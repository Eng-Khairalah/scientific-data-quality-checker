from issues_ui import Filters
from test_workspace import start, visit


def test_priority_secondary_reasons_and_combined_search(observed):
    a = observed("a;b;y\nbad;;110\n2;1;101\n3;1;0", measurements=("a", "b", "y"))
    f = Filters("y", "INVALID", "NEEDS_REVIEW", 1, "aBove")
    assert [i.raw for i in f.issues(a)] == ["110"]
    assert len(next(f.rows(a)).issues) == 3
    assert list(Filters("a", "MISSING").issues(a)) == []
    assert len(list(Filters(search="101").issues(a))) == 1
    assert [row.row_number for row in Filters(status="VALID").rows(a)] == [3]


def test_paged_and_filtered_review_keeps_all_raw_issues():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    raw = b"x,y\n" + b" ,bad\n" * 11 + b"1,  ERROR "
    app.file_uploader[0].upload("mixed.csv", raw, "text/csv").run()
    app.multiselect[1].select("y").run()
    app.selectbox[-2].select("Numeric").run()
    app.multiselect[2].select("y").run()
    app.button[0].click().run()
    a = app.session_state.session.current_analysis
    app = visit(app, "Issues")
    key = f"review-{app.session_state.session.revision}-"

    def table(name):
        return next(d.value for d in app.dataframe if name in d.value)

    found = []
    for n in (1, 2, 3):
        app.pagination(key=key + "issues").select(n).run()
        found.extend(table("Original value")["Original value"].tolist())
    assert found == [" ", "bad"] * 11 + ["  ERROR "]
    app.selectbox(key=key + "column").select("x").run()
    app.selectbox(key=key + "type").select("MISSING").run()
    app.selectbox(key=key + "status").select("INVALID").run()
    app.text_input(key=key + "record").set_value("2").run()
    app.text_input(key=key + "search").set_value("blank").run()
    assert table("Original value")["Record"].tolist() == [2]
    assert table("Primary status")["Issues"].tolist() == [2]
    assert "INVALID" in table("All reasons")["All reasons"][0]
    app.text_input(key=key + "search").set_value("absent").run()
    assert all("Original value" not in d.value for d in app.dataframe)
    app.text_input(key=key + "record").set_value("0").run()
    assert app.error
    app.button(key=key+"clear").click().run()
    assert not app.error and not app.exception and not app.get("data_editor")
    assert len(table("Original value")) == 10
    app.pagination(key=key+"rows").select(2).run()
    assert table("All reasons")["Record"].tolist() == [11, 12]
    assert a is app.session_state.session.current_analysis and a.dataset.source.raw == raw
