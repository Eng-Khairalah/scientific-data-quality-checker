"""Synthetic completed analyses for recommendation tests."""

import pytest

from sdqc.analyzer import analyze
from sdqc.config import Mode, Rule, build_config
from sdqc.loader import load_csv
from sdqc.profiler import ColumnType, profile_dataset
from sdqc.validator import ReadingOptions


@pytest.fixture
def observed():
    def make(text, *, rule=Rule(Mode.MANUAL, -100, 100), axis=None,
             decimal=".", markers=None, measurements=("y",), types=None):
        data = load_csv("synthetic.csv", text.encode(), ";")
        profiles = profile_dataset(data, ReadingOptions(decimal), markers)
        config = build_config(
            data, profiles, measurements=measurements, axis=axis,
            types={**dict.fromkeys(measurements, ColumnType.NUMERIC), **(types or {})},
            rules=dict.fromkeys(measurements, rule),
        )
        return analyze(data, config, profiles=profiles)
    return make
