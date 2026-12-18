"""Regression coverage for unselected mixed columns and the SRS §7.2 example."""

import csv
from io import StringIO
from pathlib import Path

from sdqc.models import InputError, Status
from sdqc.profiler import mixed_outside_measurements
from sdqc.reference import configure_reference, is_reference
from sdqc.reporting import HtmlReportConfig, ReportDetailLevel
from sdqc.session import Session

RAW = (Path(__file__).resolve().parents[1] / "data/samples/srs_reference_example.csv").read_bytes()
NOTICE = "Mixed columns outside numeric checks"


def opened(raw=RAW, name="srs_reference_example.csv"):
    state = Session()
    state.replace(name, raw)
    state.parse()
    state.profile()
    return state


def test_unselected_signal_is_disclosed_in_both_report_modes():
    state = opened()
    state.configure(measurements=("Time", "Temperature"))
    result = state.run_analysis()
    assert result.rows[2].status == Status.VALID
    assert result.metrics.coverage.evaluated == 0
    assert mixed_outside_measurements(result.profiles, result.metrics.measurements) == (result.profiles[1],)
    for mode in ReportDetailLevel:
        state.configure_html(HtmlReportConfig(detail_level=mode))
        html = state.prepare_report().content.decode()
        assert "Application M8 · Reporting 0.6.0" in html and "v0.8.1" in html
        assert NOTICE in html and "Signal · 2 of 3 non-missing values" in html


def test_explicit_example_retires_previous_outputs_and_preserves_cells():
    state = opened()
    state.configure(measurements=("Time", "Temperature"))
    state.run_analysis()
    old = state.prepare_csv()
    state.prepare_report()
    configure_reference(state)
    assert state.current_analysis is state.current_csv is state.current_report is None
    try:
        state.download(old)
    except InputError:
        pass
    else:
        raise AssertionError("Previous output still available")
    result = state.run_analysis()
    assert result.metrics.measurements == ("Signal",) and result.config.axis == "Time"
    assert [r.status for r in result.rows] == [
        Status.VALID, Status.MISSING, Status.INVALID, Status.NEEDS_REVIEW,
    ]
    stats = result.columns[1].statistics
    assert (stats.all_finite.mean, stats.evaluated_unflagged.mean) == (222.05, 24.1)
    state.configure_recommendations()
    state.run_recommendations()
    html = state.prepare_report().content.decode()
    assert NOTICE not in html and "SRS §7.2 example only" in html
    annotated = list(csv.reader(StringIO(state.prepare_csv().content.decode("utf-8-sig"))))
    assert [r[:-2] for r in annotated] == list(csv.reader(StringIO(RAW.decode())))
    assert [r[-2] for r in annotated[1:]] == ["VALID", "MISSING", "INVALID", "NEEDS_REVIEW"]
    assert state.source.raw == RAW and annotated[3][1] == "Error"


def test_reference_matching_uses_all_fields_and_no_filename_shortcut():
    assert is_reference(opened(b"\xef\xbb\xbf" + RAW.replace(b"\n", b"\r\n"), "other.csv").dataset)
    different = opened(RAW.replace(b"420", b"421"))
    assert not is_reference(different.dataset)
    try:
        configure_reference(different)
    except InputError:
        assert different.config is None
    else:
        raise AssertionError("Example bounds applied to another experiment")


def test_other_mixed_names_are_escaped_and_not_coerced():
    state = opened(b"index,<tag>,description\n1,5,Error\n2,Error,ok\n3,2,ok")
    state.configure(measurements=("index",))
    result = state.run_analysis()
    assert result.metrics.invalid_cells == 0
    html = state.prepare_report().content.decode()
    assert NOTICE in html and "&lt;tag&gt;" in html and "<tag>" not in html
