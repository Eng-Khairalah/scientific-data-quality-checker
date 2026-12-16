"""Bounded Plotly figures from the canonical analysis, independent of Streamlit."""

from dataclasses import dataclass
from html import escape
from math import isfinite
from unicodedata import category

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


def _time_ticks(x, labels):
    """Select actual source positions and keep offsets and subsecond digits intact."""
    ticks = [0]
    if len(x) > 1:
        middle = min(range(len(x)), key=lambda i: abs(x[i] - x[-1] / 2))
        if .32 <= x[middle] / x[-1] <= .68:
            ticks.append(middle)
        ticks.append(len(x) - 1)

    def lines(stamp):
        # prepare_axis has already checked the ISO grammar and time basis.
        parts = []
        if len(stamp) >= 10 and stamp[4] == "-":
            parts.append(stamp[:10])
            stamp = stamp[11:]
        zone = ""
        if stamp.endswith("Z"):
            stamp, zone = stamp[:-1], "Z"
        elif len(stamp) >= 11 and stamp[-6] in "+-":
            stamp, zone = stamp[:-6], stamp[-6:]
        if stamp:
            parts.append(stamp[:8])
            if len(stamp) > 8:
                parts.append(stamp[8:])
        if zone:
            if zone == "Z":
                parts[-1] += zone
            else:
                parts.append(zone)
        return "<br>".join(parts)

    return dict(tickmode="array", tickvals=[x[i] for i in ticks],
                ticktext=[lines(labels[i]) for i in ticks], tickfont_size=12)


def measurement_plot(
    result: AnalysisResult, name: str, *, approved_axis: bool = False,
    first: int = 1, last: int | None = None, source_time: bool = True,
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
    ticks = {}
    if source_time and title.startswith("Elapsed"):
        ticks = _time_ticks(x, labels)
        title = "Source date" if title == "Elapsed days" else "Source time"
    grid = "rgba(120,144,172,0.23)"
    fig.update_xaxes(title=title, gridcolor=grid, automargin=True, **ticks, range=[x[0] - pad, x[-1] + pad], nticks=5,
                     tickformat="d" if title == "Logical record" else None,
                     dtick=1 if title == "Logical record" and len(x) < 5 else None)
    fig.update_yaxes(title="Observed value", automargin=True, gridcolor=grid)
    fig.update_layout(
        height=415, margin=dict(l=8, r=18, t=18, b=12), hovermode="closest",
        legend=dict(orientation="h", y=1.02, yanchor="bottom", font_size=14),
        font_size=14, showlegend=True, dragmode="zoom",
    )
    return MeasurementPlot(fig, first, last, flags, gaps, title, notice)


def row_distribution(result: AnalysisResult) -> go.Figure:
    """Four mutually exclusive primary statuses, including zero counts."""
    m = result.metrics
    chart = go.Figure(go.Pie(
        values=[m.valid_rows, m.missing_rows, m.invalid_rows, m.review_rows],
        labels=["Valid", "Missing", "Invalid", "Needs review"], sort=False, hole=.72,
        direction="clockwise", marker_colors=[VALID, MISSING, INVALID, REVIEW],
        textinfo="none", hovertemplate="%{label} · %{value} records<extra></extra>",
    ))
    chart.add_annotation(x=.5, y=.5, text=f"<b>{m.total_rows:,}</b><br>records",
                         showarrow=False, font_size=17)
    chart.update_layout(showlegend=False, height=234, margin=dict(t=6, b=6, l=6, r=6))
    return chart


def _axis_name(name: str, number: int) -> str:
    """Truncate before HTML encoding. Identify abbreviated labels by source position."""
    raw = name[:16]
    visible = "".join(" " if category(c).startswith("C") else c for c in raw)
    clean = " ".join(visible.split())
    if clean != name:
        clean = f"{clean[:11]}… ({number})"
    return escape(clean, quote=False).replace("$", "&#36;")


def column_issues(result: AnalysisResult, start: int = 0) -> go.Figure:
    """Use stable column numbers on narrow axes. The adjacent table lists names."""
    if not 0 <= start < len(result.columns):
        raise InputError("Choose a column range in the current file.")
    columns = result.columns[start:start + 8]
    ids = [f"C{i}" for i in range(start + 1, start + 1 + len(columns))]
    names = [_axis_name(c.name, i) for i, c in enumerate(columns, start + 1)]
    chart = go.Figure()
    for label, color, pattern in (("Missing", MISSING, "/"), ("Invalid", INVALID, "x"),
                                  ("Suspicious", REVIEW, ".")):
        chart.add_bar(
            x=[getattr(c, label.lower()) for c in columns],
            y=ids, customdata=names,
            orientation="h", name=label, marker_color=color, marker_pattern_shape=pattern,
            hovertemplate="%{customdata} · " + label + " %{x}<extra></extra>",
        )
    chart.update_layout(
        height=max(234, 36 * len(columns) + 62), margin=dict(t=8, b=8, l=4, r=12),
        barmode="stack", bargap=.42, showlegend=False, font_size=14,
        yaxis=dict(autorange="reversed", type="category", automargin=True, tickmode="array",
                   tickvals=ids, ticktext=names, tickfont_size=13, ticklabelstandoff=6),
        xaxis=dict(title="Cell issues", rangemode="tozero", minallowed=0, tickformat=",d",
                   nticks=5, gridcolor="rgba(120,144,172,0.24)",
                   dtick=1 if max(c.missing + c.invalid + c.suspicious for c in columns) < 6 else None),
    )
    return chart


def distribution_plot(result: AnalysisResult, name: str, kind: str, first: int, last: int):
    """Descriptive view of one bounded sample, independent of screening and estimates."""
    if name not in result.metrics.measurements or kind not in ("Histogram", "Box plot"):
        raise InputError("Choose an approved measurement and distribution.")
    if not 1 <= first <= last <= len(result.rows) or last - first >= WINDOW:
        raise InputError(f"Choose up to {WINDOW} consecutive records.")
    series = result.columns[result.dataset.headers.index(name)].series
    values = [v for v in series.values[first - 1:last] if v is not None]
    if len(values) < 4 or len(set(values)) < 2:
        raise InputError("Choose at least four finite readings with two distinct values.")
    if not _safe_scale(values):
        raise InputError("Scale unsuitable for a distribution. Inspect the raw values instead.")
    fig = go.Figure()
    if kind == "Histogram":
        fig.add_histogram(
            x=values, histfunc="count", marker_color="#327BCC",
            hovertemplate="Interval %{x}<br>Readings %{y}<extra></extra>",
        )
        fig.update_yaxes(title="Reading count", rangemode="tozero", minallowed=0,
                         dtick=1 if len(values) < 10 else None)
    else:
        fig.add_box(
            x=values, orientation="h", quartilemethod="linear", boxpoints="all",
            pointpos=-1.4, jitter=0, name="Observed", marker_color="#327BCC",
        )
        fig.update_yaxes(showticklabels=False)
    fig.update_xaxes(title="Observed value", nticks=5, automargin=True)
    fig.update_layout(
        showlegend=False, height=300, bargap=.08, font_size=14,
        margin=dict(l=10, r=18, t=15, b=12), dragmode="zoom",
    )
    return fig
