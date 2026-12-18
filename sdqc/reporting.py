"""Canonical export artifact contracts, identity checks, and local reporting helpers."""

from __future__ import annotations

import csv
from codecs import BOM_UTF8
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum
from hashlib import sha256
from html import escape
from itertools import islice
import io
import json
from pathlib import PurePosixPath, PureWindowsPath
import re

from . import APP_MILESTONE, APP_VERSION
from .models import (
    DELIMITERS, ENGINE_VERSION, AnalysisResult, InputError,
    OutlierCriterionResult, RowResult, Status,
)
from .profiler import mixed_outside_measurements
from .recommendations import (
    RECOMMENDATION_VERSION, InterpolationEvidence, MedianEvidence,
    Recommendation, RecommendationKind, RecommendationResult, estimate_text,
)
from .report_charts import (
    render_column_issues_svg, render_distribution_svg,
    render_measurement_trend_svg, render_row_status_svg,
)
from .report_style import brand_svg, report_css
from .visualization import WINDOW

REPORTING_VERSION = "0.6.0"
DEFAULT_STATUS_COLUMN = "quality_status"
DEFAULT_REASONS_COLUMN = "quality_reasons"
DEFAULT_MAX_DETAIL_ISSUES = 500
DEFAULT_MAX_DETAIL_ROWS = 500
DEFAULT_MAX_DETAIL_RECOMMENDATIONS = 500
MAX_REPORT_DETAIL_LIMIT = 5_000
MAX_EXPORT_BYTES = 128 * 1024 * 1024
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
    if (not isinstance(source_name, str) or not isinstance(suffix, str)
            or not re.fullmatch(r"_[A-Za-z0-9_-]{1,60}\.(?:csv|html)", suffix)):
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
    filename = f"{cleaned}{suffix}"
    if re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", filename.split(".")[0], re.I):
        filename = "_" + filename
    return filename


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


_SIGNED_NEGATIVE_NUMBER = re.compile(
    r"-(?:[0-9]+(?:[.,][0-9]*)?|[.,][0-9]+)(?:[eE][+-]?[0-9]+)?"
)
_FORMULA_SAMPLE_LIMIT = 5


def is_formula_risk_cell(value: str) -> bool:
    """Detect spreadsheet formula triggers while keeping legitimate negative numbers safe."""
    if not value:
        return False
    if value[0] in ("\t", "\r", "\n"):
        return True
    trimmed = value.strip().lstrip("\ufeff").lstrip()
    if not trimmed:
        return False
    head = trimmed[0]
    if head in ("=", "+", "@"):
        return True
    if head == "-":
        return _SIGNED_NEGATIVE_NUMBER.fullmatch(trimmed) is None
    return False


def format_row_reasons(row: RowResult) -> str:
    """Serialize all canonical row issues in source column order without estimates."""
    if not row.issues:
        return ""
    return " | ".join(
        f"{issue.column}: {issue.category.value} - {issue.reason}"
        for issue in row.issues
    )


class _Output:
    """Limit generated bytes incrementally. A repeated header can dwarf the input."""

    def __init__(self, *, bom: bool = False) -> None:
        self.buffer = io.BytesIO()
        if bom:
            self.buffer.write(BOM_UTF8)

    def write(self, text: str) -> int:
        data = text.encode("utf-8")
        if self.buffer.tell() + len(data) > MAX_EXPORT_BYTES:
            raise InputError("Output exceeds the in-memory export budget. Reduce report detail "
                             "or use a smaller dataset. No partial download was created.")
        self.buffer.write(data)
        return len(text)

    append = write

    def extend(self, parts) -> None:
        for part in parts:
            self.write(part)

    def content(self) -> bytes:
        return self.buffer.getvalue()


def generate_annotated_csv(
    analysis: AnalysisResult,
    config: CsvExportConfig | None = None,
) -> AnnotatedCsvArtifact:
    """Build a complete, cell-preserving annotated CSV in memory without modifying source data."""
    validate_export_inputs(analysis)
    if config is None:
        config = CsvExportConfig()
    elif not isinstance(config, CsvExportConfig) or replace(config).fingerprint != config.fingerprint:
        raise InputError("Review CSV export settings before generating.")

    data = analysis.dataset
    delimiter = config.delimiter or data.delimiter
    encoding = "utf-8-sig" if config.include_bom else "utf-8"
    annotation_columns, collision_renamed = resolve_annotation_columns(data.headers)
    status_col, reasons_col = annotation_columns

    orig_risk = 0
    ann_risk = 0
    samples: list[tuple[int, str]] = []

    def _record_risk(row_num: int, col_name: str, cell: str, *, is_annotation: bool) -> None:
        nonlocal orig_risk, ann_risk
        if is_formula_risk_cell(cell):
            if is_annotation:
                ann_risk += 1
            else:
                orig_risk += 1
            if len(samples) < _FORMULA_SAMPLE_LIMIT:
                samples.append((row_num, col_name))

    for name in data.headers:
        _record_risk(0, name, name, is_annotation=False)
    for name in annotation_columns:
        _record_risk(0, name, name, is_annotation=True)

    buf = _Output(bom=config.include_bom)
    writer = csv.writer(
        buf,
        delimiter=delimiter,
        quotechar='"',
        quoting=csv.QUOTE_MINIMAL,
        lineterminator=CSV_LINE_ENDING,
    )
    quoting = CSV_QUOTING_LABEL
    header_writer = writer
    if data.headers[0].startswith("\ufeff"):
        # A literal first character must never become an encoding signature.
        header_writer = csv.writer(buf, delimiter=delimiter, quoting=csv.QUOTE_ALL,
                                   lineterminator=CSV_LINE_ENDING)
        quoting += " with the header row fully quoted"
    header_writer.writerow((*data.headers, status_col, reasons_col))
    headers = data.headers
    for raw_row, row_result in zip(data.rows, analysis.rows, strict=True):
        row_num = row_result.row_number
        for col_name, cell in zip(headers, raw_row, strict=True):
            _record_risk(row_num, col_name, cell, is_annotation=False)
        status_val = row_result.status.value
        reasons_val = format_row_reasons(row_result)
        _record_risk(row_num, status_col, status_val, is_annotation=True)
        _record_risk(row_num, reasons_col, reasons_val, is_annotation=True)
        writer.writerow((*raw_row, status_val, reasons_val))

    content = buf.content()
    risk_summary = FormulaRiskSummary(
        flagged_cells=orig_risk + ann_risk,
        original_flagged_cells=orig_risk,
        annotation_flagged_cells=ann_risk,
        sample_locations=tuple(samples),
    )
    identity_prefix = (
        f"{REPORTING_VERSION}:{analysis.dataset_fingerprint}:"
        f"{analysis.config_fingerprint}:{config.fingerprint}:"
    ).encode("utf-8")
    digest = sha256(identity_prefix)
    digest.update(content)
    artifact_id = digest.hexdigest()
    filename = safe_export_filename(data.source.name, "_annotated.csv")
    return AnnotatedCsvArtifact(
        artifact_id=artifact_id,
        reporting_version=REPORTING_VERSION,
        analysis_engine_version=analysis.engine_version,
        dataset_fingerprint=analysis.dataset_fingerprint,
        config_fingerprint=analysis.config_fingerprint,
        source_name=data.source.name,
        filename=filename,
        encoding=encoding,
        delimiter=delimiter,
        line_ending=CSV_LINE_ENDING,
        quoting=quoting,
        record_count=len(data.rows),
        original_columns=data.headers,
        annotation_columns=annotation_columns,
        collision_renamed=collision_renamed,
        formula_risk=risk_summary,
        config=config,
        content=content,
    )


