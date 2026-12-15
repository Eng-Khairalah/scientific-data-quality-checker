"""Small read-only Streamlit view over a completed analysis."""

from itertools import islice

import streamlit as st

from sdqc.models import AnalysisResult
from sdqc.session import Session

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


def overview(result: AnalysisResult) -> None:
    m = result.metrics
    st.header("Overview")
    st.caption(f"Engine {result.engine_version} · {m.total_rows:,} records · "
               f"{m.total_columns} columns · {len(m.measurements)} measurements")
    a, b, c = st.columns(3)
    a.metric("Valid rows", m.valid_rows)
    b.metric("Affected rows", m.affected_rows)
    c.metric("Cell issues", m.total_issues)
    st.write(f"Primary row status · VALID {m.valid_rows} · INVALID {m.invalid_rows} · "
             f"MISSING {m.missing_rows} · NEEDS_REVIEW {m.review_rows}")
    st.write(f"Cells · Missing {m.missing_cells} · Invalid {m.invalid_cells} · "
             f"Suspicious {m.suspicious_cells}")
    if m.measurements:
        cov = m.coverage
        st.write(f"Outlier checks · {cov.evaluated} of {cov.finite} finite readings evaluated "
                 f"· {cov.unevaluated} unevaluated")
    for note in result.limitations:
        st.text(note)

    with st.expander("Cell counts by column"):
        st.dataframe([
            {"Column": col.name, "Missing": col.missing, "Invalid": col.invalid,
             "Suspicious": col.suspicious} for col in result.columns
        ], hide_index=True, width="stretch")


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
