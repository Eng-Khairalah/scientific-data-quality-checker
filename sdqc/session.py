"""Lifecycle for a single session. Never share an instance between users."""

from dataclasses import dataclass, field
from secrets import token_hex
from typing import Mapping

from .analyzer import analyze
from .config import AnalysisConfig, build_config
from .loader import parse_csv
from .models import ENGINE_VERSION, AnalysisResult, Dataset, InputError, Source
from .profiler import ColumnProfile, profile_dataset
from .recommendations import (
    RECOMMENDATION_VERSION, RecommendationConfig, RecommendationResult, generate_recommendations,
)
from .reporting import (
    REPORTING_VERSION, AnnotatedCsvArtifact, CsvExportConfig, HtmlReportArtifact, HtmlReportConfig,
    generate_annotated_csv, generate_html_report,
)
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
    recommendations: RecommendationResult | None = None
    recommendation_config: RecommendationConfig | None = None
    recommendation_revision: int = 0
    recommendations_stale: bool = False
    _generated: tuple[int, RecommendationResult] | None = field(default=None, init=False)
    csv_config: CsvExportConfig = field(default_factory=CsvExportConfig)
    html_config: HtmlReportConfig = field(default_factory=HtmlReportConfig)
    report: HtmlReportArtifact | None = field(default=None, init=False)
    _csv_token: str = field(default="", init=False)
    _html_token: str = field(default="", init=False)
    _csv: AnnotatedCsvArtifact | None = field(default=None, init=False)
    _html: tuple[int, RecommendationResult | None, HtmlReportArtifact] | None = field(
        default=None, init=False,
    )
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
        return self.current_csv is not None or self.current_report is not None

    def _matches_export(self, artifact: AnnotatedCsvArtifact | HtmlReportArtifact) -> bool:
        current = self.current_analysis
        return (
            current is not None and artifact.reporting_version == REPORTING_VERSION
            and artifact.dataset_fingerprint == current.dataset_fingerprint
            and artifact.config_fingerprint == current.config_fingerprint
            and artifact.analysis_engine_version == current.engine_version
        )

    @property
    def current_csv(self) -> AnnotatedCsvArtifact | None:
        artifact = self._csv
        if artifact and artifact.config is self.csv_config and self._matches_export(artifact):
            return artifact
        return None

    @property
    def recommendation_status(self) -> str:
        if self.current_recommendations is not None:
            return "available"
        return "stale" if self.recommendations_stale else "not_generated"

    @property
    def current_report(self) -> HtmlReportArtifact | None:
        if self._html is None:
            return None
        revision, notes, artifact = self._html
        if (artifact is self.report and artifact.config is self.html_config
                and revision == self.recommendation_revision
                and notes is self.current_recommendations and notes is self.recommendations
                and artifact.recommendations_status == self.recommendation_status
                and artifact.recommendation_version == (notes.version if notes else None)
                and artifact.recommendation_fingerprint == (notes.config.fingerprint if notes else None)
                and self._matches_export(artifact)):
            return artifact
        return None

    def configure_csv(self, config: CsvExportConfig) -> None:
        if config != self.csv_config:
            self._csv = None
            self.csv_config = config

    def configure_html(self, config: HtmlReportConfig) -> None:
        if config != self.html_config:
            self._html = self.report = None
            self.html_config = config

    def prepare_csv(self) -> AnnotatedCsvArtifact:
        self._csv = None
        current, config = self.current_analysis, self.csv_config
        if current is None:
            raise InputError("Run analysis before preparing the CSV.")
        artifact = generate_annotated_csv(current, config)
        if (current is not self.current_analysis or artifact.config is not self.csv_config
                or artifact.config is not config or not self._matches_export(artifact)):
            raise InputError("File or export settings changed. Prepare the CSV again.")
        self._csv_token = token_hex(12)
        self._csv = artifact
        return artifact

    def prepare_report(self) -> HtmlReportArtifact:
        self._html = self.report = None
        current, config = self.current_analysis, self.html_config
        revision, notes = self.recommendation_revision, self.current_recommendations
        if current is None or notes is not self.recommendations:
            raise InputError("Check the analysis and recommendations before preparing the report.")
        artifact = generate_html_report(
            current, recommendations=notes, config=config,
            recommendations_status=self.recommendation_status,
        )
        if (current is not self.current_analysis or config is not self.html_config
                or revision != self.recommendation_revision or notes is not self.current_recommendations):
            raise InputError("Results or report settings changed. Prepare the report again.")
        self._html_token = token_hex(12)
        self._html = (revision, notes, artifact)
        self.report = artifact
        if self.current_report is None:
            self._html = self.report = None
            raise InputError("Report no longer matches the analysis. Prepare the report again.")
        return artifact

    def delivery_name(self, artifact: AnnotatedCsvArtifact | HtmlReportArtifact) -> str:
        """Isolate native downloads even if same-size files have identical sampled bytes."""
        self.download(artifact)
        token = self._csv_token if artifact is self._csv else self._html_token
        stem, extension = artifact.filename.rsplit(".", 1)
        return f"{stem}_{token}.{extension}"

    def download(self, artifact: AnnotatedCsvArtifact | HtmlReportArtifact) -> bytes:
        """Check the exact session-local preparation again when a download is requested."""
        if artifact is None or (artifact is not self.current_csv and artifact is not self.current_report):
            raise InputError("This download has expired. Prepare a new copy in Reports & Export.")
        return artifact.content

    @property
    def current_recommendations(self) -> RecommendationResult | None:
        if self._generated is None or self.recommendations_stale:
            return None
        revision, result = self._generated
        if (revision == self.recommendation_revision and result is self.recommendations
                and result.config is self.recommendation_config
                and result.analysis is self.current_analysis
                and result.version == RECOMMENDATION_VERSION):
            return result
        return None

    def discard_recommendations(self) -> None:
        """Retire derived notes and reports without changing the scientific analysis."""
        self.recommendations_stale |= self.recommendations is not None
        self.recommendations = self._generated = self.report = self._html = None
        self.recommendation_config = None
        self.recommendation_revision += 1

    def configure_recommendations(self, **settings) -> RecommendationConfig:
        current = self.current_analysis
        if current is None:
            self.discard_recommendations()
            raise InputError("Run analysis before choosing recommendation settings.")
        try:
            candidate = RecommendationConfig(current, **settings)
        except InputError:
            self.discard_recommendations()
            raise
        existing = self.recommendation_config
        if (existing is None or existing.analysis is not current
                or candidate.fingerprint != existing.fingerprint):
            self.discard_recommendations()
            self.recommendation_config = candidate
        return self.recommendation_config

    def run_recommendations(self) -> RecommendationResult:
        """Publish a completion only while the exact input and both revisions are current."""
        current, config = self.current_analysis, self.recommendation_config
        self.discard_recommendations()
        if current is None or config is None or config.analysis is not current:
            raise InputError("Run analysis and confirm recommendation settings first.")
        self.recommendation_config = config
        revision = self.recommendation_revision
        result = generate_recommendations(current, config)
        if (revision != self.recommendation_revision or current is not self.current_analysis
                or config is not self.recommendation_config or result.config is not config
                or result.version != RECOMMENDATION_VERSION):
            raise InputError("Analysis or recommendation settings changed. Generate again.")
        self._generated = (revision, result)
        self.recommendations = result
        self.recommendations_stale = False
        return result

    def _discard_outputs(self) -> None:
        self.stale |= any(x is not None for x in (
            self.analysis, self.recommendations, self.report,
        ))
        self.discard_recommendations()
        self.recommendations_stale = False
        self._csv = None
        self.csv_config = CsvExportConfig()
        self.html_config = HtmlReportConfig()
        self.analysis = None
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
