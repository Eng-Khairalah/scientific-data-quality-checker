"""Deterministic type suggestions over all logical records."""

from dataclasses import dataclass, field
from datetime import datetime, time
from enum import StrEnum
import re
from typing import Iterable, Mapping

from .models import Dataset, InputError
from .validator import SAFE_INTEGER_DIGITS, NumberKind, ReadingOptions, number, plain_decimal


class ColumnType(StrEnum):
    NUMERIC = "Numeric"
    TIME = "Date/Time"
    TEXT = "Text/Category"
    ID = "Identifier"
    UNKNOWN = "Undetermined"


@dataclass(frozen=True, slots=True)
class ColumnProfile:
    name: str = field(repr=False)
    source_fingerprint: str
    delimiter: str
    suggested: ColumnType
    total: int
    missing: int
    finite: int
    reasons: tuple[str, ...]
    review: bool
    options: ReadingOptions = field(repr=False)

    @property
    def present(self) -> int:
        return self.total - self.missing

    @property
    def ratio(self) -> float | None:
        return self.finite / self.present if self.present else None


def parse_temporal(token: str) -> datetime | time | None:
    """Recognize ISO dates, timestamps and clock times without guessing a locale."""
    try:
        if re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}(?:$|[T ])", token):
            return datetime.fromisoformat(token)
        elif re.match(r"^[0-9]{2}:[0-9]{2}", token):
            return time.fromisoformat(token)
    except ValueError:
        return None
    return None


def _profile(data: Dataset, index: int, opts: ReadingOptions) -> ColumnProfile:
    name = data.headers[index]
    missing = finite = nonfinite = ambiguous = temporal = padded = codes = integers = 0
    min_width, max_width = None, 0
    dot = opts.decimal == "."
    markers = opts.markers
    for row in data.rows:
        raw = row[index]
        if dot and raw not in markers and plain_decimal(raw):
            finite += 1
            continue
        if opts.missing(raw):
            missing += 1
            continue
        token = raw.strip()
        # An unsigned ASCII integer cannot match the date or clock grammar.
        # Count provably finite tokens without converting them before analysis.
        integer = token.isascii() and token.isdigit()
        if integer:
            integers += 1
            padded += len(token) > 1 and token.startswith("0")
            width = len(token)
            if min_width is None or width < min_width:
                min_width = width
            if width > max_width:
                max_width = width
            if width <= SAFE_INTEGER_DIGITS:
                finite += 1
                continue
        if not integer and parse_temporal(token) is not None:
            temporal += 1
            continue
        kind, _ = number(token, opts.decimal)
        finite += kind == NumberKind.FINITE
        nonfinite += kind == NumberKind.NONFINITE
        ambiguous += kind == NumberKind.AMBIGUOUS
        if kind == NumberKind.TEXT and re.fullmatch(r"[A-Za-z]+[-_]?[0-9]+", token):
            codes += 1

    total = len(data.rows)
    present = total - missing
    id_hint = bool(re.search(
        r"(?:(?i:^id$|[_ -]id$|^identifier$)|[a-z](?:ID|Id)$)", name.strip()
    ))
    notes = []
    review = False
    if not present:
        suggested = ColumnType.UNKNOWN
        notes.append("No non-missing observations.")
        review = True
    elif temporal == present:
        suggested = ColumnType.TIME
        notes.append("Recognizable ISO dates or times. Confirm the axis and order.")
    elif (integers == present and (id_hint or (padded and min_width == max_width))) or (
        codes == present and (id_hint or present > 1)
    ):
        suggested = ColumnType.ID
        notes.append("Code pattern, fixed-width padding or ID label with integer values.")
        review = True
    elif 5 * finite >= 4 * present:
        suggested = ColumnType.NUMERIC
        notes.append("At least 80% of non-missing values convert to finite numbers.")
        review = finite != present
    elif finite:
        suggested = ColumnType.UNKNOWN
        notes.append("Some finite readings but below 80%. Review as a possible measurement.")
        review = True
    else:
        suggested = ColumnType.TEXT
        notes.append("No finite numeric conversions or consistent date/time pattern.")

    if temporal and temporal != present:
        notes.append("Mixed temporal and other representations.")
        review = True
    if nonfinite:
        notes.append(f"{nonfinite} non-finite conversions excluded from the numerator.")
        review = True
    if ambiguous:
        notes.append(f"{ambiguous} ambiguous numeric formats. Check decimal and grouping.")
        review = True
    if padded and suggested != ColumnType.ID:
        notes.append("Leading zeros present. Check for identifiers.")
        review = True
    return ColumnProfile(
        name, data.fingerprint, data.delimiter, suggested, total, missing, finite,
        tuple(notes), review, opts,
    )


def profile_dataset(
    data: Dataset,
    options: ReadingOptions = ReadingOptions(),
    column_markers: Mapping[str, frozenset[str]] | None = None,
) -> tuple[ColumnProfile, ...]:
    """Apply column-specific markers in place of the file defaults."""
    if options.column is not None:
        raise InputError("Supply column-specific markers as overrides, not file defaults.")
    overrides = column_markers or {}
    if set(overrides).difference(data.headers):
        raise InputError("Missing markers refer to an unknown column. Review settings.")
    return tuple(
        _profile(
            data, i,
            ReadingOptions(options.decimal, overrides[name], column=name) if name in overrides else options,
        )
        for i, name in enumerate(data.headers)
    )


def mixed_outside_measurements(
    profiles: tuple[ColumnProfile, ...], measurements: Iterable[str],
) -> tuple[ColumnProfile, ...]:
    """Expose mixed numeric candidates omitted from measurement validation."""
    selected = set(measurements)
    return tuple(
        p for p in profiles
        if p.name not in selected and 0 < p.finite < p.present
        and p.suggested in (ColumnType.UNKNOWN, ColumnType.NUMERIC)
    )
