import json

from test_workspace import start, visit


def test_environmental_chart_uses_only_observations_across_windows():
    app = start()
    app.selectbox[0].select("Environmental observations").run()
    app.multiselect[2].select("AirTemp_C").run()
    app.selectbox[-2].select("ObservedAt").run()
    app.button[0].click().run()
    a = app.session_state.session.current_analysis
    visit(app, "Charts")

    def figure():
        assert not app.error and not app.exception
        return json.loads(app.get("plotly_chart")[0].proto.spec)

    assert figure()["data"][0]["x"] == list(range(1, 11))
    app.segmented_control[0].set_value("Approved axis").run()
    assert figure()["data"][0]["x"][1] == 3600
    assert [s["y0"] for s in figure()["layout"]["shapes"]] == [6.5, 20.5]
    app.number_input[0].set_value(9).run()
    assert figure()["data"][0]["y"] == [16, 32]
    assert figure()["data"][-1]["customdata"][0][0] == 10
    app.number_input[1].set_value(1).run()
    assert any("0 of 1 suspicious" in m.value for m in app.markdown)
    assert a is app.session_state.session.current_analysis


def test_unselected_or_temporarily_unavailable_plot(monkeypatch):
    app = start()
    app.button[0].click().run()
    visit(app, "Charts")
    assert not app.get("plotly_chart") and any("No measurement" in m.value for m in app.info)
    visit(app, "Settings")
    app.multiselect[2].select("Temperature").run()
    app.button[0].click().run()

    def failure(*args, **kwargs):
        raise ValueError("sensitive details")

    monkeypatch.setattr("chart_ui.measurement_plot", failure)
    visit(app, "Charts")
    assert app.error and "sensitive" not in app.error[0].value
    assert any("Raw reading" in d.value for d in app.dataframe)
    assert app.session_state.session.current_analysis
