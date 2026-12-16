"""Coverage denominators and safe names for real source columns."""

from analysis_ui import _percent
from sdqc.visualization import column_issues
from test_workspace import start


def test_original_names_are_safe_even_when_shortened(observed):
    result = observed("Area;<b>X</b>;verylongcolumnname1;verylongcolumnname2;y\n1;2;3;4;5")
    f = column_issues(result)
    axis = f.layout.yaxis
    assert axis.tickvals == f.data[0].y
    assert axis.ticktext[:2] == ("Area", "&lt;b&gt;X&lt;/b&gt;")
    assert axis.ticktext[2] != axis.ticktext[3]
    assert all(tuple(t.customdata) == axis.ticktext for t in f.data)
    assert "<b>X" not in f.to_json()
    assert result.columns[1].name == "<b>X</b>"


def test_no_fabricated_percentages_and_no_rounded_certainty():
    assert _percent(0, 0) == "N/A"
    assert _percent(7, 10) == "70.0%"
    assert _percent(1, 100000) == "<0.1%"
    assert _percent(99999, 100000) == ">99.9%"
    assert _percent(8, 8) == "100.0%"


def test_dashboard_uses_record_denominator_and_finite_coverage():
    app = start()
    app.selectbox[0].select("Environmental observations").run()
    app.multiselect[2].select("AirTemp_C").run()
    app.button[0].click().run()
    assert not app.exception
    captions = [c.value for c in app.caption]
    assert "70.0% of 10 records" in captions
    assert "30.0% of 10 records" in captions
    assert "8 of 8 finite" in captions
    assert [m.value for m in app.metric] == ["7", "3", "3"]
