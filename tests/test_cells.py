import pytest

from sdqc.loader import load_csv
from sdqc.models import InputError, Status
from sdqc.validator import ReadingOptions, validate_column


def check(raw, options=ReadingOptions(), measurement=True):
    data = load_csv("cells.csv", f'v;other\n"{raw}";a'.encode())
    values, issues = validate_column(data, 0, options, measurement=measurement)
    assert data.rows[0][0] == raw
    for issue in issues:
        assert (issue.row_number, issue.column, issue.raw) == (1, "v", raw)
        assert issue.reason and issue.rule
    return values, [i.category for i in issues]


@pytest.mark.parametrize("raw", ["", " \t ", " NaN ", " NULL", "—"])
def test_missing_before_conversion_across_roles(raw):
    assert check(raw) == ((None,), [Status.MISSING])
    assert check(raw, measurement=False) == ((), [Status.MISSING])


@pytest.mark.parametrize("raw", [
    "NA", "1e", "0x10", "nan", "Inf", "-Inf", "Infinity", "1e999",
    "3.4.5", "1,5", "1e-999", "=2+3", "Error",
])
def test_invalid_only_in_measurements(raw):
    assert check(raw) == ((None,), [Status.INVALID])
    assert check(raw, measurement=False) == ((), [])


@pytest.mark.parametrize("raw,decimal,value", [
    ("0", ".", 0), (" -00.00e50 ", ".", 0), ("+,0", ",", 0),
    (" -2,5E+02 ", ",", -250), ("-4e-310", ".", -4e-310), ("1e308", ".", 1e308),
])
def test_readings_are_preserved(raw, decimal, value):
    assert check(raw, ReadingOptions(decimal)) == ((value,), [])


def test_custom_exact_tokens_and_nonfinite_nan():
    opts = ReadingOptions(",", {" NA "})
    assert check(" NA ", opts) == ((None,), [Status.MISSING])
    assert check("na", opts) == ((None,), [Status.INVALID])
    assert check("NaN", opts) == ((None,), [Status.INVALID])
    assert check("1.5", opts) == ((None,), [Status.INVALID])


@pytest.mark.parametrize("token", ["-1", "-1.5e-2", "-.2", "-0e2"])
def test_conflicting_negative_or_zero_marker_is_rejected(token):
    with pytest.raises(InputError):
        ReadingOptions(markers={token})
    with pytest.raises(InputError):
        ReadingOptions(",", {token.replace(".", ",")})
