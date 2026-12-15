from fractions import Fraction
from sys import float_info

import pytest

from sdqc.config import Mode, Rule
from sdqc.outliers import evaluate
from sdqc.recommendations import _candidate, _median, estimate_text
from sdqc.validator import ReadingOptions

MAX = float_info.max
TINY = 5e-324
ALL = Rule(Mode.MANUAL, -MAX, MAX)


@pytest.mark.parametrize("values,n,expected", [
    ((5, None, 2, 1, 99, 4, 3), 5, 3),
    ((32, 1, 16, 4, 8, 2), 6, 6),
    ((0, -2, 1, 2, -1), 5, 0),
    ((-1, 1, 3, -2, 0, 7), 6, 0.5),
])
def test_only_eligible_median_donors(values, n, expected):
    series = evaluate(values, Rule(Mode.MANUAL, -10, 40))
    outcome = _median(series, ReadingOptions())
    assert outcome.value == outcome.evidence.median == expected
    assert outcome.evidence.eligible_count == n and not outcome.reason


@pytest.mark.parametrize("rule,values,n", [
    (ALL, (1, 2, 3, 4, None), 4),
    (Rule(), (1, 2, 3, 4, 5, 6, 7), 0),
    (Rule(Mode.OFF), tuple(range(10)), 0),
    (Rule(), (1,) * 7 + (100,), 0),
    (Rule(Mode.MANUAL, 0, 4), (1, 2, 3, 4, 5, 6, None), 4),
])
def test_insufficient_screened_readings(rule, values, n):
    outcome = _median(evaluate(values, rule), ReadingOptions())
    assert outcome.value is None and outcome.evidence.eligible_count == n
    assert "five" in outcome.reason


@pytest.mark.parametrize("values,expected", [
    ((MAX,) * 6, MAX), ((-MAX,) * 3 + (MAX,) * 3, 0),
    ((0,) * 3 + (TINY,) * 3, None), ((TINY,) * 6, TINY),
])
def test_robust_midpoint(values, expected):
    result = _median(evaluate(values, ALL), ReadingOptions())
    assert result.value == expected
    assert bool(result.reason) == (expected is None)


def test_candidate_never_clamped_or_disguised_as_a_marker():
    s = evaluate((1, 2, 3, 4, 5), Rule(Mode.MANUAL, 1, 5))
    for x in (Fraction(0), Fraction(5) + Fraction(1, 10**50), Fraction(10**400)):
        value, reason = _candidate(x, s, ReadingOptions())
        assert value is None and "criterion" in reason
    assert _candidate(Fraction(5), s, ReadingOptions()) == (5.0, "")
    assert estimate_text(3.0, ",") == "3,0"
    outcome = _median(s, ReadingOptions(",", {"3,0"}))
    assert outcome.value is None and "conflicts" in outcome.reason
    assert _candidate(Fraction(2), evaluate((1,), Rule()), ReadingOptions())[0] is None
