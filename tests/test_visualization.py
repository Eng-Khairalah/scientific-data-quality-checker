"""T09 uses independent coordinates, limits and statuses from the synthetic guide."""

from pathlib import Path
import pickle

import pytest

from sdqc.config import Mode, Rule
from sdqc.models import InputError
from sdqc.profiler import ColumnType
from sdqc.recommendations import generate_recommendations, RecommendationMethod, RecommendationConfig
from sdqc.visualization import WINDOW, measurement_plot


def sample(observed, file, name, axis, rule):
    path = Path(__file__).resolve().parents[1] / "data" / "samples" / (file + ".csv")
    return observed(path.read_text("utf8").replace(",", ";"), axis=axis,
                    measurements=(name,), rule=rule)


def test_signal_order_gaps_suspicious_marker_and_canonical_limits(observed):
    result = sample(observed, "srs_reference_example", "Signal", "Time", Rule(Mode.MANUAL, 0, 100))
    before = pickle.dumps(result)
    chart = measurement_plot(result, "Signal")
    line, inside, flag = chart.figure.data
    assert line.x == (1, 2, 3, 4) and line.y == (24.1, None, None, 420)
    assert not line.connectgaps and not line.line.simplify
    assert inside.marker.symbol != flag.marker.symbol and inside.marker.color != flag.marker.color
    assert flag.y == (420,) and flag.customdata[0][0] == 4
    assert (chart.flagged, chart.gaps) == (1, 2)
    axis = measurement_plot(result, "Signal", approved_axis=True).figure
    assert axis.data[0].x == (10, 11, 12, 13)
    assert [(s.y0, s.y1, s.line.dash) for s in axis.layout.shapes] == [
        (0, 0, "dash"), (100, 100, "dash")]
    assert before == pickle.dumps(result)


def test_time_axis_gaps_do_not_inherit_estimates(observed):
    a = sample(observed, "environmental_observations", "AirTemp_C", "ObservedAt", Rule())
    n = generate_recommendations(a, RecommendationConfig(
        a, RecommendationMethod.LINEAR, ("AirTemp_C",)))
    assert n.notes[0].suggested_value == 12.5
    plot = measurement_plot(a, "AirTemp_C", approved_axis=True)
    line, _, flag = plot.figure.data
    assert line.y == (10, 11, 12, None, 13, None, 14, 15, 16, 32)
    assert line.x == tuple(range(0, 36000, 3600))
    assert "explicit offsets" in plot.notice
    assert flag.customdata[0][0:2] == [10, "2026-03-01T15:00:00Z"]
    assert [s.y0 for s in plot.figure.layout.shapes] == [6.5, 20.5]


@pytest.mark.parametrize("axis", ["1;0\n1;2", "3;0\n1;2", ";0\n1;2", "bad;0\n1;2",
                                  "1e-305;0\n1;2"])
def test_disclosed_record_fallback_and_real_zero(observed, axis):
    a = observed("x;y\n" + axis, axis="x", types={"x": ColumnType.NUMERIC})
    p = measurement_plot(a, "y", approved_axis=True)
    assert "instead" in p.notice and p.figure.data[0].x == (1, 2)
    assert p.figure.data[0].y == (0, 2)


def test_temporal_microseconds_and_unequal_spacing(observed):
    a = observed("t;y\n14:00:00.000001;1\n14:00:00.000002;2\n14:00:00.000005;3", axis="t")
    p = measurement_plot(a, "y", approved_axis=True)
    assert p.figure.data[0].x == (0, .000001, .000004)
    assert "wall time" in p.notice


@pytest.mark.parametrize("rule", [Rule(Mode.OFF), Rule()])
def test_unscreened_readings_show_no_bounds_and_endpoint_gaps(observed, rule):
    a = observed("x;y\n1;\n2;0\n3;bad", rule=rule)
    f = measurement_plot(a, "y").figure
    assert not f.layout.shapes and f.data[1].name == "Unevaluated"
    assert f.layout.xaxis.range[0] < 1 and f.layout.xaxis.range[1] > 3
    assert f.data[0].y == (None, 0, None)


def test_equal_bounds_and_other_issues_do_not_hide_flags(observed):
    a = observed("x;y\n;2\n2;1", rule=Rule(Mode.MANUAL, 1, 1))
    p = measurement_plot(a, "y")
    assert len(p.figure.layout.shapes) == 1 and p.flagged == 1
    assert p.figure.data[-1].customdata[0][0] == 1


@pytest.mark.parametrize("token", ["bad", "", "5e-324", "1.79e308"])
def test_no_finite_or_unsafe_chart_returns_reason(observed, token):
    p = measurement_plot(observed("x;y\n1;" + token), "y")
    assert not p.figure and p.notice


def test_bounded_reproducible_window_and_reachable_late_flag(observed):
    a = observed("x;y\n" + "1;3\n" * WINDOW + "2;200")
    first = measurement_plot(a, "y")
    assert first.flagged == 0 and first.last == WINDOW
    second = measurement_plot(a, "y", first=WINDOW + 1)
    assert second.flagged == 1 and second.figure.data[-1].x == (WINDOW + 1,)
    assert second.figure.to_json() == measurement_plot(a, "y", first=WINDOW + 1).figure.to_json()
    for start, end in [(0, 1), (3, 2), (1, WINDOW + 1), (WINDOW + 2, WINDOW + 2)]:
        with pytest.raises(InputError):
            measurement_plot(a, "y", first=start, last=end)
    with pytest.raises(InputError):
        measurement_plot(a, "x")
