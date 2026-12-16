"""Read-only, session-local recommendation controls and filtered review."""

from itertools import islice

import streamlit as st

from table_ui import result_table

from sdqc.models import InputError, Status
from sdqc.recommendations import (
    InterpolationEvidence, MedianEvidence, Recommendation, RecommendationKind as Kind,
    RecommendationMethod as Method, RecommendationResult, estimate_text,
)
from sdqc.session import Session

ABSENT = "No reliable alternative available"
PAGE_SIZE = 50


def _suggestion(note: Recommendation) -> str:
    if note.suggested_value is None:
        return ABSENT
    if note.kind == Kind.ESTIMATE:
        decimal = note.config.analysis.config.columns[0].options.decimal
        return estimate_text(note.suggested_value, decimal)
    return note.suggested_value


def _evidence(note: Recommendation) -> str:
    e = note.evidence
    if isinstance(e, MedianEvidence):
        unit = "reading" if e.eligible_count == 1 else "readings"
        return f"{e.eligible_count} eligible {unit}. {e.eligibility}"
    if isinstance(e, InterpolationEvidence):
        return (f"{e.axis} · target {e.target}. "
                f"Record {e.left.row_number} at {e.left.axis_value} measured {e.left.measurement}. "
                f"Record {e.right.row_number} at {e.right.axis_value} measured {e.right.measurement}.")
    return e


def _type(note: Recommendation) -> str:
    return note.issue_type.value if note.issue_type else "Formatting note"


def _show(result: RecommendationResult, key: str) -> None:
    counts = result.summary
    st.markdown(f"**{counts.total:,} notes** · Formatting {counts.formatting} · "
             f"Estimates {counts.estimates} · Source reviews {counts.source_reviews} · "
             f"Abstentions {counts.abstentions}")
    if not counts.total:
        st.info("No recommendations for the current data and settings.")
        return
    if counts.estimates:
        st.warning(Kind.ESTIMATE.value)
    a, b = st.columns(2)
    issue = a.selectbox(
        "Filter by issue type", ["All", Status.MISSING.value, Status.INVALID.value,
                                 Status.NEEDS_REVIEW.value, "Formatting note"], key=key + "issue",
    )
    method = b.selectbox(
        "Filter by recommendation method",
        ["All", Method.TRIM.value, Method.REVIEW.value, Method.MEDIAN.value, Method.LINEAR.value],
        key=key + "method",
    )

    def matching():
        return (n for n in result.notes if (issue == "All" or _type(n) == issue)
                and (method == "All" or n.method.value == method))

    count = counts.total if issue == method == "All" else sum(1 for _ in matching())
    if not count:
        st.info("No recommendations match these filters.")
        return
    page_key = f"{key}-{issue}-{method}"
    pages = (count + PAGE_SIZE - 1) // PAGE_SIZE
    page = 1
    if pages > 1:
        page = st.number_input("Page", 1, pages, key=page_key + "page", width=180,
                               help=f"Choose page 1 to {pages:,}. Each holds up to {PAGE_SIZE} notes.")
    start = (page - 1) * PAGE_SIZE
    notes = list(islice(matching(), start, start + PAGE_SIZE))
    if count == 1:
        st.caption("One matching recommendation.")
    else:
        st.caption(f"Showing {start + 1}–{start + len(notes)} of {count} matching recommendations.")
    st.caption(f"Page {page:,} of {pages:,} · Filters affect this review only.")
    with st.container(key="note_detail", border=True, gap="small"):
        _detail(notes, f"{page_key}-{page}-detail", start)
    st.markdown("**Recommendations on this page**")
    result_table([{
        "Record": n.row_number, "Column": n.column, "Original value": n.raw,
        "Issue type": _type(n), "Recommendation": n.kind.value,
        "Suggested value": _suggestion(n), "Method": n.method.value,
        "Rationale": n.rationale, "Limitations": n.limitation,
        "Evidence": _evidence(n), "Reason if unavailable": n.abstention_reason or "",
    } for n in notes])


