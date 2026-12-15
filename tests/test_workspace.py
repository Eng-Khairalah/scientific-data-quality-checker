"""Exercise real Streamlit reruns, including while panels are inactive."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from sdqc.session import Session


def start():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),
                            default_timeout=40).run()
    assert not app.exception
    return app


def visit(app, name):
    app.pills(key="section").set_value(name).run()
    assert not app.exception and app.session_state.workspace == name
    return app


def test_navigation_preserves_upload_analysis_and_notes(monkeypatch):
    app = start()
    assert len(app.tabs) == 8 and not app.metric
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].set_value(("sample.csv", b"x,y\n1,2\n2,3", "text/csv")).run()
    visit(app, "Settings")
    app.multiselect[2].select("y").run()
    app.button[0].click().run()
    state = app.session_state.session
    analysis = state.current_analysis
    assert analysis and app.session_state.workspace == "Overview"
    visit(app, "Recommendations")
    app.button[1].click().run()
    notes = state.current_recommendations
    assert notes

    def unexpected(self):
        raise AssertionError("Navigation ran a scientific operation.")

    monkeypatch.setattr(Session, "run_analysis", unexpected)
    monkeypatch.setattr(Session, "run_recommendations", unexpected)
    for section in ("Issues", "Statistics", "Charts", "Reports", "Upload", "Settings"):
        visit(app, section)
        assert state.current_analysis is analysis and state.current_recommendations is notes
        assert state.source.raw == b"x,y\n1,2\n2,3"
    app.multiselect[2].unselect("y").run()
    assert not state.current_analysis and not state.current_recommendations
    visit(app, "Overview")
    assert not app.metric and any("cleared" in m.value for m in app.markdown)


def test_empty_and_invalid_navigation_cannot_show_results():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    visit(app, "Charts")
    assert not app.metric and not app.dataframe and not app.get("plotly_chart")
    visit(app, "Upload")
    app.file_uploader[0].upload("empty.csv", b"x,y\n", "text/csv").run()
    visit(app, "Overview")
    assert not app.metric and not app.button
    assert any("observations" in m.value for m in app.markdown)


def test_unexpected_run_error_clears_prior_snapshot_and_is_recoverable(monkeypatch):
    app = start()
    app.button[0].click().run()
    assert app.metric

    def failed(self):
        raise RuntimeError("private trace")

    with monkeypatch.context() as patch:
        patch.setattr(Session, "run_analysis", failed)
        app.button[0].click().run()
        assert not app.exception and not app.metric
        assert any("Analysis failed" in e.value for e in app.error)
        assert all("private" not in e.value for e in app.error)
        assert app.session_state.session.current_analysis is None
    visit(app, "Settings")
    app.button[0].click().run()
    assert app.metric and not app.error
