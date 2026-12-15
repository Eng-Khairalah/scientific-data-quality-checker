"""Row and cell totals reflect distinct canonical quantities."""

import json

from sdqc.visualization import column_issues, row_distribution
from test_workspace import start, visit


def test_multi_issue_row_and_unevaluated_display():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].upload("a.csv", b"x,y,z\n1,,bad\n2,good,3", "text/csv").run()
    app.multiselect[1].select("z").run()
    app.selectbox[-2].select("Numeric").run()
    app.multiselect[2].select("z").run()
    app.button[0].click().run()
    assert not app.error and not app.exception
    assert [m.value for m in app.metric] == ["1", "1", "2"]
    assert any("**1** unevaluated" in x.value for x in app.markdown)
    assert len(app.get("plotly_chart")) == 2
    chart = json.loads(app.get("plotly_chart")[0].proto.spec)
    assert chart["data"][0]["values"] == [1, 0, 1, 0]
    assert not visit(app, "Statistics").get("plotly_chart")


def test_column_windows_and_status_totals(observed):
    table = observed("a;b;c;d;e;f;g;h;y\n1;;3;4;5;6;7;8;200\n1;2;3;4;5;6;7;8;bad")
    rows = row_distribution(table).data[0]
    assert rows.values == (0, 1, 1, 0) and sum(rows.values) == 2
    assert column_issues(table).data[0].x[1] == 1
    last = column_issues(table, 8)
    assert [t.x[0] for t in last.data] == [0, 1, 1]
    assert last.data[-1].y[0] == "C9"


def test_chart_failure_has_safe_recovery(monkeypatch):
    def fail(*args):
        raise RuntimeError("sensitive details")

    app = start()
    monkeypatch.setattr("analysis_ui.row_distribution", fail)
    app.button[0].click().run()
    assert app.error and "Chart unavailable" in app.error[0].value
    assert "sensitive" not in app.error[0].value
    assert app.metric and app.session_state.session.current_analysis is not None
