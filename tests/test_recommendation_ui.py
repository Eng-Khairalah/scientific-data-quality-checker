from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sdqc.models import InputError
from sdqc.session import Session

APP = str(Path(__file__).resolve().parents[1] / "app.py")
RAW = b"x,y\n1,1\n2, 2 \n3,\n4,4\n5,5\n6,6\n7,7\n8,8\n9,9\n10,100"


def start(raw=RAW):
    app = AppTest.from_file(APP, default_timeout=45).run()
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].set_value(("synthetic.csv", raw, "text/csv")).run()
    app.multiselect[2].select("y").run()
    app.selectbox[-2].select("x").run()
    app.button[0].click().run()
    assert not app.exception and not app.error
    assert app.subheader[-1].value == "Correction Recommendations"
    assert app.radio[-1].value == "Disabled"
    return app


def generate(app):
    assert app.button[1].label == "Generate Recommendations"
    app.button[1].click().run()
    assert not app.exception and not app.error
    return app.session_state.session.current_recommendations


def notes_table(app):
    return next(d.value for d in app.dataframe if "Suggested value" in d.value.columns)


def test_default_then_median_filter_and_disable_preserve_analysis():
    app = start()
    state = app.session_state.session
    analysis = state.current_analysis
    assert generate(app).summary.estimates == 0
    assert notes_table(app)["Suggested value"].tolist() == [
        "2", "No reliable alternative available", "No reliable alternative available",
    ]
    app.radio[-1].set_value("Median").run()
    assert not state.current_recommendations and state.current_analysis is analysis
    assert app.warning and len(app.button) == 1
    app.multiselect[-1].select("y").run()
    notes = generate(app)
    assert notes.summary.estimates == 1 and state.current_analysis is analysis
    assert any("Not an observed measurement" in w.value for w in app.warning)
    app.selectbox[-3].select("MISSING").run()
    assert notes_table(app)["Suggested value"].tolist() == ["5.5"]
    assert "8 eligible" in notes_table(app).iloc[0]["Evidence"]
    assert app.code[-1].value == "5.5"
    assert any(c.value == "One matching recommendation." for c in app.caption)
    app.selectbox[-2].select("Source review").run()
    assert any("match" in i.value for i in app.info)
    assert state.current_recommendations is notes
    app.radio[-1].set_value("Disabled").run()
    assert state.current_recommendations is None and state.current_analysis is analysis
    assert all("Suggested value" not in d.value.columns for d in app.dataframe)
    assert not app.get("download_button") and not app.get("data_editor")
    assert [b.label for b in app.button] == ["Run Analysis", "Generate Recommendations"]


def test_interpolation_evidence_and_fresh_analysis_resets_opt_in():
    app = start()
    app.radio[-1].set_value("Linear interpolation").run()
    app.multiselect[-1].select("y").run()
    assert generate(app).summary.estimates == 1
    row = notes_table(app).iloc[1]
    assert row["Suggested value"] == "3.0" and "Record 2" in row["Evidence"]
    assert "Record 4" in row["Evidence"] and "target 3" in row["Evidence"]
    assert app.dataframe[0].value.iloc[2]["y"] == ""
    app.button[0].click().run()
    assert app.radio[-1].value == "Disabled"
    assert not app.session_state.session.current_recommendations
    app.file_uploader[0].clear().run()
    assert not app.button and not app.dataframe


def test_clean_empty_state_and_paginated_results():
    app = start(b"x,y\n1,1\n2,2")
    assert generate(app).summary.total == 0
    assert "No recommendations" in app.info[-1].value
    raw = b"x,y\n" + b"".join(f"{i}, {i} \n".encode() for i in range(1, 54))
    app = start(raw)
    assert generate(app).summary.formatting == 53
    assert len(notes_table(app)) == 50
    app.number_input[0].set_value(2).run()
    assert notes_table(app)["Record"].tolist() == [51, 52, 53]


@pytest.mark.parametrize("error", [InputError, MemoryError])
def test_failed_recommendation_does_not_expose_private_details_or_discard_analysis(monkeypatch, error):
    app = start()
    a = generate(app).analysis

    def fail(self):
        raise error("private details")

    monkeypatch.setattr(Session, "run_recommendations", fail)
    app.button[1].click().run()
    assert app.error and not app.exception and "private" not in app.error[0].value
    assert app.session_state.session.current_analysis is a
    assert not app.session_state.session.current_recommendations


def test_column_sentinel_review_and_removal_preserve_raw_spelling():
    app = start(b"x,y\n1, -9999 \n2,-15.7\n3,-9999.0")
    app.multiselect[0].select("y").run()
    app.text_area[1].set_value("-9999").run()
    assert not app.error and not app.metric
    app.button[0].click().run()
    result = generate(app)
    assert result.summary.source_reviews == 1 and result.summary.estimates == 0
    assert result.notes[0].raw == " -9999 "
    assert result.analysis.columns[1].series.values == (None, -15.7, -9999.0)
    assert any("Source reviews 1" in m.value for m in app.markdown)
    app.multiselect[0].unselect("y").run()
    state = app.session_state.session
    assert state.current_recommendations is state.current_analysis is None
    assert state.profiles[1].finite == 3 and state.profiles[1].missing == 0
