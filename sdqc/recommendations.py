"""Read-only recommendations for a specific completed analysis."""

from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from fractions import Fraction
from math import isfinite
from hashlib import sha256
import json

from .axis import Axis
from .models import (
    ENGINE_VERSION, AnalysisResult, Evaluation, InputError, MeasurementSeries,
    QualityIssue, Status,
)
from .validator import NumberKind, ReadingOptions, number

RECOMMENDATION_VERSION = "0.4.0"


class RecommendationMethod(StrEnum):
    DISABLED = "Disabled"
    MEDIAN = "Median"
    LINEAR = "Linear interpolation"
    TRIM = "Trim numeric whitespace"
    REVIEW = "Source review"


class RecommendationKind(StrEnum):
    FORMAT = "Formatting alternative"
    ESTIMATE = "Estimated — Not an observed measurement"
    REVIEW = "Source review"
    ABSTAIN = "No reliable alternative"


@dataclass(frozen=True, slots=True)
class RecommendationConfig:
    """One explicit estimation method for selected measurements per generation."""

    analysis: AnalysisResult = field(repr=False)
    method: RecommendationMethod = RecommendationMethod.DISABLED
    columns: tuple[str, ...] = field(default=(), repr=False)
    formatting: bool = True
    fingerprint: str = field(init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.analysis, AnalysisResult):
            raise InputError("Run analysis before choosing recommendations.")
        if not isinstance(self.method, RecommendationMethod) or self.method not in (
            RecommendationMethod.DISABLED, RecommendationMethod.MEDIAN, RecommendationMethod.LINEAR,
        ):
            raise InputError("Select a supported estimation method.")
        if (type(self.formatting) is not bool or not isinstance(self.columns, tuple)
                or not all(isinstance(c, str) for c in self.columns)):
            raise InputError("Review the recommendation settings.")
        if (self.method == RecommendationMethod.DISABLED) != (not self.columns):
            raise InputError("Select measurements for estimation or choose Disabled.")
        approved = self.analysis.config.measurements
        selected = tuple(c for c in approved if c in self.columns)
        if len(selected) != len(self.columns):
            raise InputError("Choose each approved measurement at most once.")
        object.__setattr__(self, "columns", selected)
        payload = (
            RECOMMENDATION_VERSION, self.analysis.engine_version, self.analysis.dataset_fingerprint,
            self.analysis.config_fingerprint, self.method, selected, self.formatting,
        )
        object.__setattr__(self, "fingerprint", sha256(json.dumps(payload).encode()).hexdigest())


@dataclass(frozen=True, slots=True)
class MedianEvidence:
    eligible_count: int
    median: float | None
    eligibility: str = "Same column, finite, evaluated and unflagged observations only."


@dataclass(frozen=True, slots=True)
class Anchor:
    row_number: int
    axis_value: str = field(repr=False)
    measurement: float


@dataclass(frozen=True, slots=True)
class InterpolationEvidence:
    axis: str = field(repr=False)
    target: str = field(repr=False)
    left: Anchor
    right: Anchor


@dataclass(frozen=True, slots=True)
class Recommendation:
    """A cell note. The same cell can also carry a separate formatting note."""

    config: RecommendationConfig = field(repr=False)
    row_number: int
    column: str = field(repr=False)
    raw: str = field(repr=False)
    issue: QualityIssue | None
    kind: RecommendationKind
    method: RecommendationMethod
    suggested_value: str | float | None = field(repr=False)
    rationale: str
    limitation: str
    evidence: str | MedianEvidence | InterpolationEvidence = field(repr=False)
    abstention_reason: str | None = None

    @property
    def issue_type(self) -> Status | None:
        return self.issue.category if self.issue is not None else None

    @property
    def identity(self) -> tuple[str, int, str, RecommendationKind]:
        return self.config.fingerprint, self.row_number, self.column, self.kind


@dataclass(frozen=True, slots=True)
class RecommendationSummary:
    formatting: int
    estimates: int
    source_reviews: int
    abstentions: int

    @property
    def total(self) -> int:
        return self.formatting + self.estimates + self.source_reviews + self.abstentions


@dataclass(frozen=True, slots=True)
class RecommendationResult:
    config: RecommendationConfig = field(repr=False)
    notes: tuple[Recommendation, ...] = field(repr=False)
    summary: RecommendationSummary
    version: str = RECOMMENDATION_VERSION

    @property
    def analysis(self) -> AnalysisResult:
        return self.config.analysis


