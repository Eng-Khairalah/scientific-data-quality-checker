"""One measurement and one record window, including real zeros and flagged points."""

import pickle

import pytest

from sdqc.config import Mode, Rule
from sdqc.models import InputError
from sdqc.visualization import distribution_plot
from test_workspace import start, visit


@pytest.mark.parametrize("kind", ["Histogram", "Box plot"])
@pytest.mark.parametrize("rule", [Rule(Mode.OFF), Rule(Mode.MANUAL, 0, 3)])
def test_distribution_never_fills_or_screens_observations(observed, kind, rule):
    a = observed("x;y\n1;10\n2;0\n3;bad\n4;2\n5;\n6;3\n7;150", rule=rule)
    before = pickle.dumps(a)
    f = distribution_plot(a, "y", kind, 2, 7)
    assert f.data[0].x == (0, 2, 3, 150)
    assert f.data[0].type == ("box" if kind == "Box plot" else "histogram")
    assert pickle.dumps(a) == before


def test_unsuitable_samples_and_ranges_refused(observed):
    for ys in ("1 2 3 bad", "1 1 1 1", "1e200 1 2 3"):
        a = observed("x;y\n" + "\n".join(f"{i};{v}" for i, v in enumerate(ys.split())))
        with pytest.raises(InputError):
            distribution_plot(a, "y", "Histogram", 1, 4)
    a = observed("x;y\n" + "1;2\n"*500 + "2;3")
    with pytest.raises(InputError):
        distribution_plot(a, "y", "Box plot", 1, 501)


def test_opt_in_and_narrow_range_leave_analysis_in_place():
    app = start()
    app.selectbox[0].select("Environmental observations").run()
    app.multiselect[2].select("AirTemp_C").run()
    app.button[0].click().run()
    a = app.session_state.session.current_analysis
    visit(app, "Charts")
    assert len(app.get("plotly_chart")) == 1
    for kind in ("Box plot", "Histogram"):
        app.segmented_control[-1].set_value(kind).run()
        assert len(app.get("plotly_chart")) == 2
        assert any("8 finite readings" in t.value for t in app.text)
    app.number_input[1].set_value(2).run()
    assert len(app.get("plotly_chart")) == 1
    assert any("at least four" in i.value for i in app.info)
    assert app.session_state.session.current_analysis is a and not app.exception
