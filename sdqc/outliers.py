"""Single-pass scientific criteria over approved finite measurements."""

from dataclasses import replace
from fractions import Fraction
from math import isfinite
from typing import Sequence

from .config import Mode, Rule
from .models import Coverage, Evaluation, InputError, MeasurementSeries, OutlierCriterionResult

MIN_SAMPLE = 8
MULTIPLIER = 1.5


def _quartile(ordered: Sequence[float], quarter: int) -> Fraction:
    """Interpolate at (n-1)*quarter/4 without overflowing a difference."""
    index, remainder = divmod((len(ordered) - 1) * quarter, 4)
    left = Fraction(ordered[index])
    if not remainder:
        return left
    return (left * (4 - remainder) + Fraction(ordered[index + 1]) * remainder) / 4


def _representable(value: Fraction) -> float:
    result = float(value)
    if not isfinite(result) or (value and not result):
        raise ArithmeticError
    return result


def _automatic(finite: list[float]) -> OutlierCriterionResult:
    n = len(finite)
    base = OutlierCriterionResult(Mode.AUTO, Coverage(n, 0, 0), multiplier=MULTIPLIER)
    if n < MIN_SAMPLE:
        return replace(base, unavailable=Evaluation.INSUFFICIENT, reason=(
            f"IQR needs at least {MIN_SAMPLE} finite readings. Found {n}. "
            "Review settings or supply manual bounds."
        ))
    finite.sort()
    a, b = _quartile(finite, 1), _quartile(finite, 3)
    try:
        q1, q3 = _representable(a), _representable(b)
        if a != b and q1 == q3:
            raise ArithmeticError
        base = replace(base, q1=q1, q3=q3)
        spread = b - a
        if not spread:
            return replace(base, iqr=0.0, unavailable=Evaluation.ZERO_IQR,
                           reason="IQR is zero. Review settings or supply manual bounds.")
        base = replace(base, iqr=_representable(spread))
        margin = Fraction(MULTIPLIER) * spread
        lower, upper = _representable(a - margin), _representable(b + margin)
        if lower >= q1 or upper <= q3:
            raise ArithmeticError
        return replace(base, lower=lower, upper=upper)
    except ArithmeticError:
        return replace(base, unavailable=Evaluation.UNRELIABLE, reason=(
            "IQR or its bounds cannot be represented reliably. Review units or supply manual bounds."
        ))


def evaluate(values: tuple[float | None, ...], rule: Rule) -> MeasurementSeries:
    """Screen once, retaining original record alignment and explicit non-evaluation."""
    if not isinstance(rule, Rule):
        raise InputError("Review the selected measurement rule.")
    rule = replace(rule)  # Revalidate even a directly supplied rule.
    finite = [x for x in values if x is not None]
    if not all(map(isfinite, finite)):
        raise InputError("Check numeric conversion before outlier evaluation.")
    n = len(finite)
    if rule.mode == Mode.AUTO:
        criterion = _automatic(finite)
    elif rule.mode == Mode.MANUAL:
        criterion = OutlierCriterionResult(rule.mode, Coverage(n, 0, 0),
                                           rule.lower, rule.upper, note=rule.note)
    else:
        criterion = OutlierCriterionResult(
            rule.mode, Coverage(n, 0, 0), unavailable=Evaluation.DISABLED,
            reason="Outlier checking was disabled for this measurement.",
        )

    if criterion.available:
        low, high = criterion.lower, criterion.upper
        inside, outside = Evaluation.UNFLAGGED, Evaluation.FLAGGED
        states = tuple(
            None if x is None else
            inside if low <= x <= high else outside
            for x in values
        )
        criterion = replace(criterion, coverage=Coverage(n, n, states.count(Evaluation.FLAGGED)))
    else:
        states = tuple(criterion.unavailable if x is not None else None for x in values)
    return MeasurementSeries(values, states, criterion)
