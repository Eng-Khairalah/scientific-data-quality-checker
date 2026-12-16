"""Tests for annotated CSV export, original cell preservation, collisions, and formula risk."""

from codecs import BOM_UTF8
import csv
import io
from pathlib import Path
import pickle

import pytest

from sdqc.analyzer import analyze
from sdqc.config import Mode, Rule, build_config
from sdqc.loader import load_csv
from sdqc.profiler import ColumnType, profile_dataset
from sdqc.recommendations import (
    RecommendationConfig, RecommendationMethod as Method, generate_recommendations,
)
from sdqc.reporting import (
    CsvExportConfig, generate_annotated_csv, is_formula_risk_cell,
)

SAMPLES = Path(__file__).resolve().parents[1] / "data" / "samples"


def _analyze_sample(filename, *, axis=None, rules=None, delimiter=None):
    raw = (SAMPLES / filename).read_bytes()
    data = load_csv(filename, raw, delimiter=delimiter)
    profiles = profile_dataset(data)
    rules = rules or {}
    config = build_config(
        data, profiles, axis=axis, measurements=rules, rules=rules,
        types={name: ColumnType.NUMERIC for name in rules},
    )
    return analyze(data, config, profiles=profiles)


def _reparse(content: bytes, *, delimiter: str, encoding: str):
    if encoding == "utf-8-sig":
        assert content.startswith(BOM_UTF8)
    else:
        assert not content.startswith(BOM_UTF8)
    text = content.decode(encoding)
    return list(csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True))


def test_srs_reference_annotated_csv_and_no_estimates_injected():
    analysis = _analyze_sample(
        "srs_reference_example.csv",
        axis="Time",
        rules={"Signal": Rule(Mode.MANUAL, 0, 100)},
    )
    # Generate recommendations too, to prove annotated CSV stays independent of them.
    recs = generate_recommendations(analysis, RecommendationConfig(analysis))
    assert recs.summary.total == 3

    before = pickle.dumps(analysis)
    artifact = generate_annotated_csv(analysis)
    assert pickle.dumps(analysis) == before

    assert artifact.record_count == 4
    assert artifact.annotation_columns == ("quality_status", "quality_reasons")
    assert artifact.collision_renamed == ()
    assert artifact.encoding == "utf-8"
    assert artifact.delimiter == ","

    parsed = _reparse(artifact.content, delimiter=",", encoding="utf-8")
    assert parsed[0] == ["Time", "Signal", "Temperature", "quality_status", "quality_reasons"]
    assert [row[:3] for row in parsed[1:]] == [
        ["10", "24.1", "20"],
        ["11", "—", "21"],
        ["12", "Error", "22"],
        ["13", "420", "20"],
    ]
    assert [row[3] for row in parsed[1:]] == ["VALID", "MISSING", "INVALID", "NEEDS_REVIEW"]
    assert parsed[1][4] == ""
    assert "Signal: MISSING" in parsed[2][4]
    assert "Signal: INVALID" in parsed[3][4]
    assert "Signal: NEEDS_REVIEW" in parsed[4][4]
    assert artifact == generate_annotated_csv(analysis)


def test_environmental_csv_ignores_estimates_and_preserves_observations():
    analysis = _analyze_sample(
        "environmental_observations.csv",
        axis="ObservedAt",
        rules={"AirTemp_C": Rule()},
    )
    recs = generate_recommendations(
        analysis, RecommendationConfig(analysis, Method.MEDIAN, ("AirTemp_C",))
    )
    assert recs.summary.estimates == 2

    artifact = generate_annotated_csv(analysis)
    parsed = _reparse(artifact.content, delimiter=",", encoding="utf-8")
    assert len(parsed) == 11
    assert [row[3] for row in parsed[1:]] == [
        "10", "11", "12", "", "13", "Error", "14", "15", "16", "32",
    ]
    assert [row[4] for row in parsed[1:]] == [
        "VALID", "VALID", "VALID", "MISSING", "VALID",
        "INVALID", "VALID", "VALID", "VALID", "NEEDS_REVIEW",
    ]
    assert "13.0" not in parsed[4][5] and "13" not in parsed[6][5]


