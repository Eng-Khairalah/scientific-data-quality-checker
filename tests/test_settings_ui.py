from pathlib import Path

from streamlit.testing.v1 import AppTest

from sdqc.config import Mode
from sdqc.profiler import ColumnType


def start():
    return AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30,
    ).run()


def test_sample_override_and_bounds_then_change_source():
    app = start()
    assert not app.exception
    state = app.session_state.session
    assert state.profiles[1].suggested == ColumnType.UNKNOWN
    app.multiselect[1].select("Signal").run()
    app.selectbox[-2].select("Numeric").run()
    app.multiselect[2].select("Signal").run()
    app.selectbox[-2].select("Time").run()
    assert state.config.axis == "Time" and state.config.measurements == ("Signal",)
    app.selectbox[-1].select("Manual bounds").run()
    assert not app.exception and app.error and state.config is None
    app.text_input[0].set_value("101")
    app.text_input[1].set_value("100").run()
    assert app.error and "Lower" in app.text[-1].value
    app.text_input[0].set_value("0").run()
    assert not app.error
    rule = state.config.columns[1].rule
    assert (rule.mode, rule.lower, rule.upper) == (Mode.MANUAL, 0, 100)
    app.selectbox[0].select("Physics measurements").run()
    assert not app.exception and not app.error
    assert state.config.measurements == () and state.config.axis is None
    assert not app.text_input


def test_marker_changes_and_required_column_recovery():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].set_value(("text.csv", b"id;v\nA;NA\nB;1,5", "text/csv")).run()
    app.selectbox[0].select("Semicolon").run()
    app.selectbox[2].select(",").run()
    app.text_area[0].set_value("NA").run()
    state = app.session_state.session
    assert state.profiles[1].missing == 1 and state.profiles[1].ratio == 1
    assert state.dataset.rows[0][1] == "NA"
    app.multiselect[-1].set_value(["absent"]).run()
    assert app.error and state.config is None and "absent" in app.text[-1].value
    app.multiselect[-1].set_value(["id"]).run()
    assert not app.exception and state.config.required == ("id",)
    app.text_area[0].set_value("0").run()
    assert app.error and not state.profiles and state.config is None


def test_text_only_upload_and_empty_column():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].set_value(("text.csv", b"label,empty\nA,\nB,", "text/csv")).run()
    assert not app.exception and not app.error
    assert "No numeric" in app.info[-1].value
    assert app.dataframe[1].value["Conversion"].tolist() == ["0.00%", "N/A"]
    assert not app.session_state.session.can_export
