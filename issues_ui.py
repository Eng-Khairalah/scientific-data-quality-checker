"""T07 read-only issue search and complete row review, with bounded pages."""

from dataclasses import dataclass
from itertools import islice

import streamlit as st

from scope_ui import show_exclusions
from table_ui import result_table

from chart_ui import criterion_range
from sdqc.models import AnalysisResult, QualityIssue, Status

SIZE = 10


@dataclass(frozen=True)
class Filters:
    column: str | None = None
    status: str | None = None
    category: str | None = None
    record: int | None = None
    search: str = ""

    def rows(self, result: AnalysisResult):
        rows = result.rows if self.record is None else result.rows[self.record - 1:self.record]
        return (r for r in rows if not self.status or r.status.value == self.status)

    def issues(self, result: AnalysisResult):
        query = self.search.casefold()
        for row in self.rows(result):
            for issue in row.issues:
                if self.column is not None and issue.column != self.column:
                    continue
                if self.category and issue.category.value != self.category:
                    continue
                if query and not any(query in text.casefold() for text in (
                    issue.raw, issue.column, issue.reason, issue.rule,
                )):
                    continue
                yield issue


def _clear(keys):
    for key in keys:
        st.session_state.pop(key, None)


def _controls(result: AnalysisResult, prefix: str) -> Filters | None:
    fields = [prefix + key for key in ("column", "status", "type", "record", "search")]
    pages = [prefix + "issues", prefix + "rows"]
    reset = dict(on_change=_clear, args=(pages,))
    st.caption("Filters combine with AND. Row results use primary status and record only, "
               "so you can always read every reason for a matching row.")
    with st.grid(3, min_column_width=190):
        column = st.selectbox("Column", result.dataset.headers, index=None,
                              placeholder="All columns", key=fields[0], **reset)
        status = st.selectbox("Primary row status", [s.value for s in Status], index=None,
                              placeholder="All statuses", key=fields[1], **reset)
        category = st.selectbox("Issue category", [s.value for s in Status if s != Status.VALID],
                                index=None, placeholder="All categories", key=fields[2], **reset)
    with st.grid(3, min_column_width=190, vertical_alignment="bottom"):
        record = st.text_input("Logical record", placeholder=f"1–{len(result.rows):,}",
                               key=fields[3], **reset).strip()
        query = st.text_input("Search issues", placeholder="Value, column, rule or reason",
                              key=fields[4], **reset)
        st.button("Reset filters", on_click=_clear, args=(fields + pages,), key=prefix + "clear")
    if record and (not record.isascii() or not record.isdecimal() or len(record) > 6
                   or not 1 <= int(record) <= len(result.rows)):
        st.error(f"Enter a whole record number from 1 to {len(result.rows):,} or clear the field.")
        return None
    return Filters(column, status, category, int(record) if record else None, query)


def _offset(label: str, count: int, total: int, key: str) -> int:
    pages = (count + SIZE - 1) // SIZE
    page = st.pagination(pages, key=key, max_visible_pages=5) if pages > 1 else 1
    where = f"  ·  Page {page:,} of {pages:,}" if pages else ""
    st.markdown(f"**{label}**  ·  {count:,} of {total:,}{where}")
    return (page - 1) * SIZE


def _cell(i: QualityIssue):
    return {"Record": i.row_number, "Column": i.column, "Original value": i.raw,
            "Category": i.category.value, "Rule": i.rule, "Reason": i.reason,
            "Inclusive range": criterion_range(i.criterion) if i.criterion else "N/A"}


def issues_panel(result: AnalysisResult, *, visible: bool, revision: int) -> None:
    st.header("Quality Issues")
    if visible:
        show_exclusions(result.profiles, result.metrics.measurements)
    prefix = f"review-{revision}-"
    filters = _controls(result, prefix) if visible else Filters()
    if filters is None:
        return
    total = result.metrics.total_issues
    count = total if filters == Filters() else sum(1 for _ in filters.issues(result))
    start = _offset("Matching cell issues", count, total, prefix + "issues")
    if count:
        issues = list(islice(filters.issues(result), start, start + SIZE))
        result_table([_cell(i) for i in issues])
        if visible:
            with st.expander("Read full issues on this page"):
                st.caption("Quoted values preserve spaces and line breaks. '' is an empty cell.")
                for issue in issues:
                    st.text(f"Record {issue.row_number} · {issue.column!r} · {issue.category.value}")
                    st.text(f"Original value {issue.raw!r}\n{issue.rule} · {issue.reason}")
                    if issue.criterion:
                        st.text(f"Range {criterion_range(issue.criterion)} · {issue.criterion.note}")
    elif not total:
        st.success("No issues detected under these settings.")
    else:
        st.markdown("No matching issues. Clear a filter or use **Reset filters**.")

    rows = (len(result.rows) if filters.status is None and filters.record is None
            else sum(1 for _ in filters.rows(result)))
    start = _offset("Row results", rows, len(result.rows), prefix + "rows")
    if not rows:
        st.markdown("No records match that primary status and record number.")
        return
    entries = list(islice(filters.rows(result), start, start + SIZE))
    result_table([
        {"Record": row.row_number, "Primary status": row.status.value, "Issues": len(row.issues),
         "All reasons": " | ".join(f"{i.column} · {i.category.value} · {i.reason}" for i in row.issues)}
        for row in entries
    ])
    if visible:
        st.subheader("Record details")
        record = st.selectbox("Inspect record", [r.row_number for r in entries], index=0,
                              key=f"{prefix}detail-{start}")
        row = result.rows[record - 1]
        st.markdown(f"**{row.status.value}** · {len(row.issues)} cell issues")
        for i in row.issues:
            st.text(f"{i.column!r} · {i.raw!r} · {i.category.value} · {i.rule} · {i.reason}")
            if i.criterion:
                st.text(f"Inclusive range {criterion_range(i.criterion)} · {i.criterion.note}")
        with st.expander("Original record"):
            for name, value in zip(result.dataset.headers, result.dataset.rows[record - 1]):
                st.text(f"{name!r} = {value!r}")
