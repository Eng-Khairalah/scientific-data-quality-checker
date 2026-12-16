"""Tests for script-free SVG chart rendering in standalone reports."""

from pathlib import Path

from sdqc.analyzer import analyze
from sdqc.config import Mode, Rule, build_config
from sdqc.loader import load_csv
from sdqc.profiler import ColumnType, profile_dataset
from sdqc.report_charts import (
    render_column_issues_svg, render_distribution_svg,
    render_measurement_trend_svg, render_row_status_svg,
)

SAMPLES = Path(__file__).resolve().parents[1] / "data" / "samples"


def _analyze_sample(filename, *, axis=None, rules=None):
    raw = (SAMPLES / filename).read_bytes()
    data = load_csv(filename, raw)
    profiles = profile_dataset(data)
    rules = rules or {}
    config = build_config(
        data, profiles, axis=axis, measurements=rules, rules=rules,
        types={name: ColumnType.NUMERIC for name in rules},
    )
    return analyze(data, config, profiles=profiles)


def test_svg_charts_preserve_gaps_bounds_flags_and_escape_labels(observed):
    env = _analyze_sample(
        "environmental_observations.csv",
        axis="ObservedAt",
        rules={"AirTemp_C": Rule()},
    )
    donut = render_row_status_svg(env)
    assert "<svg" in donut and "<script" not in donut.lower()
    assert "7" in donut and "10" in donut

    bars, shown, total = render_column_issues_svg(env)
    assert (shown, total) == (4, 4)
    assert "AirTemp_C" in bars and "<script" not in bars.lower()

    trend, plot = render_measurement_trend_svg(env, "AirTemp_C", approved_axis=True)
    assert plot.gaps == 2 and plot.flagged == 1
    assert "<svg" in trend and "<polygon" in trend  # diamond marker for suspicious 32
    assert 'stroke-dasharray="6,4"' in trend  # inclusive IQR bounds
    # Disconnected polyline segments around records 4 and 6 gaps:
    # [10, 11, 12] and [14, 15, 16, 32] (isolated point 13 at record 5 is a marker only).
    assert trend.count("<polyline") == 2
    assert trend.count("<circle") == 8  # 7 unflagged points + 1 legend circle
    assert trend.count("<polygon") == 2  # 1 suspicious diamond + 1 legend diamond

    hist = render_distribution_svg(env, "AirTemp_C", "Histogram", 1, 10)
    box = render_distribution_svg(env, "AirTemp_C", "Box plot", 1, 10)
    assert "<svg" in hist and "<svg" in box and "<script" not in hist.lower()

    # Adversarial HTML in column name must be escaped inside SVG.
    xss = observed("<script>alert(1)</script>;y\n1;2\n3;")
    xss_bars, _, _ = render_column_issues_svg(xss)
    assert "<script>" not in xss_bars and "&lt;script&gt;" in xss_bars

def test_record_ticks_and_precise_timestamp_lines(observed):
    from xml.etree import ElementTree

    a = observed("x;y\n" + "\n".join(f"{i};{i}" for i in range(1, 11)))
    svg, _ = render_measurement_trend_svg(a, "y")
    ticks = ElementTree.fromstring(svg).findall(".//{*}tspan")
    assert [t.text for t in ticks] == ["1", "3", "5", "8", "10"]
    times = observed("t;y\n2026-01-01T13:25:05.000001+03:00;1\n"
                     "2026-01-01T13:25:05.000002+03:00;2", axis="t")
    svg, _ = render_measurement_trend_svg(times, "y", approved_axis=True)
    assert ">+03:00</tspan>" in svg and ">.000002</tspan>" in svg


def test_histogram_has_bounded_bins_and_unambiguous_edges(observed):
    data = observed("x;y\n" + "\n".join(f"{i};{i}" for i in range(9)) + "\n9;1e20")
    histogram = render_distribution_svg(data, "y", "Histogram", 1, 10)
    assert histogram.count("<title>[") == 5
    assert histogram.count("): ") == 4 and histogram.count("]: ") == 1
    assert "): 9</title>" in histogram and "]: 1</title>" in histogram
