"""Opt-in settings for the four-record example from SRS §7.2."""

from .config import Mode, Rule
from .models import Dataset, InputError
from .profiler import ColumnType
from .session import Session


def is_reference(data: Dataset) -> bool:
    """Match all logical fields in order, never just the name or column labels."""
    return data.headers == ("Time", "Signal", "Temperature") and data.rows == (
        ("10", "24.1", "20"), ("11", "—", "21"),
        ("12", "Error", "22"), ("13", "420", "20"),
    )


def configure_reference(state: Session) -> None:
    """Apply the published example only after an explicit user choice."""
    if state.dataset is None or not is_reference(state.dataset):
        raise InputError("Choose the unmodified SRS example to use its settings.")
    state.profile()
    state.configure(
        types={"Signal": ColumnType.NUMERIC}, measurements=("Signal",), axis="Time",
        rules={"Signal": Rule(Mode.MANUAL, 0.0, 100.0, "SRS §7.2 example only")},
    )
