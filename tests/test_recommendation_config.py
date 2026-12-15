from dataclasses import FrozenInstanceError, replace

import pytest

from sdqc.models import InputError
from sdqc.recommendations import (
    RecommendationConfig, RecommendationMethod as Method, RecommendationResult,
    RecommendationSummary,
)


def test_default_is_disabled_and_bound_to_exact_snapshot(observed):
    a = observed("x;y\nA;1\nB;")
    cfg = RecommendationConfig(a)
    assert cfg.method is Method.DISABLED and cfg.columns == () and cfg.formatting
    result = RecommendationResult(cfg, (), RecommendationSummary(0, 0, 0, 0))
    assert result.analysis is a and result.summary.total == 0
    assert replace(cfg, formatting=False).fingerprint != cfg.fingerprint
    with pytest.raises(FrozenInstanceError):
        cfg.columns = ("y",)
    assert "synthetic.csv" not in repr(result)


def test_stable_source_order_and_identity(observed):
    a = observed("x;y\n1;1\n2;", measurements=("x", "y"))
    cfg = RecommendationConfig(a, Method.MEDIAN, ("y", "x"))
    assert cfg.columns == ("x", "y")
    assert replace(cfg, columns=("x", "y")).fingerprint == cfg.fingerprint
    assert replace(cfg, method=Method.LINEAR).fingerprint != cfg.fingerprint
    assert replace(cfg, columns=("x",)).fingerprint != cfg.fingerprint


@pytest.mark.parametrize("kwargs", [
    dict(method=Method.LINEAR), dict(method=Method.MEDIAN, columns=("x",)),
    dict(method=Method.MEDIAN, columns=("y", "y")), dict(columns=("y",)),
    dict(method=Method.MEDIAN, columns=["y"]), dict(method="Median", columns=("y",)),
    dict(method=Method.TRIM), dict(formatting=1), dict(method=Method.REVIEW),
])
def test_invalid_or_unapproved_estimation_settings(observed, kwargs):
    with pytest.raises(InputError):
        RecommendationConfig(observed("x;y\n1;2"), **kwargs)
