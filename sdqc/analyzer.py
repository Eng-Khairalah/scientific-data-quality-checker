"""Deterministic quality analysis. The original CSV remains the sole source."""

from collections import Counter, defaultdict

from .config import AnalysisConfig, ColumnSetting
from .models import (
    AnalysisResult, ColumnQualitySummary, Coverage, Dataset, Evaluation,
    InputError, QualityIssue, QualityMetrics, RowResult, Status,
)
from .outliers import evaluate
from .profiler import ColumnProfile
from .statistics import summarize
from .validator import validate_column

_PRIORITY = {Status.NEEDS_REVIEW: 1, Status.MISSING: 2, Status.INVALID: 3}


def _classify(record: int, issues: tuple[QualityIssue, ...]) -> RowResult:
    primary = max((i.category for i in issues), key=_PRIORITY.get, default=Status.VALID)
    return RowResult(record, primary, issues)


def _column(
    data: Dataset, index: int, setting: ColumnSetting,
    by_row: dict[int, list[QualityIssue]], limitations: list[str],
) -> ColumnQualitySummary:
    values, issues = validate_column(
        data, index, setting.options, measurement=setting.rule is not None,
    )
    missing = 0
    for issue in issues:
        by_row[issue.row_number].append(issue)
        missing += issue.category == Status.MISSING
    invalid = len(issues) - missing
    if setting.rule is None:
        return ColumnQualitySummary(setting.name, missing, invalid)

    series = evaluate(values, setting.rule)
    criterion = series.criterion
    if not criterion.available:
        limitations.append(f"{setting.name} · {criterion.reason}")
    elif criterion.coverage.flagged:
        for i, state in enumerate(series.states):
            if state is Evaluation.FLAGGED:
                reason = ("Below the inclusive lower bound." if values[i] < criterion.lower
                          else "Above the inclusive upper bound.")
                by_row[i + 1].append(QualityIssue(
                    i + 1, setting.name, data.rows[i][index], Status.NEEDS_REVIEW,
                    criterion.method.value, reason, criterion,
                ))

    stats = summarize(series)
    for label, group in (("All finite", stats.all_finite),
                         ("Evaluated and unflagged", stats.evaluated_unflagged)):
        if group.limitation:
            limitations.append(f"{setting.name} · {label} · {group.limitation}")
    if (stats.all_finite.count + missing + invalid != len(data.rows)
            or stats.all_finite.count != criterion.coverage.finite
            or stats.evaluated_unflagged.count != criterion.coverage.unflagged):
        raise InputError("Measurement counts disagree. Review settings and rerun analysis.")
    return ColumnQualitySummary(setting.name, missing, invalid, series, stats)


def _metrics(
    rows: tuple[RowResult, ...], columns: tuple[ColumnQualitySummary, ...],
) -> QualityMetrics:
    primary = Counter(r.status for r in rows)
    issues = Counter(i.category for row in rows for i in row.issues)
    measured = [c for c in columns if c.series is not None]
    coverage = [c.series.criterion.coverage for c in measured]
    result = QualityMetrics(
        total_rows=len(rows), total_columns=len(columns),
        measurements=tuple(c.name for c in measured),
        valid_rows=primary[Status.VALID], missing_rows=primary[Status.MISSING],
        invalid_rows=primary[Status.INVALID], review_rows=primary[Status.NEEDS_REVIEW],
        missing_cells=sum(c.missing for c in columns),
        invalid_cells=sum(c.invalid for c in columns),
        coverage=Coverage(sum(c.finite for c in coverage), sum(c.evaluated for c in coverage),
                          sum(c.flagged for c in coverage)),
    )
    if (result.affected_rows != result.invalid_rows + result.missing_rows + result.review_rows
            or result.affected_rows != sum(bool(r.issues) for r in rows)
            or result.missing_cells != issues[Status.MISSING]
            or result.invalid_cells != issues[Status.INVALID]
            or result.suspicious_cells != issues[Status.NEEDS_REVIEW]
            or result.total_issues != issues.total()):
        raise InputError("Quality counts disagree. Review settings and rerun analysis.")
    return result


def analyze(
    data: Dataset, config: AnalysisConfig, *, profiles: tuple[ColumnProfile, ...] = (),
) -> AnalysisResult:
    """Analyze every logical record using validated, explicitly approved roles."""
    if not isinstance(data, Dataset) or not isinstance(config, AnalysisConfig):
        raise InputError("Load a CSV and confirm its settings before analysis.")
    config.validate_for(data, profiles)
    limitations = [
        "VALID means no issue was detected under the applied rules. Scientific validity is unverified.",
        "A suspicious reading calls for review. All original observations are retained.",
    ]
    if not config.measurements:
        limitations.append("No measurements selected. Only missingness was checked. "
                           "Select numeric measurements to calculate statistics.")
    by_row = defaultdict(list)
    columns = tuple(
        _column(data, index, setting, by_row, limitations)
        for index, setting in enumerate(config.columns)
    )
    # Each column contributes at most one issue per row, in original header order.
    rows = tuple(
        _classify(record, tuple(by_row.pop(record, ())))
        for record in range(1, len(data.rows) + 1)
    )
    return AnalysisResult(data, config, columns, rows, _metrics(rows, columns),
                          tuple(limitations), profiles)
