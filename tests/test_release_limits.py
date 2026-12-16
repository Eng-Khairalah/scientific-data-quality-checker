"""T02/T12/T15. Exercise real limits independently without persisting a dataset."""

import csv
from hashlib import sha256
from io import StringIO

import pytest

from sdqc.loader import load_csv
from sdqc.models import InputError
from sdqc.reporting import HtmlReportConfig, MAX_EXPORT_BYTES, ReportDetailLevel
from sdqc.session import Session


def completed(raw):
    state = Session()
    state.replace("limits.csv", raw)
    state.parse()
    state.profile()
    state.configure()
    state.run_analysis()
    return state


def test_one_below_each_input_limit_preserves_every_record_and_unicode_byte():
    prefix = b"\xef\xbb\xbfid,note\r\n001,\"" + "Δ🧪\r\n".encode()
    raw = prefix + b"x" * (19_999_999 - len(prefix) - 1) + b'"'
    data = load_csv("large.csv", raw)
    assert data.fingerprint == sha256(raw).hexdigest()
    assert data.rows[0][1].startswith("Δ🧪\r\n")
    assert len(data.rows[0][1].encode()) == len(raw) - len(b'\xef\xbb\xbfid,note\r\n001,""')
    rows = load_csv("tall.csv", b'x\n"first\nrecord"\n' + b"0\n" * 99_998)
    assert rows.shape == (99_999, 1) and rows.rows[-1] == ("0",)
    wide = b",".join(str(i).encode() for i in range(99)) + b"\n" + b"," * 98
    assert load_csv("wide.csv", wide).shape == (1, 99)


@pytest.mark.parametrize("delta", [-1, 0, 1])
def test_exact_generated_csv_byte_boundaries(delta):
    # Amplify a synthetic long name via one canonical missing reason per row.
    assert MAX_EXPORT_BYTES == 134_217_728
    name = b"H" * 32768
    header = name + b",v,quality_status,quality_reasons\r\n"
    record = b",a,MISSING," + name + b": MISSING - Blank cell.\r\n"
    rows, extra = divmod(MAX_EXPORT_BYTES + delta - len(header), len(record))
    state = completed(name + b",v\n,a" + b"x" * extra + b"\n" + b",a\n" * (rows - 1))
    if delta > 0:
        with pytest.raises(InputError, match="No partial download"):
            state.prepare_csv()
        assert state.current_csv is None and not state.can_export
        return
    item = state.prepare_csv()
    assert item.record_count == rows and item.size_bytes == MAX_EXPORT_BYTES + delta
    assert item.content.startswith(header) and item.content.endswith(record)


def test_oversized_html_retires_prior_preparation_and_preserves_session():
    state = completed(b"H" * 150_000 + b",v\n" + b",a\n" * 500)
    summary = HtmlReportConfig(detail_level=ReportDetailLevel.SUMMARY, include_charts=False)
    state.configure_html(summary)
    old = state.prepare_report()
    state.configure_html(HtmlReportConfig(include_charts=False))
    with pytest.raises(InputError, match="No partial download"):
        state.prepare_report()
    assert not state.can_export and state.current_report is None
    with pytest.raises(InputError, match="expired"):
        state.download(old)
    state.configure_html(summary)
    assert state.prepare_report().total_issues == 500


def test_dense_issues_and_repeated_preparations_preserve_all_reasons():
    raw = b"one,two,three,four,five\n" + b",,,,\n" * 10_000
    state = completed(raw)
    original = state.current_analysis
    assert original.metrics.total_issues == 50_000 and original.metrics.affected_rows == 10_000
    state.configure_recommendations()
    assert state.run_recommendations().summary.total == 50_000
    report = state.prepare_report()
    assert report.total_recommendations == 50_000 and report.included_issues == 500
    for _ in range(2):
        state.run_analysis()
        assert state.current_analysis == original
        item = state.prepare_csv()
        with pytest.raises(InputError, match="expired"):
            state.download(report)
        stream = csv.reader(StringIO(state.download(item).decode(), newline=""))
        assert len(next(stream)) == 7
        count = 0
        for row in stream:
            assert row[:-2] == [""] * 5 and row[-2] == "MISSING"
            assert row[-1].count("MISSING - Blank cell.") == 5
            count += 1
        assert count == 10_000 and state.source.raw == raw
