"""Tests for standalone scientific HTML reports, security escaping, print CSS, and fixtures."""

import html.parser
from pathlib import Path
import re

import pytest

from sdqc.analyzer import analyze
from sdqc.config import Mode, Rule, build_config
from sdqc.loader import load_csv
from sdqc.profiler import ColumnType, profile_dataset
from sdqc.recommendations import (
    RecommendationConfig, RecommendationMethod as Method, generate_recommendations,
)
from sdqc.reporting import (
    HtmlReportConfig, ReportDetailLevel, generate_html_report,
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


class _TagScanner(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.attrs: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag.lower())
        for name, val in attrs:
            self.attrs.append((name.lower(), val or ""))


def _assert_offline_and_script_free(html_text: str) -> None:
    scanner = _TagScanner()
    scanner.feed(html_text)
    assert "script" not in scanner.tags
    assert "iframe" not in scanner.tags
    assert not any(name.startswith("on") for name, _ in scanner.attrs)
    # An SVG namespace and a URL in escaped source text are inert. Check active sinks.
    assert not {"link", "img", "object", "embed", "foreignobject", "base", "form"} & set(scanner.tags)
    for name, value in scanner.attrs:
        assert name not in ("src", "srcset", "href", "xlink:href", "action", "data")
        assert not value.lower().strip().startswith(("javascript:", "data:"))
        if name == "http-equiv":
            assert value.lower() == "content-security-policy"
        if name == "xmlns":
            assert value == "http://www.w3.org/2000/svg"
        if "url(" in value.lower():
            assert re.fullmatch(r"url\(#[a-z-]+\)", value)
    for css in re.findall(r"<style>(.*?)</style>", html_text, re.I | re.S):
        assert not re.search(r"@import|url\s*\(", css, re.I)


def test_srs_reference_html_report_matches_canonical_values_and_recommendation_states():
    analysis = _analyze_sample(
        "srs_reference_example.csv",
        axis="Time",
        rules={"Signal": Rule(Mode.MANUAL, 0, 100, note="SRS §7.2 example")},
    )
    report_no_rec = generate_html_report(analysis, created_at="2026-12-16T12:00:00+03:00")
    html_text = report_no_rec.content.decode("utf-8")
    _assert_offline_and_script_free(html_text)
    assert "<!DOCTYPE html>" in html_text
    assert "Scientific Data Quality Report" in html_text
    assert analysis.completed_at.utcoffset() is not None
    assert analysis.completed_at.isoformat(timespec="seconds") in html_text
    assert report_no_rec.created_at in html_text
    assert "default-src 'none'" in html_text
    assert analysis.dataset_fingerprint in html_text
    assert analysis.config_fingerprint in html_text
    assert "222.05" in html_text and "24.1" in html_text and "420" in html_text
    assert "Recommendations have not been generated for this analysis." in html_text
    assert "Open HTML Report &rarr; Ctrl+P &rarr; Save as PDF" in html_text
    assert "@media print" in html_text and "@page" in html_text

    # Stale recommendations state is distinguished from not generated.
    report_stale = generate_html_report(
        analysis,
        recommendations_status="stale",
        created_at="2026-12-16T12:05:00+03:00",
    )
    assert "Previous recommendations were invalidated" in report_stale.content.decode("utf-8")

    # Deterministic report_identity excludes timestamp; same timestamp reproduces exact bytes.
    report_repeat = generate_html_report(analysis, created_at="2026-12-16T12:00:00+03:00")
    assert report_repeat.content == report_no_rec.content
    report_later = generate_html_report(analysis, created_at="2026-12-16T13:00:00+03:00")
    assert report_later.report_identity == report_no_rec.report_identity

    # Automatic IQR on SRS (n=2 < 8) shows N/A for Group B and unavailable reason.
    auto_analysis = _analyze_sample(
        "srs_reference_example.csv",
        axis="Time",
        rules={"Signal": Rule()},
    )
    auto_html = generate_html_report(auto_analysis).content.decode("utf-8")
    assert "Insufficient sample" in auto_html and "N/A" in auto_html


def test_environmental_html_report_median_and_interpolation_separate():
    analysis = _analyze_sample(
        "environmental_observations.csv",
        axis="ObservedAt",
        rules={"AirTemp_C": Rule()},
    )
    median_recs = generate_recommendations(
        analysis, RecommendationConfig(analysis, Method.MEDIAN, ("AirTemp_C",))
    )
    median_html = generate_html_report(
        analysis,
        recommendations=median_recs,
        config=HtmlReportConfig(
            chart_approved_axis=True, include_histogram=True, include_boxplot=True
        ),
    ).content.decode("utf-8")
    _assert_offline_and_script_free(median_html)
    for expected in ("15.375", "13.0", "11.75", "15.25", "3.5", "6.5", "20.5", "32", "8 / 8"):
        assert expected in median_html
    assert "Estimated — Not an observed measurement" in median_html
    assert "Histogram (selected window)" in median_html
    assert "Box plot (selected window)" in median_html

    linear_recs = generate_recommendations(
        analysis, RecommendationConfig(analysis, Method.LINEAR, ("AirTemp_C",))
    )
    linear_html = generate_html_report(analysis, recommendations=linear_recs).content.decode("utf-8")
    assert "12.5" in linear_html
    assert "Linear interpolation" in linear_html
    assert ">Median<" not in linear_html


def test_physics_clean_report_distinguishes_zero_recommendations():
    analysis = _analyze_sample(
        "physics_measurements.csv",
        axis="Elapsed_s",
        rules={"Extension_mm": Rule(), "Force_N": Rule()},
    )
    recs = generate_recommendations(analysis, RecommendationConfig(analysis))
    assert recs.summary.total == 0
    html_text = generate_html_report(analysis, recommendations=recs).content.decode("utf-8")
    _assert_offline_and_script_free(html_text)
    assert "No quality issues were detected under the applied rules." in html_text
    assert "completed with <strong>0 recommendations</strong>" in html_text


def test_data_integrity_and_m4_fixture_reports():
    integrity = _analyze_sample(
        "data_integrity_cases.csv",
        rules={"Offset_mV": Rule(Mode.MANUAL, -2, 3.5), "Current_mA": Rule(Mode.MANUAL, 1, 5)},
    )
    html_int = generate_html_report(integrity).content.decode("utf-8")
    _assert_offline_and_script_free(html_int)
    for token in ("0001", "NA", "Probe &quot;A&quot;", "First line", "Second line", "Inf", "-Inf"):
        assert token in html_int

    m4 = _analyze_sample(
        "recommendation_examples.csv",
        axis="Step",
        rules={
            "Odd": Rule(Mode.MANUAL, 0, 5),
            "Even": Rule(Mode.MANUAL, 0, 32),
            "Series": Rule(Mode.MANUAL, 0, 40),
            "Precision": Rule(Mode.MANUAL, -50, 50),
        },
    )
    m4_recs = generate_recommendations(m4, RecommendationConfig(m4, Method.MEDIAN, ("Odd", "Even")))
    html_m4 = generate_html_report(m4, recommendations=m4_recs).content.decode("utf-8")
    _assert_offline_and_script_free(html_m4)
    assert "1.234567890123456789" in html_m4
    assert "No reliable alternative available" in html_m4


def test_html_security_escapes_all_untrusted_payloads():
    raw = (
        b'"<script>alert(1)</script>","<img src=x onerror=alert(2)>",val\n'
        b'"<svg onload=alert(3)>","a""b",1\n'
        b'"javascript:alert(4)","<b>raw</b>",bad\n'
        b'"ok","safe",\n'
    )
    data = load_csv("<script>evil</script>.csv", raw)
    profiles = profile_dataset(data)
    cfg = build_config(
        data, profiles,
        measurements=("val",),
        types={
            "<script>alert(1)</script>": ColumnType.TEXT,
            "<img src=x onerror=alert(2)>": ColumnType.TEXT,
            "val": ColumnType.NUMERIC,
        },
        rules={"val": Rule(Mode.MANUAL, 0, 10, note="<script>note()</script>")},
    )
    analysis = analyze(data, cfg, profiles=profiles)
    recs = generate_recommendations(analysis, RecommendationConfig(analysis))
    artifact = generate_html_report(analysis, recommendations=recs)
    html_text = artifact.content.decode("utf-8")
    _assert_offline_and_script_free(html_text)
    assert "&lt;script&gt;evil&lt;/script&gt;.csv" in html_text
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_text
    assert "&lt;script&gt;note()&lt;/script&gt;" in html_text
    assert "&lt;svg onload=alert(3)&gt;" in html_text
    assert "javascript:alert(4)" in html_text


def test_summary_mode_and_bounded_large_dataset_disclosure():
    lines = ["x,y"]
    for i in range(1, 1001):
        val = "" if i % 10 == 0 else str(i)
        lines.append(f"{i},{val}")
    raw = "\n".join(lines).encode("utf-8")
    data = load_csv("large_1000.csv", raw)
    profiles = profile_dataset(data)
    cfg = build_config(
        data, profiles, measurements=("y",), axis="x",
        types={"x": ColumnType.NUMERIC, "y": ColumnType.NUMERIC},
    )
    analysis = analyze(data, cfg, profiles=profiles)
    recs = generate_recommendations(analysis, RecommendationConfig(analysis))

    summary_art = generate_html_report(
        analysis,
        recommendations=recs,
        config=HtmlReportConfig(detail_level=ReportDetailLevel.SUMMARY, include_charts=False),
    )
    assert (summary_art.included_issues, summary_art.total_issues) == (0, 100)
    assert (summary_art.included_rows, summary_art.total_rows) == (0, 1000)
    assert (summary_art.included_recommendations, summary_art.total_recommendations) == (0, 100)
    summary_html = summary_art.content.decode("utf-8")
    assert "Summary report mode: showing 0 of 100 detected issues" in summary_html
    assert "Original record preview" not in summary_html
    assert "Visualizations were omitted per the selected report configuration." in summary_html

    bounded_art = generate_html_report(
        analysis,
        recommendations=recs,
        config=HtmlReportConfig(
            detail_level=ReportDetailLevel.DETAILED,
            max_issues=25, max_rows=50, max_recommendations=10,
        ),
    )
    assert (bounded_art.included_issues, bounded_art.total_issues) == (25, 100)
    assert (bounded_art.included_rows, bounded_art.total_rows) == (50, 1000)
    assert (bounded_art.included_recommendations, bounded_art.total_recommendations) == (10, 100)
    bounded_html = bounded_art.content.decode("utf-8")
    assert "Showing 25 of 100 detected issues (75 omitted" in bounded_html
    assert "Showing 50 of 1,000 logical records (950 omitted" in bounded_html
    assert "Showing 10 of 100 recommendation notes (90 omitted" in bounded_html

@pytest.mark.parametrize("active", [
    '<script></script>', '<svg onload="x"></svg>', '<style>@import "remote";</style>',
    '<path fill="url(https://example.invalid)"/>', '<a href="javascript:alert(1)">x</a>',
])
def test_offline_check_rejects_active_content(active):
    with pytest.raises(AssertionError):
        _assert_offline_and_script_free(active)


def test_first_column_override_does_not_change_file_defaults_or_coverage():
    data = load_csv("text.csv", b"id,name\nnone,NA\nB,ok")
    profiles = profile_dataset(data, column_markers={"id": frozenset({"none"})})
    analysis = analyze(data, build_config(data, profiles), profiles=profiles)
    report = generate_html_report(analysis).content.decode()
    assert "No numeric measurement columns" in report
    defaults = report.split("File missing markers")[1].split("Approved axis")[0]
    assert "NULL" in defaults and "none" not in defaults
    assert "none" in report and "column override" in report


@pytest.mark.parametrize("readings, finite, message", [
    ("1;\n2;Error", 0, "No finite measurements in this range."),
    ("1;1e108\n2;1", 2, "too extreme or close for reliable plotting."),
])
def test_unavailable_trend_describes_selection_once_without_a_blank_axis(
    observed, readings, finite, message,
):
    analysis = observed("x;y\n" + readings + "\n3;5")
    report = generate_html_report(analysis, config=HtmlReportConfig(chart_last=2))
    card = report.content.decode().split("Observed trend · y", 1)[1].split("</section>", 1)[0]
    assert "Records 1–2 (2 selected of 3 total)" in card
    assert f"{finite} finite readings" in card
    assert "Axis:" not in card and "displayed" not in card
    assert card.count(message) == 1
