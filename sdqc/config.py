"""Immutable, dataset-bound researcher choices. No outlier calculations."""

from dataclasses import dataclass, replace
from enum import StrEnum
from hashlib import sha256
import json
import sys
from typing import Iterable, Mapping

from .models import DELIMITERS, MAX_COLUMNS, MAX_RECORDS, Dataset, InputError
from .profiler import ColumnProfile, ColumnType
from .validator import NumberKind, ReadingOptions, number


class Mode(StrEnum):
    AUTO = "Automatic IQR"
    MANUAL = "Manual bounds"
    OFF = "Disabled"


@dataclass(frozen=True, slots=True)
class Rule:
    mode: Mode = Mode.AUTO
    lower: float | None = None
    upper: float | None = None
    note: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.note, str):
            raise InputError("Enter a text note for manual bounds.")
        if not isinstance(self.mode, Mode):
            raise InputError("Select a supported outlier method.")
        if self.mode != Mode.MANUAL:
            if self.lower is not None or self.upper is not None or self.note:
                raise InputError("Only manual checking accepts bounds or a source note.")
            return
        for endpoint in (self.lower, self.upper):
            if type(endpoint) not in (float, int) or not abs(endpoint) <= sys.float_info.max:
                raise InputError("Enter two finite numeric bounds.")
        if self.lower > self.upper:
            raise InputError("Lower bound must be less than or equal to upper bound.")

    @classmethod
    def manual(cls, lower: str, upper: str, decimal: str, note: str = "") -> "Rule":
        """Interpret user-entered bounds using the selected file convention."""
        values = []
        for text in (lower, upper):
            kind, value = number(text, decimal)
            if kind != NumberKind.FINITE:
                raise InputError("Enter two finite bounds using the selected decimal separator.")
            values.append(value)
        return cls(Mode.MANUAL, *values, note=note)


@dataclass(frozen=True, slots=True)
class ColumnSetting:
    name: str
    kind: ColumnType
    options: ReadingOptions
    rule: Rule | None  # None means this column is not a measurement.


def _consistent_table(data: Dataset) -> bool:
    headers = data.headers
    return (all(isinstance(h, str) and h.strip() for h in headers)
            and len(set(headers)) == len(headers)
            and all(isinstance(r, tuple) and len(r) == len(headers) for r in data.rows))


