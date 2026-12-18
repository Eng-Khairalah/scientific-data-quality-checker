"""Local CSV intake, researcher review and quality analysis. All private state is session-local."""

import streamlit as st
from starlette.formparsers import MultiPartParser

from analysis_ui import analysis_panel, overview, statistics_panel
from export_ui import export_panel
from issues_ui import issues_panel
from chart_ui import measurement_panel
from intake_ui import parse_source, select_source
from workspace_ui import navigation, show_state
from recommendation_ui import recommendation_panel
from review_ui import review_settings
from sdqc import APP_MILESTONE, APP_VERSION
from sdqc.models import InputError
from sdqc.session import Session


def _prepare(state: Session, upload, settings, summary) -> None:
    """Always mount intake and settings. Streamlit removes skipped file widgets."""
    panel = upload
    try:
        with upload:
            st.header("Upload & Preview")
            if not select_source(state):
                return
            data = parse_source(state)
            if not data.rows:
                return
        panel = settings
        with settings:
            st.header("Column Profile & Settings")
            review_settings(state, data)
            analysis_panel(state, summary)
    except MemoryError:
        state.invalidate()
        panel.error("Insufficient memory. Choose a smaller file and try again.")
    except InputError as error:
        state.invalidate()
        panel.error("Review your settings or choose another file.")
        panel.text(str(error))
    except Exception:
        state.invalidate()
        panel.error("Unable to prepare this file. Check the CSV and its parsing options.")


def workspace(state: Session) -> None:
    upload, settings, summary, issues, stats, charts, notes, reports = navigation()
    _prepare(state, upload, settings, summary)
    result = state.current_analysis
    if result is None:
        if not state.dataset or not state.dataset.rows:
            message = "Choose a CSV with observations in Upload & Preview."
            settings.markdown(message)
        elif state.config is None:
            message = "Correct the highlighted settings in Column Profile & Settings."
        else:
            message = "Review Column Profile & Settings and select **Run Analysis**."
        for section in (summary, issues, stats, charts, notes):
            section.markdown("**Results cleared**" if state.stale else "**No current analysis**")
            section.markdown(message)
    else:
        with summary:
            overview(result, visible=summary.open)
        with issues:
            issues_panel(result, visible=issues.open, revision=state.revision)
        with stats:
            statistics_panel(result, visible=stats.open)
        if charts.open:
            with charts:
                measurement_panel(result, state.revision)
        with notes, st.container(key="notes"):
            recommendation_panel(state)
    with reports:
        st.header("Reports & Export")
        if reports.open:
            export_panel(state)
    show_state(state)


def main() -> None:
    # Streamlit 1.68 uses Starlette multipart forms. Its default spill
    # threshold is 1 MiB. Cover the server cap plus multipart overhead
    # before exposing any uploader in this dedicated local process.
    transport_mib = st.get_option("server.maxUploadSize")
    MultiPartParser.spool_max_size = (transport_mib + 1) * 1024 * 1024
    st.set_page_config(
        page_title=f"SDQC {APP_MILESTONE} · v{APP_VERSION} · Scientific Data Quality Checker",
        layout="wide",
        menu_items={"About": "Scientific Data Quality Checker · Local scientific review"},
    )
    if "session" not in st.session_state:
        st.session_state.session = Session()
    workspace(st.session_state.session)


if __name__ == "__main__":
    main()
