"""Bounded Plotly figures from the canonical analysis, independent of Streamlit."""

from dataclasses import dataclass
from math import isfinite

import plotly.graph_objects as go

from .axis import prepare_axis
from .models import AnalysisResult, Evaluation, InputError

WINDOW = 500
VALID = "#00875A"
MISSING = "#B17409"
INVALID = "#D74545"
REVIEW = "#8B5CF6"


@dataclass(frozen=True, slots=True)
class MeasurementPlot:
    figure: go.Figure | None
    first: int
    last: int
    flagged: int
    gaps: int
    axis: str
    notice: str


def _safe_scale(values: list[float]) -> bool:
    """Leave headroom for browser range expansion and linear tick calculations."""
    if any(not isfinite(v) or v and not 1e-100 <= abs(v) <= 1e100 for v in values):
        return False
    ordered = sorted(set(values))
    return all(b - a > max(abs(a), abs(b)) * 1e-12 for a, b in zip(ordered, ordered[1:]))


def _coordinates(result: AnalysisResult, records: range, approved: bool):
    if approved and result.config.axis is not None:
        axis = prepare_axis(result)
        if not axis.reason:
            positions = axis.positions[records.start - 1:records.stop - 1]
            if axis.basis == "numeric":
                if _safe_scale(positions):
                    return positions, [str(v) for v in positions], "Approved numeric axis", ""
            else:
                # Subtract integer coordinates before converting. JS Date can lose microseconds.
                days = axis.basis == "calendar days"
                unit = "days" if days else "seconds"
                x = tuple((v - positions[0]) / (1 if days else 1_000_000) for v in positions)
                if all(a < b for a, b in zip(x, x[1:])) and _safe_scale(x):
                    stamps = [result.dataset.rows[r - 1][axis.index].strip() for r in records]
                    return x, stamps, f"Elapsed {unit}", (
                        f"From {stamps[0]} in this window · {axis.basis}. Hover for source times."
                    )
        reason = axis.reason or "Axis positions are too close or extreme for this scale."
    else:
        reason = "No approved axis." if approved else ""
    return tuple(records), [str(r) for r in records], "Logical record", (
        f"{reason} Showing logical record numbers instead." if reason else ""
    )


def measurement_plot(
    result: AnalysisResult, name: str, *, approved_axis: bool = False,
    first: int = 1, last: int | None = None,
) -> MeasurementPlot:
    """Display consecutive observed records only. Never bridge a gap or sample flags."""
    if name not in result.metrics.measurements:
        raise InputError("Choose an approved measurement.")
    if last is None:
        last = min(first + WINDOW - 1, len(result.rows))
    if not 1 <= first <= last <= len(result.rows) or last - first >= WINDOW:
        raise InputError(f"Choose an ordered range of up to {WINDOW} records.")
    series = result.columns[result.dataset.headers.index(name)].series
    criterion = series.criterion
    y = series.values[first - 1:last]
    states = series.states[first - 1:last]
    records = range(first, last + 1)
    flags = states.count(Evaluation.FLAGGED)
    gaps = y.count(None)
    if gaps == len(y):
        return MeasurementPlot(None, first, last, flags, gaps, "",
                               "No finite measurements in this range. Review the records or settings.")
    bounds = tuple(dict.fromkeys((criterion.lower, criterion.upper))) if criterion.available else ()
    if not _safe_scale([v for v in (*y, *bounds) if v is not None]):
        return MeasurementPlot(None, first, last, flags, gaps, "",
                               "Readings or bounds are too extreme or close for reliable plotting. "
                               "Inspect the values in the table or narrow the range.")
    x, labels, title, notice = _coordinates(result, records, approved_axis)
    fig = go.Figure()
    fig.add_scatter(
        x=x, y=y, mode="lines", line=dict(color="#5883BD", width=2, simplify=False),
        connectgaps=False, hoverinfo="skip", showlegend=False, name="Observed series",
    )
    # No untrusted markup in traces. Column names and notes belong in the text view.
    for state, label, color, symbol in (
        (Evaluation.UNFLAGGED, "Unflagged", VALID, "circle"),
        (criterion.unavailable, "Unevaluated", "#4784CC", "square-open"),
        (Evaluation.FLAGGED, "Suspicious", REVIEW, "diamond"),
    ):
        if state is None or state not in states:
            continue
        indices = [i for i, s in enumerate(states) if s is state]
        fig.add_scatter(
            x=[x[i] for i in indices], y=[y[i] for i in indices], name=label,
            customdata=[(records[i], labels[i], str(y[i])) for i in indices],
            mode="markers", marker=dict(color=color, symbol=symbol,
                                        size=14 if state is Evaluation.FLAGGED else 9,
                                        line=dict(width=2 if symbol == "square-open" else 0)),
            hovertemplate="Record %{customdata[0]}<br>Position %{customdata[1]}"
                          "<br>Reading %{customdata[2]}<extra>" + label + "</extra>",
        )
    for bound in bounds:
        fig.add_hline(y=bound, line=dict(color="#B17409", width=2, dash="dash"), layer="below")
    # Include missing endpoints even when Plotly would otherwise trim the x domain.
    pad = (x[-1] - x[0]) * 0.05 if len(x) > 1 else max(abs(x[0]) * .05, .5)
    fig.update_xaxes(title=title, range=[x[0] - pad, x[-1] + pad], nticks=5,
                     tickformat="d" if title == "Logical record" else None,
                     dtick=1 if title == "Logical record" and len(x) < 5 else None)
    fig.update_yaxes(title="Observed value", automargin=True)
    fig.update_layout(
        height=400, margin=dict(l=12, r=18, t=16, b=18), hovermode="closest",
        legend=dict(orientation="h", y=-.24, yanchor="top", font_size=13),
        font_size=14, showlegend=True, dragmode="zoom",
    )
    return MeasurementPlot(fig, first, last, flags, gaps, title, notice)
