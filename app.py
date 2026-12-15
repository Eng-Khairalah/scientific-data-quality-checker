"""M1 entry point for browsing the bundled synthetic CSVs."""

from pathlib import Path

import streamlit as st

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


def main() -> None:
    st.set_page_config(page_title="Scientific Data Quality Checker", layout="centered")
    st.caption("SDQC  /  M1 · Project foundation")
    st.title("Scientific Data Quality Checker")
    st.write(
        "Explore synthetic CSV files for a local tool that will help researchers "
        "review data quality while preserving original measurements."
    )
    st.info(
        "This build offers sample files only. Uploads, analysis, recommendations "
        "and reports are not available yet."
    )

    st.subheader("Synthetic samples")
    selection = st.selectbox("Choose a dataset", list(SAMPLES))
    filename, description = SAMPLES[selection]
    st.write(description)
    try:
        raw = (SAMPLE_DIR / filename).read_bytes()
        guide = (SAMPLE_DIR / "README.md").read_bytes()
        source = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        st.error(
            "Could not read this sample. Select another dataset or restore "
            "the bundled CSV files and sample guide."
        )
        return

    st.caption(filename)
    st.code(source, language="text", line_numbers=False)
    st.download_button(
        "Download sample CSV", raw, file_name=filename, mime="text/csv", type="primary"
    )
    with st.expander("Sample settings and expected outcomes"):
        st.write(
            "The Markdown guide covers all four datasets. It contains hand-calculated "
            "expectations for future tests. No analysis has been run here."
        )
        st.download_button(
            "Download sample guide", guide,
            file_name="SDQC-sample-guide.md", mime="text/markdown",
        )


if __name__ == "__main__":
    main()
