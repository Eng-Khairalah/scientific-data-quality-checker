"""Exercise the opt-in reference path in the actual Streamlit app."""

from test_workspace import start, visit


def test_reference_toggle_tracks_the_whole_file_and_retires_stale_results():
    app = visit(start(), "Settings")
    state = app.session_state.session
    assert state.config.measurements == ()
    assert any("Mixed columns outside numeric checks" in x.value for x in app.warning)
    switch = next(t for t in app.toggle if t.label == "Use SRS example settings")
    assert not switch.value
    switch.set_value(True).run()
    assert not app.exception and not app.error
    assert state.config.measurements == ("Signal",) and state.config.axis == "Time"
    app.button[0].click().run()
    assert not app.exception and [x.value for x in app.metric] == ["1", "3", "3"]
    visit(app, "Settings")
    app.toggle[0].set_value(False).run()
    assert state.current_analysis is None
    app.selectbox[0].select("Physics measurements").run()
    assert not app.exception and not app.toggle and state.config.measurements == ()


def test_upload_named_like_the_reference_does_not_receive_example_bounds():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].set_value((
        "srs_reference_example.csv", b"Time,Signal,Temperature\n10,1000,20\n11,Error,22",
        "text/csv",
    )).run()
    assert not app.exception and not app.toggle
    assert app.session_state.session.config.measurements == ()


def test_mixed_measurement_scope_follows_the_issues_and_download_views():
    app = visit(start(), "Settings")
    app.button[0].click().run()
    for excluded in (True, False):
        for name in ("Issues", "Reports"):
            visit(app, name)
            tab = next(t for t in app.tabs if t.label == name)
            warnings = [w.value for w in tab.warning if "Mixed columns outside" in w.value]
            assert len(warnings) == int(excluded)
            assert any("Signal · 2 of 3" in t.value for t in tab.text) == excluded
        if excluded:
            visit(app, "Settings")
            app.toggle[0].set_value(True).run()
            app.button[0].click().run()