def _esc(value: object) -> str:
    return escape(str(value), quote=True)


def _fmt_num(value: float | None) -> str:
    return "N/A" if value is None else str(value)


def _fmt_pct(count: int, total: int) -> str:
    if not total:
        return "N/A"
    rounded = f"{count / total:.1%}"
    if count and rounded == "0.0%":
        return "<0.1%"
    if count < total and rounded == "100.0%":
        return ">99.9%"
    return rounded


def _fmt_raw_code(raw: str) -> str:
    if raw == "":
        return '<code class="raw-cell raw-empty" title="Empty string">&lt;empty&gt;</code>'
    return f'<code class="raw-cell">{_esc(raw)}</code>'


def _status_badge(status: str) -> str:
    cls_map = {
        Status.VALID.value: "badge-valid",
        Status.MISSING.value: "badge-missing",
        Status.INVALID.value: "badge-invalid",
        Status.NEEDS_REVIEW.value: "badge-review",
        "Formatting note": "badge-format",
        RecommendationKind.ESTIMATE.value: "badge-estimate",
        RecommendationKind.REVIEW.value: "badge-review",
        RecommendationKind.FORMAT.value: "badge-format",
        RecommendationKind.ABSTAIN.value: "badge-abstain",
        "Available": "badge-valid",
    }
    cls = cls_map.get(status, "badge-neutral")
    return f'<span class="badge {cls}">{_esc(status)}</span>'


def _criterion_bounds_text(criterion: OutlierCriterionResult | None) -> str:
    if criterion is None:
        return "N/A"
    if not criterion.available:
        return criterion.unavailable.value if criterion.unavailable else "Unavailable"
    return f"[{criterion.lower}, {criterion.upper}]"


def _rec_suggestion(note: Recommendation, decimal: str) -> str:
    if note.suggested_value is None:
        return "No reliable alternative available"
    if note.kind == RecommendationKind.ESTIMATE:
        return estimate_text(note.suggested_value, decimal)
    return str(note.suggested_value)


def _rec_evidence(note: Recommendation) -> str:
    ev = note.evidence
    if isinstance(ev, MedianEvidence):
        unit = "reading" if ev.eligible_count == 1 else "readings"
        return f"{ev.eligible_count} eligible {unit}. {ev.eligibility}"
    if isinstance(ev, InterpolationEvidence):
        return (
            f"{ev.axis} · target {ev.target}. "
            f"Record {ev.left.row_number} at {ev.left.axis_value} measured {ev.left.measurement}. "
            f"Record {ev.right.row_number} at {ev.right.axis_value} measured {ev.right.measurement}."
        )
    return str(ev)


