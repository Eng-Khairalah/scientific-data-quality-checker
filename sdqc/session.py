"""Lifecycle for a single session. Never share an instance between users."""

from dataclasses import dataclass, field
from typing import Mapping

from .config import AnalysisConfig, build_config
from .loader import parse_csv
from .models import Dataset, InputError, Source
from .profiler import ColumnProfile, profile_dataset
from .validator import ReadingOptions


@dataclass(slots=True, repr=False)
class Session:
    generation: int = 0
    revision: int = 0
    structure_version: int = 0
    source: Source | None = None
    dataset: Dataset | None = None
    profiles: tuple[ColumnProfile, ...] = ()
    config: AnalysisConfig | None = None
    # Reserved references only. No result producer exists in M2.
    analysis: object | None = None
    recommendations: object | None = None
    report: object | None = None
    stale: bool = False
    _parse_key: tuple | None = field(default=None, init=False)
    _profile_key: tuple | None = field(default=None, init=False)

    @property
    def analysis_available(self) -> bool:
        return self.config is not None and self.analysis is not None and not self.stale

    @property
    def can_export(self) -> bool:
        return self.analysis_available and self.report is not None

    def invalidate(self) -> None:
        """Discard outputs even for a draft that fails validation."""
        self.stale |= any(x is not None for x in (
            self.analysis, self.recommendations, self.report,
        ))
        self.analysis = self.recommendations = self.report = None
        self.config = None
        self.revision += 1

    def reset_profile(self) -> None:
        self.invalidate()
        self.profiles = ()
        self._profile_key = None

    def clear(self) -> None:
        self.reset_profile()
        self.dataset = self.source = None
        self._parse_key = None
        self.stale = False
        self.generation += 1

    def replace(self, name: str, raw: bytes) -> None:
        """File selection is an event, even for the same name and digest."""
        self.clear()
        self.source = Source(name, raw)

    def parse(self, delimiter: str | None = None,
              encoding: str | None = None) -> Dataset:
        if self.source is None:
            raise InputError("Choose a file or sample first.")
        key = (delimiter, encoding)
        if self.dataset is None or self._parse_key != key:
            self.reset_profile()
            self.dataset = None
            self._parse_key = None
            self.structure_version += 1
            self.dataset = parse_csv(self.source, delimiter, encoding)
            self._parse_key = key
        return self.dataset

    def profile(
        self,
        options: ReadingOptions = ReadingOptions(),
        overrides: Mapping[str, frozenset[str]] | None = None,
    ) -> tuple[ColumnProfile, ...]:
        if self.dataset is None:
            raise InputError("Complete CSV parsing before profiling.")
        key = (options, tuple(sorted((k, frozenset(v)) for k, v in (overrides or {}).items())))
        if self._profile_key != key:
            self.reset_profile()
            self.profiles = profile_dataset(self.dataset, options, overrides)
            self._profile_key = key
        return self.profiles

    def configure(self, **settings) -> AnalysisConfig:
        if self.dataset is None or not self.profiles or not self.dataset.rows:
            self.invalidate()
            raise InputError("Choose a dataset with observations and review its profile.")
        try:
            candidate = build_config(self.dataset, self.profiles, **settings)
        except InputError:
            self.invalidate()
            raise
        if candidate != self.config:
            self.invalidate()
            self.config = candidate
        return self.config
