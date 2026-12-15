"""Independent M4 oracles. Preserve every original input and M3 result."""

import csv
from hashlib import sha256
import io
from pathlib import Path
import pickle

import pytest

from sdqc.analyzer import analyze
from sdqc.config import Mode, Rule, build_config
from sdqc.loader import load_csv
from sdqc.models import Status
from sdqc.profiler import ColumnType, profile_dataset
from sdqc.recommendations import (
    RecommendationConfig, RecommendationKind as Kind, RecommendationMethod as Method,
    RecommendationSummary, generate_recommendations,
)

SAMPLES = Path(__file__).resolve().parents[1] / "data" / "samples"
EXAMPLES = {"Odd": (0, 5), "Even": (0, 32), "Series": (0, 40), "Precision": (-50, 50)}


def sample(name, bounds, axis=None):
    path = SAMPLES / (name + ".csv")
    raw = path.read_bytes()
    data = load_csv(path.name, raw)
    profiles = profile_dataset(data)
    config = build_config(
        data, profiles, axis=axis, measurements=bounds,
        types=dict.fromkeys(bounds, ColumnType.NUMERIC),
        rules={n: Rule(Mode.MANUAL, *b) if b else Rule() for n, b in bounds.items()},
    )
    return analyze(data, config, profiles=profiles)


def verify(a, method=Method.DISABLED, columns=()):
    # Independent bytes capture all nested immutable fields, including coverage,
    # criteria, statistics and every original cell. No pickle is read or saved.
    before = pickle.dumps(a)
    path = SAMPLES / a.dataset.source.name
    original = path.read_bytes()
    header, *rows = csv.reader(io.StringIO(original.decode(), newline=""))
    cfg = RecommendationConfig(a, method, columns)
    result = generate_recommendations(a, cfg)
    assert result == generate_recommendations(a, cfg)
    assert result.analysis is a and pickle.dumps(a) == before
    assert a.dataset.source.raw == original == path.read_bytes()
    assert a.dataset_fingerprint == sha256(original).hexdigest()
    assert a.dataset.headers == tuple(header) and a.dataset.rows == tuple(map(tuple, rows))
    assert [n.issue for n in result.notes if n.issue] == list(a.issues())
    for n in result.notes:
        assert n.raw == rows[n.row_number - 1][header.index(n.column)]
        assert n.rationale and n.evidence and n.limitation
        assert (n.suggested_value is None) == bool(n.abstention_reason)
        if n.issue_type == Status.NEEDS_REVIEW:
            assert n.suggested_value is None and n.kind == Kind.REVIEW
    return result


@pytest.mark.parametrize("method", [Method.DISABLED, Method.MEDIAN, Method.LINEAR])
def test_reference_abstains_without_changing_any_scientific_result(method):
    a = sample("srs_reference_example", {"Signal": (0, 100)}, "Time")
    r = verify(a, method, () if method == Method.DISABLED else ("Signal",))
    assert [(n.row_number, n.raw) for n in r.notes] == [(2, "—"), (3, "Error"), (4, "420")]
    assert all(n.suggested_value is None for n in r.notes)
    assert r.summary == (RecommendationSummary(0, 0, 3, 0) if method == Method.DISABLED
                         else RecommendationSummary(0, 0, 1, 2))
    if method == Method.MEDIAN:
        assert all(n.evidence.eligible_count == 1 for n in r.notes[:2])
    if method == Method.LINEAR:
        assert "neighbors" in r.notes[0].abstention_reason
        assert "invalid" in r.notes[1].abstention_reason
    m = a.metrics
    assert (m.total_rows, m.valid_rows, m.affected_rows) == (4, 1, 3)
    assert (m.missing_cells, m.invalid_cells, m.suspicious_cells) == (1, 1, 1)
    assert [row.status.value for row in a.rows] == ["VALID", "MISSING", "INVALID", "NEEDS_REVIEW"]
    stats = a.columns[1].statistics
    assert (stats.all_finite.mean, stats.evaluated_unflagged.mean) == (222.05, 24.1)


@pytest.mark.parametrize("name,bounds,axis,expected", [
    ("physics_measurements", {"Extension_mm": None, "Force_N": None}, "Elapsed_s", (0, 0)),
    ("environmental_observations", {"AirTemp_C": None}, "ObservedAt", (3, 0)),
    ("data_integrity_cases", {"Offset_mV": (-2, 3.5), "Current_mA": (1, 5)}, None, (5, 1)),
])
def test_existing_samples_under_each_method(name, bounds, axis, expected):
    a = sample(name, bounds, axis)
    reviews, formatting = expected
    assert verify(a).summary == RecommendationSummary(formatting, 0, reviews, 0)
    median = verify(a, Method.MEDIAN, tuple(bounds))
    linear = verify(a, Method.LINEAR, tuple(bounds))
    if name.startswith("environmental"):
        assert [n.suggested_value for n in median.notes] == [13, 13, None]
        # At 09:00 the immediate observations are 12 at 08:00 and 13 at 10:00.
        assert [n.suggested_value for n in linear.notes] == [12.5, None, None]
    else:
        assert not median.summary.estimates and not linear.summary.estimates


def test_synthetic_odd_even_medians_and_verbatim_formatting():
    a = sample("recommendation_examples", EXAMPLES, "Step")
    default = verify(a)
    assert default.summary == RecommendationSummary(3, 0, 7, 0)
    assert [n.suggested_value for n in default.notes if n.kind == Kind.FORMAT] == [
        "1.234567890123456789", "24.1", "-12.5",
    ]
    assert a.dataset.rows[0][0] == "001" and a.metrics.affected_rows == 4
    notes = verify(a, Method.MEDIAN, ("Odd", "Even", "Precision")).notes
    assert [(n.row_number, n.column, n.suggested_value) for n in notes if n.kind == Kind.ESTIMATE] == [
        (7, "Odd", 3), (7, "Even", 6), (8, "Odd", 3), (8, "Even", 6),
    ]
    assert next(n for n in notes if n.raw == "1,234").kind == Kind.ABSTAIN


@pytest.mark.parametrize("axis,expected", [("Step", 22), ("ObservedAt", 21)])
def test_synthetic_gap_on_two_independent_axes(axis, expected):
    a = sample("recommendation_examples", EXAMPLES, axis)
    notes = verify(a, Method.LINEAR, ("Series", "Even")).notes
    estimate, = [n for n in notes if n.kind == Kind.ESTIMATE]
    assert (estimate.row_number, estimate.column, estimate.suggested_value) == (2, "Series", expected)
    assert [n.kind for n in notes if n.column == "Even"] == [Kind.ABSTAIN, Kind.ABSTAIN]