def _header(parts: _Output, analysis: AnalysisResult, config: HtmlReportConfig,
            timestamp: str, report_identity: str, rec_version: str | None) -> None:
    data, m = analysis.dataset, analysis.metrics
    rec_version_label = rec_version if rec_version is not None else "N/A (not generated)"
    parts.extend([
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta http-equiv="Content-Security-Policy" '
        'content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
        f"<title>SDQC Scientific Data Quality Report — {_esc(data.source.name)}</title>",
        f"<style>{report_css()}</style>",
        "</head>",
        "<body>",
        '<div class="report-shell">',
        '<div class="print-bar no-print">'
        "<span><strong>Print to PDF:</strong> Open HTML Report &rarr; Ctrl+P &rarr; Save as PDF</span>"
        f'<span class="muted">Report mode: {_esc(config.detail_level.value)} · Static offline document</span>'
        "</div>",
        '<header class="report-header">',
        '<div class="brand-row">',
        f'<div class="brand-mark">{brand_svg()}'
        f'<div><div class="brand-text">SDQC · Scientific Data Quality Checker · v{_esc(APP_VERSION)}</div>'
        "<h1>Scientific Data Quality Report</h1></div></div>"
        f'<span class="badge badge-format">Application {_esc(APP_MILESTONE)}'
        f' · Reporting {_esc(REPORTING_VERSION)}</span>',
        "</div>",
        '<div class="meta-grid">',
        f'<div class="meta-item"><span class="meta-label">Dataset filename</span>'
        f'<span class="meta-value">{_esc(data.source.name)}</span></div>',
        f'<div class="meta-item"><span class="meta-label">Analysis completed</span>'
        f'<span class="meta-value">{analysis.completed_at.isoformat(timespec="seconds")}</span></div>',
        f'<div class="meta-item"><span class="meta-label">Report timestamp</span>'
        f'<span class="meta-value">{_esc(timestamp)}</span></div>',
        f'<div class="meta-item"><span class="meta-label">Original file size</span>'
        f'<span class="meta-value">{data.source.size:,} bytes</span></div>',
        f'<div class="meta-item"><span class="meta-label">Dimensions</span>'
        f'<span class="meta-value">{m.total_rows:,} records &times; {m.total_columns} columns</span></div>',
        f'<div class="meta-item"><span class="meta-label">Analysis / Rec engines</span>'
        f'<span class="meta-value">Analysis {_esc(analysis.engine_version)} · Recs {_esc(rec_version_label)}</span></div>',
        f'<div class="meta-item"><span class="meta-label">SHA-256 fingerprint</span>'
        f'<span class="meta-value"><code class="mono">{_esc(analysis.dataset_fingerprint)}</code></span></div>',
        f'<div class="meta-item"><span class="meta-label">Analysis config identity</span>'
        f'<span class="meta-value"><code class="mono">{_esc(analysis.config_fingerprint)}</code></span></div>',
        f'<div class="meta-item"><span class="meta-label">Report identity</span>'
        f'<span class="meta-value"><code class="mono">{_esc(report_identity)}</code></span></div>',
        "</div>",
        "</header>",
    ])


def _settings(parts: _Output, analysis: AnalysisResult, included_rows: int) -> None:
    data, m = analysis.dataset, analysis.metrics
    total_rows = m.total_rows
    delimiter_label = {",": "Comma (,)", ";": "Semicolon (;)", "\t": "Tab (\\t)"}.get(
        data.delimiter, data.delimiter
    )
    decimal_label = analysis.config.columns[0].options.decimal
    profile_map = {p.name: p for p in analysis.profiles}
    defaults = next((c.options for c in analysis.config.columns if c.options.column is None), None)
    marker_text = "All columns use overrides"
    if defaults is not None:
        marker_text = ", ".join(map(repr, sorted(defaults.markers))) or "Blanks/whitespace only"
    overrides_notes = []
    for col_cfg in analysis.config.columns:
        if col_cfg.options.column is not None:
            col_markers = sorted(col_cfg.options.markers)
            overrides_notes.append(
                f"{col_cfg.name}: {', '.join(repr(x) for x in col_markers) or 'Blanks only'}"
            )
    required_text = ", ".join(analysis.config.required) if analysis.config.required else "None declared"
    axis_text = analysis.config.axis if analysis.config.axis is not None else "None (logical record numbers)"
    meas_text = ", ".join(m.measurements) if m.measurements else "None selected (missingness checked only)"

    parts.append('<section class="section"><h2>Dataset and Analysis Configuration</h2>')
    parts.append('<div class="meta-grid">')
    parts.append(
        f'<div class="meta-item"><span class="meta-label">Parsing</span>'
        f'<span class="meta-value">{_esc(data.encoding)} · {_esc(delimiter_label)} · Decimal {_esc(repr(decimal_label))}</span></div>'
    )
    parts.append(
        f'<div class="meta-item"><span class="meta-label">File missing markers</span>'
        f'<span class="meta-value">{_esc(marker_text)}</span></div>'
    )
    parts.append(
        f'<div class="meta-item"><span class="meta-label">Approved axis</span>'
        f'<span class="meta-value">{_esc(axis_text)}</span></div>'
    )
    parts.append(
        f'<div class="meta-item"><span class="meta-label">Required columns</span>'
        f'<span class="meta-value">{_esc(required_text)}</span></div>'
    )
    parts.append(
        f'<div class="meta-item"><span class="meta-label">Selected measurements</span>'
        f'<span class="meta-value">{_esc(meas_text)}</span></div>'
    )
    parts.append(
        f'<div class="meta-item"><span class="meta-label">Column marker overrides</span>'
        f'<span class="meta-value">{_esc("; ".join(overrides_notes) if overrides_notes else "None")}</span></div>'
    )
    parts.append("</div>")
    excluded = mixed_outside_measurements(analysis.profiles, m.measurements)
    if excluded:
        parts.append(
            '<div class="callout callout-warn"><strong>Mixed columns outside numeric checks</strong>'
            '<p>Only missing values were checked in these columns. VALID does not confirm that '
            'their other cells are numeric. To check a measurement, approve it as Numeric, '
            'select it in Measurement columns and run the analysis again.</p><ul>'
        )
        for p in excluded:
            parts.append(f"<li>{_esc(p.name)} · {p.finite:,} of {p.present:,} non-missing values "
                         "are finite numbers</li>")
        parts.append("</ul></div>")

    parts.append(
        '<div class="table-wrap"><table><thead><tr>'
        "<th>#</th><th>Column</th><th>Inferred type</th><th>Approved type</th>"
        "<th>Finite / present</th><th>Measurement</th><th>Effective markers</th><th>Outlier rule</th><th>Bounds &amp; notes</th>"
        "</tr></thead><tbody>"
    )
    for idx, col_cfg in enumerate(analysis.config.columns, 1):
        prof = profile_map.get(col_cfg.name)
        inferred = prof.suggested.value if prof is not None else "N/A"
        conversions = f"{prof.finite:,} / {prof.present:,}" if prof else "N/A"
        is_meas = "Yes" if col_cfg.rule is not None else "No"
        col_markers = sorted(col_cfg.options.markers)
        marker_label = (", ".join(map(repr, col_markers)) if col_markers else "Blanks only")
        if col_cfg.options.column is not None:
            marker_label += " (column override)"
        if col_cfg.rule is None:
            rule_name, bounds_note = "N/A", "—"
        else:
            rule_name = col_cfg.rule.mode.value
            if col_cfg.rule.lower is not None:
                bounds_note = f"[{col_cfg.rule.lower}, {col_cfg.rule.upper}]"
                if col_cfg.rule.note:
                    bounds_note += f" · {col_cfg.rule.note}"
            else:
                bounds_note = "—"
        parts.append(
            f"<tr><td class='num'>{idx}</td><td>{_esc(col_cfg.name)}</td><td>{_esc(inferred)}</td>"
            f"<td>{_esc(col_cfg.kind.value)}</td><td>{conversions}</td><td>{is_meas}</td><td>{_esc(marker_label)}</td>"
            f"<td>{_esc(rule_name)}</td><td>{_esc(bounds_note)}</td></tr>"
        )
    parts.append("</tbody></table></div></section>")

    if included_rows:
        preview = data.preview()[:included_rows]
        parts.append(
            '<section class="section"><h2>Original record preview</h2>'
            f'<p>First {len(preview)} of {total_rows:,} logical records, first {min(8, len(data.headers))} '
            f'of {len(data.headers)} columns. '
            'Values are shown before conversion. An italic empty marker denotes a zero-length field.</p>'
            '<div class="table-wrap preview"><table><thead><tr><th>Record</th>'
        )
        parts.extend(f"<th>{_esc(name)}</th>" for name in data.headers[:8])
        parts.append("</tr></thead><tbody>")
        for index, cells in enumerate(preview, 1):
            parts.append(f"<tr><th>{index}</th>")
            parts.extend(f"<td>{_fmt_raw_code(raw)}</td>" for raw in cells[:8])
            parts.append("</tr>")
        parts.append("</tbody></table></div></section>")


