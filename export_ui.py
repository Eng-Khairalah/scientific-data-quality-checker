"""Native export controls. Prepare and deliver only the current session's outputs."""

from dataclasses import replace

import streamlit as st

from scope_ui import show_exclusions
from sdqc.models import InputError
from sdqc.profiler import ColumnType
from sdqc.reporting import (
    MAX_REPORT_DETAIL_LIMIT, CsvExportConfig, HtmlReportConfig, ReportDetailLevel,
    resolve_annotation_columns,
)
from sdqc.session import Session
from sdqc.visualization import WINDOW

SEPARATORS = {"Source delimiter": None, "Comma": ",", "Semicolon": ";", "Tab": "\t"}


def _deliver(state: Session, item, label: str, mime: str) -> None:
    # Streamlit invokes the callable on request. Do not read st.session_state on that thread.
    filename = state.delivery_name(item)
    st.download_button(
        label, data=lambda: state.download(item), file_name=filename,
        mime=mime, on_click="ignore", icon=":material/download:",
        type="primary", width="stretch",
    )
    st.text(f"{filename} · {item.size_bytes:,} bytes")


def _csv_panel(state: Session, key: str) -> None:
    data = state.current_analysis.dataset
    names, renamed = resolve_annotation_columns(data.headers)
    st.subheader(":material/table_view: Annotated CSV")
    st.markdown("All original records and fields in source order, plus primary status and "
                "every issue reason. No estimates or formatting suggestions.")
    st.caption(f"{len(data.rows):,} records · {len(data.headers)} original columns + 2 annotations")
    st.markdown(f"Added columns · `{names[0]}` and `{names[1]}`")
    for old, new in renamed:
        st.info(f"Name collision · `{old}` was renamed to `{new}` in the annotation.")
    prior = state.csv_config
    with st.expander("CSV options"):
        separator = st.selectbox(
            "Export delimiter", list(SEPARATORS),
            index=list(SEPARATORS.values()).index(prior.delimiter), key=key + "separator",
        )
        bom = st.checkbox("Include UTF-8 BOM", prior.include_bom, key=key + "bom")
        st.caption("Changing the export format leaves the input and analysis unchanged.")
    state.configure_csv(CsvExportConfig(SEPARATORS[separator], bom))
    st.warning("Excel may run formula-like text even in quoted fields. Import the CSV as "
               "text and set every column to Text to preserve identifiers and values.")
    if st.button("Prepare CSV", key=key + "csv", icon=":material/table_view:", width="stretch"):
        with st.spinner("Preparing all records…"):
            state.prepare_csv()
    item = state.current_csv
    if item:
        risk = item.formula_risk
        if risk.has_risk:
            st.warning(f"{risk.flagged_cells:,} possible formula triggers · "
                       f"{risk.original_flagged_cells:,} in source fields including headers · "
                       f"{risk.annotation_flagged_cells:,} in annotations. Values are unchanged.")
        else:
            st.caption("No common formula prefixes detected. This check cannot guarantee safety.")
        dialect = next(k for k, v in SEPARATORS.items() if v == item.delimiter)
        st.caption(f"{item.encoding.upper()} · {dialect} · CRLF · {item.quoting}")
        _deliver(state, item, "Download annotated CSV", "text/csv")


def _chart_options(state: Session, config: HtmlReportConfig, key: str) -> HtmlReportConfig:
    result = state.current_analysis
    names, total = result.metrics.measurements, result.metrics.total_rows
    if not config.include_charts or not names:
        return config
    label = f"First {min(len(names), config.max_chart_measurements)} in source order"
    options = [None, *names]
    target = st.selectbox(
        "Trend measurements", options, index=options.index(config.chart_measurement),
        format_func=lambda name: label if name is None else f"Column · {name}",
        key=key + "measurement",
    )
    first = st.number_input("First chart record", 1, total, config.chart_first, key=key + "start")
    limit = min(WINDOW, total)
    length = st.number_input(
        "Records per chart", 1, limit, min(limit, (config.chart_last or total) - config.chart_first + 1),
        key=key + "length",
    )
    last = min(first + length - 1, total)
    st.caption(f"Charts cover records {first:,}–{last:,} of {total:,}. "
               "Statistics and quality counts always cover the full file.")
    axis = result.config.axis
    approved = st.checkbox("Use approved axis", config.chart_approved_axis,
                           disabled=axis is None, key=key + "axis")
    source = True
    if approved and axis is not None:
        st.text(axis)
        if result.config.columns[result.dataset.headers.index(axis)].kind == ColumnType.TIME:
            source = st.checkbox("Use source timestamps", config.chart_source_time, key=key + "time")
    histogram = st.checkbox("Histogram", config.include_histogram, key=key + "histogram")
    box = st.checkbox("Box plot", config.include_boxplot, key=key + "box")
    return replace(config, chart_measurement=target, chart_first=first, chart_last=last,
                   chart_approved_axis=approved, chart_source_time=source,
                   include_histogram=histogram, include_boxplot=box)


