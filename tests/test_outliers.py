from math import inf, nextafter, ulp
from sys import float_info

import pytest

from sdqc.config import Mode, Rule
from sdqc.models import Coverage, Evaluation as E, InputError
from sdqc.outliers import evaluate


@pytest.mark.parametrize("low,high,flagged", [
    (-3.5, 10.5, ()), (0, 11, (0,)), (-4, 7, (4,)),
    (nextafter(-3.5, -inf), nextafter(10.5, inf), (0, 4)),
    (-1e200, 1e200, (0, 4)),
])
def test_exact_eight_inclusive_fences_and_no_refitting(low, high, flagged):
    values = (high, 6, None, 2, low, 5, 4, None, 1, 3)
    s = evaluate(values, Rule())
    c = s.criterion
    assert s.values is values and s.states[2] is s.states[7] is None
    assert (c.q1, c.q3, c.iqr, c.multiplier) == (1.75, 5.25, 3.5, 1.5)
    assert c.available and (c.lower, c.upper) == (-3.5, 10.5)
    assert c.coverage == Coverage(8, 8, len(flagged))
    assert tuple(i for i, state in enumerate(s.states) if state == E.FLAGGED) == flagged


def test_negative_distribution_and_integer_ranks():
    s = evaluate((-100, -9, -8, -7, -6, -5, -4, -3, -2), Rule())
    c = s.criterion
    assert (c.q1, c.q3, c.iqr, c.lower, c.upper) == (-8, -4, 4, -14, 2)
    assert s.states == (E.FLAGGED,) + (E.UNFLAGGED,) * 8


@pytest.mark.parametrize("values,state", [
    ((), E.INSUFFICIENT), (tuple(range(7)), E.INSUFFICIENT),
    ((1,) * 7 + (100,), E.ZERO_IQR),
    ((float_info.max,) * 8, E.ZERO_IQR),
    ((-float_info.max,) * 4 + (float_info.max,) * 4, E.UNRELIABLE),
    ((0,) * 4 + (1e308,) * 4, E.UNRELIABLE),
    ((0,) * 6 + (ulp(0.0),) * 2, E.UNRELIABLE),
])
def test_unavailable_never_flags_or_certifies(values, state):
    s = evaluate(values + (None,), Rule())
    c = s.criterion
    assert not c.available and c.unavailable == state
    assert c.lower is c.upper is None and "manual bounds" in c.reason
    assert c.coverage == Coverage(len(values), 0, 0)
    assert s.states == (state,) * len(values) + (None,)
    if state == E.ZERO_IQR:
        assert c.iqr == 0


def test_disabled_is_distinct_even_for_sufficient_sample():
    s = evaluate(tuple(range(10)) + (None,), Rule(Mode.OFF))
    assert s.criterion.unavailable == E.DISABLED
    assert s.criterion.coverage == Coverage(10, 0, 0)
    assert s.states == (E.DISABLED,) * 10 + (None,)


def test_manual_replaces_automatic_and_retains_provenance():
    s = evaluate(tuple(range(8)), Rule(Mode.MANUAL, 1, 6, "Run protocol"))
    c = s.criterion
    assert c.q1 is c.q3 is c.iqr is c.multiplier is None
    assert c.note == "Run protocol" and c.method == Mode.MANUAL
    assert c.coverage == Coverage(8, 8, 2)
    assert s.states == (E.FLAGGED,) + (E.UNFLAGGED,) * 6 + (E.FLAGGED,)


def test_equal_manual_bounds_with_no_sample_minimum():
    s = evaluate((-1.5, -2, -1, None), Rule.manual("-1,5", "-1,5", ","))
    assert s.states == (E.UNFLAGGED, E.FLAGGED, E.FLAGGED, None)


@pytest.mark.parametrize("args", [
    (Mode.MANUAL, 0), (Mode.MANUAL, 1, 0), (Mode.MANUAL, -inf, 1),
    (Mode.MANUAL, 0, 10**400), (Mode.MANUAL, 1, 1, []),
    (Mode.OFF, 0, 1), (Mode.AUTO, None, None, "source"),
])
def test_invalid_bounds_or_provenance(args):
    with pytest.raises(InputError):
        Rule(*args)


def test_reject_unvalidated_series_or_rules():
    with pytest.raises(InputError):
        evaluate((inf,), Rule())
    rule = Rule(Mode.MANUAL, 0, 1)
    object.__setattr__(rule, "lower", 2)
    with pytest.raises(InputError):
        evaluate((1,), rule)
