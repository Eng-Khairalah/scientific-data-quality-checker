"""Only accepted, current, session-local preparations are downloadable."""

from dataclasses import replace

import pytest

import sdqc.session as lifecycle
from sdqc.models import InputError
from sdqc.recommendations import RecommendationMethod
from sdqc.reporting import CsvExportConfig, HtmlReportConfig
from sdqc.session import Session

RAW = b"x,y\n1,1\n2,2\n3,3\n4,\n5,5\n6,6"


def ready():
    s = Session()
    s.replace("experiment.csv", RAW)
    s.parse()
    s.profile()
    s.configure(measurements=["y"], axis="x")
    s.run_analysis()
    s.configure_recommendations()
    return s


def expired(state, *items):
    for item in items:
        with pytest.raises(InputError, match="expired"):
            state.download(item)


def test_no_export_before_run_and_no_transfer_between_identical_sessions():
    for prepare in (Session.prepare_csv, Session.prepare_report):
        with pytest.raises(InputError):
            prepare(Session())
    a, b = ready(), ready()
    csv, report = a.prepare_csv(), a.prepare_report()
    b.prepare_csv()
    b.prepare_report()
    assert a.can_export and b.can_export
    assert a.download(csv) == b.current_csv.content and a.download(report) == report.content
    expired(b, csv, report)
    expired(a, replace(csv), replace(report))
    b.report = report
    assert b.current_report is None


@pytest.mark.parametrize("change", ["replace", "remove", "rule", "rerun", "markers", "failure"])
def test_file_and_scientific_changes_retire_both(change):
    state = ready()
    csv, report = state.prepare_csv(), state.prepare_report()
    if change == "replace":
        state.replace("experiment.csv", RAW)
    elif change == "remove":
        state.clear()
    elif change == "rule":
        state.configure(measurements=["x"])
    elif change == "rerun":
        state.run_analysis()
    elif change == "markers":
        state.profile(overrides={"y": frozenset({"NA"})})
    else:
        with pytest.raises(InputError):
            state.configure(required=["absent"])
    assert state.current_csv is state.current_report is None and not state.can_export
    expired(state, csv, report)


def test_independent_export_settings_and_notes_never_mutate_analysis():
    s = ready()
    result = s.current_analysis
    csv, report = s.prepare_csv(), s.prepare_report()
    assert report.recommendations_status == "not_generated"
    s.configure_csv(CsvExportConfig(include_bom=True))
    s.configure_csv(CsvExportConfig())
    expired(s, csv)
    assert s.current_report is report
    csv = s.prepare_csv()
    s.configure_html(HtmlReportConfig(include_charts=False))
    expired(s, report)
    report = s.prepare_report()
    s.run_recommendations()
    expired(s, report)
    report = s.prepare_report()
    assert report.recommendations_status == "available"
    s.configure_recommendations(method=RecommendationMethod.MEDIAN, columns=("y",))
    expired(s, report)
    report = s.prepare_report()
    assert report.recommendations_status == "stale" and not report.recommendation_fingerprint
    s.run_recommendations()
    expired(s, report)
    assert s.download(csv) == csv.content and s.current_analysis is result


@pytest.mark.parametrize("kind", ["csv", "html"])
@pytest.mark.parametrize("failure", ["run", "version", "settings", "memory"])
def test_generation_discarded_on_supersession_or_failure(monkeypatch, kind, failure):
    state = ready()
    prepare = state.prepare_csv if kind == "csv" else state.prepare_report
    old = prepare()
    function = "generate_annotated_csv" if kind == "csv" else "generate_html_report"
    original = getattr(lifecycle, function)

    def interrupt(*args, **kwargs):
        expired(state, old)
        if failure == "memory":
            raise MemoryError()
        item = original(*args, **kwargs)
        if failure == "version":
            return replace(item, reporting_version="old")
        if failure == "run":
            state.run_analysis()
        elif kind == "csv":
            state.configure_csv(CsvExportConfig(include_bom=True))
        else:
            state.run_recommendations()
        return item

    monkeypatch.setattr(lifecycle, function, interrupt)
    with pytest.raises(MemoryError if failure == "memory" else InputError):
        prepare()
    assert not state.can_export
    expired(state, old)
