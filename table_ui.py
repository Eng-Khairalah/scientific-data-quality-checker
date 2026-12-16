"""Presentation rules for generated result fields. Raw headers never select a renderer."""

import streamlit as st

from sdqc.models import Evaluation, Status
from sdqc.visualization import INVALID, MISSING, REVIEW, VALID

_STATUS = {
    Status.VALID.value: VALID, Status.MISSING.value: MISSING,
    Status.INVALID.value: INVALID, Status.NEEDS_REVIEW.value: REVIEW,
    "Formatting note": "#327BCC",
    Evaluation.UNFLAGGED.value: VALID, Evaluation.FLAGGED.value: REVIEW,
}
_WIDTHS = {
    "Column": 150, "Measurement": 155, "Group": 226, "Evidence": 360,
    "Reason": 360, "All reasons": 480, "Rationale": 330, "Limitations": 330,
    "Original value": 146, "Raw reading": 155, "Approved position": 236,
    "Reason if unavailable": 320, "Recommendation": 325, "Suggested value": 218,
    "Inclusive range": 154, "Rule": 164, "Method": 175,
    "Source or note": 300, "Criterion": 166, "Suggested type": 158, "Approved type": 155,
}
_NUMERIC_TEXT = {"Mean", "Minimum", "Maximum", "Lower", "Upper", "Q1", "Q3",
                 "Multiplier", "IQR", "Coverage", "Conversion"}


def _options(name: str):
    col = st.column_config
    if name == "Record":
        return col.NumberColumn(width=86, pinned=True, format="%d")
    if name in {"Category", "Primary status", "Issue type", "Evaluation"}:
        return col.MultiselectColumn(
            width=230 if name == "Evaluation" else 168, options=list(_STATUS),
            color=[color + "33" for color in _STATUS.values()], disabled=True,
        )
    if name in _NUMERIC_TEXT:
        return col.TextColumn(width=114, alignment="right")
    return col.Column(width=_WIDTHS.get(name))


def result_table(rows: list[dict]) -> None:
    """Keep all original values in the supplied bounded records, including blanks."""
    options = {name: _options(name) for name in rows[0]} if rows else {}
    st.dataframe(rows, hide_index=True, width="stretch", row_height=41, column_config=options)
