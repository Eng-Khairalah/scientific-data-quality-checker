"""Responsive chart presentation and safe rendering boundaries."""

import streamlit as st

from sdqc.models import OutlierCriterionResult


def criterion_range(criterion: OutlierCriterionResult) -> str:
    if not criterion.available:
        return criterion.unavailable.value
    return f"[{criterion.lower}, {criterion.upper}]"


def display_figure(build, description: str) -> None:
    """Keep the canonical tables available if Plotly construction or conversion fails."""
    try:
        st.plotly_chart(
            build(), width="stretch", alt=description, theme="streamlit",
            config={"displaylogo": False, "scrollZoom": False,
                    "modeBarButtonsToRemove": ["toImage", "select2d", "lasso2d"]},
        )
    except Exception:
        st.error("Chart unavailable. Inspect the values in the table or try a smaller range.")


def criterion_details(c: OutlierCriterionResult) -> None:
    """Share exact criterion evidence between statistics and the selected plot."""
    coverage = c.coverage
    st.markdown(f"**{c.method.value}** · {criterion_range(c)} · "
                f"{coverage.evaluated:,} of {coverage.finite:,} finite readings evaluated · "
                f"{coverage.unevaluated:,} unevaluated")
    if c.q1 is not None:
        spread = "N/A" if c.iqr is None else str(c.iqr)
        st.markdown(f"Q1 **{c.q1}** · Q3 **{c.q3}** · IQR **{spread}** · Multiplier {c.multiplier}")
    if c.note:
        st.text(f"Source or note · {c.note}")
    if not c.available:
        st.warning(c.reason)
