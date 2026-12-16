"""Independent numerical oracles for T04–T11, T14 and the two export formats."""

import csv
from hashlib import sha256
from io import StringIO
from random import Random
from statistics import mean, median

import numpy as np
import pytest

from sdqc.config import Mode, Rule
from sdqc.models import Status
from sdqc.recommendations import RecommendationConfig, RecommendationMethod, generate_recommendations
from sdqc.reporting import generate_annotated_csv, generate_html_report


def approx(x):
    return pytest.approx(x, rel=1e-9, abs=1e-9)


@pytest.mark.parametrize("n", [8, 9, 13, 24, 53, 88])
def test_independent_quartiles_and_statistics_with_mixed_faults(observed, n):
    rng = Random(741 + n)
    readings = [rng.randrange(-99, 100) for _ in range(n - 2)] + [0, 5000]
    tokens = [str(v) for v in readings] + ["", "Inf", "oops"]
    raw = "id;y\n" + "\n".join(f"{i:04};{v}" for i, v in enumerate(tokens, 1))
    result = observed(raw, rule=Rule())
    q1, q3 = np.quantile(readings, [0.25, 0.75], method="linear")
    lower, upper = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    accepted = [v for v in readings if lower <= v <= upper]
    col = result.columns[1]
    criterion = col.series.criterion
    assert [criterion.q1, criterion.q3, criterion.lower, criterion.upper] == approx(
        [q1, q3, lower, upper])
    statuses = [Status.VALID if lower <= v <= upper else Status.NEEDS_REVIEW for v in readings]
    statuses += [Status.MISSING, Status.INVALID, Status.INVALID]
    assert [row.status for row in result.rows] == statuses
    for group, values in [(col.statistics.all_finite, readings),
                          (col.statistics.evaluated_unflagged, accepted)]:
        assert group.count == len(values)
        assert (group.mean, group.minimum, group.maximum) == approx((mean(values), min(values), max(values)))
    csv_before = generate_annotated_csv(result)
    config = RecommendationConfig(result, RecommendationMethod.MEDIAN, ("y",))
    notes = generate_recommendations(result, config)
    proposed = {note.row_number: note.suggested_value for note in notes.notes}
    assert proposed[n + 1] == approx(median(accepted))
    assert proposed[n] is None and proposed[n + 2] is None
    assert generate_annotated_csv(result) == csv_before
    assert observed(raw, rule=Rule()) == result
    assert result.dataset_fingerprint == sha256(raw.encode()).hexdigest()
    exported = list(csv.reader(StringIO(csv_before.content.decode()), delimiter=";"))
    assert [r[1] for r in exported[1:]] == tokens
    assert [r[2] for r in exported[1:]] == [s.value for s in statuses]
    html = generate_html_report(result, recommendations=notes).content.decode()
    assert str(float(mean(readings))) in html and str(float(mean(accepted))) in html


def test_unfamiliar_schema_manual_decimal_sentinel_and_abstention(observed):
    tokens = ["-1,5", "0", "-9999", "bad", "Inf", "2,5", "8"]
    raw = "CoreID;Flux;Site\n" + "\n".join(
        f"{i:03};{v};{' ' if i == 4 else 'NA'}" for i, v in enumerate(tokens, 1))
    a = observed(raw, measurements=("Flux",), rule=Rule(Mode.MANUAL, -1.5, 2.5, "Synthetic"),
                 decimal=",", markers={"Flux": frozenset({"-9999"})})
    assert [r.status.value for r in a.rows] == [
        "VALID", "VALID", "MISSING", "INVALID", "INVALID", "VALID", "NEEDS_REVIEW"]
    assert [i.category for i in a.rows[3].issues] == [Status.INVALID, Status.MISSING]
    assert a.metrics.affected_rows == 4 and a.metrics.total_issues == 5
    stats = a.columns[1].statistics
    assert stats.all_finite.mean == approx(2.25)
    assert stats.evaluated_unflagged.mean == approx(1/3)
    notes = generate_recommendations(a, RecommendationConfig(a, RecommendationMethod.MEDIAN, ("Flux",)))
    assert notes.summary.estimates == 0 and notes.summary.abstentions > 0
    assert all(n.suggested_value is None for n in notes.notes)
