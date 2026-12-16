"""Filenames are metadata, never directory names, executable markup or controls."""

import pytest

from sdqc.models import InputError
from sdqc.reporting import safe_export_filename
from sdqc.session import Session


@pytest.mark.parametrize("name,leaf", [
    (r"Q:\imaginary\synthetic\CON.lab.csv", "CON.lab.csv"),
    (r"\\imaginary\share\id.csv", "id.csv"),
    ("../../imaginary/δ.csv", "δ.csv"),
    ("D:sample.csv", "sample.csv"),
    ("bad\r\n\u202e.csv", "bad___.csv"),
])
def test_filename_is_flat_in_session_and_document(name, leaf):
    state = Session()
    state.replace(name, b"x,y\n1,2")
    state.parse()
    state.profile()
    state.configure()
    state.run_analysis()
    doc = state.prepare_report()
    assert state.source.name == leaf and state.prepare_csv().source_name == leaf
    assert leaf in doc.content.decode() and b"imaginary" not in doc.content
    assert "imaginary" not in doc.filename
    if leaf.startswith("CON."):
        assert doc.filename.startswith("_CON.")


@pytest.mark.parametrize("suffix", ["", "/nested/a.csv", "_a.html\n", "_x.exe", r"_..\x.csv"])
def test_reject_unsafe_filename_suffixes(suffix):
    with pytest.raises(InputError):
        safe_export_filename("synthetic.csv", suffix)
