from dataclasses import FrozenInstanceError

import pytest

from sdqc.models import (
    Coverage, Evaluation, MeasurementSeries, OutlierCriterionResult, QualityIssue, Status,
)
from sdqc.config import Mode


def test_coverage_partitions_finite_readings():
    c = Coverage(11, 8, 2)
    assert (c.unflagged, c.flagged, c.unevaluated, c.fraction) == (6, 2, 3, 8 / 11)
    assert Coverage(0, 0, 0).fraction is None
    with pytest.raises(ValueError):
        Coverage(1, 0, 1)


@pytest.mark.parametrize("state", list(Evaluation))
def test_eligibility_requires_evaluated_unflagged_reading(state):
    evaluated = state in (Evaluation.FLAGGED, Evaluation.UNFLAGGED)
    c = Coverage(1, int(evaluated), int(state == Evaluation.FLAGGED))
    criterion = OutlierCriterionResult(Mode.AUTO, c, unavailable=None if evaluated else state)
    series = MeasurementSeries((None, 0.0), (None, state), criterion)
    assert not series.eligible(1)
    assert series.eligible(2) is (state is Evaluation.UNFLAGGED)
    with pytest.raises(IndexError):
        series.eligible(0)


def test_issue_keeps_original_text_out_of_repr():
    issue = QualityIssue(1, "private", " secret ", Status.INVALID, "Numeric", "Text")
    assert issue.raw == " secret " and "secret" not in repr(issue)
    assert "private" not in repr(issue)
    with pytest.raises(FrozenInstanceError):
        issue.category = Status.MISSING
    with pytest.raises(ValueError):
        QualityIssue(0, "x", "", Status.MISSING, "Blank", "Empty")
