from dataclasses import FrozenInstanceError
from hashlib import sha256

import pytest

from sdqc.models import Dataset, InputError, Source


def test_immutable_source_and_preview():
    values = tuple((str(i),) for i in range(1, 13))
    raw = b"x\n" + b"".join(f"{i}\n".encode() for i in range(1, 13))
    source = Source("private.CSV", raw)
    data = Dataset(source, "utf-8", ",", ("x",), values)
    assert source.raw is raw and source.size == len(raw)
    assert data.fingerprint == sha256(raw).hexdigest()
    assert data.shape == (12, 1)
    assert data.preview() == values[:10]
    assert "private" not in repr(data)
    with pytest.raises(FrozenInstanceError):
        source.raw = b""


def test_size_gate_precedes_decode():
    assert Source("a.csv", b"a" * 20_000_000).size == 20_000_000
    with pytest.raises(InputError, match="20,000,000"):
        Source("a.csv", b"\xff" * 20_000_001)


@pytest.mark.parametrize("name,raw", [("a.xls", b"a"), ("a.csv", b""), ("a.txt", b"x")])
def test_reject_empty_or_unsupported(name, raw):
    with pytest.raises(InputError):
        Source(name, raw)
