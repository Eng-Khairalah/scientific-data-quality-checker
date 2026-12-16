"""Responsive chart presentation and safe rendering boundaries."""

import streamlit as st

from table_ui import result_table

from sdqc.models import AnalysisResult, InputError, OutlierCriterionResult
from sdqc.profiler import ColumnType
from sdqc.visualization import WINDOW, distribution_plot, measurement_plot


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


def measurement_panel(result: AnalysisResult, revision: int) -> None:
    st.header("Visualizations")
    if not result.metrics.measurements:
        st.info("No measurement selected. Approve numeric measurements in Settings and run analysis.")
        return
    key = f"chart-{revision}-"
    axis = result.config.axis
    with st.grid(2, min_column_width=230):
        name = st.selectbox("Measurement", result.metrics.measurements, key=key + "column")
        mode = st.segmented_control(
            "Horizontal axis", ["Logical record", "Approved axis"], required=True,
            default="Logical record", disabled=axis is None, key=key + "axis",
        )
    if axis is None:
        st.caption("Choose a numeric or time axis in Settings to enable the second option.")
    else:
        st.text(f"Approved axis · {axis}")
    source_time = True
    if (mode == "Approved axis" and axis is not None
            and result.config.columns[result.dataset.headers.index(axis)].kind == ColumnType.TIME):
        source_time = st.segmented_control(
            "Time labels", ["Source time", "Elapsed"], default="Source time", required=True,
            key=key + "time", help="Keep original timestamps or show time since the window start.",
        ) == "Source time"
    total = len(result.rows)
    first, last = 1, min(WINDOW, total)
    with st.expander("Record range", expanded=total > WINDOW):
        st.caption(f"Inspect any consecutive range up to {WINDOW} records in source order.")
        with st.grid(2, min_column_width=180):
            first = st.number_input("First record", 1, total, key=key + "first")
            length = st.number_input("Window size", 1, last, last, key=key + "length")
        last = min(total, first + length - 1)
    column = result.dataset.headers.index(name)
    series = result.columns[column].series
    st.text(f"Observed measurement · {name}")
    try:
        plot = measurement_plot(result, name, approved_axis=mode == "Approved axis",
                                first=first, last=last, source_time=source_time)
    except Exception:
        st.error("Cannot prepare this chart. Review the values below or select a different range.")
    else:
        st.markdown(f"**Records {first:,}–{last:,} of {total:,}** · {plot.gaps:,} gaps · "
                    f"{plot.flagged:,} of {series.criterion.coverage.flagged:,} suspicious readings in range")
        if plot.notice:
            if plot.axis.startswith(("Elapsed", "Source")):
                st.caption(plot.notice)
            else:
                st.info(plot.notice)
        if plot.figure is not None:
            display_figure(lambda: plot.figure, f"Observed measurements by {plot.axis}. "
                           f"{plot.flagged} suspicious readings and {plot.gaps} gaps in this range.")
            legend = ("Circles are evaluated and unflagged. Diamonds are suspicious. "
                      "Dashed lines mark inclusive limits." if series.criterion.available else
                      "Open squares are unevaluated.")
            st.caption(f"{legend} Gaps represent missing or invalid readings.")
    criterion_details(series.criterion)
    with st.expander("Inspect chart data", expanded=not series.criterion.coverage.finite):
        axis_index = result.dataset.headers.index(axis) if axis is not None else None
        data = []
        for i in range(first - 1, last):
            source = result.dataset.rows[i]
            state = series.states[i]
            status = state.value if state else next(
                issue.category.value for issue in result.rows[i].issues if issue.column == name
            )
            data.append({"Record": i + 1,
                         "Approved position": source[axis_index] if axis_index is not None else "N/A",
                         "Raw reading": source[column], "Evaluation": status})
        result_table(data)
    _distribution(result, name, first, last, key)


def _distribution(result, name, first, last, key):
    st.subheader("Measurement distribution")
    kind = st.segmented_control(
        "Show distribution", ["Off", "Histogram", "Box plot"], required=True,
        default="Off", key=key + "distribution",
    )
    if kind == "Off":
        return
    series = result.columns[result.dataset.headers.index(name)].series
    n = sum(v is not None for v in series.values[first - 1:last])
    st.text(f"{name} · Records {first:,}–{last:,} · {n} finite readings")
    st.caption("Includes flagged and unevaluated observations. Excludes missing and invalid "
               "cells and all estimates. This distribution describes the selected window only.")
    try:
        chart = distribution_plot(result, name, kind, first, last)
    except InputError as exc:
        st.info(str(exc))
        return
    except Exception:
        st.error("Distribution unavailable. Review the original chart data or change the range.")
        return
    if kind == "Box plot":
        st.caption("The box spans the linear quartiles. Whiskers and points are descriptive. "
                   "Only the approved criterion determines a flag.")
    else:
        st.caption("Bar heights count readings in automatically sized intervals.")
    display_figure(lambda: chart, f"{kind} of {n} finite readings in the selected range.")