def _quality_summary(parts: _Output, analysis: AnalysisResult) -> None:
    m = analysis.metrics
    cov = m.coverage
    cov_pct = _fmt_pct(cov.evaluated, cov.finite)
    parts.append('<section class="section"><h2>Scientific Quality Summary</h2>')
    parts.append(
        '<p class="muted">Primary row statuses are mutually exclusive per logical record '
        "(priority: INVALID &gt; MISSING &gt; NEEDS_REVIEW &gt; VALID). Cell issue counts "
        "may exceed affected records because a single record can contain multiple cell issues. "
        "Percentages use the denominators shown.</p>"
    )
    parts.append('<div class="kpi-grid">')
    kpis = (
        ("Total records", f"{m.total_rows:,}", f"{m.total_columns} columns · {len(m.measurements)} measurements", ""),
        ("Valid records", f"{m.valid_rows:,}", f"{_fmt_pct(m.valid_rows, m.total_rows)} of {m.total_rows:,} records", "kpi-valid"),
        ("Affected records", f"{m.affected_rows:,}", f"{_fmt_pct(m.affected_rows, m.total_rows)} of {m.total_rows:,} records", "kpi-missing"),
        ("Total cell issues", f"{m.total_issues:,}", f"Missing {m.missing_cells:,} · Invalid {m.invalid_cells:,} · Suspicious {m.suspicious_cells:,}", "kpi-review"),
        ("Evaluated finite", f"{cov.evaluated:,}", f"Of {cov.finite:,} finite readings ({cov_pct})", "kpi-teal"),
        ("Unevaluated finite", f"{cov.unevaluated:,}", f"Of {cov.finite:,} finite readings", ""),
    )
    for label, val, sub, cls in kpis:
        parts.append(
            f'<div class="kpi-card {cls}"><div class="kpi-label">{_esc(label)}</div>'
            f'<div class="kpi-val">{_esc(val)}</div><div class="kpi-sub">{_esc(sub)}</div></div>'
        )
    parts.append("</div>")

    parts.append(
        '<div class="table-wrap"><table><thead><tr>'
        "<th>Primary row status</th><th class='num'>Records</th><th class='num'>Share of all records</th>"
        "</tr></thead><tbody>"
    )
    for status_enum, count in (
        (Status.VALID, m.valid_rows),
        (Status.MISSING, m.missing_rows),
        (Status.INVALID, m.invalid_rows),
        (Status.NEEDS_REVIEW, m.review_rows),
    ):
        parts.append(
            f"<tr><td>{_status_badge(status_enum.value)}</td>"
            f"<td class='num'>{count:,}</td>"
            f"<td class='num'>{_esc(_fmt_pct(count, m.total_rows))}</td></tr>"
        )
    parts.append("</tbody></table></div>")

    parts.append(
        "<h3>Per-column issue counts</h3>"
        '<div class="table-wrap"><table><thead><tr>'
        "<th>#</th><th>Column</th><th class='num'>Missing</th><th class='num'>Invalid</th>"
        "<th class='num'>Suspicious</th><th class='num'>Total issues</th>"
        "</tr></thead><tbody>"
    )
    for idx, col in enumerate(analysis.columns, 1):
        col_total = col.missing + col.invalid + col.suspicious
        parts.append(
            f"<tr><td class='num'>{idx}</td><td>{_esc(col.name)}</td>"
            f"<td class='num'>{col.missing:,}</td><td class='num'>{col.invalid:,}</td>"
            f"<td class='num'>{col.suspicious:,}</td><td class='num'>{col_total:,}</td></tr>"
        )
    parts.append("</tbody></table></div></section>")


