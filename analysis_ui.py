"""Analysis action, dashboard and read-only comparison of canonical summaries."""

import streamlit as st

from sdqc.models import AnalysisResult
from sdqc.session import Session
from sdqc.visualization import column_issues, row_distribution
from chart_ui import criterion_details, criterion_range, display_figure


def _number(value: float | None) -> str:
    return "N/A" if value is None else str(value)


def statistics_panel(result: AnalysisResult, *, visible: bool) -> None:
    st.header("Statistical Analysis")
    if not result.metrics.measurements:
        st.markdown("Select numeric measurements in Settings to compare the two groups.")
        return
    selected = []
    if visible:
        selected = st.multiselect(
            "Compare measurements", result.metrics.measurements, placeholder="All measurements",
            key=f"compare-{st.session_state.session.revision}",
        )
    groups, criteria = [], []
    for column in result.columns:
        if column.series is None or selected and column.name not in selected:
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
                "Maximum": _number(group.maximum), "Limitation": group.limitation,
            })
    st.markdown("**A · All finite** includes suspicious and unevaluated readings. "
                "**B · Evaluated and unflagged** includes only readings checked and within limits.")
    st.caption("Both groups exclude missing cells, invalid text and estimates. "
               "N/A indicates an unavailable result. Compare values only in compatible units.")
    st.dataframe(groups, hide_index=True, width="stretch")
    st.subheader("Applied criteria")
    for entry in criteria:
        count, finite = entry["Evaluated"], entry["Finite"]
        entry["Coverage"] = f"{count} / {finite}" if finite else "N/A"
    st.dataframe(criteria, hide_index=True, width="stretch")
    if visible:
        for column in result.columns:
            if column.series and (not selected or column.name in selected):
                with st.container(border=True):
                    st.text(column.name)
                    for label, group in (("A", column.statistics.all_finite),
                                         ("B", column.statistics.evaluated_unflagged)):
                        st.markdown(f"**{label}** · n = {group.count:,} · Mean **{_number(group.mean)}** "
                                    f"· Min {_number(group.minimum)} · Max {_number(group.maximum)}")
                        if group.limitation:
                            st.text(group.limitation)
                    criterion_details(column.series.criterion)


def _percent(count: int, total: int) -> str:
    if not total:
        return "N/A"
    rounded = f"{count / total:.1%}"
    if count and rounded == "0.0%":
        return "<0.1%"
    if count < total and rounded == "100.0%":
        return ">99.9%"
    return rounded


def overview(result: AnalysisResult, *, visible: bool) -> None:
    m = result.metrics
    cov = m.coverage
    st.header("Overview")
    st.markdown(f":material/table_chart: **{m.total_rows:,}** logical records  ·  "
                f"**{m.total_columns}** columns  ·  **{len(m.measurements)}** measurements  ·  "
                f"Engine {result.engine_version}")
    with st.grid(4, min_column_width=145, gap="small", key="totals"):
        for key, label, count, icon in (
            ("valid", "Valid records", m.valid_rows, "check_circle"),
            ("affected", "Affected records", m.affected_rows, "error"),
            ("issues", "Cell issues", m.total_issues, "fact_check"),
        ):
            with st.container(key="summary_" + key, border=True, gap="xxsmall"):
                st.metric(f":material/{icon}: {label}", count)
                if key == "issues":
                    st.caption("Across all columns")
                else:
                    st.caption(f"{_percent(count, m.total_rows)} of {m.total_rows:,} records")
        with st.container(key="coverage", border=True, gap="xxsmall"):
            st.markdown(":material/track_changes: Coverage")
            st.markdown(f"**{_percent(cov.evaluated, cov.finite)}**")
            st.caption(f"{cov.evaluated:,} of {cov.finite:,} finite")
    st.caption("Each record has one primary status and can have several cell issues.")
    if visible:
        with st.grid(2, min_column_width=320, key="distributions"):
            with st.container(border=True):
                st.subheader("Primary row status")
                display_figure(lambda: row_distribution(result), "Primary statuses of all records")
                st.markdown(f":green[●] Valid **{m.valid_rows:,}**  ·  "
                            f":orange[▲] Missing **{m.missing_rows:,}**  ·  "
                            f":red[×] Invalid **{m.invalid_rows:,}**  ·  "
                            f":violet[◆] Needs review **{m.review_rows:,}**")
                st.caption("A row can be valid even when a reading was unevaluated.")
            with st.container(border=True):
                st.subheader("Issues by column")
                if m.total_issues:
                    start = 0
                    if m.total_columns > 8:
                        page = st.pagination((m.total_columns + 7) // 8, max_visible_pages=5,
                                             key=f"columns-{st.session_state.session.revision}")
                        start = (page - 1) * 8
                    display_figure(lambda: column_issues(result, start),
                                   "Cell issues by source column")
                else:
                    st.success("No issues detected under these settings.")
                st.markdown(f":orange[╱] Missing **{m.missing_cells:,}**  ·  "
                            f":red[×] Invalid **{m.invalid_cells:,}**  ·  "
                            f":violet[•] Suspicious **{m.suspicious_cells:,}**")
                st.caption("Totals cover all columns. Expand the table for full names.")
    with st.expander("Cell counts by column"):
        st.dataframe([
            {"Index": i, "Column": col.name, "Missing": col.missing,
             "Invalid": col.invalid, "Suspicious": col.suspicious}
            for i, col in enumerate(result.columns, 1)
        ], hide_index=True, width="stretch")
        if visible:
            for i, col in enumerate(result.columns, 1):
                st.text(f"{i} · {col.name!r}")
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


def analysis_panel(state: Session, feedback) -> None:
    # A completed run increments revision. Keep the next click bound to the
    # same widget while the file generation and effective settings are stable.
    key = f"run-{state.generation}-{state.config.fingerprint}"
    if st.button("Run Analysis", type="primary", key=key, on_click=_open_overview):
        with feedback.container():
            try:
                with st.spinner("Checking all records…"):
                    state.run_analysis()
            except MemoryError:
                state.invalidate()
                st.error("Insufficient memory. Open Upload and choose a smaller file.")
                return
            except Exception:
                state.invalidate()
                st.error("Analysis failed. Open Settings, confirm the rules and run again.")
                return
    result = state.current_analysis
    if result is not None:
        st.success("Analysis complete. Open Overview to review the current results.")
    elif state.stale:
        st.warning("Previous results cleared. Run analysis again for these settings.")
    else:
        st.caption("Run analysis to check all records with the current settings.")


def _open_overview() -> None:
    st.session_state.workspace = st.session_state.section = "Overview"
