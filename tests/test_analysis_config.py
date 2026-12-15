from dataclasses import replace

import pytest

from sdqc.config import Rule, build_config
from sdqc.loader import load_csv
from sdqc.models import InputError
from sdqc.profiler import ColumnType, profile_dataset
from sdqc.validator import ReadingOptions

DATA = load_csv("a.csv", b"x,label\n1,A\n2,B")
PROFILES = profile_dataset(DATA)
CONFIG = build_config(DATA, PROFILES, measurements=["x"])
X, LABEL = CONFIG.columns


@pytest.mark.parametrize("change", [
    dict(encoding="utf-8-sig"), dict(delimiter=";"), dict(source_fingerprint="wrong"),
    dict(columns=(LABEL, X)), dict(columns=(X,)), dict(columns=[X, LABEL]),
    dict(columns=(replace(X, kind=ColumnType.ID), LABEL)),
    dict(columns=(X, replace(LABEL, rule=Rule()))),
    dict(columns=(replace(X, rule="auto"), LABEL)),
    dict(columns=(replace(X, options=None), LABEL)),
    dict(columns=(X, replace(LABEL, options=ReadingOptions(",")))),
    dict(required=("absent",)), dict(required=("x", "x")), dict(axis="label"),
])
def test_inconsistent_direct_config(change):
    with pytest.raises(InputError):
        replace(CONFIG, **change).validate_for(DATA)


def test_dataset_and_profile_identity():
    CONFIG.validate_for(DATA, PROFILES)
    with pytest.raises(InputError):
        CONFIG.validate_for(load_csv("a.csv", b"x,label\n2,A\n1,B"))
    with pytest.raises(InputError):
        CONFIG.validate_for(replace(DATA, rows=(("1",),)))
    with pytest.raises(InputError):
        CONFIG.validate_for(DATA, profile_dataset(DATA, ReadingOptions(",")))
    with pytest.raises(InputError):
        CONFIG.validate_for(DATA, PROFILES[::-1])


def test_header_only_has_no_analysis():
    empty = load_csv("empty.csv", b"x,label")
    with pytest.raises(InputError, match="observations"):
        build_config(empty, profile_dataset(empty)).validate_for(empty)
