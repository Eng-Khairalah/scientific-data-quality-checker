"""Streamlit controls for researcher settings. Keep this adapter outside the domain package."""

import streamlit as st

from sdqc.config import Mode, Rule
from sdqc.models import Dataset, InputError
from sdqc.profiler import ColumnProfile, ColumnType
from sdqc.session import Session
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


def _show_profiles(profiles: tuple[ColumnProfile, ...], approved: dict[str, ColumnType]) -> None:
    st.caption(
        "Suggestions use all records. Numeric conversion is the finite share of "
        "non-missing cells. The 80% threshold is a starting point for review."
    )
    st.dataframe(
        [
            {
                "Column": p.name,
                "Suggested type": p.suggested.value,
                "Approved type": approved[p.name].value,
                "Review": "Check" if p.review else "—",
                "Conversion": "N/A" if p.ratio is None else f"{p.ratio:.2%}",
                "Finite": p.finite,
                "Present": p.present,
                "Missing": p.missing,
                "Records": p.total,
                "Evidence": " ".join(p.reasons),
            }
            for p in profiles
        ],
        hide_index=True, width="stretch",
    )
    with st.expander("Read the inference reasons"):
        for p in profiles:
            st.text(f"{p.name} · {p.suggested.value}\n{' '.join(p.reasons)}")


def _rules(data: Dataset, measurements: list[str], decimal: str, key: str):
    rules = {}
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
                rules[name] = Rule.manual(low, high, decimal, note)
            else:
                rules[name] = Rule(mode)
    return rules


def review_settings(state: Session, data: Dataset) -> None:
    key = f"settings-{state.generation}-{state.structure_version}-"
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
    rules = _rules(data, measurements, profiles[0].options.decimal, key)
    state.configure(
        types=approved, measurements=measurements, axis=axis, required=required, rules=rules,
    )
    st.badge("Ready for analysis", color="green")
    if any(rule.mode == Mode.AUTO for rule in rules.values()):
        st.caption("Automatic IQR needs at least 8 finite readings and positive IQR.")
