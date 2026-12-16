"""Tests for M6 export configurations, filename sanitization, collisions, and validation."""

from dataclasses import replace

import pytest

from sdqc.models import InputError
from sdqc.recommendations import (
    RECOMMENDATION_VERSION, RecommendationConfig, RecommendationMethod, generate_recommendations,
)
from sdqc.reporting import (
    DEFAULT_REASONS_COLUMN, DEFAULT_STATUS_COLUMN, MAX_REPORT_DETAIL_LIMIT,
    CsvExportConfig, HtmlReportConfig, ReportDetailLevel,
    resolve_annotation_columns, safe_export_filename, validate_export_inputs,
)


def test_csv_and_html_config_validation_and_fingerprints():
    c1 = CsvExportConfig()
    c2 = CsvExportConfig(delimiter=None, include_bom=False)
    c3 = CsvExportConfig(delimiter=";", include_bom=True)
    assert c1.fingerprint == c2.fingerprint and c1.fingerprint != c3.fingerprint
    with pytest.raises(InputError):
        CsvExportConfig(delimiter="|")
    with pytest.raises(InputError):
        CsvExportConfig(include_bom="yes")  # type: ignore[arg-type]

    h1 = HtmlReportConfig()
    h2 = HtmlReportConfig(detail_level=ReportDetailLevel.SUMMARY)
    assert h1.fingerprint != h2.fingerprint
    with pytest.raises(InputError):
        HtmlReportConfig(max_issues=-1)
    with pytest.raises(InputError):
        HtmlReportConfig(max_rows=MAX_REPORT_DETAIL_LIMIT + 1)
    with pytest.raises(InputError):
        HtmlReportConfig(chart_first=5, chart_last=4)
    with pytest.raises(InputError):
        HtmlReportConfig(chart_first=1, chart_last=501)


def test_safe_export_filename_strips_paths_and_unsafe_chars():
    assert safe_export_filename("srs_reference_example.csv", "_annotated.csv") == (
        "srs_reference_example_annotated.csv"
    )
    assert safe_export_filename(r"C:\private\dir\..\my data (v1).CSV", "_quality_report.html") == (
        "my_data_v1_quality_report.html"
    )
    assert safe_export_filename("<script>alert(1)</script>.csv", "_quality_report.html") == (
        "script_quality_report.html"
    )
    assert safe_export_filename("<img onerror=alert(1)>.csv", "_annotated.csv") == (
        "img_onerror_alert_1_annotated.csv"
    )
    assert safe_export_filename("../../../.csv", "_annotated.csv") == "dataset_annotated.csv"
    assert safe_export_filename("   ", "_annotated.csv") == "dataset_annotated.csv"


def test_resolve_annotation_columns_case_insensitive_collisions():
    cols, renamed = resolve_annotation_columns(("Time", "Signal"))
    assert cols == (DEFAULT_STATUS_COLUMN, DEFAULT_REASONS_COLUMN)
    assert renamed == ()

    cols, renamed = resolve_annotation_columns(
        ("Quality_Status", "quality_status_2", "QUALITY_REASONS")
    )
    assert cols == ("quality_status_3", "quality_reasons_2")
    assert renamed == (
        ("quality_status", "quality_status_3"),
        ("quality_reasons", "quality_reasons_2"),
    )


def test_validate_export_inputs_accepts_current_and_rejects_mismatched(observed):
    a1 = observed("x;y\n1;2\n3;4")
    a2 = observed("x;y\n1;2\n3;4")
    r1 = generate_recommendations(a1, RecommendationConfig(a1))
    validate_export_inputs(a1)
    validate_export_inputs(a1, r1)

    with pytest.raises(InputError):
        validate_export_inputs("not-an-analysis")  # type: ignore[arg-type]
    with pytest.raises(InputError):
        validate_export_inputs(replace(a1, engine_version="0.0.0"))
    with pytest.raises(InputError):
        validate_export_inputs(a2, r1)
    with pytest.raises(InputError):
        validate_export_inputs(a1, replace(r1, version=RECOMMENDATION_VERSION + ".old"))
