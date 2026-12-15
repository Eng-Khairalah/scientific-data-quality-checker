from dataclasses import replace

import pytest

import sdqc.session as lifecycle
from sdqc.config import Mode, Rule
from sdqc.models import InputError
from sdqc.recommendations import RecommendationMethod as Method
from sdqc.session import Session

RAW = b"x,y\n1,1\n2,2\n3,3\n4,\n5,5\n6,6"
MEDIAN = dict(method=Method.MEDIAN, columns=("y",))


def completed():
    state = Session()
    state.replace("synthetic.csv", RAW)
    state.parse()
    state.profile()
    state.configure(axis="x", measurements=["y"], rules={"y": Rule(Mode.MANUAL, 0, 6)})
    analysis = state.run_analysis()
    state.configure_recommendations(**MEDIAN)
    notes = state.run_recommendations()
    assert notes.notes[0].suggested_value == 3 and state.current_analysis is analysis
    assert state.current_recommendations is notes
    return state, analysis, notes


def test_only_recommendation_changes_keep_analysis_and_reset_stale_notes():
    state, analysis, notes = completed()
    revision = state.revision
    state.configure_recommendations(**MEDIAN)
    assert state.current_recommendations is notes
    state.report = object()
    state.configure_recommendations()
    assert state.recommendations_stale and state.current_recommendations is state.report is None
    assert state.revision == revision and state.current_analysis is analysis
    assert state.run_recommendations().notes[0].suggested_value is None
    state.configure_recommendations(**MEDIAN)
    state.recommendations = notes
    assert state.current_recommendations is None
    fresh = state.run_recommendations()
    assert fresh == notes and fresh is not notes
    with pytest.raises(InputError):
        state.configure_recommendations(method=Method.MEDIAN, columns=("x",))
    assert state.current_recommendations is None and state.current_analysis is analysis


@pytest.mark.parametrize("change", ["rerun", "rule", "file", "marker", "invalid"])
def test_analysis_changes_invalidate_estimation_opt_in(change):
    state, analysis, old = completed()
    if change == "rerun":
        assert state.run_analysis() == analysis and state.current_analysis is not analysis
    elif change == "rule":
        state.configure(measurements=["x"])
    elif change == "file":
        state.replace("synthetic.csv", RAW)
    elif change == "marker":
        state.profile(overrides={"y": frozenset({"-9999"})})
    else:
        with pytest.raises(InputError):
            state.configure(required=["missing"])
    assert state.current_recommendations is state.recommendations is None
    assert state.recommendation_config is None
    state.recommendations = old
    assert state.current_recommendations is None
    with pytest.raises(InputError):
        state.run_recommendations()


@pytest.mark.parametrize("fault", ["failure", "foreign", "settings", "rerun", "version"])
def test_interrupted_generation_or_wrong_completion(monkeypatch, fault):
    state, analysis, prior = completed()
    other, _, foreign = completed()
    state.recommendations = foreign
    assert state.current_recommendations is None
    state.recommendations = prior

    def interrupt(*args):
        assert state.current_recommendations is state.recommendations is None
        if fault == "failure":
            raise InputError("Cannot generate.")
        if fault == "settings":
            state.configure_recommendations()
            state.configure_recommendations(**MEDIAN)
        if fault == "rerun":
            state.run_analysis()
        if fault == "version":
            return replace(prior, version="old")
        return foreign if fault == "foreign" else prior

    monkeypatch.setattr(lifecycle, "generate_recommendations", interrupt)
    with pytest.raises(InputError):
        state.run_recommendations()
    assert state.current_recommendations is None and other.current_recommendations is foreign
    if fault != "rerun":
        assert state.current_analysis is analysis
