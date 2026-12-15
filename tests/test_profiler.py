from pathlib import Path

from sdqc.loader import load_csv
from sdqc.profiler import ColumnType as T, profile_dataset
from sdqc.validator import ReadingOptions


def column(values, name="x", options=ReadingOptions()):
    raw = (name + "\n" + "\n".join(values)).encode()
    return profile_dataset(load_csv("x.csv", raw, ";"), options)[0]


def test_threshold_and_missing_denominator():
    p = column(["-1", "0", "3", "4", "bad", "NULL", "  "])
    assert (p.total, p.missing, p.present, p.finite) == (7, 2, 5, 4)
    assert p.ratio == 0.8 and p.suggested == T.NUMERIC and p.review
    mixed = column(["0", "1", "2", "bad", "other"])
    assert mixed.ratio == 0.6 and mixed.review and mixed.suggested == T.UNKNOWN


def test_empty_text_and_identifiers():
    p = column(["NaN", "NULL", "—"])
    assert p.suggested == T.UNKNOWN and p.ratio is None
    assert column(["apple", "NA"]).suggested == T.TEXT
    assert column(["1", "2", "3"]).suggested == T.NUMERIC
    assert column(["001", "002", "010"]).suggested == T.ID
    assert column(["1", "2"], "sample_id").suggested == T.ID
    assert column(["A01", "B02"]).suggested == T.ID
    assert column(["2024-02-29", "2024-03-01"]).suggested == T.TIME
    assert column(["08:00", "09:30"]).suggested == T.TIME
    assert column(["2025-02-29"]).suggested != T.TIME


def test_non_finite_and_decimal_ambiguity():
    p = column(["Inf", "-Infinity", "NA", "0", "1,5"])
    assert p.present == 5 and p.finite == 1 and p.review
    assert "non-finite" in str(p.reasons) and "ambiguous" in str(p.reasons)
    assert column(["1,5", "2,5"], options=ReadingOptions(",")).ratio == 1


def test_column_specific_markers_and_originals():
    data = load_csv("a.csv", b"X,Y\nNA,NA\n1,2\n")
    x, y = profile_dataset(data, column_markers={"X": frozenset({"NA"})})
    assert x.ratio == 1 and y.ratio == 0.5
    assert data.rows[0] == ("NA", "NA")


def test_two_unrelated_schemas_and_determinism():
    samples = Path(__file__).resolve().parents[1] / "data" / "samples"
    physics = load_csv("a.csv", (samples / "physics_measurements.csv").read_bytes())
    env = load_csv("b.csv", (samples / "environmental_observations.csv").read_bytes())
    assert [p.suggested for p in profile_dataset(physics)] == [T.NUMERIC] * 3
    profiles = profile_dataset(env)
    assert profiles == profile_dataset(env)
    assert [p.suggested for p in profiles] == [T.ID, T.TIME, T.TEXT, T.NUMERIC]
    assert profiles[-1].ratio == 8 / 9
