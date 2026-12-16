"""Recommendation inspection identifies the issue before showing any alternative."""

from test_recommendation_ui import generate, start
from test_workspace import visit


def test_choose_note_by_record_and_method_preserves_original():
    app = visit(start(), "Recommendations")
    result = generate(app)
    current = app.session_state.session.current_analysis
    picker = app.selectbox[-1]
    assert "Record 2" in picker.options[0] and "Formatting note" in picker.options[0]
    assert "Record 3" in picker.options[1] and "MISSING" in picker.options[1]
    assert app.code[-1].value == "2"
    assert any(t.value == "' 2 '" for t in app.text)
    picker.set_value(2).run()
    assert not app.exception
    assert any(t.value == "''" for t in app.text)
    assert any(t.value == "No reliable alternative available" for t in app.text)
    assert app.session_state.session.current_recommendations is result
    assert app.session_state.session.current_analysis is current
    assert current.dataset.rows[1][1] == " 2 "
    assert current.dataset.rows[2][1] == ""
