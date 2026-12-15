from sys import float_info

import pytest

from sdqc.axis import prepare_axis
from sdqc.config import Mode, Rule
from sdqc.profiler import ColumnType
from sdqc.recommendations import _interpolate


def attempt(a, row=2):
    return _interpolate(a, a.rows[row - 1].issues[-1], 1, prepare_axis(a))


@pytest.mark.parametrize("axis,expected", [
    (("10", "12", "14"), 22), (("10", "11", "14"), 21),
    (("2026-01-01", "2026-01-02", "2026-01-05"), 21),
    (("01:00", "01:15", "02:00"), 21),
    (("2026-01-01T00:00:00Z", "2026-01-01T01:00:01+01:00", "2026-01-01T00:00:04Z"), 21),
    (tuple(f"9998-01-01T01:00:00.00000{i}Z" for i in (1, 2, 5)), 21),
])
def test_weighted_interpolation_and_anchor_provenance(observed, axis, expected):
    a = observed(f"x;y\n{axis[0]};20\n{axis[1]};\n{axis[2]};24", axis="x")
    result = attempt(a)
    assert result.value == expected and not result.reason
    e = result.evidence
    assert (e.left.row_number, e.right.row_number) == (1, 3)
    assert (e.left.axis_value, e.target, e.right.axis_value) == axis
    assert (e.left.measurement, e.right.measurement) == (20, 24)


@pytest.mark.parametrize("positions", [
    ("0", "1", "1"), ("0", "2", "1"), ("0", "1", "2", "1"), ("0", "1", "2", "2"),
    ("0", "NaN", "2"), ("0", "bad", "2"), ("0", "Inf", "2"),
    ("9007199254740992", "9007199254740993", "9007199254740994"),
])
def test_invalid_or_collapsed_numeric_axis_anywhere(observed, positions):
    text = "x;y\n" + "\n".join(f"{p};{y}" for p, y in zip(positions, ("1", "", "2", "3")))
    a = observed(text, axis="x", types={"x": ColumnType.NUMERIC})
    assert attempt(a).value is None and attempt(a).reason


@pytest.mark.parametrize("middle", [
    "2026-01-01T00:00:01", "2026-01-01", "01/01/2026", "01:00:00Z",
    "2026-01-01T01:00:00+01:00", "2026-01-01T00:00:00.0000009Z",
    "2026-01-01T00:00:01-00:00", "2026-01-01T00:00:01+00:60",
])
def test_ambiguous_mixed_duplicate_or_unsupported_time_axis(observed, middle):
    text = f"x;y\n2026-01-01T00:00:00Z;1\n{middle};\n2026-01-01T00:00:04Z;2"
    a = observed(text, axis="x", types={"x": ColumnType.TIME})
    assert attempt(a).value is None and attempt(a).reason


@pytest.mark.parametrize("data,row", [
    ("0;\n1;2\n2;3", 1), ("0;2\n1;3\n2;", 3),
    ("0;2\n1;\n2;\n3;4", 2), ("0;2\n1;\n2;\n3;4", 3),
    ("0;101\n1;\n2;3", 2), ("0;3\n1;\n2;bad", 2),
    ("0;2\n1;Error\n2;3", 2), ("0;2\n1;101\n2;3", 2),
])
def test_no_extrapolation_chaining_or_bad_anchors(observed, data, row):
    attempt_result = attempt(observed("x;y\n" + data, axis="x"), row)
    assert attempt_result.value is None and attempt_result.reason


@pytest.mark.parametrize("rule", [Rule(), Rule(Mode.OFF)])
def test_no_unevaluated_anchors_or_unapproved_axis(observed, rule):
    text = "x;y\n1;1\n2;\n3;4"
    assert attempt(observed(text, rule=rule, axis="x")).value is None
    assert attempt(observed(text)).value is None


def test_extreme_numeric_positions_and_measurements(observed):
    m = float_info.max
    a = observed(f"x;y\n-{m};-{m}\n0;\n{m};{m}", rule=Rule(Mode.MANUAL, -m, m), axis="x")
    assert attempt(a).value == 0
    outcome = attempt(observed("x;y\n0;0\n1;\n2;5e-324", axis="x"))
    assert outcome.value is None and "reliably" in outcome.reason