def _statistics_and_criteria(parts: _Output, analysis: AnalysisResult) -> None:
    m = analysis.metrics
    parts.append('<section class="section"><h2>Statistical Analysis</h2>')
    if not m.measurements:
        parts.append(
            "<p>No numeric measurement columns were approved for statistical summaries. "
            "Only missingness was checked.</p>"
        )
    else:
        parts.append(
            '<p class="muted"><strong>Group A (All finite)</strong> includes flagged and unevaluated finite readings. '
            "<strong>Group B (Evaluated and unflagged)</strong> includes only readings evaluated and within criterion bounds. "
            "Both groups exclude missing cells, invalid text, and all statistical estimates. N/A indicates unavailable results.</p>"
        )
        parts.append(
            '<div class="table-wrap"><table><thead><tr>'
            "<th>Measurement</th><th>Group</th><th class='num'>Count</th>"
            "<th class='num'>Mean</th><th class='num'>Minimum</th><th class='num'>Maximum</th>"
            "<th>Limitations</th></tr></thead><tbody>"
        )
        for col in analysis.columns:
            if col.series is None or col.statistics is None:
                continue
            for group_label, summary in (
                ("Group A · All finite", col.statistics.all_finite),
                ("Group B · Evaluated and unflagged", col.statistics.evaluated_unflagged),
            ):
                parts.append(
                    f"<tr><td>{_esc(col.name)}</td><td>{_esc(group_label)}</td>"
                    f"<td class='num'>{summary.count:,}</td>"
                    f"<td class='num'>{_esc(_fmt_num(summary.mean))}</td>"
                    f"<td class='num'>{_esc(_fmt_num(summary.minimum))}</td>"
                    f"<td class='num'>{_esc(_fmt_num(summary.maximum))}</td>"
                    f"<td>{_esc(summary.limitation or '—')}</td></tr>"
                )
        parts.append("</tbody></table></div>")
    parts.append("</section>")

    parts.append('<section class="section"><h2>Scientific Criteria</h2>')
    parts.append(
        "<p>Bounds are inclusive. Manual bounds replace automatic screening. Automatic IQR "
        "requires at least eight finite readings and positive spread. Quartiles use linear "
        "interpolation at (n − 1)p. The fences are Q1 − 1.5 × IQR and Q3 + 1.5 × IQR.</p>"
    )
    if not m.measurements:
        parts.append("<p>No outlier criteria applied because no measurement columns were selected.</p>")
    else:
        parts.append(
            '<div class="table-wrap"><table><thead><tr>'
            "<th>Measurement</th><th>Method</th><th>Evaluation status</th>"
            "<th class='num'>Finite</th><th class='num'>Evaluated</th>"
            "<th class='num'>Flagged</th><th class='num'>Unevaluated</th>"
            "<th class='num'>Coverage</th><th class='num'>Lower</th><th class='num'>Upper</th>"
            "<th class='num'>Q1</th><th class='num'>Q3</th><th class='num'>IQR</th>"
            "<th class='num'>Multiplier</th><th>Notes / Unavailable reason</th>"
            "</tr></thead><tbody>"
        )
        for col in analysis.columns:
            if col.series is None:
                continue
            c = col.series.criterion
            eval_status = "Available" if c.available else c.unavailable.value
            cov_str = f"{c.coverage.evaluated:,} / {c.coverage.finite:,}" if c.coverage.finite else "N/A"
            note_parts = [x for x in (c.note, c.reason) if x]
            parts.append(
                f"<tr><td>{_esc(col.name)}</td><td>{_esc(c.method.value)}</td>"
                f"<td>{_status_badge(eval_status)}</td>"
                f"<td class='num'>{c.coverage.finite:,}</td>"
                f"<td class='num'>{c.coverage.evaluated:,}</td>"
                f"<td class='num'>{c.coverage.flagged:,}</td>"
                f"<td class='num'>{c.coverage.unevaluated:,}</td>"
                f"<td class='num'>{_esc(cov_str)}</td>"
                f"<td class='num'>{_esc(_fmt_num(c.lower))}</td>"
                f"<td class='num'>{_esc(_fmt_num(c.upper))}</td>"
                f"<td class='num'>{_esc(_fmt_num(c.q1))}</td>"
                f"<td class='num'>{_esc(_fmt_num(c.q3))}</td>"
                f"<td class='num'>{_esc(_fmt_num(c.iqr))}</td>"
                f"<td class='num'>{_esc(_fmt_num(c.multiplier))}</td>"
                f"<td>{_esc(' · '.join(note_parts) if note_parts else '—')}</td></tr>"
            )
        parts.append("</tbody></table></div>")
    parts.append("</section>")


