"""Column summaries over original, finite measurements only."""

from collections.abc import Iterable
from fractions import Fraction

from .models import ColumnStatistics, Evaluation, MeasurementSeries, NumericSummary


def _summary(values: Iterable[float]) -> NumericSummary:
    # Binary floats have power-of-two denominators. Grouping by denominator
    # keeps exact integer partial sums in bounded space, even after cancellation.
    totals: dict[int, int] = {}
    count = 0
    low, high = float("inf"), float("-inf")
    for value in values:
        num, den = value.as_integer_ratio()
        totals[den] = totals.get(den, 0) + num
        count += 1
        if value < low:
            low = value
        if value > high:
            high = value
    if not count:
        return NumericSummary(0, None, None, None)
    total = sum(Fraction(num, den) for den, num in totals.items())
    # An average of finite inputs is within their range. Round only once.
    mean = float(total / count)
    if total and not mean:
        return NumericSummary(count, None, low, high,
                              "The nonzero mean is too small to represent.")
    return NumericSummary(count, mean, low, high)


def summarize(series: MeasurementSeries) -> ColumnStatistics:
    """Group A includes flags and unscreened readings. Group B requires screening."""
    general = _summary(x for x in series.values if x is not None)
    if series.criterion.coverage.unflagged == general.count:
        return ColumnStatistics(general, general)
    screened = _summary(
        x for x, state in zip(series.values, series.states, strict=True)
        if state is Evaluation.UNFLAGGED
    )
    return ColumnStatistics(general, screened)
