"""Shared numeric interpretation and mutually exclusive cell checks."""

from dataclasses import dataclass
from enum import StrEnum
import math
import re

from .models import Dataset, InputError, QualityIssue, Status

_NONFINITE = re.compile(r"[+-]?(?:inf(?:inity)?|nan)", re.IGNORECASE)
DEFAULT_MARKERS = frozenset({"NaN", "NULL", "—"})
_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
_ZERO = re.compile(r"[+-]?(?:0+(?:[.,]0*)?|[.,]0+)(?:[eE][+-]?[0-9]+)?")


@dataclass(frozen=True, slots=True)
class ReadingOptions:
    """A file decimal convention and exact markers, optionally per column."""

    decimal: str = "."
    markers: frozenset[str] = DEFAULT_MARKERS
    column: str | None = None

    def __post_init__(self) -> None:
        if self.decimal not in (".", ","):
            raise InputError("Choose a decimal point or decimal comma.")
        if isinstance(self.markers, str):
            raise InputError("Supply separate missing markers.")
        tokens = frozenset(m.strip() for m in self.markers if m.strip())
        if any(_ZERO.fullmatch(m) for m in tokens):
            raise InputError("Zero is a reading. Remove zero from the missing markers.")
        if self.column is not None:
            if not isinstance(self.column, str) or not self.column.strip():
                raise InputError("Select a column for the missing markers.")
        elif any(m.startswith("-") and number(m, self.decimal)[0] == NumberKind.FINITE
                 for m in tokens):
            raise InputError("Set negative missing markers on specific columns only.")
        object.__setattr__(self, "markers", tokens)

    def missing(self, raw: str) -> bool:
        token = raw.strip()
        return not token or token in self.markers


class NumberKind(StrEnum):
    FINITE = "finite"
    NONFINITE = "non-finite"
    AMBIGUOUS = "ambiguous"
    TEXT = "text"


# Every unsigned ASCII integer below 10**308 fits the finite binary64 range.
SAFE_INTEGER_DIGITS = 308

# Nonzero magnitudes in this subset are between 1e-18 and 1e18 (before
# rounding). These tokens cannot be integers, ISO times, codes or blanks.
plain_decimal = re.compile(r"[+-]?[0-9]{1,18}\.[0-9]{1,18}").fullmatch


def number(raw: str, decimal: str = ".") -> tuple[NumberKind, float | None]:
    """Interpret a non-missing token without guessing grouping or units."""
    if decimal not in (".", ","):
        raise InputError("Choose a decimal point or decimal comma.")
    token = raw.strip()
    if len(token) <= SAFE_INTEGER_DIGITS and token.isascii() and token.isdigit():
        return NumberKind.FINITE, float(token)
    if decimal == ",":
        if "." in token and any(c.isdigit() for c in token):
            return NumberKind.AMBIGUOUS, None
        token = token.replace(",", ".")
    if not _DECIMAL.fullmatch(token):
        if _NONFINITE.fullmatch(token):
            return NumberKind.NONFINITE, None
        if re.search(r"\d", token) and re.search(r"[,._'\s]", token):
            return NumberKind.AMBIGUOUS, None
        return NumberKind.TEXT, None
    value = float(token)
    if not math.isfinite(value):
        return NumberKind.NONFINITE, None
    if value == 0 and not _ZERO.fullmatch(token):
        return NumberKind.AMBIGUOUS, None  # finite float underflow
    return NumberKind.FINITE, value


_INVALID_REASONS = {
    NumberKind.NONFINITE: "Non-finite number or numeric overflow.",
    NumberKind.AMBIGUOUS: "Ambiguous notation or numeric underflow. Check the decimal format.",
    NumberKind.TEXT: "Expected a numeric measurement. Check the text or notation.",
}


def validate_column(
    data: Dataset, index: int, options: ReadingOptions, *, measurement: bool,
) -> tuple[tuple[float | None, ...], tuple[QualityIssue, ...]]:
    """Check every role for missingness. Convert selected measurements once."""
    name = data.headers[index]
    if options.column is not None and options.column != name:
        raise InputError("Use the missing markers assigned to this column.")
    issues = []
    values = []
    fast = measurement and options.decimal == "."
    markers = options.markers
    for record, row in enumerate(data.rows, 1):
        raw = row[index]
        if fast and raw not in markers and plain_decimal(raw):
            values.append(float(raw))
            continue
        if options.missing(raw):
            reason = "Matches a configured missing marker." if raw.strip() else "Blank cell."
            issues.append(QualityIssue(record, name, raw, Status.MISSING,
                                       "Missing value", reason))
            if measurement:
                values.append(None)
        elif measurement:
            kind, value = number(raw, options.decimal)
            values.append(value)
            if kind != NumberKind.FINITE:
                issues.append(QualityIssue(record, name, raw, Status.INVALID,
                                           "Finite number", _INVALID_REASONS[kind]))
    return tuple(values), tuple(issues)
