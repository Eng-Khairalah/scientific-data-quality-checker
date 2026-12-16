"""Script-free vector SVG graphics derived from canonical SDQC results."""

from __future__ import annotations

from fractions import Fraction
from html import escape
from math import cos, pi, sin
import numpy as np

from .models import AnalysisResult, Evaluation, InputError
from .visualization import (
    INVALID, MISSING, REVIEW, VALID, WINDOW,
    MeasurementPlot, _axis_name, distribution_plot, measurement_plot,
)

_BLUE = "#2259CE"
_TEAL = "#0E7490"
_LINE = "#3B6FB6"
_GRID = "#D7E1EE"
_AXIS = "#48617E"
_TEXT = "#152943"
_MUTED = "#4B637E"
_BOUND = "#B17409"
_UNEVAL = "#4784CC"


def _esc(text: object) -> str:
    return escape(str(text), quote=True)


def _fmt_tick(value: float) -> str:
    if value == 0:
        return "0"
    abs_v = abs(value)
    if abs_v >= 1e6 or abs_v < 1e-4:
        return f"{value:.3e}"
    return f"{value:.6g}"


def render_row_status_svg(result: AnalysisResult) -> str:
    """Render primary row status distribution donut SVG with zero counts supported."""
    m = result.metrics
    total = m.total_rows
    entries = (
        ("Valid", m.valid_rows, VALID),
        ("Missing", m.missing_rows, MISSING),
        ("Invalid", m.invalid_rows, INVALID),
        ("Needs review", m.review_rows, REVIEW),
    )
    cx, cy, r = 92.0, 92.0, 66.0
    stroke_w = 24.0
    parts: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 184" '
        'role="img" aria-label="Primary row status distribution" '
        'style="max-width:100%;height:auto;display:block;">'
    ]
    if total == 0:
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{_GRID}" stroke-width="{stroke_w}"/>'
        )
    else:
        nonzero = [(label, count, color) for label, count, color in entries if count > 0]
        if len(nonzero) == 1:
            parts.append(
                f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
                f'stroke="{nonzero[0][2]}" stroke-width="{stroke_w}"/>'
            )
        else:
            angle = -pi / 2
            for label, count, color in nonzero:
                span = 2.0 * pi * (count / total)
                end = angle + span
                x1, y1 = cx + r * cos(angle), cy + r * sin(angle)
                x2, y2 = cx + r * cos(end), cy + r * sin(end)
                large = 1 if span > pi else 0
                parts.append(
                    f'<path d="M {x1:.2f} {y1:.2f} A {r} {r} 0 {large} 1 {x2:.2f} {y2:.2f}" '
                    f'fill="none" stroke="{color}" stroke-width="{stroke_w}">'
                    f'<title>{_esc(label)}: {count:,} records</title></path>'
                )
                angle = end

    parts.append(
        f'<text x="{cx}" y="{cy - 4}" text-anchor="middle" font-size="18" font-weight="700" '
        f'fill="{_TEXT}">{total:,}</text>'
        f'<text x="{cx}" y="{cy + 14}" text-anchor="middle" font-size="11" '
        f'fill="{_MUTED}">records</text>'
    )
    lx, ly = 186, 36
    for idx, (label, count, color) in enumerate(entries):
        y = ly + idx * 32
        pct = f"{(count / total):.1%}" if total else "N/A"
        parts.append(
            f'<rect x="{lx}" y="{y - 10}" width="12" height="12" rx="3" fill="{color}"/>'
            f'<text x="{lx + 20}" y="{y}" font-size="12" font-weight="600" fill="{_TEXT}">'
            f'{_esc(label)}</text>'
            f'<text x="{lx + 158}" y="{y}" text-anchor="end" font-size="12" fill="{_MUTED}">'
            f'{count:,} ({pct})</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def render_column_issues_svg(result: AnalysisResult, *, max_columns: int = 12) -> tuple[str, int, int]:
    """Render stacked cell issues by source column with distinct patterns."""
    total_cols = len(result.columns)
    cols = result.columns[:max_columns]
    shown = len(cols)
    if not result.metrics.total_issues:
        svg = (
            '<div class="chart-empty">No cell-level quality issues detected under the current settings.</div>'
        )
        return svg, shown, total_cols

    row_h = 28
    top_pad, bottom_pad = 30, 34
    left_pad, right_pad = 152, 26
    width = 620
    plot_w = width - left_pad - right_pad
    height = top_pad + max(shown, 1) * row_h + bottom_pad
    max_val = max((c.missing + c.invalid + c.suspicious for c in cols), default=0)
    scale_max = max(max_val, 1)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'role="img" aria-label="Cell issues by original column" '
        'style="max-width:100%;height:auto;display:block;">',
        '<defs>'
        f'<pattern id="pat-miss" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<rect width="6" height="6" fill="{MISSING}" fill-opacity="0.22"/>'
        f'<line x1="0" y1="0" x2="0" y2="6" stroke="{MISSING}" stroke-width="2.5"/></pattern>'
        f'<pattern id="pat-inv" width="6" height="6" patternUnits="userSpaceOnUse">'
        f'<rect width="6" height="6" fill="{INVALID}" fill-opacity="0.20"/>'
        f'<path d="M0,0 L6,6 M6,0 L0,6" stroke="{INVALID}" stroke-width="1.4"/></pattern>'
        f'<pattern id="pat-rev" width="6" height="6" patternUnits="userSpaceOnUse">'
        f'<rect width="6" height="6" fill="{REVIEW}" fill-opacity="0.22"/>'
        f'<circle cx="3" cy="3" r="1.4" fill="{REVIEW}"/></pattern>'
        '</defs>',
    ]
    # Legend at top
    legend_items = (
        ("Missing", MISSING, "url(#pat-miss)"),
        ("Invalid", INVALID, "url(#pat-inv)"),
        ("Suspicious", REVIEW, "url(#pat-rev)"),
    )
    lx = left_pad
    for label, stroke_c, fill_p in legend_items:
        parts.append(
            f'<rect x="{lx}" y="6" width="12" height="12" rx="2" fill="{fill_p}" '
            f'stroke="{stroke_c}" stroke-width="1"/>'
            f'<text x="{lx + 17}" y="16" font-size="11" fill="{_TEXT}">{label}</text>'
        )
        lx += 96

    # Grid ticks
    ticks = sorted({0, scale_max, max(1, scale_max // 2)})
    for t in ticks:
        tx = left_pad + (t / scale_max) * plot_w
        parts.append(
            f'<line x1="{tx:.1f}" y1="{top_pad}" x2="{tx:.1f}" y2="{height - bottom_pad}" '
            f'stroke="{_GRID}" stroke-width="1"/>'
            f'<text x="{tx:.1f}" y="{height - 14}" text-anchor="middle" font-size="10.5" fill="{_MUTED}">{t:,}</text>'
        )
    parts.append(
        f'<text x="{left_pad + plot_w / 2:.1f}" y="{height - 2}" text-anchor="middle" '
        f'font-size="10.5" fill="{_MUTED}">Cell issues</text>'
    )

    for idx, col in enumerate(cols, 1):
        y = top_pad + (idx - 1) * row_h + 4
        bar_h = 18
        label = _axis_name(col.name, idx)
        parts.append(
            f'<text x="{left_pad - 8}" y="{y + 13}" text-anchor="end" font-size="11" fill="{_TEXT}">'
            f'{label}</text>'
        )
        cur_x = float(left_pad)
        for cat, count, stroke_c, fill_p in (
            ("Missing", col.missing, MISSING, "url(#pat-miss)"),
            ("Invalid", col.invalid, INVALID, "url(#pat-inv)"),
            ("Suspicious", col.suspicious, REVIEW, "url(#pat-rev)"),
        ):
            if count <= 0:
                continue
            w = max(2.0, (count / scale_max) * plot_w)
            parts.append(
                f'<rect x="{cur_x:.1f}" y="{y}" width="{w:.1f}" height="{bar_h}" '
                f'fill="{fill_p}" stroke="{stroke_c}" stroke-width="1">'
                f'<title>{_esc(col.name)} · {cat}: {count:,}</title></rect>'
            )
            cur_x += w

    parts.append("</svg>")
    return "".join(parts), shown, total_cols


def render_measurement_trend_svg(
    result: AnalysisResult,
    name: str,
    *,
    approved_axis: bool = False,
    first: int = 1,
    last: int | None = None,
    source_time: bool = True,
) -> tuple[str, MeasurementPlot]:
    """Build static SVG trend chart using the canonical measurement_plot coordinates and bounds."""
    plot = measurement_plot(
        result, name, approved_axis=approved_axis, first=first, last=last, source_time=source_time,
    )
    if plot.figure is None:
        msg = _esc(plot.notice or "Chart unavailable for the selected window.")
        return f'<div class="chart-empty">{msg}</div>', plot

    fig = plot.figure
    line_trace = fig.data[0]
    x_vals = list(line_trace.x)
    y_vals = list(line_trace.y)
    bounds = [float(s.y0) for s in fig.layout.shapes]

    finite_y = [float(v) for v in y_vals if v is not None]
    all_y = finite_y + bounds
    y_min, y_max = min(all_y), max(all_y)
    if y_min == y_max:
        pad_y = max(abs(y_min) * 0.1, 1.0)
        y_min -= pad_y
        y_max += pad_y
    else:
        pad_y = (y_max - y_min) * 0.1
        y_min -= pad_y
        y_max += pad_y

    x_min, x_max = float(min(x_vals)), float(max(x_vals))
    if x_min == x_max:
        pad_x = max(abs(x_min) * 0.1, 0.5)
        x_min -= pad_x
        x_max += pad_x
    else:
        pad_x = (x_max - x_min) * 0.04
        x_min -= pad_x
        x_max += pad_x

    width, height = 760, 290
    left, right, top, bottom = 74, 24, 30, 54
    pw = width - left - right
    ph = height - top - bottom

    def sx(x: float) -> float:
        return left + ((float(x) - x_min) / (x_max - x_min)) * pw

    def sy(y: float) -> float:
        return top + ph - ((float(y) - y_min) / (y_max - y_min)) * ph

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="Observed trend for {_esc(name)}" '
        'style="max-width:100%;height:auto;display:block;">'
    ]
    # Grid and Y ticks
    for step in range(5):
        frac = step / 4.0
        yv = y_min + frac * (y_max - y_min)
        yp = sy(yv)
        parts.append(
            f'<line x1="{left}" y1="{yp:.1f}" x2="{width - right}" y2="{yp:.1f}" '
            f'stroke="{_GRID}" stroke-width="1"/>'
            f'<text x="{left - 8}" y="{yp + 4:.1f}" text-anchor="end" font-size="10.5" fill="{_MUTED}">'
            f'{_esc(_fmt_tick(yv))}</text>'
        )
    # X ticks from figure layout if supplied, else 5 spaced ticks
    xaxis = fig.layout.xaxis
    if xaxis.tickmode == "array" and xaxis.tickvals is not None and xaxis.ticktext is not None:
        for xv, xt in zip(xaxis.tickvals, xaxis.ticktext):
            xp = sx(xv)
            label = str(xt).replace("<br>", " ")
            parts.append(
                f'<line x1="{xp:.1f}" y1="{top}" x2="{xp:.1f}" y2="{top + ph}" '
                f'stroke="{_GRID}" stroke-width="1"/>'
                f'<text x="{xp:.1f}" y="{top + ph + 16}" text-anchor="middle" font-size="10" fill="{_MUTED}">'
                f'{_esc(label)}</text>'
            )
    else:
        span_x = [float(v) for v in x_vals]
        t_min, t_max = min(span_x), max(span_x)
        if t_min == t_max:
            tick_xs = [t_min]
        elif len(x_vals) <= 5 and plot.axis == "Logical record":
            tick_xs = span_x
        else:
            tick_xs = [t_min + i * (t_max - t_min) / 4.0 for i in range(5)]
        for xv in tick_xs:
            xp = sx(xv)
            lbl = str(int(round(xv))) if plot.axis == "Logical record" else _fmt_tick(xv)
            parts.append(
                f'<line x1="{xp:.1f}" y1="{top}" x2="{xp:.1f}" y2="{top + ph}" '
                f'stroke="{_GRID}" stroke-width="1"/>'
                f'<text x="{xp:.1f}" y="{top + ph + 16}" text-anchor="middle" font-size="10.5" fill="{_MUTED}">'
                f'{_esc(lbl)}</text>'
            )
    # Axes frame & titles
    parts.append(
        f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="none" stroke="{_AXIS}" stroke-width="1"/>'
        f'<text x="{left + pw / 2:.1f}" y="{height - 8}" text-anchor="middle" font-size="11" fill="{_TEXT}">'
        f'{_esc(plot.axis)}</text>'
        f'<text x="16" y="{top + ph / 2:.1f}" text-anchor="middle" font-size="11" fill="{_TEXT}" '
        f'transform="rotate(-90 16 {top + ph / 2:.1f})">Observed value</text>'
    )
    # Inclusive bound lines
    for b in bounds:
        yb = sy(b)
        parts.append(
            f'<line x1="{left}" y1="{yb:.1f}" x2="{width - right}" y2="{yb:.1f}" '
            f'stroke="{_BOUND}" stroke-width="1.8" stroke-dasharray="6,4">'
            f'<title>Criterion bound: {_esc(b)}</title></line>'
        )
    # Disconnected polyline segments across genuine missing/invalid gaps
    segment: list[str] = []
    for xv, yv in zip(x_vals, y_vals):
        if yv is None:
            if len(segment) >= 2:
                parts.append(
                    f'<polyline fill="none" stroke="{_LINE}" stroke-width="2" '
                    f'points="{" ".join(segment)}"/>'
                )
            segment = []
        else:
            segment.append(f"{sx(xv):.1f},{sy(yv):.1f}")
    if len(segment) >= 2:
        parts.append(
            f'<polyline fill="none" stroke="{_LINE}" stroke-width="2" points="{" ".join(segment)}"/>'
        )
    # Markers (Unflagged circle, Unevaluated open square, Suspicious diamond)
    legend_entries: list[tuple[str, str]] = []
    for trace in fig.data[1:]:
        tname = trace.name
        legend_entries.append((tname, trace.marker.color))
        for xv, yv, cd in zip(trace.x, trace.y, trace.customdata):
            xp, yp = sx(xv), sy(yv)
            tip = f"Record {cd[0]} | Position {cd[1]} | Reading {cd[2]} ({tname})"
            if tname == "Suspicious":
                r = 6.5
                pts = f"{xp:.1f},{yp - r:.1f} {xp + r:.1f},{yp:.1f} {xp:.1f},{yp + r:.1f} {xp - r:.1f},{yp:.1f}"
                parts.append(
                    f'<polygon points="{pts}" fill="{REVIEW}" stroke="#FFFFFF" stroke-width="1">'
                    f'<title>{_esc(tip)}</title></polygon>'
                )
            elif tname == "Unevaluated":
                s = 8.0
                parts.append(
                    f'<rect x="{xp - s / 2:.1f}" y="{yp - s / 2:.1f}" width="{s}" height="{s}" '
                    f'fill="none" stroke="{_UNEVAL}" stroke-width="2">'
                    f'<title>{_esc(tip)}</title></rect>'
                )
            else:
                parts.append(
                    f'<circle cx="{xp:.1f}" cy="{yp:.1f}" r="4.2" fill="{VALID}" stroke="#FFFFFF" stroke-width="0.8">'
                    f'<title>{_esc(tip)}</title></circle>'
                )
    # Top legend
    lx = left
    for tname, color in legend_entries:
        if tname == "Suspicious":
            parts.append(
                f'<polygon points="{lx + 6},6 {lx + 12},12 {lx + 6},18 {lx},12" fill="{color}"/>'
            )
        elif tname == "Unevaluated":
            parts.append(
                f'<rect x="{lx + 1}" y="7" width="10" height="10" fill="none" stroke="{color}" stroke-width="2"/>'
            )
        else:
            parts.append(f'<circle cx="{lx + 6}" cy="12" r="4.5" fill="{color}"/>')
        parts.append(
            f'<text x="{lx + 18}" y="16" font-size="11" fill="{_TEXT}">{_esc(tname)}</text>'
        )
        lx += 110
    if bounds:
        parts.append(
            f'<line x1="{lx}" y1="12" x2="{lx + 16}" y2="12" stroke="{_BOUND}" '
            'stroke-width="2" stroke-dasharray="5,3"/>'
            f'<text x="{lx + 22}" y="16" font-size="11" fill="{_TEXT}">Inclusive bounds</text>'
        )
    parts.append("</svg>")
    return "".join(parts), plot


def _linear_quartile(ordered: list[float], q: float) -> float:
    idx_f = (len(ordered) - 1) * q
    lo = int(idx_f)
    rem = idx_f - lo
    if rem == 0 or lo + 1 >= len(ordered):
        return ordered[lo]
    return float(Fraction(ordered[lo]) * (1 - Fraction(rem)) + Fraction(ordered[lo + 1]) * Fraction(rem))


def render_distribution_svg(
    result: AnalysisResult,
    name: str,
    kind: str,
    first: int,
    last: int,
) -> str:
    """Render descriptive Histogram or Box plot SVG using canonical distribution rules."""
    try:
        distribution_plot(result, name, kind, first, last)
    except InputError as exc:
        return f'<div class="chart-empty">{_esc(str(exc))}</div>'

    series = result.columns[result.dataset.headers.index(name)].series
    values = [float(v) for v in series.values[first - 1:last] if v is not None]
    width, height = 620, 210
    left, right, top, bottom = 60, 22, 20, 44
    pw = width - left - right
    ph = height - top - bottom
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{_esc(kind)} for {_esc(name)}" '
        'style="max-width:100%;height:auto;display:block;">'
    ]

    if kind == "Histogram":
        counts, edges = np.histogram(values, bins="auto")
        max_count = max(int(c) for c in counts) if len(counts) else 1
        x_min, x_max = float(edges[0]), float(edges[-1])
        if x_min == x_max:
            x_min -= 0.5
            x_max += 0.5
        for step in range(4):
            yv = max_count * step / 3.0
            yp = top + ph - (yv / max_count) * ph
            parts.append(
                f'<line x1="{left}" y1="{yp:.1f}" x2="{width - right}" y2="{yp:.1f}" stroke="{_GRID}"/>'
                f'<text x="{left - 8}" y="{yp + 4:.1f}" text-anchor="end" font-size="10.5" fill="{_MUTED}">'
                f'{_esc(_fmt_tick(yv))}</text>'
            )
        for i, c in enumerate(counts):
            x0 = left + ((float(edges[i]) - x_min) / (x_max - x_min)) * pw
            x1 = left + ((float(edges[i + 1]) - x_min) / (x_max - x_min)) * pw
            bw = max(2.0, x1 - x0 - 2.0)
            bh = (int(c) / max_count) * ph
            yp = top + ph - bh
            parts.append(
                f'<rect x="{x0 + 1:.1f}" y="{yp:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
                f'fill="{_BLUE}" fill-opacity="0.82" stroke="#FFFFFF" stroke-width="0.8">'
                f'<title>[{_esc(_fmt_tick(float(edges[i])))}, {_esc(_fmt_tick(float(edges[i + 1])))}]: {int(c)}</title></rect>'
            )
        for step in range(5):
            xv = x_min + step * (x_max - x_min) / 4.0
            xp = left + (step / 4.0) * pw
            parts.append(
                f'<text x="{xp:.1f}" y="{top + ph + 16}" text-anchor="middle" font-size="10.5" fill="{_MUTED}">'
                f'{_esc(_fmt_tick(xv))}</text>'
            )
        parts.append(
            f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="none" stroke="{_AXIS}"/>'
            f'<text x="{left + pw / 2:.1f}" y="{height - 6}" text-anchor="middle" font-size="11" fill="{_TEXT}">'
            f'Observed value (window records {first:,}–{last:,})</text>'
        )
    else:
        ordered = sorted(values)
        vmin, vmax = ordered[0], ordered[-1]
        q1 = _linear_quartile(ordered, 0.25)
        med = _linear_quartile(ordered, 0.50)
        q3 = _linear_quartile(ordered, 0.75)
        pad = (vmax - vmin) * 0.08 if vmax > vmin else 1.0
        x_min, x_max = vmin - pad, vmax + pad

        def sx(val: float) -> float:
            return left + ((val - x_min) / (x_max - x_min)) * pw

        cy = top + ph * 0.44
        box_h = 44.0
        x_lo, x_q1, x_med, x_q3, x_hi = sx(vmin), sx(q1), sx(med), sx(q3), sx(vmax)
        parts.append(
            f'<line x1="{x_lo:.1f}" y1="{cy:.1f}" x2="{x_q1:.1f}" y2="{cy:.1f}" stroke="{_AXIS}" stroke-width="2"/>'
            f'<line x1="{x_q3:.1f}" y1="{cy:.1f}" x2="{x_hi:.1f}" y2="{cy:.1f}" stroke="{_AXIS}" stroke-width="2"/>'
            f'<line x1="{x_lo:.1f}" y1="{cy - 12:.1f}" x2="{x_lo:.1f}" y2="{cy + 12:.1f}" stroke="{_AXIS}" stroke-width="2"/>'
            f'<line x1="{x_hi:.1f}" y1="{cy - 12:.1f}" x2="{x_hi:.1f}" y2="{cy + 12:.1f}" stroke="{_AXIS}" stroke-width="2"/>'
            f'<rect x="{x_q1:.1f}" y="{cy - box_h / 2:.1f}" width="{max(2.0, x_q3 - x_q1):.1f}" height="{box_h}" '
            f'fill="{_TEAL}" fill-opacity="0.22" stroke="{_TEAL}" stroke-width="2">'
            f'<title>Q1={_esc(_fmt_tick(q1))}, Median={_esc(_fmt_tick(med))}, Q3={_esc(_fmt_tick(q3))}</title></rect>'
            f'<line x1="{x_med:.1f}" y1="{cy - box_h / 2:.1f}" x2="{x_med:.1f}" y2="{cy + box_h / 2:.1f}" '
            f'stroke="{_BLUE}" stroke-width="2.5"/>'
        )
        for v in ordered:
            parts.append(
                f'<circle cx="{sx(v):.1f}" cy="{cy + box_h / 2 + 16:.1f}" r="3.2" '
                f'fill="{_BLUE}" fill-opacity="0.75"><title>{_esc(_fmt_tick(v))}</title></circle>'
            )
        for step in range(5):
            xv = x_min + step * (x_max - x_min) / 4.0
            xp = left + (step / 4.0) * pw
            parts.append(
                f'<text x="{xp:.1f}" y="{top + ph + 16}" text-anchor="middle" font-size="10.5" fill="{_MUTED}">'
                f'{_esc(_fmt_tick(xv))}</text>'
            )
        parts.append(
            f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="none" stroke="{_AXIS}"/>'
            f'<text x="{left + pw / 2:.1f}" y="{height - 6}" text-anchor="middle" font-size="11" fill="{_TEXT}">'
            f'Observed value (window records {first:,}–{last:,})</text>'
        )

    parts.append("</svg>")
    return "".join(parts)
