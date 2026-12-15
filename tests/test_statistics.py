from math import ulp
from sys import float_info

import pytest

from sdqc.config import Mode, Rule
from sdqc.models import NumericSummary
from sdqc.outliers import evaluate
from sdqc.statistics import summarize

EMPTY = NumericSummary(0, None, None, None)
MAX = float_info.max
TINY = ulp(0.0)


def test_both_groups_against_hand_sums():
    stats = summarize(evaluate((0, 1, 2, 3, None, 4, 5, 6, 11), Rule()))
    assert stats.all_finite == NumericSummary(8, 4, 0, 11)
    assert stats.evaluated_unflagged == NumericSummary(7, 3, 0, 6)


@pytest.mark.parametrize("rule", [Rule(), Rule(Mode.OFF), Rule(Mode.MANUAL, 1, 2)])
def test_empty_group_has_no_artificial_values(rule):
    stats = summarize(evaluate((None, None), rule))
    assert stats.all_finite == stats.evaluated_unflagged == EMPTY
    stats = summarize(evaluate((-3, 0, 3, None), rule))
    assert stats.all_finite == NumericSummary(3, 0, -3, 3)
    assert stats.evaluated_unflagged == EMPTY


def test_zero_iqr_keeps_extreme_in_general_only():
    stats = summarize(evaluate((1,) * 7 + (100,), Rule()))
    assert stats.all_finite == NumericSummary(8, 13.375, 1, 100)
    assert stats.evaluated_unflagged == EMPTY


@pytest.mark.parametrize("values,mean", [
    ((MAX,) * 8, MAX), ((-MAX,) * 4 + (MAX,) * 4, 0),
    ((MAX, MAX, -MAX, -MAX, 1), 0.2), ((1e20, 1.0, -1e20), 1 / 3),
    ((TINY, TINY), TINY), ((-TINY, TINY), 0), ((3e-307, 1e-307), 2e-307),
])
def test_exact_accumulation_and_single_final_rounding(values, mean):
    stats = summarize(evaluate(values, Rule(Mode.MANUAL, -MAX, MAX)))
    assert stats.all_finite == stats.evaluated_unflagged
    assert stats.all_finite.mean == mean
    assert not stats.all_finite.limitation


def test_nonzero_mean_cannot_silently_underflow_to_zero():
    stats = summarize(evaluate((0, TINY), Rule(Mode.MANUAL, 0, 1)))
    for group in (stats.all_finite, stats.evaluated_unflagged):
        assert group.mean is None and group.limitation
        assert (group.count, group.minimum, group.maximum) == (2, 0, TINY)
