from dataclasses import replace

import pytest

import sdqc.session as lifecycle
from sdqc.config import Mode, Rule
from sdqc.models import InputError
from sdqc.session import Session
from sdqc.validator import ReadingOptions

RAW = b"reading,context\n1,a\n2,b"


def prepare(state):
    state.replace("file.csv", RAW)
    state.parse()
    state.profile()
    state.configure(measurements=["reading"])


def completed():
    state = Session()
    prepare(state)
    result = state.run_analysis()
    assert state.analysis_available and state.current_analysis is result
    assert not state.can_export
    return state, result


def test_unchanged_rerun_then_change_and_return_to_same_settings():
    state, old = completed()
    state.parse()
    state.profile()
    state.configure(measurements=["reading"])
    assert state.current_analysis is old
    state.configure(measurements=["reading"], rules={"reading": Rule(Mode.MANUAL, 1, 1)})
    assert state.stale and state.current_analysis is None
    assert state.run_analysis().metrics.suspicious_cells == 1
    state.configure(measurements=["reading"])
    state.analysis = old
    assert not state.analysis_available
    fresh = state.run_analysis()
    assert fresh == old and fresh is not old


def test_cross_session_identical_upload_and_old_generation_are_rejected():
    first, original = completed()
    second, other = completed()
    assert original == other
    second.analysis = original
    assert second.current_analysis is None and first.current_analysis is original
    prepare(first)
    first.analysis = original
    assert first.current_analysis is None
    fresh = first.run_analysis()
    assert fresh == original and fresh.dataset is not original.dataset
    first.clear()
    assert not first.analysis_available


@pytest.mark.parametrize("change", ["markers", "dialect", "required", "file"])
def test_profile_parse_invalid_settings_or_replacement_discard_results(change):
    state, _ = completed()
    if change == "markers":
        state.profile(ReadingOptions(markers={"NA"}))
    elif change == "dialect":
        state.parse(",")
    elif change == "required":
        with pytest.raises(InputError):
            state.configure(required=["absent"])
    else:
        state.replace("new.csv", b"y\n1")
    assert state.analysis is state.current_analysis is state.config is None
    with pytest.raises(InputError):
        state.run_analysis()


@pytest.mark.parametrize("fault", ["failure", "changed", "version", "foreign"])
def test_rejected_completion_never_revives_previous_outputs(monkeypatch, fault):
    state, old = completed()
    _, foreign = completed()
    state.report = state.recommendations = object()

    def interrupted(*args, **kwargs):
        assert state.current_analysis is state.report is state.recommendations is None
        if fault == "failure":
            raise InputError("Analysis interrupted.")
        if fault == "changed":
            state.configure(axis="reading")
            return old
        if fault == "version":
            return replace(old, engine_version="obsolete")
        return foreign

    monkeypatch.setattr(lifecycle, "analyze", interrupted)
    with pytest.raises(InputError):
        state.run_analysis()
    assert state.current_analysis is state.analysis is None and not state.can_export