def _charts(parts: _Output, analysis: AnalysisResult, config: HtmlReportConfig) -> None:
    data, m = analysis.dataset, analysis.metrics
    parts.append('<section class="section"><h2>Scientific Visualizations</h2>')
    if not config.include_charts:
        parts.append("<p>Visualizations were omitted per the selected report configuration.</p>")
    else:
        donut_svg = render_row_status_svg(analysis)
        bars_svg, shown_cols, total_cols = render_column_issues_svg(analysis)
        col_note = (
            f"Showing {shown_cols} of {total_cols} columns in source order."
            if shown_cols < total_cols
            else f"Showing all {total_cols} columns in source order."
        )
        parts.append('<div class="chart-grid">')
        parts.append(
            f'<div class="chart-card"><div class="chart-title">Primary row status distribution</div>'
            f'<div class="chart-meta">All {m.total_rows:,} logical records</div>{donut_svg}</div>'
        )
        parts.append(
            f'<div class="chart-card"><div class="chart-title">Issues by original column</div>'
            f'<div class="chart-meta">All {m.total_rows:,} records. {_esc(col_note)}</div>{bars_svg}</div>'
        )
        parts.append("</div>")

        if m.measurements and m.total_rows > 0:
            if config.chart_first > m.total_rows or (config.chart_last or 1) > m.total_rows:
                raise InputError("Choose a report chart range within this dataset.")
            if config.chart_measurement is not None:
                if config.chart_measurement not in m.measurements:
                    raise InputError("Selected report chart measurement is not an approved measurement.")
                chart_targets = (config.chart_measurement,)
            else:
                chart_targets = m.measurements[:config.max_chart_measurements]
            if len(m.measurements) > len(chart_targets) and config.chart_measurement is None:
                parts.append(
                    f'<p class="muted">Showing trend charts for {len(chart_targets)} of '
                    f'{len(m.measurements)} measurements (bounded by report chart limit).</p>'
                )
            first = config.chart_first
            last = config.chart_last if config.chart_last is not None else min(first + WINDOW - 1, m.total_rows)
            for meas_name in chart_targets:
                trend_svg, plot = render_measurement_trend_svg(
                    analysis,
                    meas_name,
                    approved_axis=config.chart_approved_axis,
                    first=first,
                    last=last,
                    source_time=config.chart_source_time,
                )
                series = analysis.columns[data.headers.index(meas_name)].series
                window_finite = sum(v is not None for v in series.values[plot.first - 1:plot.last])
                displayed_count = plot.last - plot.first + 1
                meta = (
                    f"Records {plot.first:,}–{plot.last:,} ({displayed_count:,} displayed of {m.total_rows:,} total) · "
                    f"{window_finite:,} finite readings · {plot.flagged:,} suspicious · {plot.gaps:,} gaps · "
                    f"Axis: {plot.axis}"
                )
                if plot.notice:
                    meta += f" · {plot.notice}"
                parts.append(
                    f'<div class="chart-card"><div class="chart-title">Observed trend · {_esc(meas_name)}</div>'
                    f'<div class="chart-meta">{_esc(meta)}</div>{trend_svg}</div>'
                )
                if config.include_histogram:
                    hist_svg = render_distribution_svg(analysis, meas_name, "Histogram", plot.first, plot.last)
                    parts.append(
                        f'<div class="chart-card"><div class="chart-title">Histogram (selected window) · {_esc(meas_name)}</div>'
                        f'<div class="chart-meta">Sturges count bins. Describes records {plot.first:,}–{plot.last:,} of {m.total_rows:,} total. All {window_finite:,} finite readings, including flagged and unevaluated values. Gaps and estimates excluded.</div>'
                        f"{hist_svg}</div>"
                    )
                if config.include_boxplot:
                    box_svg = render_distribution_svg(analysis, meas_name, "Box plot", plot.first, plot.last)
                    parts.append(
                        f'<div class="chart-card"><div class="chart-title">Box plot (selected window) · {_esc(meas_name)}</div>'
                        f'<div class="chart-meta">Descriptive quartiles with minimum and maximum whiskers (independent of scientific flags) for records {plot.first:,}–{plot.last:,} of {m.total_rows:,} total. All {window_finite:,} finite readings, including flagged and unevaluated values. Gaps and estimates excluded.</div>'
                        f"{box_svg}</div>"
                    )
    parts.append("</section>")


def _issues(parts: _Output, analysis: AnalysisResult, config: HtmlReportConfig,
            included_issues: int) -> None:
    total_issues = analysis.metrics.total_issues
    parts.append('<section class="section"><h2>Detailed Quality Issues</h2>')
    if total_issues == 0:
        parts.append("<p>No quality issues were detected under the applied rules.</p>")
    else:
        omitted_issues = total_issues - included_issues
        if config.detail_level == ReportDetailLevel.SUMMARY:
            parts.append(
                f'<div class="callout">Summary report mode: showing 0 of {total_issues:,} detected issues '
                f"({omitted_issues:,} omitted). Select Detailed HTML report to inspect individual issues.</div>"
            )
        else:
            disclosure = (
                f"Showing all {total_issues:,} detected issues in canonical record and column order."
                if omitted_issues == 0
                else f"Showing {included_issues:,} of {total_issues:,} detected issues "
                     f"({omitted_issues:,} omitted due to report detail limit of {config.max_issues:,})."
            )
            parts.append(f'<div class="callout">{_esc(disclosure)}</div>')
            parts.append(
                '<div class="table-wrap"><table><thead><tr>'
                "<th class='num'>Record</th><th>Column</th><th>Original value</th>"
                "<th>Issue category</th><th>Applied rule</th><th>Reason</th><th>Bounds</th>"
                "</tr></thead><tbody>"
            )
            for issue in islice(analysis.issues(), included_issues):
                parts.append(
                    f"<tr><td class='num'>{issue.row_number:,}</td>"
                    f"<td>{_esc(issue.column)}</td>"
                    f"<td>{_fmt_raw_code(issue.raw)}</td>"
                    f"<td>{_status_badge(issue.category.value)}</td>"
                    f"<td>{_esc(issue.rule)}</td>"
                    f"<td>{_esc(issue.reason)}</td>"
                    f"<td>{_esc(_criterion_bounds_text(issue.criterion))}</td></tr>"
                )
            parts.append("</tbody></table></div>")
    parts.append("</section>")


