"""Canonical export artifact contracts, identity checks, and local reporting helpers."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from enum import StrEnum
from hashlib import sha256
import json
from pathlib import PurePosixPath, PureWindowsPath
import re

from .models import (
    DELIMITERS, ENGINE_VERSION, AnalysisResult, InputError,
)
from .recommendations import RECOMMENDATION_VERSION, RecommendationResult
from .visualization import WINDOW

REPORTING_VERSION = "0.6.0"
DEFAULT_STATUS_COLUMN = "quality_status"
DEFAULT_REASONS_COLUMN = "quality_reasons"
DEFAULT_MAX_DETAIL_ISSUES = 500
DEFAULT_MAX_DETAIL_ROWS = 500
DEFAULT_MAX_DETAIL_RECOMMENDATIONS = 500
MAX_REPORT_DETAIL_LIMIT = 5_000
CSV_LINE_ENDING = "\r\n"
CSV_QUOTING_LABEL = "RFC 4180 minimal quoting (quotechar='\"', doublequote=True)"
SPREADSHEET_IMPORT_GUIDANCE = (
    "Standard CSV quoting does not prevent spreadsheet formula execution. "
    "Open or import this CSV in spreadsheet software using a Text data import wizard "
    "with all columns formatted as Text."
)


class ReportDetailLevel(StrEnum):
    SUMMARY = "Summary"
    DETAILED = "Detailed"


@dataclass(frozen=True, slots=True)
class CsvExportConfig:
    """Immutable CSV export settings bound to deterministic identity."""

    delimiter: str | None = None
    include_bom: bool = False
    fingerprint: str = field(init=False)

    def __post_init__(self) -> None:
        if self.delimiter is not None and self.delimiter not in DELIMITERS:
            raise InputError("Choose comma, semicolon, or tab for the CSV export delimiter.")
        if type(self.include_bom) is not bool:
            raise InputError("Choose whether to include a UTF-8 BOM.")
        payload = (REPORTING_VERSION, self.delimiter, self.include_bom)
        object.__setattr__(self, "fingerprint", sha256(json.dumps(payload).encode()).hexdigest())


@dataclass(frozen=True, slots=True)
class HtmlReportConfig:
    """Immutable standalone HTML report configuration and detail bounds."""

    detail_level: ReportDetailLevel = ReportDetailLevel.DETAILED
    include_charts: bool = True
    max_issues: int = DEFAULT_MAX_DETAIL_ISSUES
    max_rows: int = DEFAULT_MAX_DETAIL_ROWS
    max_recommendations: int = DEFAULT_MAX_DETAIL_RECOMMENDATIONS
    chart_measurement: str | None = None
    chart_first: int = 1
    chart_last: int | None = None
    chart_approved_axis: bool = False
    chart_source_time: bool = True
    include_histogram: bool = False
    include_boxplot: bool = False
    max_chart_measurements: int = 6
    fingerprint: str = field(init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.detail_level, ReportDetailLevel):
            raise InputError("Choose Summary or Detailed HTML report mode.")
        for flag in (
            self.include_charts,
            self.chart_approved_axis,
            self.chart_source_time,
            self.include_histogram,
            self.include_boxplot,
        ):
            if type(flag) is not bool:
                raise InputError("Review HTML report boolean options.")
        for limit in (self.max_issues, self.max_rows, self.max_recommendations):
            if type(limit) is not int or not 0 <= limit <= MAX_REPORT_DETAIL_LIMIT:
                raise InputError(
                    f"Report detail limits must be whole numbers from 0 to {MAX_REPORT_DETAIL_LIMIT:,}."
                )
        if type(self.max_chart_measurements) is not int or not 1 <= self.max_chart_measurements <= 20:
            raise InputError("Chart measurement limit must be between 1 and 20.")
        if type(self.chart_first) is not int or self.chart_first < 1:
            raise InputError("Chart start record must be at least 1.")
        if self.chart_last is not None:
            if type(self.chart_last) is not int or self.chart_last < self.chart_first:
                raise InputError("Chart end record must be greater than or equal to start record.")
            if self.chart_last - self.chart_first >= WINDOW:
                raise InputError(f"Chart range cannot exceed {WINDOW} consecutive records.")
        if self.chart_measurement is not None and not isinstance(self.chart_measurement, str):
            raise InputError("Select a valid measurement name for report charts.")
        payload = (
            REPORTING_VERSION,
            self.detail_level.value,
            self.include_charts,
            self.max_issues,
            self.max_rows,
            self.max_recommendations,
            self.chart_measurement,
            self.chart_first,
            self.chart_last,
            self.chart_approved_axis,
            self.chart_source_time,
            self.include_histogram,
            self.include_boxplot,
            self.max_chart_measurements,
        )
        object.__setattr__(self, "fingerprint", sha256(json.dumps(payload).encode()).hexdigest())


@dataclass(frozen=True, slots=True)
class FormulaRiskSummary:
    """Counts and cell coordinates of potential spreadsheet formula triggers."""

    flagged_cells: int
    original_flagged_cells: int
    annotation_flagged_cells: int
    sample_locations: tuple[tuple[int, str], ...] = ()

    @property
    def has_risk(self) -> bool:
        return self.flagged_cells > 0


@dataclass(frozen=True, slots=True)
class AnnotatedCsvArtifact:
    """In-memory annotated CSV export tied to a specific completed analysis."""

    artifact_id: str
    reporting_version: str
    analysis_engine_version: str
    dataset_fingerprint: str
    config_fingerprint: str
    source_name: str = field(repr=False)
    filename: str
    encoding: str
    delimiter: str
    line_ending: str
    quoting: str
    record_count: int
    original_columns: tuple[str, ...] = field(repr=False)
    annotation_columns: tuple[str, str]
    collision_renamed: tuple[tuple[str, str], ...]
    formula_risk: FormulaRiskSummary
    config: CsvExportConfig
    content: bytes = field(repr=False)

    @property
    def size_bytes(self) -> int:
        return len(self.content)


@dataclass(frozen=True, slots=True)
class HtmlReportArtifact:
    """In-memory standalone HTML report tied to current analysis and optional recommendations."""

    artifact_id: str
    report_identity: str
    created_at: str
    reporting_version: str
    analysis_engine_version: str
    recommendation_version: str | None
    dataset_fingerprint: str
    config_fingerprint: str
    recommendation_fingerprint: str | None
    recommendations_status: str
    filename: str
    config: HtmlReportConfig
    included_issues: int
    total_issues: int
    included_rows: int
    total_rows: int
    included_recommendations: int
    total_recommendations: int
    content: bytes = field(repr=False)

    @property
    def size_bytes(self) -> int:
        return len(self.content)


def safe_export_filename(source_name: str, suffix: str) -> str:
    """Derive a safe deterministic export filename without path separators or unsafe characters."""
    if not isinstance(source_name, str) or not isinstance(suffix, str) or not suffix:
        raise InputError("Provide a valid export filename suffix.")
    # Strip both Windows and POSIX directory components so untrusted names stay flat.
    base = PureWindowsPath(PurePosixPath(source_name).name).name
    if base.lower().endswith(".csv"):
        base = base[:-4]
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", base).strip("._-")
    if not cleaned:
        cleaned = "dataset"
    if len(cleaned) > 80:
        cleaned = cleaned[:80].rstrip("._-") or "dataset"
    return f"{cleaned}{suffix}"


def resolve_annotation_columns(
    headers: tuple[str, ...],
) -> tuple[tuple[str, str], tuple[tuple[str, str], ...]]:
    """Choose non-colliding annotation column names comparing case-insensitively."""
    used = {h.casefold() for h in headers}
    chosen: list[str] = []
    renamed: list[tuple[str, str]] = []
    for base in (DEFAULT_STATUS_COLUMN, DEFAULT_REASONS_COLUMN):
        candidate = base
        suffix = 2
        while candidate.casefold() in used:
            candidate = f"{base}_{suffix}"
            suffix += 1
        used.add(candidate.casefold())
        chosen.append(candidate)
        if candidate != base:
            renamed.append((base, candidate))
    return (chosen[0], chosen[1]), tuple(renamed)


def validate_export_inputs(
    analysis: AnalysisResult,
    recommendations: RecommendationResult | None = None,
) -> None:
    """Verify canonical analysis and optional recommendation snapshots before exporting."""
    if not isinstance(analysis, AnalysisResult):
        raise InputError("Run analysis before generating exports.")
    data = analysis.dataset
    analysis.config.validate_for(data, analysis.profiles)
    if (
        analysis.engine_version != ENGINE_VERSION
        or analysis.config.fingerprint != analysis.config_fingerprint
        or tuple(c.name for c in analysis.columns) != data.headers
        or (analysis.metrics.total_rows, analysis.metrics.total_columns) != data.shape
        or analysis.metrics.measurements != analysis.config.measurements
        or len(analysis.rows) != len(data.rows)
        or any(row.row_number != n for n, row in enumerate(analysis.rows, 1))
    ):
        raise InputError("Analysis results are out of date. Run analysis again before exporting.")
    if recommendations is not None:
        if not isinstance(recommendations, RecommendationResult):
            raise InputError("Invalid recommendation snapshot for export.")
        if (
            recommendations.analysis is not analysis
            or recommendations.version != RECOMMENDATION_VERSION
            or recommendations.config.analysis is not analysis
            or replace(recommendations.config).fingerprint != recommendations.config.fingerprint
            or len(recommendations.notes) != recommendations.summary.total
        ):
            raise InputError(
                "Recommendations do not match the current analysis. Regenerate recommendations or clear them."
            )
