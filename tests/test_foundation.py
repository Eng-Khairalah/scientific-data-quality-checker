"""M1 checks only. These do not exercise the SRS analysis scenarios."""

import csv
from importlib import import_module
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys
import tomllib

import pytest

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "data" / "samples"
FIXTURES = {
    "srs_reference_example.csv": (["Time", "Signal", "Temperature"], 4),
    "physics_measurements.csv": (["Elapsed_s", "Extension_mm", "Force_N"], 8),
    "environmental_observations.csv": (
        ["ObservationID", "ObservedAt", "Habitat", "AirTemp_C"], 10
    ),
    "data_integrity_cases.csv": (
        ["SampleID", "Group", "Offset_mV", "Current_mA", "Note"], 6
    ),
}


def read_sample(name):
    with (SAMPLES / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream, strict=True))


def test_package_imports_without_loading_streamlit():
    # A fresh interpreter prevents earlier UI tests from masking an import.
    subprocess.run(
        [
            sys.executable, "-c",
            "import importlib, pkgutil, sys, sdqc\n"
            "for module in pkgutil.iter_modules(sdqc.__path__):\n"
            "    importlib.import_module('sdqc.' + module.name)\n"
            "assert 'streamlit' not in sys.modules",
        ],
        cwd=ROOT,
        check=True,
    )


def test_dependencies_import_at_pinned_versions():
    pins = (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
    assert len(pins) == 5
    assert {line.split("==")[0] for line in pins} == {
        "pandas", "numpy", "streamlit", "plotly", "pytest"
    }
    for line in pins:
        package, pin = line.split("==")
        import_module(package)
        assert version(package) == pin


def test_project_layout():
    files = [
        "app.py", ".streamlit/config.toml", ".gitignore", "README.md",
        "requirements.txt", "AGENTS.md", "START_HERE.md", "data/samples/README.md",
        "docs/SRS.md", "docs/MASTER_PROMPT.md", "docs/DECISIONS.md",
        "docs/TRACEABILITY.md", "docs/IMPLEMENTATION_STATUS.md",
        "scripts/check_local.py",
    ]
    modules = (
        "__init__", "models", "loader", "profiler", "config", "validator",
        "outliers", "analyzer", "statistics", "recommendations", "visualization",
        "reporting",
    )
    files.extend(f"sdqc/{name}.py" for name in modules)
    for path in files:
        assert (ROOT / path).is_file(), path
        assert (ROOT / path).stat().st_size > 0, path


@pytest.mark.parametrize("name", FIXTURES)
def test_fixture_structure(name):
    header, *rows = read_sample(name)
    expected_header, expected_count = FIXTURES[name]
    assert header == expected_header
    assert len(rows) == expected_count
    assert all(len(row) == len(header) for row in rows)


def test_srs_source_matches_specification():
    assert read_sample("srs_reference_example.csv")[1:] == [
        ["10", "24.1", "20"],
        ["11", "—", "21"],
        ["12", "Error", "22"],
        ["13", "420", "20"],
    ]


def test_physics_and_environmental_inputs():
    physics = read_sample("physics_measurements.csv")[1:]
    assert physics[0] == ["0", "0", "0"]
    assert physics[-1] == ["7", "14", "3.5"]
    observations = read_sample("environmental_observations.csv")[1:]
    assert observations[0][:3] == ["E01", "2026-03-01T06:00:00Z", "meadow"]
    assert [r[-1] for r in observations] == [
        "10", "11", "12", "", "13", "Error", "14", "15", "16", "32"
    ]


def test_integrity_tokens_and_multiline_record():
    rows = read_sample("data_integrity_cases.csv")[1:]
    assert rows[0] == ["0001", "NA", "0", "1", "Baseline, stable"]
    assert rows[1][2:] == ["-2", "2", "Δ at 20 °C"]
    assert rows[2][2:] == [" 3.5 ", "3", 'Probe "A"']
    assert rows[3][2] == "Inf"
    assert rows[4][2:4] == ["-Inf", "   "]
    assert rows[4][4].splitlines() == ["First line", "Second line"]
    assert rows[5][2:4] == ["—", "9"]


def test_local_streamlit_configuration():
    from streamlit import config

    settings = tomllib.loads((ROOT / ".streamlit/config.toml").read_text("utf-8"))
    assert settings["server"]["address"] == "127.0.0.1"
    assert settings["browser"]["gatherUsageStats"] is False
    assert config.get_option("server.address") == "127.0.0.1"
    assert config.get_option("browser.gatherUsageStats") is False


def test_app_runs_and_selects_original_samples():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not app.exception
    assert app.title[0].value == "Scientific Data Quality Checker"
    assert "Synthetic samples · M8 · v0.8.1" == app.caption[0].value
    assert "not available yet" in app.info[0].value
    assert not app.get("file_uploader")
    options = app.selectbox[0].options
    assert len(options) == len(FIXTURES)
    for option, name in zip(options, FIXTURES, strict=True):
        app.selectbox[0].select(option).run()
        assert not app.exception and not app.error
        assert app.caption[1].value == name
        assert app.code[0].value.strip() == (SAMPLES / name).read_text("utf-8").strip()
        assert len(app.get("download_button")) == 2
