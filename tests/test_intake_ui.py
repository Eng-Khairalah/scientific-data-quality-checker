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


def test_private_upload_transport_and_preview_controls(monkeypatch):
    """Exercise the same installed multipart parser above its 1 MiB default."""
    import asyncio
    import tempfile

    import streamlit as st
    from starlette.datastructures import Headers
    from starlette.formparsers import MultiPartParser

    uploader()
    assert st.get_option("server.maxUploadSize") == 20
    assert st.get_option("server.disconnectedSessionTTL") == 0
    assert st.get_option("client.disableDataExport") is True
    assert MultiPartParser.spool_max_size >= 20_000_000

    def unexpected_rollover(self):
        raise AssertionError("Upload spilled to disk")

    monkeypatch.setattr(tempfile.SpooledTemporaryFile, "rollover", unexpected_rollover)
    block = b"x" * 20_000_000

    async def body():
        yield b'--sample\r\nContent-Disposition: form-data; name="file"; filename="a.csv"\r\n\r\n'
        yield block
        yield b"\r\n--sample--\r\n"

    async def inspect():
        headers = Headers({"Content-Type": "multipart/form-data; boundary=sample"})
        form = await MultiPartParser(headers, body()).parse()
        try:
            assert await form["file"].read() == block
        finally:
            await form.close()

    asyncio.run(inspect())
