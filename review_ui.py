"""Streamlit controls for researcher settings. Keep this adapter outside the domain package."""

import streamlit as st

from table_ui import result_table

from sdqc.config import Mode, Rule
from sdqc.models import Dataset, InputError
from sdqc.profiler import ColumnProfile, ColumnType
from sdqc.reference import configure_reference, is_reference
from sdqc.session import Session
from scope_ui import show_exclusions
from sdqc.validator import ReadingOptions


def _interpretation(state: Session, data: Dataset, key: str):
    st.caption("Review the inferred types and confirm the columns used by your experiment.")
    with st.expander("Decimals and missing values"):
        left, right = st.columns(2)
        decimal = left.selectbox("Decimal separator", [".", ","], key=key + "decimal")
        markers = right.text_area(
            "Missing markers · one per line", "NaN\nNULL\n—", key=key + "markers",
        )
        st.caption(
            "Exact case after trimming. Blanks are missing. Zero is protected. "
            "Set negative sentinels only on specific columns. "
            "NA stays literal unless listed. Thousands separators are unsupported."
        )
        custom = st.multiselect(
            "Use different markers for these columns", data.headers, key=key + "custom",
        )
        overrides = {}
        for name in custom:
            index = data.headers.index(name)
            st.text(name)
            values = st.text_area(
                f"Markers for column {index + 1} · one per line",
                markers, key=f"{key}markers-{index}",
            )
            overrides[name] = frozenset(values.splitlines())
    try:
        options = ReadingOptions(decimal, frozenset(markers.splitlines()))
        return state.profile(options, overrides)
    except InputError:
        state.reset_profile()
        raise


def _conversion(finite: int, present: int) -> str:
    if not present:
        return "N/A"
    label = f"{finite / present:.2%}"
    if label == "80.00%" and 5 * finite != 4 * present:
        return "<80.00%" if 5 * finite < 4 * present else ">80.00%"
    if label == "100.00%" and finite < present:
        return ">99.99%"
    if label == "0.00%" and finite:
        return "<0.01%"
    return label


def _show_profiles(profiles: tuple[ColumnProfile, ...], approved: dict[str, ColumnType]) -> None:
    st.caption(
        "Suggestions use all records. Numeric conversion is the finite share of "
        "non-missing cells. The 80% threshold is a starting point for review."
    )
    result_table(
        [
            {
                "Column": p.name,
                "Suggested type": p.suggested.value,
                "Approved type": approved[p.name].value,
                "Review": "Check" if p.review else "—",
                "Conversion": _conversion(p.finite, p.present),
                "Finite": p.finite,
                "Present": p.present,
                "Missing": p.missing,
                "Records": p.total,
                "Evidence": " ".join(p.reasons),
            }
            for p in profiles
        ],
    )
    with st.expander("Read the inference reasons"):
        for p in profiles:
            st.text(f"{p.name} · {p.suggested.value}\n{' '.join(p.reasons)}")


def _rules(data: Dataset, measurements: list[str], decimal: str, key: str):
    drafts = {}
    for name in measurements:
        i = data.headers.index(name)
        prefix = f"{key}rule-{i}"
        with st.container(border=True):
            st.text(name)
            method = st.selectbox(
                f"Outlier method · column {i + 1}", [m.value for m in Mode], key=prefix,
            )
            mode = Mode(method)
            if mode == Mode.MANUAL:
                a, b = st.columns(2)
                low = a.text_input("Lower bound", key=prefix + "-low")
                high = b.text_input("Upper bound", key=prefix + "-high")
                note = st.text_input("Source or note (optional)", key=prefix + "-note")
                drafts[name] = (mode, (low, high, decimal, note))
            else:
                drafts[name] = (mode, ())
    # Render every widget before a validation error can end the Streamlit run.
    return {name: Rule.manual(*args) if mode == Mode.MANUAL else Rule(mode)
            for name, (mode, args) in drafts.items()}


def review_settings(state: Session, data: Dataset) -> None:
    key = f"settings-{state.generation}-{state.structure_version}-"
    if is_reference(data):
        st.info(
            "This file matches the SRS example. To check Error as invalid and 420 as "
            "outside the example range, enable the settings below and run the analysis."
        )
        if st.toggle(
            "Use SRS example settings", key=key + "reference",
            help="Use the default decimal point and missing markers. Turn off for custom settings.",
        ):
            configure_reference(state)
            st.success("Signal · Numeric · 0 to 100 inclusive | Axis · Time | Context · Temperature")
            st.caption("These limits are for this example only. The original cells stay unchanged.")
            _show_profiles(state.profiles, {c.name: c.kind for c in state.config.columns})
            return
    profiles = _interpretation(state, data, key)
    profile_view = st.container()
    st.subheader("Researcher settings")
    st.caption("Changing a rule or column role clears prior results. "
               "Override a mixed measurement to Numeric before selecting it.")
    selected = st.multiselect("Override column types", data.headers, key=key + "overrides")
    approved = {p.name: p.suggested for p in profiles}
    for name in selected:
        i = data.headers.index(name)
        st.text(name)
        kind = st.selectbox(
            f"Approved type · column {i + 1}", [t.value for t in ColumnType],
            index=list(ColumnType).index(approved[name]), key=f"{key}type-{i}",
        )
        approved[name] = ColumnType(kind)

    with profile_view:
        _show_profiles(profiles, approved)
    numeric = [name for name, kind in approved.items() if kind == ColumnType.NUMERIC]
    axes = [name for name, kind in approved.items() if kind in (ColumnType.NUMERIC, ColumnType.TIME)]
    left, right = st.columns(2)
    measurements = left.multiselect(
        "Measurement columns", numeric, key=key + "measurements",
        help="Only approved numeric columns are available. No columns are required by default.",
    )
    axis = right.selectbox(
        "Axis (optional)", axes, index=None, placeholder="Record number", key=key + "axis",
    )
    required = st.multiselect(
        "Required columns (optional)", data.headers, accept_new_options=True,
        help="Choose a name or type an absent name and press Enter to check your reference.",
        key=key + "required",
    )
    if not numeric:
        st.info("No numeric columns approved. Review suggested types or use the missing counts.")
    if not measurements:
        st.caption("No measurements selected. Analysis will check missing values only.")
    show_exclusions(profiles, measurements)
    rules = _rules(data, measurements, profiles[0].options.decimal, key)
    state.configure(
        types=approved, measurements=measurements, axis=axis, required=required, rules=rules,
    )
    st.badge("Ready for analysis", color="green")
    if any(rule.mode == Mode.AUTO for rule in rules.values()):
        st.caption("Automatic IQR needs at least 8 finite readings and positive IQR.")
