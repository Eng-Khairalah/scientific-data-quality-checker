"""Exercise the report tab through real Streamlit reruns."""

import csv
import io

import pytest

from sdqc.session import Session
from test_workspace import start, visit


def click(app, label):
    next(b for b in app.button if b.label == label).click().run()
    assert not app.exception


def upload():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    raw = b'quality_status,QUALITY_REASONS,y\n001,"a\nb",2\n002,=1+1,\n003,NA,5'
    app.file_uploader[0].set_value(("mixed.csv", raw, "text/csv")).run()
    visit(app, "Reports")
    assert not app.get("download_button")
    visit(app, "Settings")
    app.multiselect[2].select("y").run()
    click(app, "Run Analysis")
    visit(app, "Reports")
    assert not app.error and not app.get("download_button")
    return app


def downloads(app):
    return [item.proto.label for item in app.get("download_button")]


def test_uploaded_mixed_file_to_downloads_and_independent_invalidations():
    app = upload()
    state = app.session_state.session
    assert any("Excel" in w.value for w in app.warning)
    click(app, "Prepare CSV")
    assert not app.error
    assert downloads(app) == ["Download annotated CSV"]
    assert any("formula triggers" in w.value for w in app.warning)
    assert sum("Name collision" in m.value for m in app.info) == 2
    item = state.current_csv
    parsed = list(csv.reader(io.StringIO(state.download(item).decode(), newline="")))
    assert parsed[0][-2:] == ["quality_status_2", "quality_reasons_2"]
    assert [tuple(r[:3]) for r in parsed[1:]] == list(state.dataset.rows)
    assert [r[3] for r in parsed[1:]] == ["VALID", "MISSING", "VALID"]
    click(app, "Prepare HTML report")
    assert not app.error and downloads(app) == ["Download annotated CSV", "Download HTML report"]
    report = state.current_report
    assert report.total_issues == state.current_analysis.metrics.total_issues == 1
    assert state.dataset.fingerprint in state.download(report).decode()
    visit(app, "Issues")
    visit(app, "Reports")
    assert state.current_csv is item and state.current_report is report
    next(w for w in app.checkbox if w.label == "Include UTF-8 BOM").check().run()
    assert downloads(app) == ["Download HTML report"]
    click(app, "Prepare CSV")
    assert state.current_csv.content.startswith(b"\xef\xbb\xbf")
    visit(app, "Recommendations")
    click(app, "Generate Recommendations")
    visit(app, "Reports")
    assert downloads(app) == ["Download annotated CSV"]
    click(app, "Prepare HTML report")
    assert state.current_report.total_recommendations == 1
    visit(app, "Settings")
    app.multiselect[2].unselect("y").run()
    visit(app, "Reports")
    assert not downloads(app) and not state.can_export
    assert any("Downloads cleared" in w.value for w in app.warning)


def test_report_mode_and_chart_controls_use_separate_settings():
    app = upload()
    state = app.session_state.session
    analysis = state.current_analysis
    next(w for w in app.number_input if w.label == "First chart record").set_value(2).run()
    click(app, "Prepare HTML report")
    assert b"2 displayed of 3 total" in state.current_report.content
    next(w for w in app.segmented_control if w.label == "Report detail").set_value("Summary").run()
    assert not downloads(app)
    next(w for w in app.checkbox if w.label == "Include scientific charts").uncheck().run()
    click(app, "Prepare HTML report")
    assert not state.current_report.included_rows
    assert b"Visualizations were omitted" in state.current_report.content
    assert state.current_analysis is analysis
    visit(app, "Upload")
    app.file_uploader[0].set_value(("new.csv", b"x,y\n1,2", "text/csv")).run()
    visit(app, "Reports")
    assert not downloads(app) and state.current_report is None


@pytest.mark.parametrize("method,button", [
    ("prepare_csv", "Prepare CSV"), ("prepare_report", "Prepare HTML report"),
])
def test_failures_do_not_disclose_source_or_tracebacks(monkeypatch, method, button):
    app = upload()

    def fail(self):
        raise RuntimeError("sensitive failure detail")

    with monkeypatch.context() as patch:
        patch.setattr(Session, method, fail)
        click(app, button)
        assert app.error and not downloads(app)
        assert "sensitive" not in str(app.error)
    click(app, button)
    assert not app.error and len(downloads(app)) == 1
