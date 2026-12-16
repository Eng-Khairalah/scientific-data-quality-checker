"""Differential checks against the full numeric and temporal grammars."""

from math import copysign

import pytest

from sdqc import profiler, validator
from sdqc.analyzer import analyze
from sdqc.config import build_config
from sdqc.loader import load_csv
from sdqc.recommendations import generate_recommendations
from sdqc.reporting import generate_annotated_csv


@pytest.mark.parametrize("decimal", [".", ","])
def test_decimal_subset_matches_general_path(monkeypatch, decimal):
    tokens = ["0.000000000000000001", "+999999999999999999.999999999999999999",
              "-0.0", "0001.70", "5.50", "-1.50", " -1.50 ", "1,9", "0.0e-7",
              "1.", ".5", "1e999", "9e-999", "009", "2026-01-01", "12:20", "A12",
              "９.５", "Inf", "0." + "0" * 399 + "1", "", " 6.6 "]
    raw = ("x;label\n" + "".join(f"{t};{t}\n" for t in tokens)).encode()
    data = load_csv("mix.csv", raw, delimiter=";")

    def run():
        profiles = profiler.profile_dataset(
            data, validator.ReadingOptions(decimal, {"5.50"}), {"x": {"-1.50"}},
        )
        config = build_config(data, profiles, types={"x": profiler.ColumnType.NUMERIC},
                              measurements=["x"])
        result = analyze(data, config, profiles=profiles)
        return profiles, result, generate_recommendations(result).notes, generate_annotated_csv(result).content

    fast = run()
    for module in (validator, profiler):
        monkeypatch.setattr(module, "plain_decimal", lambda raw: None)
    assert fast == run()
    assert [row[0] for row in data.rows] == tokens
    assert fast[0][0].missing == 3 and fast[0][1].missing == 2
    if decimal == ".":
        assert copysign(1, fast[1].columns[0].series.values[2]) == -1