def _formatting_notes(config: RecommendationConfig) -> Iterator[Recommendation]:
    """Only trim outer whitespace on approved, already converted measurements."""
    if not config.formatting:
        return
    analysis = config.analysis
    measured = [
        (i, column, analysis.config.columns[i].options)
        for i, column in enumerate(analysis.columns) if column.series is not None
    ]
    if not measured:
        return
    for i, row in enumerate(analysis.dataset.rows):
        for index, column, options in measured:
            value = column.series.values[i]
            if value is None:
                continue
            raw = row[index]
            trimmed = raw.strip()
            if trimmed == raw or options.missing(trimmed):
                continue
            # Never reserialize a float. Keep all digits, exponents, signs and punctuation.
            if number(trimmed, options.decimal) != (NumberKind.FINITE, value):
                continue
            yield Recommendation(
                config, i + 1, column.name, raw, None, RecommendationKind.FORMAT,
                RecommendationMethod.TRIM, trimmed,
                "Remove surrounding whitespace while retaining the original numeric token.",
                "Presentation only. Any outlier flag still applies.",
                f"Same finite value verified with decimal separator '{options.decimal}'.",
            )


@dataclass(frozen=True, slots=True)
class _Estimate:
    value: float | None
    evidence: MedianEvidence | InterpolationEvidence | str
    reason: str = ""


def estimate_text(value: float, decimal: str) -> str:
    """Round-trip spelling for an estimate, respecting the chosen decimal separator."""
    return repr(value).replace(".", decimal)


def _candidate(
    exact: Fraction, series: MeasurementSeries, options: ReadingOptions,
) -> tuple[float | None, str]:
    criterion = series.criterion
    if not criterion.available or criterion.lower is None or criterion.upper is None:
        return None, "No available criterion to check this estimate."
    if not criterion.lower <= exact <= criterion.upper:
        return None, "The calculated estimate is outside the applied criterion."
    try:
        value = float(exact)
    except OverflowError:
        return None, "The calculated estimate exceeds the numeric range."
    if not isfinite(value) or (exact and not value):
        return None, "The calculated estimate cannot be represented reliably."
    if not criterion.lower <= value <= criterion.upper:
        return None, "The represented estimate fails the applied criterion."
    token = estimate_text(value, options.decimal)
    if options.missing(token) or number(token, options.decimal) != (NumberKind.FINITE, value):
        return None, "The estimate conflicts with the approved numeric or missing-value settings."
    return value, ""


def _median(series: MeasurementSeries, options: ReadingOptions) -> _Estimate:
    """Prepare one reusable result for all eligible targets in this column."""
    donors = [
        x for x, state in zip(series.values, series.states, strict=True)
        if state is Evaluation.UNFLAGGED and x is not None and isfinite(x)
    ]
    n = len(donors)
    if n < 5:
        return _Estimate(None, MedianEvidence(n, None),
                         f"Median requires at least five eligible readings. Found {n}.")
    donors.sort()
    middle = n // 2
    exact = Fraction(donors[middle])
    if n % 2 == 0:
        exact = (Fraction(donors[middle - 1]) + exact) / 2
    value, reason = _candidate(exact, series, options)
    return _Estimate(value, MedianEvidence(n, value), reason)


def _interpolate(
    analysis: AnalysisResult, issue: QualityIssue, index: int, axis: Axis,
) -> _Estimate:
    """Only a single missing reading bracketed by two adjacent observations."""
    if issue.category is not Status.MISSING:
        return _Estimate(None, "Only missing values qualify.",
                         "Interpolation cannot replace invalid or suspicious readings.")
    if axis.reason:
        return _Estimate(None, "Entire axis checked in original order.", axis.reason)
    i = issue.row_number - 1
    if i <= 0 or i >= len(analysis.rows) - 1:
        return _Estimate(None, "Endpoint gap.", "Extrapolation at an endpoint is not allowed.")
    series = analysis.columns[index].series
    if series is None or not series.eligible(i) or not series.eligible(i + 2):
        return _Estimate(None, "Only immediately adjacent observed readings qualify.",
                         "Both neighbors must be finite, evaluated and unflagged. "
                         "Consecutive gaps cannot be interpolated.")
    left, right = series.values[i - 1], series.values[i + 1]
    rows = analysis.dataset.rows
    evidence = InterpolationEvidence(
        analysis.dataset.headers[axis.index], rows[i][axis.index],
        Anchor(i, rows[i - 1][axis.index], left),
        Anchor(i + 2, rows[i + 1][axis.index], right),
    )
    x1, x, x2 = map(Fraction, axis.positions[i - 1:i + 2])
    weight = (x - x1) / (x2 - x1)
    exact = Fraction(left) + (Fraction(right) - Fraction(left)) * weight
    value, reason = _candidate(exact, series, analysis.config.columns[index].options)
    return _Estimate(value, evidence, reason)
