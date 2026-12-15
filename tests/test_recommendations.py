from dataclasses import replace

import pytest

import sdqc.recommendations as engine
from sdqc.config import Mode, Rule
from sdqc.models import InputError, Status
from sdqc.recommendations import (
    RecommendationConfig, RecommendationKind as Kind, RecommendationMethod as Method,
    RecommendationSummary, generate_recommendations,
)


def generate(a, method):
    return generate_recommendations(a, RecommendationConfig(a, method, ("y",)))


def test_default_review_and_independent_formatting_in_original_order(observed):
    a = observed("id;y;extra\n001; 101 ;\n002; 1 ;ok\n003;Error;ok\n004;;ok")
    result = generate_recommendations(a)
    assert result.summary == RecommendationSummary(2, 0, 4, 0)
    assert result.summary.total != a.metrics.total_issues
    assert [(n.row_number, n.column, n.kind) for n in result.notes] == [
        (1, "y", Kind.REVIEW), (1, "y", Kind.FORMAT), (1, "extra", Kind.REVIEW),
        (2, "y", Kind.FORMAT), (3, "y", Kind.REVIEW), (4, "y", Kind.REVIEW),
    ]
    review = result.notes[0]
    assert review.issue is a.rows[0].issues[0] and review.issue_type is Status.NEEDS_REVIEW
    assert "calibration" in review.rationale and "genuine" in review.rationale
    assert all(n.suggested_value is None and n.abstention_reason for n in result.notes if n.issue)
    assert len({n.identity for n in result.notes}) == 6
    assert result == generate_recommendations(a)
    assert result.analysis is a and a.metrics.total_issues == 4


def test_opt_in_median_once_per_column_no_cross_column_or_chain(observed, monkeypatch):
    a = observed("y;z\n1;99\n2;98\n3;97\n4;96\n5;95\n99;94\n;\nError;bad",
                 measurements=("y", "z"), rule=Rule(Mode.MANUAL, 0, 5))
    called = []
    original = engine._median

    def counted(series, options):
        called.append(series)
        return original(series, options)

    monkeypatch.setattr(engine, "_median", counted)
    result = generate(a, Method.MEDIAN)
    assert len(called) == 1 and called[0] is a.columns[0].series
    estimates = [n for n in result.notes if n.kind == Kind.ESTIMATE]
    assert [(n.row_number, n.suggested_value) for n in estimates] == [(7, 3), (8, 3)]
    assert all(n.evidence.eligible_count == 5 for n in estimates)
    assert all(n.method == Method.REVIEW for n in result.notes if n not in estimates)
    assert all(n.suggested_value is None for n in result.notes if n.column == "z")


@pytest.mark.parametrize("raw", ["Inf", "-Infinity", "nan", "1,2", "3 kg", "4e", "1e999"])
def test_unreliable_numeric_text_abstains_even_with_enough_donors(observed, raw):
    a = observed("y\n1\n2\n3\n4\n5\n" + raw)
    note, = generate(a, Method.MEDIAN).notes
    assert note.kind is Kind.ABSTAIN and note.suggested_value is None
    assert note.abstention_reason and note.issue.raw == raw


def test_linear_does_not_fall_back_to_median_or_estimate_invalid_text(observed):
    a = observed("x;y\n1;1\n2;2\n3;3\n4;4\n5;5\n6;\n7;bad\n8;101", axis="x")
    result = generate(a, Method.LINEAR)
    assert result.summary == RecommendationSummary(0, 0, 1, 2)
    assert all(n.suggested_value is None and n.abstention_reason for n in result.notes)
    assert result.notes[0].method == result.notes[1].method == Method.LINEAR
    assert result.notes[2].method == Method.REVIEW


def test_full_input_and_empty_result(observed):
    assert generate_recommendations(observed("y\n1\n2")).summary.total == 0
    a = observed("y\n" + "1\n" * 11 + " 3 \nNULL")
    result = generate(a, Method.MEDIAN)
    assert [n.row_number for n in result.notes] == [12, 13]
    assert result.notes[-1].suggested_value == 1


def test_reject_foreign_settings_wrong_source_version_and_incomplete_snapshot(observed):
    a = observed("y\n1\n2")
    cfg = RecommendationConfig(a)
    with pytest.raises(InputError):
        generate_recommendations(observed("y\n1\n2"), cfg)
    for wrong in (None, replace(a, dataset=observed("y\n3\n4").dataset),
                  replace(a, engine_version="obsolete"), replace(a, rows=a.rows[1:]),
                  replace(a, columns=())):
        with pytest.raises(InputError):
            generate_recommendations(wrong)
    object.__setattr__(cfg, "formatting", False)
    with pytest.raises(InputError):
        generate_recommendations(a, cfg)


def test_changed_manual_limits_in_a_reconstructed_config_require_reanalysis(observed):
    a = observed("y\n1\n2\n3\n4\n5\nNULL")
    revised = replace(a.config.columns[0], rule=Rule(Mode.MANUAL, 10, 20))
    inconsistent = replace(a, config=replace(a.config, columns=(revised,)))
    with pytest.raises(InputError, match="criterion"):
        generate(inconsistent, Method.MEDIAN)


@pytest.mark.parametrize("fault", ["wrong_column", "raw", "row", "duplicate", "criterion"])
def test_reject_detached_issue_coordinates_or_evidence(observed, fault):
    a = observed("y\n101\n2")
    first, second = a.rows
    original, = first.issues
    bad = {
        "wrong_column": replace(original, column="z"),
        "raw": replace(original, raw="copy"),
        "row": replace(original, row_number=2),
        "duplicate": original,
        "criterion": replace(original, criterion=None),
    }[fault]
    issues = (original, bad) if fault == "duplicate" else (bad,)
    inconsistent = replace(a, rows=(replace(first, issues=issues), second))
    with pytest.raises(InputError):
        generate_recommendations(inconsistent)
