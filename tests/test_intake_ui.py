from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def uploader():
    app = AppTest.from_file(APP, default_timeout=30).run()
    app.radio[0].set_value("Upload CSV").run()
    assert not app.exception and not app.dataframe
    return app


def test_live_upload_preview_and_removal():
    app = uploader()
    raw = b"Record,label\n001,NA\n" + b"002,x\n" * 11
    app.file_uploader[0].upload("source.csv", raw, "text/csv").run()
    assert not app.exception and not app.error
    assert app.session_state.session.dataset.shape == (12, 2)
    assert app.session_state.session.source.raw == raw
    preview = app.dataframe[0].value
    assert preview.shape == (10, 2)
    assert list(preview.index) == list(range(1, 11))
    assert list(preview.iloc[0]) == ["001", "NA"]
    app.file_uploader[0].clear().run()
    assert not app.dataframe and app.session_state.session.source is None


def test_ambiguous_dialect_recovery_then_malformed_replacement():
    app = uploader()
    app.file_uploader[0].set_value(("a.csv", b"x,y;z\n1,2;3", "text/csv")).run()
    assert app.error and not app.dataframe
    assert "delimiter" in app.text[-1].value
    app.selectbox[0].select("Semicolon").run()
    assert list(app.dataframe[0].value.columns) == ["x,y", "z"]
    app.file_uploader[0].set_value(("b.csv", b"x,x\n1,2", "text/csv")).run()
    assert not app.exception and app.error and not app.dataframe
    assert "Duplicate" in app.text[-1].value
    assert app.session_state.session.dataset is None
    assert app.selectbox[0].value == "Auto"


def test_header_only_ui_and_return_to_samples():
    app = uploader()
    app.file_uploader[0].set_value(("header.csv", b"p,q", "text/csv")).run()
    assert app.warning and "No observations" in app.warning[0].value
    assert not app.dataframe
    app.radio[0].set_value("Synthetic samples").run()
    assert not app.exception and not app.file_uploader
    assert app.session_state.session.source.name == "srs_reference_example.csv"
