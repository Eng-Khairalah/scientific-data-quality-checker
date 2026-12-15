"""Bounded navigation is presentation only."""

from test_workspace import start, visit


def test_preview_paging_preserves_raw_text_and_snapshot():
    app = start()
    app.radio[0].set_value("Upload CSV").run()
    raw = b'id,x,note\n' + b'001,1,NA\n' * 10 + b'011, -9999 ,"a\nb"\n'
    app.file_uploader[0].upload("example.csv", raw, "text/csv").run()
    app.multiselect[2].select("x").run()
    app.button[0].click().run()
    snapshot = app.session_state.session.current_analysis
    visit(app, "Upload")
    app.pagination[0].select(2).run()
    assert not app.exception
    preview = app.dataframe[0].value
    assert list(preview.index) == [11] and list(preview.iloc[0]) == ["011", " -9999 ", "a\nb"]
    assert snapshot is app.session_state.session.current_analysis
    assert snapshot.dataset.source.raw == raw


def test_profile_shows_original_and_approved_types():
    app = visit(start(), "Settings")
    app.multiselect[1].select("Signal").run()
    app.selectbox[-2].select("Numeric").run()
    row = app.dataframe[1].value.iloc[1]
    assert row["Suggested type"] == "Undetermined" and row["Approved type"] == "Numeric"
    assert (row["Conversion"], row["Missing"], row["Present"], row["Finite"]) == (
        "66.67%", 1, 3, 2)
    assert row["Evidence"] and row["Review"] == "Check"
