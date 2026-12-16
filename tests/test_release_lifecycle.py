"""M7 invalidation matrix, starting with both downloads prepared."""

import pytest

from sdqc.models import InputError
from sdqc.profiler import ColumnType
import sdqc.session as lifecycle
from test_export_session import expired, ready


@pytest.mark.parametrize("action", [
    "parse", "required", "role", "profile", "removed", "analysis", "recommendations", "report",
])
def test_prepared_callbacks_retired_on_input_or_failure(monkeypatch, action):
    s = ready()
    s.run_recommendations()
    csv, html = s.prepare_csv(), s.prepare_report()

    def fail(*args, **kwargs):
        raise InputError("Synthetic operation failed.")

    if action == "parse":
        s.parse(delimiter=",")
    elif action == "required":
        s.configure(axis="x", measurements=["y"], required=["x"])
    elif action == "role":
        s.configure(types={"y": ColumnType.TEXT})
    elif action == "profile":
        s.profile(overrides={"y": frozenset({"-99"})})
    elif action == "removed":
        s.clear()
    else:
        function, invoke = {
            "analysis": ("analyze", s.run_analysis),
            "recommendations": ("generate_recommendations", s.run_recommendations),
            "report": ("generate_html_report", s.prepare_report),
        }[action]
        monkeypatch.setattr(lifecycle, function, fail)
        with pytest.raises(InputError, match="Synthetic"):
            invoke()
    expired(s, html)
    if action in ("recommendations", "report"):
        assert s.download(csv) == csv.content
    else:
        expired(s, csv)
        assert not s.can_export
