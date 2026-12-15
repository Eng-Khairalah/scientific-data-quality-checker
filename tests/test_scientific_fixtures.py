"""Independent hand calculations from the SRS and the original M1 sample guide."""

import csv
from hashlib import sha256
import io
from pathlib import Path

import pytest

from sdqc.analyzer import analyze
from sdqc.config import Mode, Rule, build_config
from sdqc.loader import load_csv
from sdqc.models import ENGINE_VERSION, Coverage, Evaluation, NumericSummary, Status
from sdqc.profiler import ColumnType, profile_dataset

SAMPLES = Path(__file__).resolve().parents[1] / "data" / "samples"
V, M, I, R = Status.VALID, Status.MISSING, Status.INVALID, Status.NEEDS_REVIEW


def verified_sample(filename, axis, rules, statuses, counts, coverage):
    path = SAMPLES / filename
    raw = path.read_bytes()
    header, *records = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    data = load_csv(filename, raw)
    profiles = profile_dataset(data)
    config = build_config(data, profiles, axis=axis, measurements=rules, rules=rules,
                          types={name: ColumnType.NUMERIC for name in rules})
    identity = config.fingerprint
    result = analyze(data, config, profiles=profiles)
    assert result == analyze(data, config, profiles=profiles)
    assert result.dataset is data and result.config is config and result.profiles is profiles
    assert result.dataset_fingerprint == sha256(raw).hexdigest() == sha256(path.read_bytes()).hexdigest()
    assert result.config_fingerprint == identity and result.engine_version == ENGINE_VERSION
    assert data.source.raw == raw and data.headers == tuple(header)
    assert data.rows == tuple(tuple(row) for row in records)
    assert [r.row_number for r in result.rows] == list(range(1, len(records) + 1))
    assert [r.status for r in result.rows] == statuses
    m = result.metrics
    assert (m.total_rows, m.total_columns) == (len(records), len(header))
    assert (m.valid_rows, m.affected_rows, m.missing_cells, m.invalid_cells,
            m.suspicious_cells) == counts
    assert m.coverage == coverage
    assert all(i.raw == records[i.row_number - 1][header.index(i.column)] for i in result.issues())
    return result


def groups(column, expected_a, expected_b):
    stats = column.statistics
    for group, expected in [(stats.all_finite, expected_a), (stats.evaluated_unflagged, expected_b)]:
        assert group.count == expected[0]
        assert (group.mean, group.minimum, group.maximum) == pytest.approx(
            expected[1:], rel=1e-9, abs=1e-9,
        )


def fences(column, expected):
    c = column.series.criterion
    assert c.method == Mode.AUTO and c.available and c.coverage.finite == 8
    assert (c.q1, c.q3, c.iqr, c.lower, c.upper) == expected


def test_srs_section_7_2():
    result = verified_sample(
        "srs_reference_example.csv", "Time", {"Signal": Rule(Mode.MANUAL, 0, 100)},
        [V, M, I, R], (1, 3, 1, 1, 1), Coverage(2, 2, 1),
    )
    signal = result.columns[1]
    assert [(i.row_number, i.raw, i.category) for i in result.issues()] == [
        (2, "—", M), (3, "Error", I), (4, "420", R),
    ]
    groups(signal, (2, 222.05, 24.1, 420), (1, 24.1, 24.1, 24.1))
    assert signal.series.states == (Evaluation.UNFLAGGED, None, None, Evaluation.FLAGGED)


def test_same_signal_without_manual_bounds():
    result = verified_sample(
        "srs_reference_example.csv", "Time", {"Signal": Rule()},
        [V, M, I, V], (2, 2, 1, 1, 0), Coverage(2, 0, 0),
    )
    signal = result.columns[1]
    assert signal.series.criterion.unavailable == Evaluation.INSUFFICIENT
    assert signal.statistics.all_finite == NumericSummary(2, 222.05, 24.1, 420)
    assert signal.statistics.evaluated_unflagged == NumericSummary(0, None, None, None)


def test_physics():
    result = verified_sample(
        "physics_measurements.csv", "Elapsed_s", {"Extension_mm": Rule(), "Force_N": Rule()},
        [V] * 8, (8, 0, 0, 0, 0), Coverage(16, 16, 0),
    )
    _, extension, force = result.columns
    fences(extension, (3.5, 10.5, 7, -7, 21))
    fences(force, (0.875, 2.625, 1.75, -1.75, 5.25))
    groups(extension, (8, 7, 0, 14), (8, 7, 0, 14))
    groups(force, (8, 1.75, 0, 3.5), (8, 1.75, 0, 3.5))


def test_environment():
    result = verified_sample(
        "environmental_observations.csv", "ObservedAt", {"AirTemp_C": Rule()},
        [V, V, V, M, V, I, V, V, V, R], (7, 3, 1, 1, 1), Coverage(8, 8, 1),
    )
    temp = result.columns[3]
    fences(temp, (11.75, 15.25, 3.5, 6.5, 20.5))
    groups(temp, (8, 15.375, 10, 32), (7, 13, 10, 16))
    assert [i.raw for i in result.issues()] == ["", "Error", "32"]


def test_integrity():
    result = verified_sample(
        "data_integrity_cases.csv", None,
        {"Offset_mV": Rule(Mode.MANUAL, -2, 3.5), "Current_mA": Rule(Mode.MANUAL, 1, 5)},
        [V, V, V, I, I, M], (3, 3, 2, 2, 1), Coverage(8, 8, 1),
    )
    groups(result.columns[2], (3, 0.5, -2, 3.5), (3, 0.5, -2, 3.5))
    groups(result.columns[3], (5, 3.8, 1, 9), (4, 2.5, 1, 4))
    assert [i.raw for i in result.issues()] == ["Inf", "-Inf", "   ", "—", "9"]
    assert result.columns[3].series.eligible(4)
