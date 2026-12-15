"""Lifecycle for a single session. Never share an instance between users."""

from dataclasses import dataclass, field
from typing import Mapping

from .analyzer import analyze
from .config import AnalysisConfig, build_config
from .loader import parse_csv
from .models import ENGINE_VERSION, AnalysisResult, Dataset, InputError, Source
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
    analysis: AnalysisResult | None = None
    _completed: tuple[int, int, AnalysisResult] | None = field(default=None, init=False)
    recommendations: object | None = None
    report: object | None = None
    stale: bool = False
    _parse_key: tuple | None = field(default=None, init=False)
    _profile_key: tuple | None = field(default=None, init=False)

    def _matches(self, result: AnalysisResult) -> bool:
        return (
            self.dataset is not None and self.config is not None
            and result.dataset is self.dataset and self.source is self.dataset.source
            and result.config is self.config and result.profiles is self.profiles
            and result.dataset_fingerprint == self.source.fingerprint
            and result.config_fingerprint == self.config.fingerprint
            and result.engine_version == ENGINE_VERSION
        )

    @property
    def current_analysis(self) -> AnalysisResult | None:
        """Expose only the exact completion accepted by this session revision."""
        if self.stale or self._completed is None:
            return None
        generation, revision, result = self._completed
        if (generation == self.generation and revision == self.revision
                and result is self.analysis and self._matches(result)):
            return result
        return None

    @property
    def analysis_available(self) -> bool:
        return self.current_analysis is not None

    @property
    def can_export(self) -> bool:
        return self.analysis_available and self.report is not None

    def _discard_outputs(self) -> None:
        self.stale |= any(x is not None for x in (
            self.analysis, self.recommendations, self.report,
        ))
        self.analysis = self.recommendations = self.report = None
        self._completed = None
        self.revision += 1

    def invalidate(self) -> None:
        """Discard outputs even for a draft that fails validation."""
        self._discard_outputs()
        self.config = None

    def run_analysis(self) -> AnalysisResult:
        """Clear old results before starting. Never accept a superseded run."""
        self._discard_outputs()
        if self.config is None or self.dataset is None:
            raise InputError("Choose a file and confirm the settings before analysis.")
        generation, revision = self.generation, self.revision
        result = analyze(self.dataset, self.config, profiles=self.profiles)
        if ((generation, revision) != (self.generation, self.revision)
                or not self._matches(result)):
            raise InputError("File or settings changed. Review them and run analysis again.")
        self._completed = (generation, revision, result)
        self.analysis = result
        self.stale = False
        return result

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
        if self.config is None or candidate.fingerprint != self.config.fingerprint:
            self.invalidate()
            self.config = candidate
        return self.config
