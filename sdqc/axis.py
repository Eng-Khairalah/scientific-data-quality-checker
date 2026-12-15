"""Validate an entire approved interpolation axis once in original record order."""

from dataclasses import dataclass, field
from datetime import datetime
import re

from .models import AnalysisResult, Evaluation
from .profiler import ColumnType, parse_temporal
from .validator import number

_DATE = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
_CLOCK = r"[0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:[.,][0-9]{1,6})?)?"
_ZONE = r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
_TIMESTAMP = re.compile(rf"(?:{_DATE}[T ])?{_CLOCK}{_ZONE}?")


@dataclass(frozen=True, slots=True)
class Axis:
    index: int | None = None
    positions: tuple[float | int, ...] = field(default=(), repr=False)
    basis: str = ""
    reason: str = ""


def _instant(token: str) -> tuple[int, str] | None:
    # fromisoformat may silently truncate fractional seconds. Reject unsupported
    # precision and unknown offsets before applying the shared calendar parser.
    date_only = re.fullmatch(_DATE, token)
    if not date_only and (not _TIMESTAMP.fullmatch(token) or token.endswith("-00:00")):
        return None
    parsed = parse_temporal(token)
    if parsed is None:
        return None
    if date_only:
        return parsed.toordinal(), "calendar days"
    timestamp = isinstance(parsed, datetime)
    days = parsed.toordinal() if timestamp else 0
    seconds = ((days * 24 + parsed.hour) * 60 + parsed.minute) * 60 + parsed.second
    offset = parsed.utcoffset()
    if offset is not None:
        seconds -= offset.days * 86400 + offset.seconds
    basis = "timestamp" if timestamp else "clock time"
    zone = "explicit offsets" if offset is not None else "wall time without timezone"
    return seconds * 1_000_000 + parsed.microsecond, f"{basis}, {zone}"


def prepare_axis(analysis: AnalysisResult) -> Axis:
    name = analysis.config.axis
    if name is None:
        return Axis(reason="Approve a numeric or date/time axis before interpolating.")
    index = analysis.dataset.headers.index(name)
    setting = analysis.config.columns[index]
    series = analysis.columns[index].series
    positions = []
    basis = None
    for i, row in enumerate(analysis.dataset.rows):
        raw = row[index]
        if setting.options.missing(raw):
            return Axis(reason="The approved axis contains a missing position.")
        if setting.kind == ColumnType.NUMERIC:
            if series is not None:
                if series.states[i] is Evaluation.FLAGGED:
                    return Axis(reason="The selected axis contains a suspicious reading.")
                position = series.values[i]
            else:
                _, position = number(raw, setting.options.decimal)
            if position is None:
                return Axis(reason="The approved axis contains an invalid numeric position.")
            current = "numeric"
        elif setting.kind == ColumnType.TIME:
            instant = _instant(raw.strip())
            if instant is None:
                return Axis(reason="Use unambiguous ISO dates or times with at most six fractional digits.")
            position, current = instant
        else:
            return Axis(reason="Choose a numeric or date/time axis.")
        if basis is not None and current != basis:
            return Axis(reason="Axis date/time forms or timezone information are inconsistent.")
        if positions and position <= positions[-1]:
            return Axis(reason="Axis positions must be strictly increasing in original record order.")
        positions.append(position)
        basis = current
    return Axis(index, tuple(positions), basis)
