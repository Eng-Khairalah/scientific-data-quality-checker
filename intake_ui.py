"""CSV source, parse controls and a bounded view of the original data."""

from pathlib import Path

import pandas as pd
import streamlit as st

from sdqc import APP_MILESTONE, APP_VERSION
from sdqc.models import MAX_BYTES, Dataset, InputError
from sdqc.session import Session

SAMPLE_DIR = Path(__file__).resolve().parent / "data" / "samples"
SAMPLES = {
    "SRS reference example": (
        "srs_reference_example.csv",
        "Four observations from the specification. Open Settings and turn on "
        "Use SRS example settings to check Signal against the example range.",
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
        st.text(state.source.name)
        return True

    st.caption(f"Synthetic samples · {APP_MILESTONE} · v{APP_VERSION}")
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
        if not state.analysis_available:
            st.info("Analysis downloads are not available yet. Run Analysis, then open Reports & Export.")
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
    delimiters = {"Auto": None, "Comma": ",", "Semicolon": ";", "Tab": "\t"}
    encodings = {"Auto": None, "UTF-8": "utf-8", "UTF-8 with BOM": "utf-8-sig"}
    with st.expander("Parsing options & file fingerprint"):
        st.caption(f"SHA-256 · {state.source.fingerprint}")
        st.write("Auto checks UTF-8 with or without BOM and comma, semicolon or tab separators.")
        left, right = st.columns(2)
    delimiter = left.selectbox("Delimiter", list(delimiters), key=f"d-{state.generation}")
    encoding = right.selectbox("Encoding", list(encodings), key=f"e-{state.generation}")
    data = state.parse(delimiters[delimiter], encodings[encoding])
    actual = next(label for label, sep in delimiters.items() if sep == data.delimiter)
    rows, cols = data.shape
    st.subheader("Original data")
    st.caption(f"{rows:,} records · {cols} columns · {state.source.size:,} bytes · {actual} · {data.encoding}")
    if not rows:
        st.warning("Header only. No observations to profile. Choose a CSV with data records.")
        st.text(" | ".join(data.headers))
        return data

    pages = (rows + 9) // 10
    key = f"preview-{state.generation}-{state.structure_version}"
    page = st.pagination(pages, key=key, max_visible_pages=5) if pages > 1 else 1
    start = (page - 1) * 10
    preview = data.rows[start:start + 10]
    label = "Record"
    while label in data.headers:
        label += " #"
    table = pd.DataFrame(
        preview, columns=data.headers, dtype=object,
        index=pd.RangeIndex(start + 1, start + len(preview) + 1, name=label),
    )
    st.dataframe(
        table, hide_index=False, width="stretch", row_height=41,
        column_config={i + 1: st.column_config.TextColumn(width=158)
                       for i in range(len(data.headers))},
    )
    st.caption(f"Records {start + 1:,}–{start + len(preview):,} of {rows:,} · "
               "Original text in file order. A multiline cell belongs to one logical record.")
    inspector = st.expander("Read raw values and whitespace", key=key + "-inspect", on_change="rerun")
    if inspector.open:
        with inspector:
            st.markdown("Quoted strings show spaces and escaped line breaks. '' is an empty cell.")
            for i, row in enumerate(preview, start + 1):
                st.text(f"Record {i}  ·  " + "  |  ".join(
                    f"{name!r} = {value!r}" for name, value in zip(data.headers, row)
                ))
    st.markdown("**Next** · Open Settings to confirm column types and choose measurements.")
    return data
