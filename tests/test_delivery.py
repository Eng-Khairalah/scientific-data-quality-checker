"""Private user-facing delivery names are scoped to a specific preparation."""

import re

import pytest

from sdqc.models import InputError
from sdqc.session import Session


def ready(value):
    state = Session()
    state.replace("reading.csv", b"id,note\n1," + b"a" * 270_000 + value + b"z" * 810_000)
    state.parse()
    state.profile()
    state.configure()
    state.run_analysis()
    return state


@pytest.mark.parametrize("method,ext", [("prepare_csv", "csv"), ("prepare_report", "html")])
def test_same_named_large_outputs_have_independent_delivery_names(method, ext):
    first, second = ready(b"X"), ready(b"Y")
    left = getattr(first, method)()
    right = getattr(second, method)()
    assert left.filename == right.filename
    assert len(left.content) == len(right.content) > 1024**2
    assert b"aXz" in first.download(left) and b"aYz" in second.download(right)
    original = first.delivery_name(left)
    assert re.fullmatch(r"reading_\w+_[a-f0-9]{24}\." + ext, original)
    assert first.delivery_name(left) == original != second.delivery_name(right)
    with pytest.raises(InputError, match="expired"):
        first.delivery_name(right)
    again = getattr(first, method)()
    assert again.filename == left.filename and first.delivery_name(again) != original
    with pytest.raises(InputError, match="expired"):
        first.download(left)
