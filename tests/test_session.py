import pytest

from sdqc.models import InputError
from sdqc.session import Session
from sdqc.validator import ReadingOptions

RAW = b"v,w\n1,NA\n2,5"


def prepared():
    state = Session()
    state.replace("one.csv", RAW)
    state.parse()
    state.profile()
    state.configure(measurements=["v"])
    return state


def put_sentinels(state):
    # Opaque references exercise cleanup only. They contain no analysis data.
    state.analysis, state.report, state.recommendations = object(), object(), object()


def assert_cleared(state):
    assert not state.analysis_available and not state.can_export
    assert state.analysis is state.report is state.recommendations is None


@pytest.mark.parametrize("name", ["one.csv", "two.csv"])
def test_even_identical_bytes_begin_new_session(name):
    state = prepared()
    old = state.generation
    put_sentinels(state)
    state.replace(name, RAW)
    assert state.generation > old
    assert state.source.name == name
    assert not state.profiles and state.dataset is state.config is None
    assert not state.stale
    assert_cleared(state)


def test_change_settings_and_invalid_draft():
    state = prepared()
    previous = state.config.fingerprint
    put_sentinels(state)
    state.configure(axis="v")
    assert state.config.fingerprint != previous and state.stale
    assert_cleared(state)
    put_sentinels(state)
    with pytest.raises(InputError):
        state.configure(required=["absent"])
    assert state.config is None
    assert_cleared(state)


def test_profile_refresh_and_reparse_failure():
    state = prepared()
    put_sentinels(state)
    old = state.profiles
    assert state.parse() is state.dataset and state.profile() is old
    state.profile(ReadingOptions(markers={"NA"}))
    assert old[1].missing == 0 and state.profiles[1].missing == 1
    assert state.config is None
    assert_cleared(state)
    with pytest.raises(InputError):
        state.parse(encoding="utf-8-sig")
    assert state.dataset is None and not state.profiles
    assert state.source.raw == RAW
    assert state.parse().shape == (2, 2)


def test_isolation_removal_and_rejected_replacement():
    a, b = prepared(), prepared()
    put_sentinels(a)
    with pytest.raises(InputError):
        a.replace("new.xlsx", b"bad")
    assert_cleared(a)
    assert a.source is None and not a.profiles
    assert b.source.raw == RAW and b.config.measurements == ("v",)
    b.clear()
    assert b.source is b.dataset is b.config is None


def test_header_only_cannot_be_configured():
    state = Session()
    state.replace("empty.csv", b"a,b\n")
    state.parse()
    state.profile()
    with pytest.raises(InputError, match="observations"):
        state.configure()
    assert_cleared(state)