def test_physics_clean_dataset_csv():
    analysis = _analyze_sample(
        "physics_measurements.csv",
        axis="Elapsed_s",
        rules={"Extension_mm": Rule(), "Force_N": Rule()},
    )
    artifact = generate_annotated_csv(analysis)
    parsed = _reparse(artifact.content, delimiter=",", encoding="utf-8")
    assert len(parsed) == 9
    assert all(row[3] == "VALID" and row[4] == "" for row in parsed[1:])
    assert not artifact.formula_risk.has_risk


def test_data_integrity_cases_preserves_tokens_multiline_whitespace_and_multi_issues():
    analysis = _analyze_sample(
        "data_integrity_cases.csv",
        rules={"Offset_mV": Rule(Mode.MANUAL, -2, 3.5), "Current_mA": Rule(Mode.MANUAL, 1, 5)},
    )
    artifact = generate_annotated_csv(analysis)
    parsed = _reparse(artifact.content, delimiter=",", encoding="utf-8")
    assert [tuple(row[:5]) for row in parsed[1:]] == list(analysis.dataset.rows)
    assert parsed[1][0] == "0001" and parsed[1][1] == "NA"
    assert parsed[3][2] == " 3.5 " and parsed[3][4] == 'Probe "A"'
    assert parsed[5][4].splitlines() == ["First line", "Second line"]
    assert [row[5] for row in parsed[1:]] == [
        "VALID", "VALID", "VALID", "INVALID", "INVALID", "MISSING",
    ]
    # Row 5 has both Offset_mV INVALID (-Inf) and Current_mA MISSING ("   ").
    assert "Offset_mV: INVALID" in parsed[5][6] and "Current_mA: MISSING" in parsed[5][6]
    # Row 6 has both Offset_mV MISSING ("—") and Current_mA NEEDS_REVIEW ("9").
    assert "Offset_mV: MISSING" in parsed[6][6] and "Current_mA: NEEDS_REVIEW" in parsed[6][6]
    # Legitimate negative "-2" must not trigger formula risk; only "-Inf" at row 5 starts with non-numeric "-".
    assert artifact.formula_risk.flagged_cells == 1
    assert artifact.formula_risk.sample_locations == ((5, "Offset_mV"),)


def test_m4_fixture_preserves_whitespace_and_excludes_formatting_or_estimates():
    analysis = _analyze_sample(
        "recommendation_examples.csv",
        axis="Step",
        rules={
            "Odd": Rule(Mode.MANUAL, 0, 5),
            "Even": Rule(Mode.MANUAL, 0, 32),
            "Series": Rule(Mode.MANUAL, 0, 40),
            "Precision": Rule(Mode.MANUAL, -50, 50),
        },
    )
    generate_recommendations(
        analysis, RecommendationConfig(analysis, Method.MEDIAN, ("Odd", "Even"))
    )
    artifact = generate_annotated_csv(analysis)
    parsed = _reparse(artifact.content, delimiter=",", encoding="utf-8")
    assert [tuple(r[:7]) for r in parsed[1:]] == list(analysis.dataset.rows)
    assert parsed[1][6] == " 1.234567890123456789 "
    assert parsed[3][6] == " 24.1 "
    assert parsed[4][6] == " -12.5 "


