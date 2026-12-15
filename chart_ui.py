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
