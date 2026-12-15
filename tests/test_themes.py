"""Check the configured contrast targets separately from a live browser inspection."""

from pathlib import Path
import tomllib

from sdqc.visualization import INVALID, MISSING, REVIEW, VALID


def luminance(color):
    values = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055)**2.4 for v in values]
    return sum(w * v for w, v in zip((.2126, .7152, .0722), linear))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def test_text_links_control_and_graphic_contrast():
    settings = Path(__file__).resolve().parents[1] / ".streamlit/config.toml"
    theme = tomllib.loads(settings.read_text("utf8"))["theme"]
    for name in ("light", "dark"):
        t = theme[name]
        assert contrast("#FFFFFF", t["primaryColor"]) >= 4.5
        for bg in (t["backgroundColor"], t["secondaryBackgroundColor"],
                   t["sidebar"]["backgroundColor"]):
            assert contrast(t["textColor"], bg) >= 4.5
            assert contrast(t["linkColor"], bg) >= 4.5
            for status in (VALID, MISSING, INVALID, REVIEW):
                assert contrast(status, bg) >= 3
