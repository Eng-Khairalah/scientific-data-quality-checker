"""Parse CSV text strictly, without inferring or normalizing any cell."""

import csv
import io
import re
from codecs import BOM_UTF8
from collections.abc import Iterator

from .models import DELIMITERS, MAX_BYTES, MAX_COLUMNS, MAX_RECORDS, Dataset, InputError, Source

# csv's limit is process-wide. Raise it once so a valid large cell fits.
if csv.field_size_limit() < MAX_BYTES:
    csv.field_size_limit(MAX_BYTES)


class AmbiguousDelimiter(InputError):
    """Manual delimiter confirmation is required."""


def _detect(text: str) -> str:
    # Escaped quotes toggle twice, so only separators outside quotes count.
    quoted = False
    found = set()
    for match in re.finditer(r'[",;\t\r\n]', text):
        token = match[0]
        if token == '"':
            quoted = not quoted
        elif not quoted:
            if token in "\r\n":
                break
            found.add(token)
            if len(found) > 1:
                raise AmbiguousDelimiter(
                    "Several separators appear in the header. Select the delimiter manually."
                )
    if not found and any(ch in text for ch in DELIMITERS):
        raise AmbiguousDelimiter(
            "No clear header separator. Select the delimiter to confirm the file structure."
        )
    return next(iter(found), ",")


def _where(record: int) -> str:
    return f"Data record {record}" if record else "Header"


def _checked_lines(text: str, delimiter: str) -> Iterator[str]:
    """Bound width before csv.reader allocates a row. Reject bare inner quotes."""
    tokens = re.compile(f'["{delimiter}]')
    record = 0
    width = 1
    quoted = False
    for line in io.StringIO(text, newline=""):
        if record > MAX_RECORDS:
            raise InputError("More than 100,000 data records. Choose a smaller file.")
        start = 0
        closed = -1
        for token in tokens.finditer(line):
            position = token.start()
            if token[0] == '"':
                if quoted:
                    quoted = False
                    closed = position
                elif position == start or position == closed + 1:
                    quoted = True
                else:
                    raise InputError(
                        f"{_where(record)} contains a misplaced quote. Check field quoting."
                    )
            elif not quoted:
                width += 1
                if width > MAX_COLUMNS:
                    raise InputError(f"{_where(record)} exceeds the limit of 100 columns.")
                start = position + 1
        yield line
        if not quoted:
            record += 1
            width = 1


def parse_csv(source: Source, delimiter: str | None = None,
              encoding: str | None = None) -> Dataset:
    """Read one validated source. None requests detection, never lossy fallback."""
    if encoding not in (None, "utf-8", "utf-8-sig"):
        raise InputError("Unsupported encoding. Save the file as UTF-8 with or without BOM.")
    if delimiter is not None and delimiter not in DELIMITERS:
        raise InputError("Choose comma, semicolon or tab as the delimiter.")
    detected = "utf-8-sig" if source.raw.startswith(BOM_UTF8) else "utf-8"
    if encoding is not None and encoding != detected:
        raise InputError("The selected BOM setting differs from the file. Choose Auto.")
    try:
        text = source.raw.decode(detected)
    except UnicodeDecodeError:
        raise InputError("Invalid UTF-8. Save the file as UTF-8 and retry.") from None
    if "\x00" in text:
        raise InputError("Unexpected NUL character. Check for binary data or UTF-16.")
    if not text:
        raise InputError("Empty file. Supply a header row.")
    delimiter = delimiter or _detect(text)
    reader = csv.reader(_checked_lines(text, delimiter), delimiter=delimiter, strict=True)
    rows = []
    headers = None
    try:
        headers = tuple(next(reader))
        if not headers or any(not name.strip() for name in headers):
            raise InputError("Empty header. Supply a name for each column.")
        if len(set(headers)) != len(headers):
            raise InputError("Duplicate headers. Give each column a distinct name.")
        for number, fields in enumerate(reader, 1):
            if len(fields) != len(headers):
                raise InputError(
                    f"Data record {number} has {len(fields)} fields. Expected "
                    f"{len(headers)}. Check the delimiter and record structure."
                )
            rows.append(tuple(fields))
    except csv.Error:
        location = _where(0 if headers is None else len(rows) + 1)
        raise InputError(f"{location} has malformed quoting. Check quotes and escapes.") from None
    return Dataset(source, detected, delimiter, headers, tuple(rows))


def load_csv(name: str, raw: bytes, delimiter: str | None = None,
             encoding: str | None = None) -> Dataset:
    return parse_csv(Source(name, raw), delimiter, encoding)
