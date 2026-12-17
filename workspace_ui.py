"""Native navigation and file context. Never put dataset values in URLs or HTML."""

from pathlib import Path

import streamlit as st

from sdqc import APP_MILESTONE
from sdqc.session import Session

SECTIONS = {
    "Upload": "Upload & Preview",
    "Settings": "Column Profile & Settings",
    "Overview": "Overview",
    "Issues": "Quality Issues",
    "Statistics": "Statistical Analysis",
    "Charts": "Visualizations",
    "Recommendations": "Correction Recommendations",
    "Reports": "Reports & Export",
}


# The native radio group keeps a single keyboard selection across all three sections.
ICONS = {
    "Upload": "upload_file", "Settings": "tune",
    "Overview": "dashboard", "Issues": "fact_check",
    "Statistics": "analytics", "Charts": "show_chart",
    "Recommendations": "lightbulb", "Reports": "description",
}


def _label(section: str) -> str:
    return f":material/{ICONS[section]}: {SECTIONS[section]}"


def _sync(source: str, target: str) -> None:
    st.session_state[target] = st.session_state[source]


def navigation():
    """The compact tab strip remains accessible with the sidebar collapsed."""
    st.html(Path(__file__).with_name("workspace.css"))
    with st.sidebar:
        st.html(f"""
            <div class="sdqc-brand">
              <span aria-hidden="true"><i></i><i></i><i></i></span>SDQC <small>{APP_MILESTONE}</small>
            </div>
        """)
        st.html('<div class="sdqc-group">Data</div>')
        st.pills(
            "Workspace", list(SECTIONS), format_func=_label, default="Upload",
            label_visibility="collapsed", width="stretch",
            required=True, key="section", on_change=_sync, args=("section", "workspace"),
        )
    with st.container(key="product", horizontal=True, vertical_alignment="center",
                      horizontal_alignment="distribute", gap="small"):
        st.title("Scientific Data Quality Checker", anchor=False, width="content")
        st.markdown(":material/contrast: Theme in ⋮ menu", width="content")
    return st.tabs(list(SECTIONS), key="workspace", on_change=_sync, args=("workspace", "section"))


def show_state(state: Session) -> None:
    with st.sidebar:
        with st.container(key="dataset", border=True, gap="xsmall"):
            st.markdown(":material/database: **Current dataset**")
            _dataset(state)
        st.markdown(":material/lock: Local session · Read-only")
        with st.expander("Quick guide"):
            st.markdown(
                "1. Choose a CSV or sample in **Upload**.\n"
                "2. Check types and choose measurements in **Settings**.\n"
                "3. Run analysis to review the results.\n"
                "4. Generate separate recommendations if needed."
            )
            st.markdown("5. Prepare files in **Reports & Export** and download them locally.")
            st.markdown("Use the main menu to switch between System, Light and Dark.")


def _dataset(state: Session) -> None:
    if state.dataset is None:
        st.markdown("No dataset loaded")
    else:
        data = state.dataset
        if state.config is not None:
            st.text(data.source.name)
        else:
            st.markdown("Check the file in **Upload**.")
        st.markdown(f"{len(data.rows):,} records · {len(data.headers)} columns")
        if not data.rows:
            st.badge("Header only", color="orange")
        elif state.analysis_available:
            st.badge("Analysis complete", icon=":material/check_circle:", color="green")
            if state.current_recommendations:
                st.badge(f"{state.current_recommendations.summary.total:,} recommendations", color="blue")
            elif state.recommendations_stale:
                st.badge("Recommendations outdated", color="orange")
            else:
                st.badge("Recommendations pending", color="gray")
        elif state.config is None:
            st.badge("Review settings", color="red")
        elif state.stale:
            st.badge("Reanalysis required", color="orange")
        elif st.session_state.workspace == "Upload" and not state.config.measurements:
            st.badge("Review column types", color="blue")
        else:
            st.badge("Ready for analysis", color="green")