def _detail(notes: list[Recommendation], key: str, start: int) -> None:
    def label(position: int) -> str:
        entry = notes[position - 1]
        return (f"{start + position:,}  ·  Record {entry.row_number:,}  ·  "
                f"{_type(entry)}  ·  {entry.method.value}")

    position = st.selectbox("Inspect recommendation on this page", range(1, len(notes) + 1),
                            format_func=label, key=key)
    note = notes[position - 1]
    st.text(f"Record {note.row_number:,} · {note.column}")
    colors = {Kind.ESTIMATE: "orange", Kind.REVIEW: "violet",
              Kind.FORMAT: "blue", Kind.ABSTAIN: "gray"}
    st.badge(note.kind.value, color=colors[note.kind])
    with st.grid(2, min_column_width=230, gap="small"):
        with st.container(key="note_source", border=True, gap="xsmall"):
            st.markdown(":material/visibility: **Original value**")
            st.text(repr(note.raw))
            st.caption("Empty string" if not note.raw else "Quoted source text")
        with st.container(key="note_proposal", border=True, gap="xsmall"):
            st.markdown(":material/content_copy: **Suggested value**")
            if note.suggested_value is None:
                st.text(ABSENT)
            else:
                st.code(_suggestion(note), language="text", wrap_lines=True)
            st.caption(f"Method · {note.method.value}")
    if note.abstention_reason:
        st.markdown("**Reason for abstention**")
        st.text(note.abstention_reason)
    st.markdown("**Rationale**")
    st.text(note.rationale)
    st.markdown("**Supporting evidence**")
    st.text(_evidence(note))
    st.markdown("**Scientific limitations**")
    st.text(note.limitation)


def _controls(state: Session) -> None:
    key = f"recommend-{state.generation}-{state.revision}-"
    measurements = state.current_analysis.metrics.measurements
    with st.grid(2, min_column_width=300, vertical_alignment="center"):
        formatting = st.checkbox("Include numeric formatting notes", value=True, key=key + "format")
        method = Method(st.radio(
            "Estimation method", [Method.DISABLED.value, Method.MEDIAN.value, Method.LINEAR.value],
            horizontal=True, disabled=not measurements, key=key + "estimate",
        ))
    columns = ()
    if method != Method.DISABLED:
        st.caption("Median needs five evaluated, unflagged readings." if method == Method.MEDIAN
                   else "Interpolation needs an approved increasing axis and two eligible neighbors "
                        "around a single missing measurement.")
        columns = tuple(st.multiselect("Estimate only these measurements", measurements,
                                       key=key + "columns"))
        if not columns:
            if state.recommendation_config is not None:
                state.discard_recommendations()
            st.warning("Choose at least one measurement or return to Disabled.")
            return
    elif not measurements:
        st.caption("Select numeric measurements in researcher settings to enable estimation.")
    config = state.configure_recommendations(method=method, columns=columns, formatting=formatting)
    if st.button("Generate Recommendations", type="primary", key=key + config.fingerprint):
        with st.spinner("Reviewing all records…"):
            state.run_recommendations()
    result = state.current_recommendations
    if result is not None:
        _show(result, key + str(state.recommendation_revision))
    elif state.recommendations_stale:
        st.warning("Previous recommendations cleared. Generate again for these settings.")
    else:
        st.caption("Generate recommendations to review any issues or formatting alternatives.")


def recommendation_panel(state: Session) -> None:
    st.subheader("Correction Recommendations", anchor=False)
    st.markdown("Review and copy suggestions separately. Original observations, counts and "
                "statistics stay unchanged. Estimates require explicit selection.")
    try:
        _controls(state)
    except InputError:
        state.discard_recommendations()
        st.error("Review recommendation settings and confirm the current analysis.")
    except MemoryError:
        state.discard_recommendations()
        st.error("Insufficient memory for recommendations. Try a smaller dataset.")
    except Exception:
        state.discard_recommendations()
        st.error("Review failed. Check your measurement selection and generate again.")
