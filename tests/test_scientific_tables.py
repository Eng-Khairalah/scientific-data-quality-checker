"""Field styling applies only to known result columns, never to arbitrary input names."""

from table_ui import _options
from test_workspace import start, visit


def test_output_styles_are_explicit_and_read_only():
    assert _options("Record")["pinned"]
    assert _options("Category")["disabled"]
    assert _options("Mean")["alignment"] == "right"
    assert _options("Reason")["width"] > _options("Original value")["width"]


def test_raw_headers_do_not_trigger_formatting_or_hide_blank_details():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    raw = b'Category,Record,Mean\n"VALID, MISSING",00001, \nINVALID,00002,'
    app.file_uploader[0].upload("cells.csv", raw, "text/csv").run()
    assert not app.exception
    assert app.dataframe[0].value.values.tolist() == [
        ["VALID, MISSING", "00001", " "], ["INVALID", "00002", ""],
    ]
    app.button[0].click().run()
    visit(app, "Issues")
    assert not app.exception and not app.get("data_editor")
    details = [t.value for t in app.text if t.value.startswith("Original value")]
    assert len(details) == 2 and "' '" in details[0] and "''" in details[1]
    assert app.session_state.session.source.raw == raw