def _classifications(parts: _Output, analysis: AnalysisResult, config: HtmlReportConfig,
                     included_rows: int) -> None:
    total_rows = analysis.metrics.total_rows
    parts.append('<section class="section"><h2>Row Classification</h2>')
    omitted_rows = total_rows - included_rows
    if config.detail_level == ReportDetailLevel.SUMMARY:
        parts.append(
            f'<div class="callout">Summary report mode: {total_rows:,} total records classified '
            f"(0 row-level entries included; {omitted_rows:,} omitted). "
            "Use the annotated CSV export for complete row-by-row classifications.</div>"
        )
    else:
        row_disclosure = (
            f"Showing all {total_rows:,} logical records with complete primary status and issue reasons."
            if omitted_rows == 0
            else f"Showing {included_rows:,} of {total_rows:,} logical records "
                 f"({omitted_rows:,} omitted due to report detail limit of {config.max_rows:,}). "
                 "Use the annotated CSV export for all records."
        )
        parts.append(f'<div class="callout">{_esc(row_disclosure)}</div>')
        parts.append(
            '<div class="table-wrap"><table><thead><tr>'
            "<th class='num'>Record</th><th>Primary status</th><th class='num'>Issue count</th>"
            "<th>All associated reasons</th></tr></thead><tbody>"
        )
        for row in analysis.rows[:included_rows]:
            reasons_cell = (
                "No issues detected under the selected rules"
                if not row.issues
                else format_row_reasons(row)
            )
            parts.append(
                f"<tr><td class='num'>{row.row_number:,}</td>"
                f"<td>{_status_badge(row.status.value)}</td>"
                f"<td class='num'>{len(row.issues):,}</td>"
                f"<td>{_esc(reasons_cell)}</td></tr>"
            )
        parts.append("</tbody></table></div>")
    parts.append("</section>")


def _recommendations(parts: _Output, recommendations: RecommendationResult | None,
                     rec_status: str, config: HtmlReportConfig, included_recs: int) -> None:
    parts.append('<section class="section"><h2>Independent Correction Recommendations</h2>')
    parts.append(
        '<div class="callout callout-rec">'
        "Recommendations are strictly independent of the source dataset, row classifications, "
        "statistical summaries, and annotated CSV export. No values were automatically modified."
        "</div>"
    )
    if rec_status == "not_generated":
        parts.append(
            "<p>Recommendations have not been generated for this analysis. "
            "Open Correction Recommendations in the application if review notes or opt-in estimates are desired.</p>"
        )
    elif rec_status == "stale":
        parts.append(
            '<div class="callout callout-warn">'
            "Previous recommendations were invalidated after recommendation settings changed "
            "and have not been regenerated for the current settings."
            "</div>"
        )
    else:
        assert recommendations is not None
        decimal_label = recommendations.analysis.config.columns[0].options.decimal
        total_recs = recommendations.summary.total
        rec_cfg = recommendations.config
        rec_sum = recommendations.summary
        cols_label = ", ".join(rec_cfg.columns) if rec_cfg.columns else "None (estimation disabled)"
        parts.append('<div class="meta-grid">')
        parts.append(
            f'<div class="meta-item"><span class="meta-label">Recommendation version</span>'
            f'<span class="meta-value">{_esc(recommendations.version)}</span></div>'
        )
        parts.append(
            f'<div class="meta-item"><span class="meta-label">Formatting notes</span>'
            f'<span class="meta-value">{"Enabled" if rec_cfg.formatting else "Disabled"}</span></div>'
        )
        parts.append(
            f'<div class="meta-item"><span class="meta-label">Estimation method</span>'
            f'<span class="meta-value">{_esc(rec_cfg.method.value)}</span></div>'
        )
        parts.append(
            f'<div class="meta-item"><span class="meta-label">Selected columns for estimation</span>'
            f'<span class="meta-value">{_esc(cols_label)}</span></div>'
        )
        parts.append(
            f'<div class="meta-item"><span class="meta-label">Summary counts</span>'
            f'<span class="meta-value">Total {rec_sum.total:,} · Formatting {rec_sum.formatting:,} · '
            f'Estimates {rec_sum.estimates:,} · Source reviews {rec_sum.source_reviews:,} · '
            f'Abstentions {rec_sum.abstentions:,}</span></div>'
        )
        parts.append("</div>")
        if rec_sum.estimates > 0:
            parts.append(
                '<div class="callout callout-warn"><strong>Estimated — Not an observed measurement.</strong> '
                "Numerical estimates are advisory and are excluded from all scientific statistics.</div>"
            )
        if rec_sum.total == 0:
            parts.append(
                "<p>Recommendations were generated for this analysis and completed with <strong>0 recommendations</strong> "
                "under the selected settings.</p>"
            )
        else:
            omitted_recs = total_recs - included_recs
            if config.detail_level == ReportDetailLevel.SUMMARY:
                parts.append(
                    f'<div class="callout">Summary report mode: 0 of {total_recs:,} recommendation entries '
                    f"shown ({omitted_recs:,} omitted). Select Detailed HTML report to view individual notes.</div>"
                )
            else:
                rec_disc = (
                    f"Showing all {total_recs:,} recommendation notes."
                    if omitted_recs == 0
                    else f"Showing {included_recs:,} of {total_recs:,} recommendation notes "
                         f"({omitted_recs:,} omitted due to report detail limit of {config.max_recommendations:,})."
                )
                parts.append(f'<div class="callout">{_esc(rec_disc)}</div>')
                parts.append(
                    '<div class="table-wrap"><table><thead><tr>'
                    "<th class='num'>Record</th><th>Column</th><th>Original value</th>"
                    "<th>Issue category</th><th>Recommendation type</th><th>Suggested value</th>"
                    "<th>Method</th><th>Rationale &amp; supporting evidence</th>"
                    "<th>Scientific limitations</th><th>Abstention reason</th>"
                    "</tr></thead><tbody>"
                )
                for note in recommendations.notes[:included_recs]:
                    issue_cat = note.issue_type.value if note.issue_type is not None else "Formatting note"
                    suggested = _rec_suggestion(note, decimal_label)
                    rationale_ev = f"{note.rationale} Evidence: {_rec_evidence(note)}"
                    abstention = note.abstention_reason or "—"
                    parts.append(
                        f"<tr><td class='num'>{note.row_number:,}</td>"
                        f"<td>{_esc(note.column)}</td>"
                        f"<td>{_fmt_raw_code(note.raw)}</td>"
                        f"<td>{_status_badge(issue_cat)}</td>"
                        f"<td>{_status_badge(note.kind.value)}</td>"
                        f"<td>{_esc(suggested)}</td>"
                        f"<td>{_esc(note.method.value)}</td>"
                        f"<td>{_esc(rationale_ev)}</td>"
                        f"<td>{_esc(note.limitation)}</td>"
                        f"<td>{_esc(abstention)}</td></tr>"
                    )
                parts.append("</tbody></table></div>")
    parts.append("</section>")


