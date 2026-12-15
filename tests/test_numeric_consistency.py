"""Check profile and analysis agreement across the integer shortcut boundary."""

import pytest

from sdqc.analyzer import analyze
from sdqc.config import build_config
from sdqc.loader import load_csv
from sdqc.profiler import ColumnType, profile_dataset
from sdqc.validator import ReadingOptions


@pytest.mark.parametrize("decimal", [".", ","])
def test_finite_range_padding_and_unsupported_digits(decimal):
    tokens = ["0", "000", "9" * 308, "1" + "0" * 308, "9" * 309, "0" * 400 + "3",
              "４", "½", "1e309", "+Inf", "-NaN", "001", "2026-01-01", "7", "2"]
    raw = ("v\n" + "\n".join(tokens)).encode()
    data = load_csv("a.csv", raw)
    profiles = profile_dataset(data, ReadingOptions(decimal, {"7"}))
    assert profiles[0].finite == 7 and profiles[0].missing == 1
    config = build_config(data, profiles, types={"v": ColumnType.NUMERIC}, measurements=["v"])
    result = analyze(data, config)
    assert result.columns[0].series.values == (
        0, 0, 1e308, 1e308, None, 3, None, None, None, None, None, 1, None, None, 2,
    )
    assert result.metrics.invalid_cells == 7
    assert result.metrics.coverage.finite == 7
    assert [row[0] for row in data.rows] == tokens


def test_long_padded_codes_are_still_identifiers():
    raw = b"id\n" + b"0" * 307 + b"1\n" + b"0" * 307 + b"2"
    profile, = profile_dataset(load_csv("codes.csv", raw))
    assert profile.suggested == ColumnType.ID and profile.finite == 2
