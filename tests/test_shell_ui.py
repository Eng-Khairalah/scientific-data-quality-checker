"""The visible navigation and the compact tabs address the same session."""

from workspace_ui import ICONS, SECTIONS, _label
from test_workspace import start, visit


def test_navigation_groups_keep_every_view_reachable():
    assert list(ICONS) == list(SECTIONS)
    assert len(set(ICONS.values())) == len(SECTIONS)
    app = start()
    source = app.session_state.session.source
    for section in ("Settings", "Overview", "Reports", "Upload"):
        assert _label(section).endswith(SECTIONS[section])
        visit(app, section)
        assert app.session_state.session.source is source
        assert not app.metric
    assert len(app.tabs) == len(SECTIONS)
    assert not app.get("data_editor")
