"""Check generator, benchmark phase accounting and failure conditions."""

from hashlib import sha256

import pytest

from scripts import benchmark


@pytest.mark.parametrize("mixed", [False, True])
def test_seeded_workload_and_completeness(mixed):
    data, counts = benchmark.generate(1000, 10, mixed)
    assert counts == ([11, 11, 11] if mixed else [0, 0, 0])
    assert benchmark.generate(1000, 10, mixed) == (data, counts)
    small = benchmark.run("small", mixed)
    assert small["sha256"] == sha256(data).hexdigest()
    assert small["passed"] is None
    times = small["runs"][0]
    assert all(times[phase] > 0 for phase in benchmark.FIELDS)
    assert sum(times[k] for k in benchmark.FIELDS[:5]) == pytest.approx(times["total"])
    assert small["median"] == small["mean"] == times["total"]
    with pytest.raises(ValueError, match="workload"):
        benchmark.once(data, [1, 1, 1], (1000, 10))


def test_gate_requires_all_five_repetitions_after_warmup(monkeypatch):
    calls = iter([999, 4, 4, 4, 4, 5.001])
    monkeypatch.setattr(benchmark, "once", lambda *args: ((0, 1, 1, "same"), {"total": next(calls)}))
    result = benchmark.run("reference", False)
    assert result["median"] == 4 and result["maximum"] == 5.001
    assert not result["passed"]
