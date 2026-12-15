"""Small read-only Streamlit view over a completed analysis."""

from itertools import islice

import streamlit as st

from sdqc.models import AnalysisResult
from sdqc.session import Session
from sdqc.visualization import column_issues, row_distribution
from chart_ui import criterion_range, display_figure

PREVIEW = 10


def _number(value: float | None) -> str:
    return "N/A" if value is None else str(value)


def statistics_panel(result: AnalysisResult) -> None:
    st.header("Statistical Analysis")
    if not result.metrics.measurements:
        st.markdown("Select numeric measurements in Settings to compare the two groups.")
        return
    groups, criteria = [], []
    for column in result.columns:
        if column.series is None:
            continue
        c = column.series.criterion
        criteria.append({
            "Column": column.name, "Method": c.method.value,
            "Status": "Available" if c.available else c.unavailable.value,
            "Finite": c.coverage.finite, "Evaluated": c.coverage.evaluated,
            "Flagged": c.coverage.flagged, "Unevaluated": c.coverage.unevaluated,
            "Lower": _number(c.lower), "Upper": _number(c.upper),
            "Q1": _number(c.q1), "Q3": _number(c.q3), "IQR": _number(c.iqr),
            "Multiplier": _number(c.multiplier), "Source or note": c.note,
        })
        stats = column.statistics
        for label, group in (("All finite", stats.all_finite),
                             ("Evaluated and unflagged", stats.evaluated_unflagged)):
            groups.append({
                "Column": column.name, "Group": label, "Count": group.count,
                "Mean": _number(group.mean), "Minimum": _number(group.minimum),
                "Maximum": _number(group.maximum),
            })
    st.markdown("**Measurement statistics**")
    st.caption("All finite includes flagged and unevaluated readings. The second group "
               "includes only readings screened and within the inclusive bounds.")
    st.dataframe(groups, hide_index=True, width="stretch")
    st.markdown("**Applied criteria**")
    st.dataframe(criteria, hide_index=True, width="stretch")


def overview(result: AnalysisResult, *, visible: bool) -> None:
    m = result.metrics
    st.header("Overview")
    st.markdown(f"**{m.total_rows:,}** logical records  ·  **{m.total_columns}** columns  ·  "
                f"**{len(m.measurements)}** selected for measurement  ·  Engine {result.engine_version}")
    with st.grid(3, min_column_width=170, key="totals"):
        st.metric("Valid rows", m.valid_rows, border=True)
        st.metric("Affected rows", m.affected_rows, border=True)
        st.metric("Cell issues", m.total_issues, border=True)
    st.caption("Each row has one primary status. A single affected row can have several cell issues.")
    if visible:
        with st.grid(2, min_column_width=320, key="distributions"):
            with st.container(border=True):
                st.subheader("Primary row status")
                display_figure(lambda: row_distribution(result), "Primary statuses of all records")
                st.markdown(f":green[●] Valid **{m.valid_rows:,}**  ·  "
                            f":orange[▲] Missing **{m.missing_rows:,}**  ·  "
                            f":red[×] Invalid **{m.invalid_rows:,}**  ·  "
                            f":violet[◆] Needs review **{m.review_rows:,}**")
            with st.container(border=True):
                st.subheader("Issues by column")
                if m.total_issues:
                    start = 0
                    if m.total_columns > 8:
                        page = st.pagination((m.total_columns + 7) // 8, max_visible_pages=5,
                                             key=f"columns-{st.session_state.session.revision}")
                        start = (page - 1) * 8
                    display_figure(lambda: column_issues(result, start),
                                   "Cell issues by original column number")
                else:
                    st.success("No issues detected under these settings.")
                st.markdown(f":orange[╱] Missing **{m.missing_cells:,}**  ·  "
                            f":red[×] Invalid **{m.invalid_cells:,}**  ·  "
                            f":violet[•] Suspicious **{m.suspicious_cells:,}**")
                st.caption("Totals for all columns. C1 is the first column in the file.")
    with st.expander("Cell counts by column"):
        st.dataframe([
            {"Index": f"C{i}", "Column": col.name, "Missing": col.missing,
             "Invalid": col.invalid, "Suspicious": col.suspicious}
            for i, col in enumerate(result.columns, 1)
        ], hide_index=True, width="stretch")
    cov = m.coverage
    st.subheader("Evaluation coverage")
    st.markdown(f"**{cov.evaluated:,}** of **{cov.finite:,}** finite readings evaluated  ·  "
                f"**{cov.unevaluated:,}** unevaluated")
    if cov.fraction is not None:
        st.progress(cov.fraction)
    if m.measurements:
        st.dataframe([{
            "Measurement": c.name, "Criterion": c.series.criterion.method.value,
            "Inclusive range": criterion_range(c.series.criterion),
            "Evaluated": c.series.criterion.coverage.evaluated,
            "Unevaluated": c.series.criterion.coverage.unevaluated,
        } for c in result.columns if c.series], hide_index=True, width="stretch")
    for note in result.limitations:
        st.text(note)


def issues_panel(result: AnalysisResult) -> None:
    st.header("Quality Issues")
    m = result.metrics
    st.markdown("**Review individual records**")
    st.caption(f"First {min(PREVIEW, m.total_rows)} of {m.total_rows} records in source order.")
    st.dataframe([
        {"Record": row.row_number, "Primary status": row.status.value,
         "Issues": len(row.issues)} for row in result.rows[:PREVIEW]
    ], hide_index=True, width="stretch")
    if m.total_issues:
        st.caption(f"First {min(PREVIEW, m.total_issues)} of {m.total_issues} cell issues.")
        st.dataframe([
            {"Record": i.row_number, "Column": i.column, "Original value": i.raw,
             "Category": i.category.value, "Rule": i.rule, "Reason": i.reason}
            for i in islice(result.issues(), PREVIEW)
        ], hide_index=True, width="stretch")
    else:
        st.caption("No issues detected under these settings.")


def analysis_panel(state: Session) -> None:
    # A completed run increments revision. Keep the next click bound to the
    # same widget while the file generation and effective settings are stable.
    key = f"run-{state.generation}-{state.config.fingerprint}"
    if st.button("Run Analysis", type="primary", key=key, on_click=_open_overview):
        with st.spinner("Checking all records…"):
            state.run_analysis()
    result = state.current_analysis
    if result is not None:
        st.success("Analysis complete. Open Overview to review the current results.")
    elif state.stale:
        st.warning("Previous results cleared. Run analysis again for these settings.")
    else:
        st.caption("Run analysis to check all records with the current settings.")


def _open_overview() -> None:
    st.session_state.workspace = st.session_state.section = "Overview"
