import pytest

from sdqc.config import Mode, Rule, build_config
from sdqc.loader import load_csv
from sdqc.models import InputError
from sdqc.profiler import ColumnType as T, profile_dataset

DATA = load_csv("test.csv", b"id,when,value,tag\n001,2026-01-01,3,A\n002,2026-01-02,bad,B")
PROFILES = profile_dataset(DATA)


def config(**settings):
    return build_config(DATA, PROFILES, **settings)


def test_override_axis_and_default_rules():
    assert config().measurements == ()
    assert config().axis is None
    result = config(types={"value": T.NUMERIC}, measurements=["value"], axis="when")
    assert result.measurements == ("value",)
    assert result.columns[2].rule == Rule(Mode.AUTO)
    assert result.source_fingerprint == DATA.fingerprint
    assert result.axis == "when"
    assert config(types={"id": T.NUMERIC}, axis="id").axis == "id"


def test_equal_manual_bounds_and_disabled():
    rule = Rule.manual("-1,5", "-1,5", ",", "Researcher note")
    assert rule.lower == rule.upper == -1.5
    selections = dict(types={"value": T.NUMERIC}, measurements=["value"])
    result = config(**selections, rules={"value": rule})
    assert result.columns[2].rule.note == "Researcher note"
    off = config(**selections, rules={"value": Rule(Mode.OFF)})
    assert off.columns[2].rule.mode == Mode.OFF
    assert result.fingerprint != off.fingerprint


@pytest.mark.parametrize("settings,message", [
    ({"required": ["missing"]}, "missing"),
    ({"measurements": ["when"]}, "numeric"),
    ({"measurements": ["id"]}, "numeric"),
    ({"axis": "tag"}, "axis"),
    ({"axis": "nowhere"}, "axis"),
    ({"types": {"unknown": T.NUMERIC}}, "unknown"),
    ({"rules": {"value": Rule()}}, "only"),
    ({"measurements": ["value"], "types": {"value": T.TEXT}}, "numeric"),
])
def test_reject_invalid_choices(settings, message):
    with pytest.raises(InputError, match=message):
        config(**settings)


@pytest.mark.parametrize("low,high", [
    ("2", "1"), ("NaN", "3"), ("0", "inf"), ("-Inf", "0"), ("", "0"),
    ("0", ""), ("0", "2,1"), ("a", "9"),
])
def test_invalid_manual_bounds(low, high):
    with pytest.raises(InputError):
        Rule.manual(low, high, ".")


def test_direct_bounds_and_conflicting_settings():
    with pytest.raises(InputError):
        Rule(Mode.MANUAL, 1, float("nan"))
    for mode in (Mode.AUTO, Mode.OFF):
        with pytest.raises(InputError):
            Rule(mode, 0, 1)


def test_config_identity_ignores_required_order_and_binds_data():
    a = config(required=["id", "tag"])
    b = config(required=["tag", "id"])
    assert a == b and a.fingerprint == b.fingerprint
    assert config().fingerprint != a.fingerprint
    other = load_csv("x.csv", DATA.source.raw.replace(b"bad", b"ok"))
    assert build_config(other, profile_dataset(other)).fingerprint != config().fingerprint
    with pytest.raises(InputError, match="profiles"):
        build_config(other, PROFILES)
