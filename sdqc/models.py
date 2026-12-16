"""Immutable CSV inputs and canonical scientific results."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING
from dataclasses import dataclass, field
from hashlib import sha256
import re

if TYPE_CHECKING:
    from .config import AnalysisConfig, Mode
    from .profiler import ColumnProfile

ENGINE_VERSION = "0.3.1"
MAX_BYTES = 20_000_000
MAX_RECORDS = 100_000
MAX_COLUMNS = 100
DELIMITERS = (",", ";", "\t")
Row = tuple[str, ...]


class InputError(ValueError):
    """Safe, actionable feedback without source values or system paths."""


@dataclass(frozen=True, slots=True)
class Source:
    """Exact file identity and payload, independent of parsing choices."""

    name: str = field(repr=False)
    raw: bytes = field(repr=False)
    fingerprint: str = field(init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.raw, bytes):
            raise TypeError("Expected immutable bytes.")
        if self.size > MAX_BYTES:
            raise InputError("File exceeds 20,000,000 bytes. Choose a smaller CSV.")
        # Never display an uploaded directory. Keep literal closing tags as inert
        # filename text (a slash inside a closing tag is not a path separator).
        leaf = re.split(r"\\|(?<!<)/", self.name)[-1]
        leaf = re.sub(r"^[A-Za-z]:", "", leaf)
        leaf = re.sub(r"[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]", "_", leaf)
        object.__setattr__(self, "name", leaf)
        if not self.name.lower().endswith(".csv"):
            raise InputError("Choose a CSV file with a .csv extension.")
        if not self.raw:
            raise InputError("Empty file. Choose a CSV with a header.")
        object.__setattr__(self, "fingerprint", sha256(self.raw).hexdigest())

    @property
    def size(self) -> int:
        return len(self.raw)


@dataclass(frozen=True, slots=True)
class Dataset:
    """Text only. Record n is rows[n - 1], regardless of embedded newlines."""

    source: Source
    encoding: str
    delimiter: str
    headers: Row = field(repr=False)
    rows: tuple[Row, ...] = field(repr=False)

    @property
    def fingerprint(self) -> str:
        return self.source.fingerprint

    @property
    def shape(self) -> tuple[int, int]:
        return len(self.rows), len(self.headers)

    def preview(self) -> tuple[Row, ...]:
        """Expose at most the first ten whole records in source order."""
        return self.rows[:10]


class Status(StrEnum):
    VALID = "VALID"
    MISSING = "MISSING"
    INVALID = "INVALID"
    NEEDS_REVIEW = "NEEDS_REVIEW"


class Evaluation(StrEnum):
    """Only finite measurements have one of these states."""

    UNFLAGGED = "Evaluated and unflagged"
    FLAGGED = "Evaluated and flagged"
    INSUFFICIENT = "Insufficient sample"
    ZERO_IQR = "Zero IQR"
    DISABLED = "Disabled"
    UNRELIABLE = "Unreliable calculation"


@dataclass(frozen=True, slots=True)
class Coverage:
    finite: int
    evaluated: int
    flagged: int

    def __post_init__(self) -> None:
        if not 0 <= self.flagged <= self.evaluated <= self.finite:
            raise ValueError("Inconsistent evaluation counts.")

    @property
    def unflagged(self) -> int:
        return self.evaluated - self.flagged

    @property
    def unevaluated(self) -> int:
        return self.finite - self.evaluated

    @property
    def fraction(self) -> float | None:
        return self.evaluated / self.finite if self.finite else None


@dataclass(frozen=True, slots=True)
class OutlierCriterionResult:
    method: Mode
    coverage: Coverage
    lower: float | None = None
    upper: float | None = None
    q1: float | None = None
    q3: float | None = None
    iqr: float | None = None
    multiplier: float | None = None
    unavailable: Evaluation | None = None
    reason: str = ""
    note: str = field(default="", repr=False)

    @property
    def available(self) -> bool:
        return self.unavailable is None


@dataclass(frozen=True, slots=True)
class QualityIssue:
    """Stable issue key within one result is (row_number, column)."""

    row_number: int
    column: str = field(repr=False)
    raw: str = field(repr=False)
    category: Status
    rule: str
    reason: str
    criterion: OutlierCriterionResult | None = None

    def __post_init__(self) -> None:
        if self.row_number < 1 or self.category == Status.VALID:
            raise ValueError("Expected an issue at a positive logical record number.")


@dataclass(frozen=True, slots=True)
class RowResult:
    row_number: int
    status: Status
    issues: tuple[QualityIssue, ...]


@dataclass(frozen=True, slots=True)
class NumericSummary:
    count: int
    mean: float | None
    minimum: float | None
    maximum: float | None
    limitation: str = ""


@dataclass(frozen=True, slots=True)
class ColumnStatistics:
    all_finite: NumericSummary
    evaluated_unflagged: NumericSummary


@dataclass(frozen=True, slots=True)
class MeasurementSeries:
    """Columnar cell evaluations. Index n-1 belongs to logical record n.

    Missing or invalid cells have None in both tuples. Reuse enum members
    across rows instead of allocating a result object for every good cell.
    """

    values: tuple[float | None, ...] = field(repr=False)
    states: tuple[Evaluation | None, ...] = field(repr=False)
    criterion: OutlierCriterionResult

    def eligible(self, row_number: int) -> bool:
        if not 1 <= row_number <= len(self.states):
            raise IndexError("Expected a logical data record number.")
        return self.states[row_number - 1] is Evaluation.UNFLAGGED


@dataclass(frozen=True, slots=True)
class ColumnQualitySummary:
    name: str = field(repr=False)
    missing: int
    invalid: int
    series: MeasurementSeries | None = None
    statistics: ColumnStatistics | None = None

    @property
    def suspicious(self) -> int:
        return self.series.criterion.coverage.flagged if self.series else 0


@dataclass(frozen=True, slots=True)
class QualityMetrics:
    total_rows: int
    total_columns: int
    measurements: tuple[str, ...] = field(repr=False)
    valid_rows: int
    missing_rows: int
    invalid_rows: int
    review_rows: int
    missing_cells: int
    invalid_cells: int
    coverage: Coverage

    @property
    def affected_rows(self) -> int:
        return self.total_rows - self.valid_rows

    @property
    def suspicious_cells(self) -> int:
        return self.coverage.flagged

    @property
    def total_issues(self) -> int:
        return self.missing_cells + self.invalid_cells + self.suspicious_cells


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    """One immutable snapshot shared by all downstream consumers."""

    dataset: Dataset = field(repr=False)
    config: AnalysisConfig = field(repr=False)
    columns: tuple[ColumnQualitySummary, ...] = field(repr=False)
    rows: tuple[RowResult, ...] = field(repr=False)
    metrics: QualityMetrics
    limitations: tuple[str, ...] = field(repr=False)
    profiles: tuple[ColumnProfile, ...] = field(default=(), repr=False)
    engine_version: str = ENGINE_VERSION
    config_fingerprint: str = field(init=False)
    completed_at: datetime = field(default_factory=lambda: datetime.now().astimezone(),
                                   init=False, compare=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "config_fingerprint", self.config.fingerprint)

    @property
    def dataset_fingerprint(self) -> str:
        return self.dataset.fingerprint

    def issues(self) -> Iterator[QualityIssue]:
        """Iterate in source order without retaining another issue collection."""
        for row in self.rows:
            yield from row.issues
