from pathlib import Path

from streamlit.testing.v1 import AppTest

from sdqc.session import Session


def start():
    return AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30,
    ).run()


def run(app):
    assert app.button[0].label == "Run Analysis"
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert app.session_state.session.current_analysis is not None


def table(app, name):
    return next(x.value for x in app.dataframe if name in x.value.columns)


def test_srs_ui_reanalysis_changed_invalid_and_recovered_settings():
    app = start()
    app.multiselect[1].select("Signal").run()
    app.selectbox[-2].select("Numeric").run()
    app.multiselect[2].select("Signal").run()
    app.selectbox[-2].select("Time").run()
    run(app)
    assert table(app, "Mean").iloc[1]["Mean"] == "N/A"
    assert table(app, "Method").iloc[0]["Unevaluated"] == 2
    assert any("manual bounds" in t.value for t in app.text)
    app.selectbox[-1].select("Manual bounds").run()
    assert app.error and not app.metric and not app.button
    app.text_input[0].set_value("0")
    app.text_input[1].set_value("100")
    app.text_input[2].set_value("Example").run()
    assert app.warning and not app.metric
    run(app)
    assert [x.value for x in app.metric] == ["1", "3", "3"]
    assert table(app, "Mean")["Mean"].tolist() == ["222.05", "24.1"]
    assert table(app, "Method").iloc[0]["Source or note"] == "Example"
    assert table(app, "Primary status")["Primary status"].tolist() == [
        "VALID", "MISSING", "INVALID", "NEEDS_REVIEW",
    ]
    assert table(app, "Original value")["Original value"].tolist() == ["—", "Error", "420"]
    app.run()
    assert app.metric and not app.exception
    app.text_input[1].set_value("500").run()
    assert not app.metric and app.warning
    run(app)
    assert app.metric[1].value == "2"
    app.text_input[0].set_value("501").run()
    assert app.error and not app.metric
    app.selectbox[0].select("Physics measurements").run()
    assert not app.metric and not app.exception
    app.multiselect[2].set_value(["Extension_mm", "Force_N"]).run()
    run(app)
    assert [x.value for x in app.metric] == ["8", "0", "0"]
    assert table(app, "Method")["Lower"].tolist() == ["-7.0", "-1.75"]


def test_text_upload_only_literal_content_and_removal():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    raw = b"label,note\nA,=1+1\nB,<b>text</b>\nC,"
    app.file_uploader[0].set_value(("a.csv", raw, "text/csv")).run()
    run(app)
    assert any("Only missingness" in t.value for t in app.text)
    assert table(app, "Primary status")["Primary status"].tolist() == ["VALID", "VALID", "MISSING"]
    assert not app.get("download_button")
    app.file_uploader[0].clear().run()
    assert not app.metric and not app.button
    app.file_uploader[0].set_value(("empty.csv", b"x,y", "text/csv")).run()
    assert not app.metric and not app.button and app.warning


def test_preview_limits_do_not_change_analysis_and_failed_run_clears_results(monkeypatch):
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].set_value(("a.csv", b"x\n" + b"NULL\n" * 12, "text/csv")).run()
    run(app)
    assert app.metric[1].value == "12"
    assert len(table(app, "Original value")) == len(table(app, "Primary status")) == 10

    def fail(self):
        raise MemoryError("sensitive details")

    monkeypatch.setattr(Session, "run_analysis", fail)
    app.button[0].click().run()
    assert not app.metric and not app.exception
    assert app.error and "sensitive" not in app.error[0].value
    assert app.session_state.session.current_analysis is None
