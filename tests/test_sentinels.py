from dataclasses import replace

import pytest

from sdqc.analyzer import analyze
from sdqc.config import build_config
from sdqc.loader import load_csv
from sdqc.models import InputError, Status
from sdqc.profiler import profile_dataset
from sdqc.validator import ReadingOptions


@pytest.mark.parametrize("decimal,sentinel", [(".", "-9999"), (",", "-9,9"), (".", "-1e3")])
def test_exact_negative_marker_is_scoped_to_one_column(decimal, sentinel):
    other = {"-9999": "-9999.0", "-9,9": "-9,90", "-1e3": "-1E3"}[sentinel]
    raw = f"x;y\n {sentinel} ;{sentinel}\n{other};-15\n0;-0".encode()
    data = load_csv("s.csv", raw)
    default = ReadingOptions(decimal)
    assert all(p.finite == 3 for p in profile_dataset(data, default))
    profiles = profile_dataset(data, default, {"x": {sentinel}})
    assert [(p.finite, p.missing) for p in profiles] == [(2, 1), (3, 0)]
    config = build_config(data, profiles, measurements=data.headers)
    result = analyze(data, config, profiles=profiles)
    issue, = result.issues()
    assert (issue.column, issue.raw, issue.category) == ("x", f" {sentinel} ", Status.MISSING)
    assert result.columns[1].series.values[0] == float(sentinel.replace(",", "."))
    assert data.source.raw == raw and result.metrics.invalid_cells == 0
    with pytest.raises(InputError):
        profile_dataset(data, profiles[0].options)
    with pytest.raises(InputError):
        analyze(data, replace(config, columns=(
            config.columns[0], replace(config.columns[1], options=profiles[0].options),
        )))


@pytest.mark.parametrize("zero", ["0", "-0", "-.0e-10", "-0,00", " +00e2 "])
def test_override_cannot_hide_zero(zero):
    with pytest.raises(InputError, match="Zero"):
        profile_dataset(load_csv("s.csv", b"x\n0"), column_markers={"x": {zero}})