def _html_panel(state: Session, key: str) -> None:
    st.subheader(":material/description: HTML report")
    st.markdown("A standalone, printable report with settings, criteria, quality counts and "
                "both statistical groups. Open offline in a browser.")
    notes = state.current_recommendations
    if notes is not None:
        st.caption(f"Separate recommendations · {notes.summary.total:,} notes · "
                   f"{notes.summary.estimates:,} estimates")
    elif state.recommendations_stale:
        st.warning("Previous recommendations expired. Only the status will be included until "
                   "you regenerate them in Correction Recommendations.")
    else:
        st.caption("Recommendations have not been generated. The report will state this.")
    prior = state.html_config
    mode = st.segmented_control(
        "Report detail", [level.value for level in ReportDetailLevel],
        default=prior.detail_level.value, required=True, key=key + "detail",
    )
    detailed = mode == ReportDetailLevel.DETAILED
    if detailed:
        st.caption("Includes an original preview of up to 10 records × 8 columns. "
                   "Detail tables start at record 1 in source order.")
    else:
        st.caption("Omits record previews and individual issue, row and recommendation entries. "
                   "Charts can still reveal observations.")
    with st.expander("Report options"):
        entries = prior.max_rows
        if detailed:
            entries = st.number_input("Maximum entries per detail table", 1, MAX_REPORT_DETAIL_LIMIT,
                                      entries, key=key + "limit")
        charts = st.checkbox("Include scientific charts", prior.include_charts, key=key + "charts")
        config = replace(prior, detail_level=ReportDetailLevel(mode), include_charts=charts,
                         max_issues=entries, max_rows=entries, max_recommendations=entries)
        config = _chart_options(state, config, key)
    state.configure_html(config)
    if detailed:
        st.caption(f"Up to {entries:,} issues, {entries:,} row statuses and {entries:,} notes. "
                   "Any omissions are listed in the report.")
    if st.button("Prepare HTML report", key=key + "html", icon=":material/description:", width="stretch"):
        with st.spinner("Preparing the offline report…"):
            state.prepare_report()
    report = state.current_report
    if report:
        st.caption(f"Included · {report.included_issues:,}/{report.total_issues:,} issues · "
                   f"{report.included_rows:,}/{report.total_rows:,} rows · "
                   f"{report.included_recommendations:,}/{report.total_recommendations:,} notes")
        _deliver(state, report, "Download HTML report", "text/html")
    st.caption("To save a PDF, open the HTML report and choose Print → Save as PDF.")


def export_panel(state: Session) -> None:
    result = state.current_analysis
    if result is None:
        if state.stale:
            st.warning("Downloads cleared. Review the changed settings and run analysis again.")
        elif state.dataset and state.dataset.rows:
            st.info("Review Column Profile & Settings and select Run Analysis to prepare downloads.")
        else:
            st.info("Choose a CSV with observations in Upload & Preview to begin.")
        return
    show_exclusions(result.profiles, result.metrics.measurements)
    st.text(f"{result.dataset.source.name} · {result.metrics.total_rows:,} records · "
            f"{result.metrics.affected_rows:,} affected · {result.metrics.total_issues:,} cell issues")
    st.caption("Prepared in this local session. Downloads may contain sensitive data. "
               "Changing settings retires affected downloads. View filters do not limit exports.")
    with st.grid(2, min_column_width=365, vertical_alignment="top"):
        for render, name in ((_csv_panel, "csv"), (_html_panel, "html")):
            with st.container(border=True, key="export_" + name, gap="small"):
                try:
                    render(state, f"export-{state.revision}-")
                except MemoryError:
                    st.error("Insufficient memory. Reduce report detail or upload a smaller file.")
                except InputError as error:
                    st.error("Review the export options and prepare again.")
                    st.text(str(error))
                except Exception:
                    st.error("Unable to prepare this download. Retry, review settings or choose another file.")
