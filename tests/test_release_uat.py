"""A researcher overrides an unseen schema, exports and removes the upload."""

import csv
from io import StringIO

import pytest

from sdqc.models import InputError
from sdqc.profiler import ColumnType
from test_export_ui import click, downloads
from test_workspace import start, visit


def test_flux_review_abstention_export_and_removal():
    raw = (b"CoreID;Flux;Site\n001;-1,5;NA\n002;0;NA\n003;-9999;NA\n"
           b"004;bad; \n005;Inf;NA\n006;2,5;NA\n007;8;NA")
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].set_value(("cores.csv", raw, "text/csv")).run()
    visit(app, "Settings")
    state = app.session_state.session

    def field(widgets, label):
        return next(w for w in widgets if w.label.startswith(label))

    field(app.selectbox, "Decimal separator").select(",").run()
    field(app.multiselect, "Use different markers").select("Flux").run()
    field(app.text_area, "Markers for column 2").set_value("-9999").run()
    assert state.profiles[0].suggested is ColumnType.ID
    assert state.profiles[1].suggested is ColumnType.UNKNOWN
    field(app.multiselect, "Override column types").select("Flux").run()
    field(app.selectbox, "Approved type").select("Numeric").run()
    field(app.multiselect, "Measurement columns").select("Flux").run()
    field(app.selectbox, "Outlier method").select("Manual bounds").run()
    assert app.error and state.config is None
    field(app.text_input, "Lower bound").set_value("-1,5")
    field(app.text_input, "Upper bound").set_value("2,5")
    field(app.text_input, "Source or note").set_value("Field reference").run()
    click(app, "Run Analysis")
    result = state.current_analysis
    assert result.metrics.affected_rows == 4 and result.metrics.total_issues == 5
    assert result.columns[1].statistics.all_finite.mean == 2.25
    visit(app, "Recommendations")
    app.radio[-1].set_value("Median").run()
    field(app.multiselect, "Estimate only").select("Flux").run()
    click(app, "Generate Recommendations")
    summary = state.current_recommendations.summary
    assert summary.abstentions and not summary.estimates
    visit(app, "Reports")
    click(app, "Prepare CSV")
    click(app, "Prepare HTML report")
    assert len(downloads(app)) == 2
    items = state.current_csv, state.current_report
    extracted = csv.reader(StringIO(state.download(items[0]).decode(), newline=""), delimiter=";")
    assert [row[:-2] for row in extracted] == list(csv.reader(StringIO(raw.decode()), delimiter=";"))
    assert b"Field reference" in state.download(items[1])
    assert state.source.raw == raw and state.current_analysis is result
    visit(app, "Upload")
    app.file_uploader[0].clear().run()
    visit(app, "Reports")
    assert state.source is None and not downloads(app)
    for item in items:
        with pytest.raises(InputError, match="expired"):
            state.download(item)
