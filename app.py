"""Local CSV intake, researcher review and quality analysis. All private state is session-local."""

from pathlib import Path

import pandas as pd
import streamlit as st
from starlette.formparsers import MultiPartParser

from analysis_ui import analysis_panel
from recommendation_ui import recommendation_panel
from review_ui import review_settings
from sdqc.models import MAX_BYTES, Dataset, InputError
from sdqc.session import Session

SAMPLE_DIR = Path(__file__).resolve().parent / "data" / "samples"
SAMPLES = {
    "SRS reference example": (
        "srs_reference_example.csv",
        "Four observations from the specification. Compare the original Signal "
        "values with the manual bounds in the sample guide.",
    ),
    "Physics measurements": (
        "physics_measurements.csv",
        "A spring under load. Follow extension in millimetres and force in "
        "newtons across eight observations.",
    ),
    "Environmental observations": (
        "environmental_observations.csv",
        "Hourly air temperature in a meadow, with a gap, a text entry "
        "and an unusually warm reading.",
    ),
    "Data integrity cases": (
        "data_integrity_cases.csv",
        "Check how the file represents leading zeros, spaces, Unicode, "
        "quoted text and a note spanning two lines.",
    ),
}


def select_source(state: Session) -> bool:
    mode = st.radio(
        "Data source", ["Synthetic samples", "Upload CSV"], horizontal=True,
        key="source_mode", on_change=state.clear,
    )
    if mode == "Upload CSV":
        st.caption("One UTF-8 CSV · 20,000,000 bytes · 100,000 records · 100 columns")
        upload = st.file_uploader(
            "Choose a CSV file", type=["csv"], max_upload_size=20,
            key="upload", on_change=state.clear,
        )
        if upload is None:
            st.info("Choose a file to see its structure or switch to synthetic samples.")
            return False
        if upload.size > MAX_BYTES:
            state.clear()
            raise InputError("File exceeds 20,000,000 bytes. Choose a smaller CSV.")
        if state.source is None:
            state.replace(upload.name, upload.getvalue())
        st.text(upload.name)
        return True

    selection = st.selectbox(
        "Choose a dataset", list(SAMPLES), key="sample", on_change=state.clear,
    )
    filename, description = SAMPLES[selection]
    st.write(description)
    try:
        raw = (SAMPLE_DIR / filename).read_bytes()
        guide = (SAMPLE_DIR / "README.md").read_bytes()
        source = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        state.clear()
        raise InputError("Restore the bundled sample files and guide or switch to upload.") from None
    if state.source is None or state.source.name != filename or state.source.raw != raw:
        state.replace(filename, raw)
    st.caption(filename)
    with st.expander("Original sample and field guide"):
        st.code(source, language="text", line_numbers=False)
        st.download_button(
            "Download sample CSV", raw, file_name=filename, mime="text/csv", type="primary"
        )
        st.write(
            "The guide contains hand-calculated expectations. Choose the documented "
            "measurement settings below to compare your analysis."
        )
        st.download_button(
            "Download sample guide", guide,
            file_name="SDQC-sample-guide.md", mime="text/markdown",
        )
    return True


def parse_source(state: Session) -> Dataset:
    st.caption(f"{state.source.size:,} bytes · SHA-256 {state.source.fingerprint}")
    delimiters = {"Auto": None, "Comma": ",", "Semicolon": ";", "Tab": "\t"}
    encodings = {"Auto": None, "UTF-8": "utf-8", "UTF-8 with BOM": "utf-8-sig"}
    left, right = st.columns(2)
    delimiter = left.selectbox("Delimiter", list(delimiters), key=f"d-{state.generation}")
    encoding = right.selectbox("Encoding", list(encodings), key=f"e-{state.generation}")
    data = state.parse(delimiters[delimiter], encodings[encoding])
    actual = next(label for label, sep in delimiters.items() if sep == data.delimiter)
    rows, cols = data.shape
    st.subheader("Original data")
    st.caption(f"{rows:,} records · {cols} columns · {actual} · {data.encoding}")
    if not rows:
        st.warning("Header only. No observations to profile. Choose a CSV with data records.")
        st.text(" | ".join(data.headers))
        return data

    preview = data.preview()
    label = "Record"
    while label in data.headers:
        label += " #"
    table = pd.DataFrame(
        preview, columns=data.headers, dtype=object,
        index=pd.RangeIndex(1, len(preview) + 1, name=label),
    )
    st.dataframe(table, hide_index=False, width="stretch")
    st.caption(f"First {len(preview)} logical records. Values are displayed as text.")
    return data


def main() -> None:
    # Streamlit 1.68 uses Starlette multipart forms. Its default spill
    # threshold is 1 MiB. Cover the server cap plus multipart overhead
    # before exposing any uploader in this dedicated local process.
    transport_mib = st.get_option("server.maxUploadSize")
    MultiPartParser.spool_max_size = (transport_mib + 1) * 1024 * 1024
    st.set_page_config(page_title="Scientific Data Quality Checker", layout="wide")
    st.caption("SDQC  /  M4 · Quality and recommendations  /  M1 sample library")
    st.title("Scientific Data Quality Checker")
    st.write("Inspect the structure of a scientific CSV locally. Original values stay unchanged.")
    st.info("Charts and result exports are not available yet.")
    if "session" not in st.session_state:
        st.session_state.session = Session()
    state = st.session_state.session
    try:
        if select_source(state):
            data = parse_source(state)
            if data.rows:
                review_settings(state, data)
                analysis_panel(state)
                if state.current_analysis is not None:
                    recommendation_panel(state)
    except MemoryError:
        state.invalidate()
        st.error("Insufficient memory. Choose a smaller file and try again.")
    except InputError as error:
        state.invalidate()
        st.error("Review your settings or choose another file.")
        st.text(str(error))


if __name__ == "__main__":
    main()
