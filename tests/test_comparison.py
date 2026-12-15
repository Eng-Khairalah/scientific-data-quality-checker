from test_workspace import start, visit


def test_comparison_selection_does_not_change_statistics_or_exclude_zero():
    app = start()
    app.selectbox[0].select("Physics measurements").run()
    app.multiselect[2].set_value(["Extension_mm", "Force_N"]).run()
    app.button[0].click().run()
    a = app.session_state.session.current_analysis
    visit(app, "Statistics")

    def table(name):
        return next(d.value for d in app.dataframe if name in d.value)

    assert table("Mean")["Mean"].tolist() == ["7.0", "7.0", "1.75", "1.75"]
    select = next(m for m in app.multiselect if m.label == "Compare measurements")
    select.select("Force_N").run()
    assert table("Mean")["Minimum"].tolist() == ["0.0", "0.0"]
    assert table("Mean")["Count"].tolist() == [8, 8]
    assert table("Coverage")["Coverage"].tolist() == ["8 / 8"]
    assert a is app.session_state.session.current_analysis


def test_no_finite_coverage_and_unavailable_means():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    app.file_uploader[0].upload("a.csv", b"x\nNULL\nbad", "text/csv").run()
    app.multiselect[1].select("x").run()
    app.selectbox[-2].select("Numeric").run()
    app.multiselect[2].select("x").run()
    app.button[0].click().run()
    visit(app, "Statistics")
    assert next(t.value for t in app.dataframe if "Mean" in t.value)["Mean"].tolist() == ["N/A"] * 2
    assert next(t.value for t in app.dataframe if "Coverage" in t.value)["Coverage"][0] == "N/A"
    assert any("at least 8" in m.value for m in app.warning)
