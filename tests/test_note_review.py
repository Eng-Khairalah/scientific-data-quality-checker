from test_workspace import start, visit


def test_evidence_is_independent_and_can_be_revisited():
    app = start()
    app.selectbox[0].select("Environmental observations").run()
    app.multiselect[2].select("AirTemp_C").run()
    app.selectbox[-2].select("ObservedAt").run()
    app.button[0].click().run()
    visit(app, "Recommendations")
    a = app.session_state.session.current_analysis
    assert app.radio[-1].value == "Disabled"
    app.radio[-1].set_value("Linear interpolation").run()
    app.multiselect[-1].select("AirTemp_C").run()
    app.button[1].click().run()
    assert not app.exception and not app.error
    notes = app.session_state.session.current_recommendations
    assert app.code[-1].value == "12.5"
    assert any("Record 3" in t.value and "Record 5" in t.value for t in app.text)
    assert any("Not an observed measurement" in w.value for w in app.warning)
    assert any("Scientific limitations" in m.value for m in app.markdown)
    for tab in ("Charts", "Statistics", "Issues", "Recommendations"):
        visit(app, tab)
        assert a is app.session_state.session.current_analysis
        assert notes is app.session_state.session.current_recommendations
    app.checkbox[0].uncheck().run()
    assert not app.session_state.session.current_recommendations
    assert a is app.session_state.session.current_analysis
    assert any("Previous recommendations cleared" in w.value for w in app.warning)
    assert not app.get("data_editor")
