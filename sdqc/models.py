"""Immutable inputs for profiling and later analysis."""

from dataclasses import dataclass, field
from hashlib import sha256

MAX_BYTES = 20_000_000
MAX_RECORDS = 100_000
MAX_COLUMNS = 100
DELIMITERS = (",", ";", "\t")
Row = tuple[str, ...]


class InputError(ValueError):
    """Safe, actionable feedback without source values or system paths."""


@dataclass(frozen=True, slots=True)
class Source:
    """Exact file identity and payload, independent of parsing choices."""

    name: str = field(repr=False)
    raw: bytes = field(repr=False)
    fingerprint: str = field(init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.raw, bytes):
            raise TypeError("Expected immutable bytes.")
        if self.size > MAX_BYTES:
            raise InputError("File exceeds 20,000,000 bytes. Choose a smaller CSV.")
        if not self.name.lower().endswith(".csv"):
            raise InputError("Choose a CSV file with a .csv extension.")
        if not self.raw:
            raise InputError("Empty file. Choose a CSV with a header.")
        object.__setattr__(self, "fingerprint", sha256(self.raw).hexdigest())

    @property
    def size(self) -> int:
        return len(self.raw)


@dataclass(frozen=True, slots=True)
class Dataset:
    """Text only. Record n is rows[n - 1], regardless of embedded newlines."""

    source: Source
    encoding: str
    delimiter: str
    headers: Row = field(repr=False)
    rows: tuple[Row, ...] = field(repr=False)

    @property
    def fingerprint(self) -> str:
        return self.source.fingerprint

    @property
    def shape(self) -> tuple[int, int]:
        return len(self.rows), len(self.headers)

    def preview(self) -> tuple[Row, ...]:
        """Expose at most the first ten whole records in source order."""
        return self.rows[:10]
