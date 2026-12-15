from dataclasses import replace

import pytest

from sdqc.analyzer import analyze
from sdqc.config import Mode, Rule, build_config
from sdqc.loader import load_csv
from sdqc.models import Coverage, Evaluation, InputError, NumericSummary, Status
from sdqc.profiler import ColumnType, profile_dataset
from sdqc.validator import ReadingOptions


def run(raw, rules, *, options=ReadingOptions(), markers=None):
    data = load_csv("test.csv", raw, ";")
    profiles = profile_dataset(data, options, markers)
    config = build_config(data, profiles, measurements=rules, rules=rules,
                          types={k: ColumnType.NUMERIC for k in rules})
    return analyze(data, config, profiles=profiles)


def test_all_priority_pairs_full_issue_preservation_and_reconciliation():
    raw = (b"x;y;z\nbad;;101\n1;;102\nbad;2;103\nbad;;3\n1;2;3\n"
           b"0;100;-1\n1;;2\n")
    result = run(raw, dict.fromkeys("xyz", Rule(Mode.MANUAL, 0, 100)))
    assert [r.status.value for r in result.rows] == [
        "INVALID", "MISSING", "INVALID", "INVALID", "VALID", "NEEDS_REVIEW", "MISSING",
    ]
    m = result.metrics
    assert (m.valid_rows, m.affected_rows, m.total_rows, m.total_columns) == (1, 6, 7, 3)
    assert (m.invalid_rows, m.missing_rows, m.review_rows) == (3, 2, 1)
    assert (m.invalid_cells, m.missing_cells, m.suspicious_cells, m.total_issues) == (3, 4, 4, 11)
    assert m.coverage == Coverage(14, 14, 4)
    assert m.measurements == tuple("xyz")
    assert [(c.invalid, c.missing, c.suspicious) for c in result.columns] == [
        (3, 0, 0), (0, 4, 0), (0, 0, 4),
    ]
    issues = list(result.issues())
    assert [i.raw for i in issues] == ["bad", "", "101", "", "102", "bad", "103",
                                       "bad", "", "-1", ""]
    assert len({(i.row_number, i.column) for i in issues}) == 11
    assert all(i.reason and i.rule for i in issues)
    assert issues[2].criterion is result.columns[2].series.criterion
    assert "Above" in issues[2].reason and "Below" in issues[-2].reason


def test_column_markers_case_sensitive_decimal_and_nonmeasurement_roles():
    raw = (b"id;day;tag;v;context\n001;2026-01-01;NA; -2,5 ;bad\n"
           b"002;2026-01-02; NA ;NaN;Inf\n003;2026-01-03;na;1.2;NULL")
    result = run(raw, {"v": Rule(Mode.OFF)}, options=ReadingOptions(","),
                 markers={"tag": {"NA"}, "v": {"?"}})
    assert [p.suggested for p in result.profiles[:2]] == [ColumnType.ID, ColumnType.TIME]
    assert [(i.column, i.raw, i.category.value) for i in result.issues()] == [
        ("tag", "NA", "MISSING"), ("tag", " NA ", "MISSING"),
        ("v", "NaN", "INVALID"), ("v", "1.2", "INVALID"), ("context", "NULL", "MISSING"),
    ]
    assert result.columns[3].series.values == (-2.5, None, None)
    assert result.metrics.coverage == Coverage(1, 0, 0)


def test_no_numeric_selection_still_checks_all_columns():
    result = run(b"name;category\nBob;NA\n ;red\n=?;NULL", {})
    assert result.metrics.measurements == ()
    assert result.metrics.missing_cells == 2 and result.metrics.invalid_cells == 0
    assert all(c.series is c.statistics is None for c in result.columns)
    assert "Only missingness" in result.limitations[-1]
    assert result.metrics.coverage.fraction is None


@pytest.mark.parametrize("values,category", [
    (b'""\nNULL\n  ', Status.MISSING), (b"bad\nInf\n-Inf", Status.INVALID),
])
def test_no_usable_values(values, category):
    result = run(b"reading\n" + values, {"reading": Rule()})
    stats = result.columns[0].statistics
    assert stats.all_finite == stats.evaluated_unflagged == NumericSummary(0, None, None, None)
    assert [row.status for row in result.rows] == [category] * 3


def test_unevaluated_readings_can_be_valid_without_being_screened():
    result = run(b"a;b;c\n1;0;2\n2;1;1", {
        "a": Rule(), "b": Rule(Mode.OFF), "c": Rule(Mode.MANUAL, 2, 2),
    })
    assert result.metrics.coverage == Coverage(6, 2, 1)
    assert result.rows[0].status == Status.VALID
    assert result.columns[0].series.states[0] == Evaluation.INSUFFICIENT
    assert result.columns[1].series.states[0] == Evaluation.DISABLED
    assert not result.columns[0].series.eligible(1)
    assert not result.columns[1].series.eligible(1)
    assert result.columns[2].series.eligible(1)
    assert not result.columns[2].series.eligible(2)
    assert len(result.limitations) == 4


def test_all_records_including_the_last_supported_record():
    result = run(b"v\n" + b"1\n" * 99_999 + b"bad", {"v": Rule()})
    assert result.metrics.total_rows == len(result.rows) == 100_000
    assert result.rows[-1].issues[0].row_number == 100_000
    assert result.metrics.coverage == Coverage(99_999, 0, 0)
    assert result.columns[0].series.criterion.unavailable == Evaluation.ZERO_IQR


def test_analysis_rejects_mismatches_and_invalid_configuration():
    source = load_csv("a.csv", b"x\n1")
    config = build_config(source, profile_dataset(source), measurements=["x"])
    with pytest.raises(InputError):
        analyze(load_csv("a.csv", b"x\n2"), config)
    with pytest.raises(InputError):
        analyze(source, replace(config, axis="missing"))
    with pytest.raises(InputError):
        analyze(source, None)
    empty = load_csv("a.csv", b"x\n")
    with pytest.raises(InputError, match="observations"):
        analyze(empty, build_config(empty, profile_dataset(empty)))
