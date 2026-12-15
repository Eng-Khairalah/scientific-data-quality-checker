"""Read-only recommendations for a specific completed analysis."""

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from heapq import merge
from enum import StrEnum
from fractions import Fraction
from math import isfinite
from hashlib import sha256
import json

from .axis import Axis, prepare_axis
from .config import Mode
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


_REVIEW = "Review the original record, units and measurement source before using this observation."


def _advice(
    config: RecommendationConfig, issue: QualityIssue, method: RecommendationMethod,
    attempt: _Estimate, limitation: str = "",
) -> Recommendation:
    estimated = attempt.value is not None
    review = method is RecommendationMethod.REVIEW
    kind = (RecommendationKind.ESTIMATE if estimated else
            RecommendationKind.REVIEW if review else RecommendationKind.ABSTAIN)
    if issue.category is Status.NEEDS_REVIEW:
        rationale = ("Check the original reading, instrument, calibration, documented units, "
                     "transcription and applied criterion. Consider a genuine scientific event.")
        limitation = "A flag alone does not establish an error or justify a replacement."
    elif estimated and method is RecommendationMethod.MEDIAN:
        rationale = "Median of eligible observations in this measurement column."
        limitation = "Assumes a representative center. Trends and local variation may be lost."
    elif estimated:
        rationale = "Linear interpolation between the two immediately adjacent observations."
    else:
        rationale = _REVIEW
        limitation = "No supported alternative for this observation."
    return Recommendation(
        config, issue.row_number, issue.column, issue.raw, issue, kind, method,
        attempt.value, rationale, limitation, attempt.evidence, attempt.reason or None,
    )


def _checked_issues(
    analysis: AnalysisResult, indexes: dict[str, int],
) -> Iterator[QualityIssue]:
    """Reject detached or duplicated issue evidence without reclassifying cells."""
    for row, raw in zip(analysis.rows, analysis.dataset.rows, strict=True):
        previous = -1
        for issue in row.issues:
            index = indexes.get(issue.column, -1)
            if (index <= previous or issue.row_number != row.row_number
                    or raw[index] != issue.raw or not isinstance(issue.category, Status)):
                raise InputError("Issue coordinates disagree with the source. Run analysis again.")
            previous = index
            series = analysis.columns[index].series
            if issue.category is Status.NEEDS_REVIEW:
                if (series is None or issue.criterion != series.criterion
                        or series.states[row.row_number - 1] is not Evaluation.FLAGGED):
                    raise InputError("Outlier evidence is inconsistent. Run analysis again.")
            elif ((series is None and issue.category is Status.INVALID)
                  or (series is not None and series.values[row.row_number - 1] is not None)):
                raise InputError("Issue evidence conflicts with the measurement. Run analysis again.")
            yield issue


def _issue_notes(
    config: RecommendationConfig, indexes: dict[str, int],
) -> Iterator[Recommendation]:
    analysis = config.analysis
    selected = set(config.columns)
    medians: dict[int, _Estimate] = {}
    axis = None
    for issue in _checked_issues(analysis, indexes):
        index = indexes[issue.column]
        column = analysis.columns[index]
        options = analysis.config.columns[index].options
        method = config.method
        limitation = ""
        if issue.category is Status.NEEDS_REVIEW:
            method = RecommendationMethod.REVIEW
            c = column.series.criterion
            attempt = _Estimate(None, f"{c.method.value} inclusive range [{c.lower}, {c.upper}].",
                                "Suspicious readings require source review.")
        elif issue.column not in selected:
            method = RecommendationMethod.REVIEW
            reason = ("Only approved measurements can be estimated." if column.series is None
                      else "Estimation is disabled for this measurement.")
            attempt = _Estimate(None, issue.reason, reason)
        elif method is RecommendationMethod.LINEAR:
            if axis is None:
                axis = prepare_axis(analysis)
            attempt = _interpolate(analysis, issue, index, axis)
            limitation = f"Assumes local linear change on the approved axis ({axis.basis})."
        else:
            if issue.category is Status.INVALID:
                # Only plain nonnumeric text is a median target. Never guess a
                # malformed number, a unit conversion or a non-finite reading.
                kind, _ = number(issue.raw, options.decimal)
                if kind is not NumberKind.TEXT or any(ch.isdigit() for ch in issue.raw):
                    yield _advice(config, issue, method, _Estimate(
                        None, issue.reason,
                        "Non-finite or ambiguous numeric input requires source review.",
                    ))
                    continue
            if index not in medians:
                medians[index] = _median(column.series, options)
            attempt = medians[index]
        yield _advice(config, issue, method, attempt, limitation)


def _validate_snapshot(analysis: AnalysisResult, config: RecommendationConfig) -> None:
    if (not isinstance(config, RecommendationConfig) or config.analysis is not analysis
            or replace(config).fingerprint != config.fingerprint):
        raise InputError("Recommendation settings changed. Review the current analysis.")
    data = analysis.dataset
    analysis.config.validate_for(data, analysis.profiles)
    if (analysis.engine_version != ENGINE_VERSION
            or analysis.config.fingerprint != analysis.config_fingerprint
            or tuple(c.name for c in analysis.columns) != data.headers
            or (analysis.metrics.total_rows, analysis.metrics.total_columns) != data.shape
            or analysis.metrics.measurements != analysis.config.measurements
            or len(analysis.rows) != len(data.rows)
            or any(row.row_number != n for n, row in enumerate(analysis.rows, 1))):
        raise InputError("The analysis snapshot is inconsistent. Run analysis again.")
    for column, setting in zip(analysis.columns, analysis.config.columns):
        series = column.series
        if ((series is None) != (setting.rule is None) or series is not None and (
            len(series.values) != len(data.rows) or len(series.states) != len(data.rows)
            or series.criterion.method != setting.rule.mode
        )):
            raise InputError("Measurement evidence is incomplete. Run analysis again.")
        if series is not None and setting.rule.mode is Mode.MANUAL:
            rule, criterion = setting.rule, series.criterion
            if (rule.lower, rule.upper, rule.note) != (criterion.lower, criterion.upper, criterion.note):
                raise InputError("The manual criterion has changed. Run analysis again.")


def generate_recommendations(
    analysis: AnalysisResult, config: RecommendationConfig | None = None,
) -> RecommendationResult:
    """Generate one issue note per issue plus independent optional formatting notes."""
    if not isinstance(analysis, AnalysisResult):
        raise InputError("Run analysis before generating recommendations.")
    if config is None:
        config = RecommendationConfig(analysis)
    _validate_snapshot(analysis, config)
    indexes = {name: i for i, name in enumerate(analysis.dataset.headers)}
    # Both streams already follow logical record and header order. Stable merge
    # keeps issue guidance first when a flagged reading also has whitespace.
    notes = tuple(merge(
        _issue_notes(config, indexes), _formatting_notes(config),
        key=lambda note: (note.row_number, indexes[note.column]),
    ))
    counts = Counter(n.kind for n in notes)
    summary = RecommendationSummary(
        counts[RecommendationKind.FORMAT], counts[RecommendationKind.ESTIMATE],
        counts[RecommendationKind.REVIEW], counts[RecommendationKind.ABSTAIN],
    )
    if summary.total - summary.formatting != analysis.metrics.total_issues:
        raise InputError("Issue references disagree. Run analysis again.")
    return RecommendationResult(config, notes, summary)
