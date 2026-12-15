import pytest

from sdqc.models import InputError
from sdqc.validator import NumberKind, ReadingOptions, number


def test_exact_marker_policy():
    defaults = ReadingOptions()
    assert all(defaults.missing(v) for v in ["", "  ", "\t", " NaN ", "NULL", "—"])
    assert all(not defaults.missing(v) for v in ["NA", "nan", "Null", "0", "-0.0"])
    custom = ReadingOptions(markers={" NA ", "?"})
    assert custom.missing(" NA ") and custom.missing(" ? ")
    assert not custom.missing("na") and not custom.missing("NULL")


@pytest.mark.parametrize("zero", ["0", " 0.0", "-0", "+00", ".0", "0,00", "0e4"])
def test_cannot_mark_zero(zero):
    with pytest.raises(InputError, match="Zero"):
        ReadingOptions(markers={zero})


@pytest.mark.parametrize("token,decimal,value", [
    (" 0 ", ".", 0), ("-3.25", ".", -3.25), (" 1,25 ", ",", 1.25),
    ("001", ".", 1), ("+.5e2", ".", 50), ("-1,2E-1", ",", -0.12),
])
def test_finite_readings(token, decimal, value):
    assert number(token, decimal) == (NumberKind.FINITE, value)


@pytest.mark.parametrize("token", ["+Inf", "-infinity", "NaN", "1e9999"])
def test_nonfinite(token):
    assert number(token) == (NumberKind.NONFINITE, None)


@pytest.mark.parametrize("token", ["1,234", "1,2.3", "1 000", "1_000", "1.2.3", "1e-999"])
def test_no_ambiguous_conversion(token):
    assert number(token) == (NumberKind.AMBIGUOUS, None)


def test_invalid_decimal_and_literal_text():
    assert number("NA") == (NumberKind.TEXT, None)
    assert number("1.2", ",") == (NumberKind.AMBIGUOUS, None)
    with pytest.raises(InputError):
        ReadingOptions(decimal=":")
