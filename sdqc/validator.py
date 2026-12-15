"""Shared text interpretation for profiling and settings. No quality judgments."""

from dataclasses import dataclass
from enum import StrEnum
import math
import re

from .models import InputError

DEFAULT_MARKERS = frozenset({"NaN", "NULL", "—"})
_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
_ZERO = re.compile(r"[+-]?(?:0+(?:[.,]0*)?|[.,]0+)(?:[eE][+-]?[0-9]+)?")


@dataclass(frozen=True, slots=True)
class ReadingOptions:
    """A file decimal convention and exact markers, optionally per column."""

    decimal: str = "."
    markers: frozenset[str] = DEFAULT_MARKERS

    def __post_init__(self) -> None:
        if self.decimal not in (".", ","):
            raise InputError("Choose a decimal point or decimal comma.")
        if isinstance(self.markers, str):
            raise InputError("Supply separate missing markers.")
        tokens = frozenset(m.strip() for m in self.markers if m.strip())
        if any(_ZERO.fullmatch(m) for m in tokens):
            raise InputError("Zero is a reading. Remove zero from the missing markers.")
        object.__setattr__(self, "markers", tokens)

    def missing(self, raw: str) -> bool:
        token = raw.strip()
        return not token or token in self.markers


class NumberKind(StrEnum):
    FINITE = "finite"
    NONFINITE = "non-finite"
    AMBIGUOUS = "ambiguous"
    TEXT = "text"


def number(raw: str, decimal: str = ".") -> tuple[NumberKind, float | None]:
    """Interpret a non-missing token without guessing grouping or units."""
    if decimal not in (".", ","):
        raise InputError("Choose a decimal point or decimal comma.")
    token = raw.strip()
    if re.fullmatch(r"[+-]?(?:inf(?:inity)?|nan)", token, re.IGNORECASE):
        return NumberKind.NONFINITE, None
    if decimal == ",":
        if "." in token and any(c.isdigit() for c in token):
            return NumberKind.AMBIGUOUS, None
        token = token.replace(",", ".")
    if not _DECIMAL.fullmatch(token):
        if re.search(r"\d", token) and re.search(r"[,._'\s]", token):
            return NumberKind.AMBIGUOUS, None
        return NumberKind.TEXT, None
    value = float(token)
    if not math.isfinite(value):
        return NumberKind.NONFINITE, None
    if value == 0 and not _ZERO.fullmatch(token):
        return NumberKind.AMBIGUOUS, None  # finite float underflow
    return NumberKind.FINITE, value