def _limitations(parts: _Output, analysis: AnalysisResult) -> None:
    parts.append('<section class="section"><h2>Scientific Integrity and Limitations</h2>')
    parts.append('<ul class="clean-list">')
    standard_notices = (
        "Original scientific observations and uploaded file bytes remain completely unchanged.",
        "Suspicious readings outside an applied criterion are flagged for review and are not necessarily scientifically incorrect.",
        "VALID indicates only that no issue was detected under the applied rules; it does not establish scientific truth.",
        "Unevaluated finite readings were not screened by an outlier criterion (due to insufficient sample size, zero spread, disabled checking, or numerical limitations).",
        "Statistical estimates (median or linear interpolation) are labeled estimates and are never observed measurements.",
        "All estimates and recommendations are excluded from observed-measurement statistics and the annotated CSV.",
        "The researcher remains responsible for scientific interpretation, unit verification, and any external data correction.",
        SPREADSHEET_IMPORT_GUIDANCE,
    )
    for item in standard_notices:
        parts.append(f"<li>{_esc(item)}</li>")
    for lim in analysis.limitations:
        parts.append(f"<li>{_esc(lim)}</li>")
    parts.append("</ul></section>")


def generate_html_report(
    analysis: AnalysisResult,
    *,
    recommendations: RecommendationResult | None = None,
    recommendations_status: str | None = None,
    config: HtmlReportConfig | None = None,
    created_at: str | None = None,
) -> HtmlReportArtifact:
    """Build a self-contained, static, script-free HTML report from canonical snapshots."""
    validate_export_inputs(analysis, recommendations)
    if config is None:
        config = HtmlReportConfig()
    elif not isinstance(config, HtmlReportConfig) or replace(config).fingerprint != config.fingerprint:
        raise InputError("Review HTML report settings before generating.")

    if recommendations_status is None:
        rec_status = "available" if recommendations is not None else "not_generated"
    elif recommendations_status in ("not_generated", "available", "stale"):
        if recommendations_status == "available" and recommendations is None:
            raise InputError("Generate recommendations before marking report recommendations available.")
        if recommendations_status != "available" and recommendations is not None:
            raise InputError("Recommendation snapshot state does not match report inclusion status.")
        rec_status = recommendations_status
    else:
        raise InputError("Invalid recommendation status for HTML report.")

    data = analysis.dataset
    m = analysis.metrics
    timestamp = created_at or datetime.now().astimezone().isoformat(timespec="seconds")

    rec_version = recommendations.version if recommendations is not None else None
    rec_fp = recommendations.config.fingerprint if recommendations is not None else None
    identity_payload = (
        APP_MILESTONE, APP_VERSION, REPORTING_VERSION,
        analysis.engine_version,
        analysis.dataset_fingerprint,
        analysis.config_fingerprint,
        rec_version,
        rec_fp,
        rec_status,
        config.fingerprint,
    )
    report_identity = sha256(json.dumps(identity_payload).encode("utf-8")).hexdigest()

    summary_mode = config.detail_level == ReportDetailLevel.SUMMARY
    issue_limit = 0 if summary_mode else config.max_issues
    row_limit = 0 if summary_mode else config.max_rows
    rec_limit = 0 if summary_mode else config.max_recommendations

    total_issues = m.total_issues
    total_rows = m.total_rows
    total_recs = recommendations.summary.total if recommendations is not None else 0

    included_issues = min(total_issues, issue_limit)
    included_rows = min(total_rows, row_limit)
    included_recs = min(total_recs, rec_limit)
    parts = _Output()
    _header(parts, analysis, config, timestamp, report_identity, rec_version)
    _settings(parts, analysis, included_rows)
    _quality_summary(parts, analysis)
    _statistics_and_criteria(parts, analysis)
    _charts(parts, analysis, config)
    _issues(parts, analysis, config, included_issues)
    _classifications(parts, analysis, config, included_rows)
    _recommendations(parts, recommendations, rec_status, config, included_recs)
    _limitations(parts, analysis)
    parts.append("</div></body></html>")
    content = parts.content()
    digest = sha256(f"{report_identity}:".encode("utf-8"))
    digest.update(content)
    artifact_id = digest.hexdigest()
    filename = safe_export_filename(data.source.name, "_quality_report.html")
    return HtmlReportArtifact(
        artifact_id=artifact_id,
        report_identity=report_identity,
        created_at=timestamp,
        reporting_version=REPORTING_VERSION,
        analysis_engine_version=analysis.engine_version,
        recommendation_version=rec_version,
        dataset_fingerprint=analysis.dataset_fingerprint,
        config_fingerprint=analysis.config_fingerprint,
        recommendation_fingerprint=rec_fp,
        recommendations_status=rec_status,
        filename=filename,
        config=config,
        included_issues=included_issues,
        total_issues=total_issues,
        included_rows=included_rows,
        total_rows=total_rows,
        included_recommendations=included_recs,
        total_recommendations=total_recs,
        content=content,
    )