@dataclass(frozen=True, slots=True)
class AnalysisConfig:
    source_fingerprint: str
    encoding: str
    delimiter: str
    columns: tuple[ColumnSetting, ...]
    required: tuple[str, ...]
    axis: str | None

    def validate_for(self, data: Dataset, profiles: tuple[ColumnProfile, ...] = ()) -> None:
        """Guard the analysis boundary, including callers bypassing build_config."""
        self._check_dataset(data)
        self._check_binding(data)
        self._check_roles(data)
        for column in self.columns:
            self._check_column(column)
        self._check_profiles(data, profiles)

    @staticmethod
    def _check_dataset(data: Dataset) -> None:
        if not data.rows:
            raise InputError("No observations. Choose a CSV with data records.")
        error = "Invalid dataset structure or identity. Reload the CSV."
        if (not isinstance(data.rows, tuple) or not isinstance(data.headers, tuple)
                or not 1 <= len(data.headers) <= MAX_COLUMNS or len(data.rows) > MAX_RECORDS
                or data.delimiter not in DELIMITERS or data.encoding not in ("utf-8", "utf-8-sig")):
            raise InputError(error)
        if not _consistent_table(data) or sha256(data.source.raw).hexdigest() != data.fingerprint:
            raise InputError(error)

    def _check_binding(self, data: Dataset) -> None:
        if (self.source_fingerprint != data.fingerprint or self.encoding != data.encoding
                or self.delimiter != data.delimiter or not isinstance(self.columns, tuple)
                or not all(isinstance(c, ColumnSetting) for c in self.columns)
                or tuple(c.name for c in self.columns) != data.headers):
            raise InputError("Settings do not match this dataset. Review the current file.")

    def _check_roles(self, data: Dataset) -> None:
        if (not isinstance(self.required, tuple)
                or any(name not in data.headers for name in self.required)
                or self.required != tuple(sorted(set(self.required)))):
            raise InputError("Review the required columns for this dataset.")
        if self.axis is not None and not any(
            c.name == self.axis and c.kind in (ColumnType.NUMERIC, ColumnType.TIME)
            for c in self.columns
        ):
            raise InputError("Select a numeric or date/time axis from this dataset.")

    def _check_column(self, c: ColumnSetting) -> None:
        if not isinstance(c.kind, ColumnType) or not isinstance(c.options, ReadingOptions):
            raise InputError("Review column types and interpretation settings.")
        if c.options.column is not None and c.options.column != c.name:
            raise InputError("Check the column assignment of the missing markers.")
        if (not isinstance(c.options.markers, frozenset)
                or not all(isinstance(m, str) for m in c.options.markers)
                or replace(c.options) != c.options
                or c.options.decimal != self.columns[0].options.decimal):
            raise InputError("Review markers and use one decimal separator.")
        if c.rule is not None:
            if c.kind != ColumnType.NUMERIC or not isinstance(c.rule, Rule):
                raise InputError("Choose one rule per approved numeric measurement.")
            replace(c.rule)  # Repeat constructor validation before any calculations.

    def _check_profiles(self, data: Dataset, profiles: tuple[ColumnProfile, ...]) -> None:
        error = "Refresh the column profiles for these settings."
        if not isinstance(profiles, tuple):
            raise InputError(error)
        if not profiles:
            return
        if len(profiles) != len(self.columns):
            raise InputError(error)
        for p, c in zip(profiles, self.columns):
            if (not isinstance(p, ColumnProfile) or p.name != c.name or p.options != c.options
                    or p.total != len(data.rows) or p.source_fingerprint != data.fingerprint
                    or p.delimiter != data.delimiter):
                raise InputError(error)

    @property
    def measurements(self) -> tuple[str, ...]:
        return tuple(c.name for c in self.columns if c.rule is not None)

    @property
    def fingerprint(self) -> str:
        columns = [
            (c.name, c.kind, c.options.decimal, sorted(c.options.markers),
             (c.rule.mode, c.rule.lower, c.rule.upper, c.rule.note) if c.rule else None)
            for c in self.columns
        ]
        payload = (self.source_fingerprint, self.encoding, self.delimiter,
                   columns, self.required, self.axis)
        return sha256(json.dumps(payload, allow_nan=False).encode()).hexdigest()


def build_config(
    data: Dataset,
    profiles: tuple[ColumnProfile, ...],
    *,
    types: Mapping[str, ColumnType] | None = None,
    measurements: Iterable[str] = (),
    axis: str | None = None,
    required: Iterable[str] = (),
    rules: Mapping[str, Rule] | None = None,
) -> AnalysisConfig:
    """Validate all references before accepting any settings for this dataset."""
    if tuple(p.name for p in profiles) != data.headers or any(
        p.source_fingerprint != data.fingerprint or p.delimiter != data.delimiter
        for p in profiles
    ):
        raise InputError("Column profiles do not match this dataset. Refresh the profile.")
    if len({p.options.decimal for p in profiles}) != 1:
        raise InputError("Choose one decimal separator for the entire file.")
    types, rules = types or {}, rules or {}
    chosen = set(measurements)
    mandatory = tuple(sorted(set(required)))
    absent = set(mandatory).difference(data.headers)
    if absent:
        names = ", ".join(repr(n) for n in sorted(absent))
        raise InputError(f"Missing required columns: {names}. Edit the list or choose another file.")
    if (set(types) | chosen | set(rules)).difference(data.headers):
        raise InputError("Settings refer to unknown columns. Review the current file.")
    if set(rules) - chosen:
        raise InputError("Outlier rules apply only to selected measurement columns.")
    if not all(isinstance(r, Rule) for r in rules.values()):
        raise InputError("Choose one valid rule per measurement.")
    approved = {p.name: types.get(p.name, p.suggested) for p in profiles}
    if not all(isinstance(t, ColumnType) for t in approved.values()):
        raise InputError("Choose a supported type for each column.")
    if any(approved[name] != ColumnType.NUMERIC for name in chosen):
        raise InputError("Select only approved numeric measurements or change their type.")
    if axis is not None and approved.get(axis) not in (ColumnType.NUMERIC, ColumnType.TIME):
        raise InputError("Choose a numeric or date/time axis from this file.")
    columns = tuple(
        ColumnSetting(p.name, approved[p.name], p.options,
                      rules.get(p.name, Rule()) if p.name in chosen else None)
        for p in profiles
    )
    return AnalysisConfig(data.fingerprint, data.encoding, data.delimiter,
                          columns, mandatory, axis)
