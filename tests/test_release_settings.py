"""Preserve researcher choices during transient invalid drafts."""

import pytest

from review_ui import _conversion
from sdqc.config import Mode
from test_workspace import start


def test_invalid_earlier_rule_does_not_reset_later_column():
    app = start()
    app.selectbox[0].select("Physics measurements").run()
    app.multiselect[2].select("Extension_mm").select("Force_N").run()
    app.selectbox[-1].select("Disabled").run()
    app.selectbox[-2].select("Manual bounds").run()
    state = app.session_state.session
    assert app.error and state.config is None
    assert app.selectbox[-1].value == "Disabled"
    app.text_input[0].set_value("1")
    app.text_input[1].set_value("5").run()
    assert not app.error and not app.exception
    assert state.config.columns[2].rule.mode == Mode.OFF
    assert state.config.columns[1].rule.lower == 1


@pytest.mark.parametrize("finite,expected", [
    (0, "0.00%"), (1, "<0.01%"), (79999, "<80.00%"), (80000, "80.00%"),
    (80001, ">80.00%"), (99999, ">99.99%"), (100000, "100.00%"),
])
def test_conversion_keeps_threshold_and_endpoints_unambiguous(finite, expected):
    assert _conversion(finite, 100000) == expected
    assert _conversion(0, 0) == "N/A"
