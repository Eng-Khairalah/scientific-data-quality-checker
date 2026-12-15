from dataclasses import replace

import pytest

from sdqc.models import Status
from sdqc.recommendations import (
    RecommendationConfig, RecommendationKind, RecommendationMethod, _formatting_notes,
)


@pytest.mark.parametrize("decimal,token", [
    (".", "24.1"), (".", "-12.5"), (",", "+001,2300e-02"),
    (".", "1.234567890123456789123456789"), (".", "-00.000e10"),
])
def test_only_whitespace_changes_and_all_digits_survive(observed, decimal, token):
    a = observed(f"id;y;tag\n001;  {token}  ;  5 \n002;0;ok", decimal=decimal)
    cfg = RecommendationConfig(a)
    note, = _formatting_notes(cfg)
    assert (note.row_number, note.column, note.raw) == (1, "y", f"  {token}  ")
    assert note.kind is RecommendationKind.FORMAT and note.method is RecommendationMethod.TRIM
    assert note.issue_type is None and note.suggested_value == token
    assert a.metrics.total_issues == 0 and a.metrics.valid_rows == 2
    assert a.dataset.rows[0][0] == "001" and a.dataset.rows[0][1] == note.raw
    assert not list(_formatting_notes(replace(cfg, formatting=False)))


def test_no_ambiguous_or_invalid_format_guesses(observed):
    a = observed("y\n 1,234 \n 33 kg \n NaN \n Inf \n  \n 1.2.3 \n=1+1")
    assert not list(_formatting_notes(RecommendationConfig(a)))
    assert a.metrics.total_issues == 7


def test_flagged_observation_retains_its_flag_and_original_value(observed):
    a = observed("y\n 999.000 ")
    note, = _formatting_notes(RecommendationConfig(a))
    assert note.suggested_value == "999.000" and note.issue is None
    assert a.rows[0].status is Status.NEEDS_REVIEW
    assert a.metrics.suspicious_cells == 1 and "flag" in note.limitation
