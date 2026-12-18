"""Display measurement coverage without inserting untrusted column names into Markdown."""

from typing import Iterable

import streamlit as st

from sdqc.profiler import ColumnProfile, mixed_outside_measurements


def show_exclusions(profiles: tuple[ColumnProfile, ...], measurements: Iterable[str]) -> None:
    excluded = mixed_outside_measurements(profiles, measurements)
    if not excluded:
        return
    st.warning(
        "Mixed columns outside numeric checks. Only missing values are checked in the columns "
        "below. A VALID row can still contain text there. If a column is a measurement, "
        "approve it as Numeric in Settings, select it in Measurement columns and run again."
    )
    for profile in excluded:
        st.text(f"{profile.name} · {profile.finite:,} of {profile.present:,} "
                "non-missing values are finite numbers")
