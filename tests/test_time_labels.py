"""Source time ticks annotate the same strictly increasing elapsed coordinates."""

from sdqc.visualization import measurement_plot
from test_workspace import start, visit


def test_repeated_wall_clock_and_precision_keep_exact_zone(observed):
    first = "2026-10-25T02:00:00.000001+02:00"
    last = "2026-10-25T02:00:00.000002+01:00"
    a = observed(f"t;y\n{first};0\n{last};200", axis="t")
    src = measurement_plot(a, "y", approved_axis=True)
    elapsed = measurement_plot(a, "y", approved_axis=True, source_time=False)
    assert src.axis == "Source time" and elapsed.axis == "Elapsed seconds"
    assert src.figure.data[0].x == elapsed.figure.data[0].x == (0, 3600.000001)
    assert src.figure.layout.xaxis.ticktext == (
        "2026-10-25<br>02:00:00<br>.000001<br>+02:00",
        "2026-10-25<br>02:00:00<br>.000002<br>+01:00",
    )
    assert elapsed.figure.layout.xaxis.ticktext is None
    assert src.figure.data[-1].customdata[0] == [2, last, "200.0"]


def test_date_ticks_do_not_invent_samples(observed):
    a = observed("t;y\n2026-01-01;1\n2026-01-02;\n2026-02-01;2", axis="t")
    p = measurement_plot(a, "y", approved_axis=True)
    assert p.axis == "Source date"
    assert p.figure.layout.xaxis.tickvals == (0, 31)
    assert p.figure.data[0].y == (1, None, 2)
    assert not p.figure.data[0].connectgaps


def test_time_choice_only_changes_labels():
    app = start()
    app.selectbox[0].select("Environmental observations").run()
    app.multiselect[2].select("AirTemp_C").run()
    app.selectbox[-2].select("ObservedAt").run()
    app.button[0].click().run()
    result = app.session_state.session.current_analysis
    visit(app, "Charts")
    app.segmented_control[0].set_value("Approved axis").run()
    assert "Source time" in app.get("plotly_chart")[0].proto.spec
    app.segmented_control[1].set_value("Elapsed").run()
    assert "Elapsed seconds" in app.get("plotly_chart")[0].proto.spec
    assert app.session_state.session.current_analysis is result
    assert not app.exception and not app.error
