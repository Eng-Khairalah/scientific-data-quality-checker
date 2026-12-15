"""Read-only recommendations for a specific completed analysis."""

from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from hashlib import sha256
import json

from .models import ENGINE_VERSION, AnalysisResult, InputError, QualityIssue, Status
from .validator import NumberKind, number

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