@pytest.mark.parametrize("sep", [",", ";", "\t"])
@pytest.mark.parametrize("bom", [False, True])
def test_delimiters_bom_unicode_and_collisions(observed, sep, bom):
    header = sep.join(["quality_status", "Quality_Reasons", "quality_status_2", "val"])
    rows = sep.join(['"001"', '"a\nb"', '"Δ °C"', "2"]) + "\n" + sep.join(["002", "NA", '"q""x"', ""])
    raw = (header + "\n" + rows).encode("utf-8")
    data = load_csv("unicode.csv", raw, delimiter=sep)
    profiles = profile_dataset(data)
    cfg = build_config(
        data, profiles, measurements=("val",),
        types={"quality_status": ColumnType.ID, "Quality_Reasons": ColumnType.TEXT,
               "quality_status_2": ColumnType.TEXT, "val": ColumnType.NUMERIC},
    )
    analysis = analyze(data, cfg, profiles=profiles)
    artifact = generate_annotated_csv(analysis, CsvExportConfig(include_bom=bom))
    assert artifact.annotation_columns == ("quality_status_3", "quality_reasons_2")
    assert artifact.collision_renamed == (
        ("quality_status", "quality_status_3"),
        ("quality_reasons", "quality_reasons_2"),
    )
    parsed = _reparse(artifact.content, delimiter=sep, encoding=artifact.encoding)
    assert parsed[0] == [
        "quality_status", "Quality_Reasons", "quality_status_2", "val",
        "quality_status_3", "quality_reasons_2",
    ]
    assert [tuple(r[:4]) for r in parsed[1:]] == list(data.rows)
    assert parsed[1][4] == "VALID" and parsed[2][4] == "MISSING"


def test_formula_risk_detection_distinguishes_negative_numbers_and_never_mutates(observed):
    for safe in ("", "   ", "-2", "-15.7", "-9999.0", "-1.5e-4", " -3.5 ", "-2,5", "0", "24.1"):
        assert not is_formula_risk_cell(safe), safe
    for risky in ("=1+1", " =cmd", "+A1", "+10", "@SUM(1,2)", "-1+1", "-A1", "\t1", "\r1", "-Inf"):
        assert is_formula_risk_cell(risky), risky

    analysis = observed("=hdr;y\n=1+1;-15.7\n;-1+1\n+SUM(A1);-2")
    artifact = generate_annotated_csv(analysis)
    assert artifact.formula_risk.has_risk
    assert artifact.formula_risk.original_flagged_cells == 4  # header =hdr + 3 cells (=1+1, -1+1, +SUM)
    # Row 2 has missing cell in column '=hdr', so quality_reasons starts with '=hdr: MISSING...'
    assert artifact.formula_risk.annotation_flagged_cells == 1
    assert artifact.formula_risk.flagged_cells == 5
    parsed = _reparse(artifact.content, delimiter=";", encoding="utf-8")
    assert parsed[0][:2] == ["=hdr", "y"]
    assert [tuple(r[:2]) for r in parsed[1:]] == list(analysis.dataset.rows)


@pytest.mark.parametrize("bom", [False, True])
def test_literal_bom_in_first_header_roundtrips_with_signature_aware_reader(observed, bom):
    result = observed('"\ufeffidentifier";y\n001;0\n002;')
    artifact = generate_annotated_csv(result, CsvExportConfig(include_bom=bom))
    decoded = artifact.content.decode("utf-8-sig")
    header = next(csv.reader(io.StringIO(decoded), delimiter=";"))
    assert header[0] == result.dataset.headers[0] == "\ufeffidentifier"
    assert "fully quoted" in artifact.quoting
    assert is_formula_risk_cell("\ufeff =1+1")


def test_repeated_header_budget_fails_closed_for_both_formats(observed, monkeypatch):
    from sdqc.models import InputError
    from sdqc.reporting import generate_html_report

    result = observed("x" * 1000 + ";y\n" + ";\n" * 40)
    monkeypatch.setattr("sdqc.reporting.MAX_EXPORT_BYTES", 30_000)
    for generate in (generate_annotated_csv, generate_html_report):
        with pytest.raises(InputError, match="No partial download"):
            generate(result)
    assert len(result.rows) == 40
