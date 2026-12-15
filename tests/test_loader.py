from codecs import BOM_UTF8
from hashlib import sha256

import pytest

from sdqc.loader import AmbiguousDelimiter, load_csv
from sdqc.models import InputError


@pytest.mark.parametrize("sep", [",", ";", "\t"])
@pytest.mark.parametrize("bom", [b"", BOM_UTF8])
def test_exact_logical_values(sep, bom):
    original = bom + (
        f'"Δ,;X"{sep} id {sep}token\r\n'
        f'"x""y\r\nz"{sep}0001{sep}NA\r\n'
        f'"a{sep}b"{sep} 42 {sep}\r\n'
    ).encode()
    data = load_csv("a.csv", original)
    assert data.headers == ("Δ,;X", " id ", "token")
    assert data.rows == (('x"y\r\nz', "0001", "NA"), (f"a{sep}b", " 42 ", ""))
    assert data.source.raw == original
    assert data.fingerprint == sha256(original).hexdigest()
    assert data.delimiter == sep
    assert data.encoding == ("utf-8-sig" if bom else "utf-8")


def test_header_only_and_one_column():
    assert load_csv("f.csv", b"x,y\n").shape == (0, 2)
    assert load_csv("f.csv", b'x\r""\r0').rows == (("",), ("0",))
    assert load_csv("f.csv", b"x,y\n,\n").rows == (("", ""),)


@pytest.mark.parametrize("raw,message", [
    (b"", "Empty"), (BOM_UTF8, "Empty"), (b"\n", "header"), (b"a,  \n", "header"),
    (b"b,b\n", "Duplicate"), (b"x,y\n1\n", "record 1"),
    (b"x,y\n1,2,3\n", "record 1"), (b"x,y\n\n", "record 1"),
    (b'a,b\n"x\ny",1\nbad', "record 2"),
    (b'x,y\nun"quoted,1', "quote"), (b'x,y\n"unclosed,2', "quoting"),
    (b'x,y\n"a"oops,2', "quoting"), (b'"a"b,c\n1,2', "quoting"),
    (b"x,y\n\xff", "UTF-8"), (b"x\x00y", "NUL"),
])
def test_bad_input_is_rejected(raw, message):
    with pytest.raises(InputError, match=message):
        load_csv("f.csv", raw)


def test_dialect_selection():
    raw = b"a,b;c\n1,2;3"
    with pytest.raises(AmbiguousDelimiter):
        load_csv("f.csv", raw)
    assert load_csv("f.csv", raw, ";").rows == (("1,2", "3"),)
    assert load_csv("f.csv", raw, ",").rows == (("1", "2;3"),)
    with pytest.raises(InputError):
        load_csv("f.csv", raw, "|")
    with pytest.raises(InputError):
        load_csv("f.csv", raw, encoding="latin1")
    with pytest.raises(InputError, match="BOM"):
        load_csv("f.csv", raw, encoding="utf-8-sig")


def test_byte_boundary_single_large_field():
    data = load_csv("f.csv", b"x\n" + b"a" * 19_999_998)
    assert len(data.rows[0][0]) == 19_999_998
    with pytest.raises(InputError, match="20,000,000"):
        load_csv("f.csv", b"\xff" * 20_000_001)


def test_record_boundary_includes_multiline():
    content = b'x\n"one\ntwo"\n' + b"0\n" * 99_999
    assert load_csv("f.csv", content).shape == (100_000, 1)
    with pytest.raises(InputError, match="100,000"):
        load_csv("f.csv", content + b"1\n")


def test_width_boundary():
    header = b",".join(str(i).encode() for i in range(100))
    assert load_csv("f.csv", header + b"\n" + b"," * 99).shape == (1, 100)
    for extra in (header + b",last", header + b"\n" + b"," * 100):
        with pytest.raises(InputError, match="100 columns"):
            load_csv("f.csv", extra)
