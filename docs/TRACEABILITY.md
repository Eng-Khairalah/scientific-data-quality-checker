# SDQC requirements and verification matrix

## Post-delivery review · 19 December 2026

The [new evidence](TEST_REPORT.md#post-delivery-verification) supplements the dated matrices below. All 39 requirement identifiers and T01–T16 retain their approved definitions.

| Scope | Additional coverage |
|---|---|
| NFR-05–09, FR-21, T16 | [Windows entry point](../START_SDQC.cmd), [environment tests](../tests/test_bootstrap.py), [listener ownership and fallback](../tests/test_start_local.py), [setup and recovery](../README.md#python-discovery-and-troubleshooting). |
| FR-04–07, FR-09, FR-11, FR-14, FR-19, BR-01–03, T03–06, T12–13 | [Scope visibility](../tests/test_reference_ui.py) follows the approved measurements through Issues and Reports. The [reference contract](../tests/test_reference_scope.py) preserves Error and the original statistics. |
| FR-15, FR-20, NFR-01–02, NFR-10–11, T09, T12, T14, T16 | [Unavailable trend windows](../tests/test_reporting_html.py), [browser version and offline print checks](../scripts/release_browser.cjs), [independent downloads](../scripts/check_downloads.py). |
| NFR-03–04, T15 | [Reference benchmark](../scripts/benchmark.py) rerun for both qualities. Existing limit tests remain in the full suite. |

## M8.1 review · 18 December 2026

| Scope | Evidence |
|---|---|
| FR-04–07, FR-09–11, FR-19–20, BR-01–04, NFR-01, NFR-07, NFR-10, T03–06, T12–13 | [Example configuration](../sdqc/reference.py), [scope tests](../tests/test_reference_scope.py) and [Streamlit tests](../tests/test_reference_ui.py) cover the mixed column, unchanged text, manual range, stale outputs and the identically named file with different contents. |
| FR-20, NFR-09, T16 | [Launcher tests](../tests/test_start_local.py) check selection of a different port. [Windows verification](../scripts/verify_release.py) uses the [browser driver](../scripts/release_browser.cjs) and decodes the downloaded files. |

## M8 final delivery · 17 December 2026

The [SRS 11.1 checklist](IMPLEMENTATION_STATUS.md#srs-111-delivery-checklist) maps the required files and local outputs. The [M8 verification record](IMPLEMENTATION_STATUS.md#m8-verification-record) adds fresh-install evidence to the 39 requirements and 16 scenarios below. M7 results, including D7-01 and the benchmark, remain dated evidence. The subsequent M8 label correction covers FR-20 and NFR-07 in `workspace_ui.py` and `sdqc/reporting.py`. See the [focused checks](IMPLEMENTATION_STATUS.md#m8-label-correction) and the new assertions in `scripts/release_browser.cjs`. Scientific rules and dependencies are unchanged.

| Scope | M8 evidence | Remaining limit |
|---|---|---|
| NFR-08, NFR-09 | [Windows setup](../README.md#windows-quick-start), [architecture](../README.md#architecture), fresh venv with 40/40 versions, 491 passing tests and browser launch | Python 3.11.17 on Windows. The direct interpreter path was used because the launcher only listed 3.9. |
| FR-01–07, FR-12–20, BR-01, BR-06, NFR-01, NFR-06, NFR-10, T01, T03, T08–10, T12–14, T16 | [Walkthroughs](../README.md#try-two-scientific-examples), sample guide download, upload and export on port 8503. Independent checks covered field order, criteria, statistics, note separation and isolation. | Synthetic examples only. Protect generated files and live media links. |
| NFR-03, NFR-04, T15 | [Benchmark command](../README.md#verify-the-application), [measured M7 results](M7_BENCHMARK.md) and M8 rerun of resource tests | No new benchmark or maximum-size time commitment. |

## M7 release evidence · 17 December 2026

This dated matrix supersedes earlier planned and pending statuses below. The original tables remain for the SRS wording, cross-links and historical scope. The initial D7-01 failure on the pre-fix process was reproduced with synthetic data. After the authorized restart, the primary endpoint at `127.0.0.1:8501` passed the overlapping-session regression and the complete browser workflow. The [primary deployment evidence](TEST_REPORT.md#primary-endpoint-verification) closes the remaining checks for FR-07, NFR-06 and T13. See the [test report](TEST_REPORT.md) for commands, browser evidence, defects, deployment caveats and the [benchmark appendix](M7_BENCHMARK.md) for all measurements.

Domain modules resolve to `sdqc/<module>.py`, UI modules to root-level Python files, `config.toml` under `.streamlit`, and `benchmark` under `scripts`. Each test stem resolves to `tests/test_<stem>.py`. Chrome observations use `scripts/release_browser.cjs` with `scripts/check_downloads.py`. Pass applies to the documented scope. The UAT runs are engineering checks. External user approval is separate.

| SRS ID | Implementation | Pytest stems | Result and evidence | Scope or limitation |
|---|---|---|---|---|
| **FR-01** | `models`, `loader`, `intake_ui` | `models`, `loader`, `intake_ui`, `release_limits` | Pass · Chrome upload and rejection | One local CSV, byte cap applies |
| **FR-02** | `loader`, `intake_ui` | `loader`, `intake_ui` | Pass · Malformed upload rejected | UTF-8 with optional BOM, three dialects |
| **FR-03** | `models`, `intake_ui` | `preview_pages`, `loader`, `reporting_csv` | Pass · Raw E04 and Error preview, file hashes | Preview in groups of ten |
| **FR-04** | `profiler`, `review_ui` | `profiler`, `numeric_consistency`, `release_settings` | Pass · Inferred time, identifier and numeric roles | Suggestions require review |
| **FR-05** | `config`, `review_ui` | `config`, `settings_ui`, `analysis_config`, `release_uat` | Pass · Physics and environmental selection | Required names must be declared |
| **FR-06** | `config`, `outliers`, `review_ui` | `analysis_config`, `release_settings`, `sentinels` | Pass · Rule change in Chrome, draft error in AppTest | Researcher supplies physical bounds |
| **FR-07** | `session`, `export_ui` | `session`, `delivery`, `export_session`, `release_lifecycle` | Pass · Two overlapping contexts on 8501, 8,000 correct records each with no foreign marker | Trusted local browser |
| **FR-08** | `validator`, `analyzer` | `cells`, `sentinels`, `release_oracles` | Pass · E04 empty, zero retained in physics | Column-specific markers are exact |
| **FR-09** | `validator`, `analyzer` | `validator`, `numeric_consistency`, `release_oracles` | Pass · E06 text invalid, habitat retained | Approved measurements only |
| **FR-10** | `outliers`, `analyzer` | `outliers`, `release_oracles` | Pass · E10 above 20.5 retained | Suspicion requires review |
| **FR-11** | `analyzer`, `models` | `analyzer`, `release_oracles` | Pass · Flux row four invalid with two reasons | Priority describes one primary status |
| **FR-12** | `statistics`, `analysis_ui` | `statistics`, `scientific_fixtures`, `release_oracles` | Pass · Environmental A 15.375 and B 13 | Empty or unrepresentable results disclosed |
| **FR-13** | `analyzer`, `analysis_ui` | `overview`, `analyzer` | Pass · Seven valid, three affected, three issues | Counts depend on selected rules |
| **FR-14** | `issues_ui`, `table_ui` | `issue_review` | Pass · Missing filter gives 1 of 3, full reason | Filters apply to their respective lists |
| **FR-15** | `visualization`, `chart_ui` | `visualization`, `distributions`, `time_labels`, `report_charts` | Pass · Two gaps, both distributions, approved time axis | Consecutive chart windows |
| **FR-16** | `recommendations`, `recommendation_ui` | `recommendations`, `recommendation_detail` | Pass · Three independent notes | Evidence can be insufficient |
| **FR-17** | `recommendations`, `axis` | `formatting`, `median`, `interpolation` | Pass · Median 13 twice, no flag replacement | No extrapolation |
| **FR-18** | `recommendation_ui`, `reporting` | `recommendation_ui`, `note_review`, `reporting_csv` | Pass · Separate median view and two CSV additions only | Manual review only |
| **FR-19** | `reporting`, `export_ui` | `reporting_csv`, `reporting_contracts`, `release_limits` | Pass · All fields and reasons independently compared for 27 downloaded records on 8501 | Formula warnings, 128 MiB budget |
| **FR-20** | `reporting`, `report_charts`, `export_ui` | `reporting_html`, `report_charts`, `filename_privacy` | Pass · Three reports downloaded on 8501, opened offline and printed | Detail caps disclosed. Browser PDF |
| **FR-21** | `app`, `loader`, `export_ui` | `intake_ui`, `export_ui`, `release_lifecycle` | Pass · Bad quotes, safe recovery text | Tested failure paths |
| **BR-01** | `models`, `analyzer`, `reporting` | `reporting_csv`, `release_oracles`, `release_limits` | Pass · SHA-256 and every CSV row checked | Logical equivalence permits new quoting |
| **BR-02** | `profiler`, `review_ui` | `profiler`, `release_settings`, `decimal_equivalence` | Pass · 79,999 / 100,000 boundary | 80% suggests a role only |
| **BR-03** | `validator`, `profiler` | `sentinels`, `cells`, `decimal_equivalence` | Pass · Decimal-comma Flux case | File and column choices matter |
| **BR-04** | `outliers` | `outliers`, `release_oracles` | Pass · Independent linear quantiles, E10 | At least eight finite readings and positive IQR |
| **BR-05** | `config`, `outliers`, `review_ui` | `analysis_config`, `outliers`, `release_settings` | Pass · Inclusive Flux range and rejected drafts | No inferred scientific ranges |
| **BR-06** | `recommendations`, `axis` | `median`, `interpolation`, `recommendation_fixtures` | Pass · Two median estimates and Flux abstention | Eligibility and approved axis required |
| **BR-07** | `models`, `analyzer`, `reporting` | `release_oracles`, `decimal_equivalence`, `benchmark` | Pass · Input and combined digests match | Times and delivery names vary |
| **NFR-01** | `models`, `reporting` | `loader`, `reporting_csv`, `release_limits` | Pass · All 27 downloaded records compared | Logical fields, not byte-identical re-encoding |
| **NFR-02** | `statistics`, `outliers`, `recommendations` | `scientific_fixtures`, `release_oracles`, `recommendation_fixtures` | Pass · Independent numerical references | 1e-9 relative or absolute where appropriate |
| **NFR-03** | `benchmark`, `validator`, `profiler` | `benchmark`, `decimal_equivalence` | Pass · M7 benchmark series B and repeat | Shared desktop. Initial A missed |
| **NFR-04** | `models`, `loader`, `reporting` | `loader`, `release_limits` | Pass · All four caps exercised | Independent limits, no latency guarantee |
| **NFR-05** | `app`, `session`, `reporting` | `intake_ui`, `release_lifecycle`, `release_limits` | Pass · Controlled malformed input and interrupted generation | Finite synthetic corpus |
| **NFR-06** | `config.toml`, `app`, `session`, `export_ui` | `foundation`, `delivery`, `release_lifecycle` | Pass · 8501 loopback only, independent decoding of 16,000 records and log marker checks | Trusted OS and browser, keep generated links private |
| **NFR-07** | `workspace_ui`, `workspace.css`, `chart_ui` | `themes`, `shell_ui`, `issue_review` | Pass · Keyboard, six widths, both themes and axe | Canvas grids require internal scrolling |
| **NFR-08** | `sdqc`, `app`, `scripts` | `foundation`, `analyzer`, `release_oracles` | Pass · UI-free benchmark, direct domain tests | Maintainability also needs human review |
| **NFR-09** | `README`, `requirements.txt` | `foundation` | Pass · Installed Windows venv, Chrome launch | Other OS and clean-machine rehearsal unverified |
| **NFR-10** | `models`, `reporting`, `intake_ui` | `filename_privacy`, `reporting_html`, `reporting_csv` | Pass · Inert markup, warned formula triggers, no error paths in the UI | Local OS trace contained interpreter paths. Keep QA logs private |
| **NFR-11** | `models`, `reporting`, `recommendations` | `benchmark`, `release_oracles`, `release_limits` | Pass · Repeated results and actual report criteria | Volatile timestamps and delivery suffixes |
| **T01** | `loader`, `intake_ui` | `intake_ui`, `preview_pages` | Pass · Preview and metadata agree | Ten records per page |
| **T02** | `loader`, `intake_ui` | `loader`, `intake_ui` | Pass · Malformed input rejected, header-only distinguished | Supported encodings only |
| **T03** | `profiler`, `review_ui`, `config` | `profiler`, `settings_ui`, `release_oracles`, `release_uat` | Pass · Two disciplines and unfamiliar Flux override | Agent scenarios |
| **T04** | `validator` | `cells`, `sentinels`, `numeric_consistency` | Pass · Blank, zero, Inf and bad text distinct | Measurement selection matters |
| **T05** | `outliers` | `outliers`, `release_oracles` | Pass · Linear bounds agree, small or flat samples abstain | Review flags only |
| **T06** | `config`, `review_ui`, `outliers` | `analysis_config`, `release_settings`, `outliers` | Pass · Inclusive bounds, invalid draft rejected | Researcher supplied bounds |
| **T07** | `analyzer`, `issues_ui` | `analyzer`, `issue_review`, `release_oracles` | Pass · Five issues, four affected Flux rows | Primary priority separate from reasons |
| **T08** | `statistics`, `analysis_ui` | `statistics`, `scientific_fixtures` | Pass · Both groups and empty group checked | No artificial zero |
| **T09** | `visualization`, `chart_ui` | `visualization`, `chart_ui`, `time_labels` | Pass · Two nulls and gap connection disabled | Windowed series |
| **T10** | `recommendations`, `recommendation_ui` | `formatting`, `recommendations`, `recommendation_ui` | Pass · Independent notes, CSV unchanged | No automatic application |
| **T11** | `recommendations`, `axis` | `median`, `interpolation`, `release_oracles` | Pass · Insufficient observations and bad axes abstain | No endpoint estimates |
| **T12** | `reporting`, `export_ui` | `reporting_csv`, `reporting_html`, `report_charts` | Pass · Offline HTML and actual CSV pass | Detailed lists bounded |
| **T13** | `session`, `export_ui` | `export_session`, `delivery`, `release_lifecycle`, `release_uat` | Pass · 8501 Chrome retired HTML on changed notes and both controls on rule changes, reanalysis or replacement. Callback expiry covered by pytest | Cannot revoke saved files |
| **T14** | `models`, `analyzer`, `reporting` | `release_limits`, `release_oracles`, `benchmark` | Pass · Equal results and digests | Metadata excluded as documented |
| **T15** | `loader`, `benchmark`, `reporting` | `release_limits`, `loader`, `benchmark` | Pass · Observed target met after optimization | Reference workload only |
| **T16** | `app`, `export_ui` | `workspace`, `export_ui`, `release_lifecycle`, `release_uat` | Pass · 8501 Chrome uploads through checked CSV bytes, offline HTML and PDF generation | Agent workflows. No external-user study |

## Earlier milestone records

## Current coverage · M6 · 16 December 2026

The [M6 report](M6_VERIFICATION_REPORT.md) and [D27–D29](DECISIONS.md) supersede earlier pending-export entries. Historical tables below retain the original 39 requirement and 16 scenario identifiers. M5.1 and prior scientific checks remain part of the 444 passing tests.

| Scope | Implementation and checks | M6 outcome |
|---|---|---|
| FR-19, BR-01, FR-18, NFR-01, T12 | `sdqc/reporting.py`, `tests/test_reporting_contracts.py`, `tests/test_reporting_csv.py`, actual browser download comparisons | Passed. All original fields, exactly two disclosed collision-safe additions and all canonical reasons. No suggestions in CSV |
| FR-20, FR-08–17, BR-02–07, NFR-02, NFR-11, T04–12, T14 | `sdqc/models.py`, `sdqc/reporting.py`, `sdqc/report_charts.py`, `sdqc/report_style.py`, `tests/test_reporting_html.py`, `tests/test_report_charts.py`, reference fixtures | Passed for covered reports. Distinct analysis and report timestamps, criterion availability, both statistical groups, labeled windows, independent notes and explicit omissions |
| FR-07, FR-21, NFR-05–06, T13 | `sdqc/session.py`, `tests/test_export_session.py`, `tests/test_export_ui.py`, two independent session objects and browser invalidation | Passed. Replacement, reanalysis, changed rules, interrupted preparation and cross-session rejection. Only HTML depends on recommendations |
| FR-01–07, FR-12–21, NFR-07–09, T01–03, T16 | `app.py`, `export_ui.py`, `intake_ui.py`, `recommendation_ui.py`, `workspace_ui.py`, `workspace.css`, AppTest and Chrome on Windows | Passed through actual uploads and both downloads for clean and mixed data. Six viewport widths and light/dark checks |
| NFR-10, T12, T16 | Original formula-like strings, Excel warning, inert markup, HTML parser checks, offline opening and browser print | Passed for M6 synthetic cases. Broad security and accessibility assessment remains open |
| NFR-03–04, T15 | Existing input-limit regressions and new output-budget failure tests | Input limits retained. Formal performance check remains M7 |

## Current coverage · M5.1 · 16 December 2026

[UI refinement evidence](UI_REFINEMENT_REPORT.md) supplements M5 without changing scientific definitions, resource limits or export scope.

| Scope | Checks | Outcome |
|---|---|---|
| FR-01–07, FR-21, NFR-07–08, T01, T03, T13 | `test_shell_ui.py`, preserved navigation and session tests, narrow and wide browser views | Retained local session, compact controls and actionable states |
| FR-12–14, T07–08 | `test_dashboard_labels.py`, `test_scientific_tables.py`, overview and comparison regressions | Denominators, bounded pages, controlled status labels, complete reasons and unmodified raw cells |
| FR-15, T09 | `test_time_labels.py`, `test_distributions.py`, original Plotly tests and actual Chrome plots | Source and elapsed time, offset order, true gaps, unchanged flags and criteria, windowed distributions |
| FR-16–18, BR-01, BR-06–07, T10–11, T14 | `test_recommendation_detail.py`, existing recommendation and scientific fixtures | Opt-in estimates, readable originals and reasons, independent results and unchanged inputs |
| FR-19–20, T12, T15–16 | No report or export implementation in baseline or M5.1 | Download-specific checks pending M6. Formal performance pending M7 |

## Current coverage · M5 · 16 December 2026

This section updates the historical entries below. [M5 verification](M5_VERIFICATION_REPORT.md) records Chrome workflows A–E and the test and publication evidence. All earlier tests remain in place.

| Requirement scope | Implementation and focused evidence | M5 outcome |
|---|---|---|
| Intake · FR-01–FR-06, BR-02–BR-03, T01–T03 | `intake_ui.py`, `review_ui.py`, `test_preview_pages.py` and `test_workspace.py`. Raw pages, type overrides, manual limits, recovery. A, B, D, E. | UI passed |
| Dashboard and detail · FR-08–FR-11, FR-13–FR-14, T04–T07 | `analysis_ui.py`, `issues_ui.py`, `test_overview.py`, `test_issue_review.py`. Canonical totals, precedence, all reasons and pages, combined and reset filters. A–D. | Passed |
| Group summaries · FR-12, BR-04–BR-05, T08 | `analysis_ui.py`, `test_comparison.py`. Both groups, sample sizes, limitations, N/A, criteria and coverage. A–C. | Passed |
| Scientific plots · FR-15, T09 | `sdqc/visualization.py`, `chart_ui.py`, `test_visualization.py`, `test_chart_ui.py`. Record references, approved axes and fallback, distinct states, gaps, canonical limits, extreme scales, bounded ranges. A–C. | **Passed** |
| Separate review · FR-16–FR-18, BR-06, T10–T11 | `recommendation_ui.py`, `test_note_review.py` and retained M4 tests. Opt-in, copy, supporting evidence, labels, filters and abstention. A–C. | Passed through review |
| Session, errors and integrity · FR-07, FR-21, BR-01, BR-07, NFR-01–02, NFR-05–06, NFR-10–11, T13–T14 | `app.py`, `test_workspace.py`, chart failure tests, retained session and fixture tests. File/rule replacement, safe failure, stable bytes, unchanged scientific results. A, B, D, E. | UI and engine passed. Download checks pending |
| Usability and maintenance · NFR-07–08 | `workspace_ui.py`, `workspace.css`, `test_themes.py`, `test_workspace.py`. Six widths, keyboard and two themes. E. | Checked within documented scope |
| Release gates · FR-19–FR-20, NFR-03–04, NFR-09, T12, T15–T16 | M5 Windows flow ends at independent review. Bounded plot timings are preliminary. | T16 through review passed. Exports pending M6. Formal performance pending M7 |

## Current coverage · M4 · 15 December 2026

The [M4 report](M4_VERIFICATION_REPORT.md) supplements M3. All 225 earlier tests are retained. No historical SRS matrix rows have been rewritten.

| Scope | Implementation and evidence | Acceptance |
|---|---|---|
| Marker clarification · FR-04, FR-06, FR-08, BR-02–BR-03, T03–T04 | `validator.py`, `profiler.py`, `config.py`, `review_ui.py` and `test_sentinels.py`. UI removal test in `test_recommendation_ui.py`. Explicit column only, exact negative spelling, zero protection and preserved raw cells. | Passed within M4 |
| Independent notes · FR-16–FR-17, T10 | `recommendations.py` with `test_recommendation_config.py`, `test_formatting.py`, `test_recommendations.py`. One issue response, deterministic whitespace notes, opt-in settings, source review and explained abstention. | Core passed |
| Scientific prerequisites · BR-06, FR-17, T11 | `axis.py`, `recommendations.py`, `test_median.py` and `test_interpolation.py`. Donor threshold, eligibility, ordering, precision and candidate guards. | Core passed |
| Separation · FR-18, T10 | `recommendation_ui.py` and `test_recommendation_ui.py`. Independent counts, filters, paginated detail, copyable alternatives and explicit estimate labels. UI tested with live environmental and SRS flows. | M4 passed. M5 integration and M6 export separation pending |
| Lifecycle and errors · FR-07, FR-21, T13 | `session.py` and `test_recommendation_session.py`. Reject stale, failed, changed or cross-session completions. Preserve analysis on recommendation-only changes. | Analysis and recommendations passed. M6 download checks pending |
| Integrity · BR-01, BR-07, NFR-01–NFR-02, NFR-11, T14 | `test_recommendation_fixtures.py` checks all five inputs, repeat generation, ordered cells, SHA-256 and unchanged analysis including classifications, statistics and criteria. | Core passed. M6 output checks pending |
| Quality attributes · NFR-03–NFR-10, T15 | Local-only core, earlier limits and configuration retained. Preliminary recommendation timing and allocation evidence. | Partial. Formal performance, stress, privacy, platform and accessibility checks pending |
| Later work · FR-13–FR-15, FR-19–FR-20, T07, T09, T12, T16 | M3 core and limited M4 review only. | M5 dashboard and charts, M6 exports and M7 release verification pending |

## Current coverage · M3 · 15 December 2026

This section supersedes status labels in the preserved earlier records. [M3 evidence](M3_VERIFICATION_REPORT.md) covers 225 tests including all 106 earlier checks. The original SRS rows below retain the planned release scope.

| Scope and scenarios | Current evidence | Remaining acceptance |
|---|---|---|
| Intake · FR-01–FR-05, BR-02, T01–T03 | M2 regressions retained. `test_numeric_consistency.py` checks integer profiling, finite range and identifier preservation. | Final guided workflow and exports |
| Missing and invalid · FR-08–FR-09, BR-03, T04 | **Passed.** `validator.py`, `test_cells.py` and `test_analyzer.py` cover every role, exact marker precedence, decimals, text and non-finite values. | Recheck on final release |
| Criteria · FR-06, FR-10, BR-04–BR-05, T05–T06 | **Passed.** `config.py`, `outliers.py`, `test_analysis_config.py` and `test_outliers.py` cover independent fences, equal endpoints, replacement, disabled and unavailable checks. Criteria shown in `analysis_ui.py`. | Report rendering in M6 |
| Quality · FR-11, FR-13–FR-14, T07 | **Core passed.** `models.py` and `analyzer.py` retain every reason, classify all rows and reconcile unique affected records with cell counts. `test_analyzer.py` and `test_analysis_ui.py` verify counts and previews. | Full dashboard and three issue filters in M5 |
| Statistics · FR-12, Q4, T08 | **Passed.** `statistics.py`, `test_statistics.py`, `test_analysis_models.py`, `test_scientific_fixtures.py` and UI tests cover both groups, absent values, extreme magnitudes and N/A. | Report consistency |
| Lifecycle · FR-07, FR-21, T13 | **Analysis passed.** `session.py`, `test_analysis_session.py` and UI tests cover replacement, rejected settings, reruns, failures and stale completions. | Full workflow and stale export prevention in M5–M6 |
| Preservation · BR-01, BR-07, NFR-01–NFR-02, NFR-11, T14 | **Analysis passed.** Each documented sample independently decoded, SHA-256 checked and analyzed twice. Counts, groups and criteria match hand calculations. | Recommendations and export equivalence in M4–M6 |
| Resources · NFR-03–NFR-04, T15 | **Partial.** Existing limit tests plus analysis of record 100,000. Preliminary timings recorded for 10,000 × 20. | M7 benchmark and stress checks |
| Quality attributes · NFR-05–NFR-10 | Partial checks for controlled failures, privacy, independent imports, Windows startup, inert text and usability. | Release security, export, accessibility and portability evidence |
| Later work · FR-15–FR-20, BR-06, T09–T12, T16 | Pending. No estimation or correction, charts, HTML or annotated CSV. | M4–M7 |

## Current coverage · M2 · 15 December 2026

The tables below are the current status. Earlier labeled M1 and M0 sections are retained as historical snapshots. [Verification evidence](M2_VERIFICATION_REPORT.md) covers 106 automated tests, including 12 unchanged foundation tests. Only the stated layers are accepted.

| Coverage | Implementation and tests | Status and remaining work |
|---|---|---|
| Intake · FR-01, FR-02, FR-03 | `models.py`, `loader.py`, `app.py`, `test_models.py`, `test_loader.py`, `test_intake_ui.py` | Implemented and checked in M2. One file, dialect recovery, original bytes and cells, logical preview and limits. Annotated round trips await M6. |
| Discovery · FR-04, FR-05, BR-02 | `profiler.py`, `config.py`, `review_ui.py`, `test_profiler.py`, `test_settings_ui.py` | Implemented and checked in M2. Two scientific schemas, ratio, type evidence, overrides, axis, measurements and Q3 required names. |
| Interpretation and criteria · FR-06, BR-03, BR-05 | `validator.py`, `config.py`, `test_validator.py`, `test_config.py` | Q2 and Q6 settings, conversion, modes and provenance checked. Partial until M3 checks missing issues, rule application, IQR availability and explanations. |
| Session and integrity · FR-07, BR-01 | `session.py`, `models.py`, `test_session.py`, `test_intake_ui.py` | File reset, config changes, two separate state objects, read-only raw data and invalidation tested. Partial until real results and downloads exist. |
| Errors · FR-21 | Intake and settings tests and controlled UI messages | Partial. Later analysis, insufficient-sample and output errors pending. |
| Resources · NFR-04 | `test_loader.py` and `test_models.py` | Exact and over-limit bytes, records and columns verified in core. Transport memory threshold checked separately. M7 stress testing remains. |
| Quality · NFR-01, NFR-02, NFR-05–NFR-11, BR-07 | All M2 suites and foundation checks | Partial integrity, conversion counts, repeatability, privacy configuration, usability, reliability, modularity and Windows operation. Release evidence remains pending. |
| Later work · FR-08–FR-20, BR-04, BR-06, NFR-03 | M3–M7 | No acceptance claimed. Profile counts do not constitute quality engine results. |

| Scenario group | Current M2 evidence | Gate status |
|---|---|---|
| Input · T01 | Real local synthetic upload, preservation assertions, record order and limited preview | Passed for input and preview |
| Failure paths · T02 | Structural rejection, encoding errors, manual recovery, header-only and UI replacement checks | Passed for intake |
| Discovery · T03 | Distinct schemas, exact threshold, axis and measurement overrides, manual bounds, required-column error and recovery | Passed for profile and configuration |
| Lifecycle · T13 | Resets and stale-reference tests using opaque sentinels | Partial. Actual result and export checks pending |
| Determinism · T14 | Byte and SHA-256 preservation plus repeat profiles and configuration identity | Partial. Reanalysis and output equivalence pending |
| Limits · T15 | Q1 and shape limits on both sides of every boundary | Partial. Performance measurement pending M7 |
| Remaining · T04–T12, T16 | No full scenarios exercised | Pending |

## Current coverage · M1 · 15 December 2026

M0 approved. The original 39 requirement rows and 16 SRS scenarios are preserved below as the historical plan. **Every SRS scenario remains pending.** The current evidence below supersedes the baseline for foundation work only. No FR, BR or NFR has full release acceptance. See the [M1 report](M1_VERIFICATION_REPORT.md) for commands and the [approved decisions](DECISIONS.md) for Q1–Q6.

| Scope | M1 implementation and verification | Remaining evidence |
|---|---|---|
| Privacy · NFR-06, NFR-10 | Partial. [.streamlit/config.toml](../.streamlit/config.toml) restricts the listener and disables usage statistics. `test_local_streamlit_configuration` checks file and effective settings. The live socket listened on 127.0.0.1 only. [.gitignore](../.gitignore) covers local data and secrets. | Session isolation, upload privacy, log, network and export security checks remain open. |
| Module boundaries · NFR-08 | Partial. [Package](../sdqc/__init__.py) and `test_package_imports_without_loading_streamlit` verify independent imports. | Implement actual typed core functions and review dependencies and interfaces. |
| Windows setup · NFR-09 | Partial. [Setup](../README.md), direct pins and [resolved constraints](../requirements-win-py311.lock) on Windows. `test_dependencies_import_at_pinned_versions` and `test_project_layout` passed. | Rehearse a fresh checkout at delivery. |
| Interface · NFR-05, NFR-07 | Foundation only. [Entry point](../app.py), `test_app_runs_and_selects_original_samples` and [HTTP checks](../scripts/check_local.py) exercised the sample browser. | Real workflow, invalid inputs, error recovery, accessibility and responsive testing remain pending. |
| Fixture inputs · FR-01–FR-06, FR-08–FR-13, BR-01–BR-05, NFR-01–NFR-02 | Inputs only. [Four documented fixtures](../data/samples/README.md) checked by `test_fixture_structure` (four cases), `test_srs_source_matches_specification`, `test_physics_and_environmental_inputs` and `test_integrity_tokens_and_multiline_record`. | The tests use the standard library to inspect bundled text. No application parser, profiling, classifications, validation or statistics were tested. |

[Foundation tests](../tests/test_foundation.py) produced **12 passes**. Separate HTTP checks succeeded. Downloading the original synthetic CSV does not exercise annotated export or the full workflow. All other requirements remain planned.

### Approved refinements to future checks

| Decision | Additional checks for the corresponding scenarios |
|---|---|
| Q1 · FR-01, NFR-04 | T15 must distinguish 20,000,000 source bytes from 20,000,001 before analysis. Test 100,000 records and 100 columns independently. |
| Q2 · FR-08, BR-03 | T03–T04 check trimmed exact case, opt-in `NA`, zero and preserved originals. |
| Q3 · FR-05, FR-21 | T03 blocks analysis only when explicitly required names are absent and verifies recovery. |
| Q4 · FR-10–FR-12, BR-04, BR-06 | T05, T08 and T11 verify coverage, separate unevaluated counts, exclusion from the second group and donor pool, and N/A when no evaluated unflagged readings exist. |
| Q5 · FR-16–FR-18, BR-06 | T10–T11 check disabled defaults, ≥5 eligible donors for median, isolated interpolation with approved increasing axis and eligible neighbors, no extrapolation or outlier replacement. |
| Q6 · FR-06, FR-10, BR-05 | T06 checks two finite endpoints, equality, rejection of reversal and substitution for automatic bounds. |

## Historical M0 record

**M0 · 15 December 2026 · SRS v1.0**

[SRS](SRS.md) §§3–6, 9–10 supply the requirement IDs, scenarios and acceptance criteria. [Decisions](DECISIONS.md) defines the proposed interpretation. [Implementation status](IMPLEMENTATION_STATUS.md) records actual work. This matrix is a plan. **Planned** means unimplemented and unverified. **Not run** means no scenario evidence exists. No row claims a pass.

Module names below resolve to `sdqc/<name>.py`, except `app` for `app.py`, `config.toml` for `.streamlit/config.toml` and `benchmark` for `scripts/benchmark.py`. Each row identifies its first relevant milestones. M7 rechecks all rows. When implementation starts, attach actual code and test references, run evidence and remaining gaps before changing a status.

## Functional requirements

| ID | Required behavior | Planned modules and milestones | Verification | Status |
|---|---|---|---|---|
| FR-01 | One CSV per session with name and size, reject unsupported or oversized uploads, never execute content. | loader, app · M2/M5 | T01, T02, T15, T16 and security checks | Planned |
| FR-02 | UTF-8/BOM and comma, semicolon or tab detection, manual choice on ambiguity, strict header and record checks, header-only notice. | loader, config, app · M2/M5 | T01–T03, T16 including quoted multiline records | Planned |
| FR-03 | Retain bytes, textual values, order and dimensions. Limit preview and number logical records from 1. | models, loader, app · M2/M5 | T01, T12, T14 and byte comparison | Planned |
| FR-04 | Propose numeric, date/time, text/category, identifier or undetermined with ratio and evidence for arbitrary schemas. | profiler, models, app · M2/M5 | T03, T16 and threshold fixtures | Planned |
| FR-05 | Override types, measurements, axis and optional required columns. Protect identifiers and dates. | profiler, config, app · M2/M5 | T03, T09, T16 and absent-reference check | Planned |
| FR-06 | Review markers, decimal convention, per-column IQR/manual/off, bounds, conflicts and unavailable criteria. | config, outliers, app · M2/M3/M5 | T03, T05, T06, T13 | Planned |
| FR-07 | Reset state on replacement, isolate sessions and prevent stale exports. | models, config, app, reporting · M2/M5/M6 | T13, T16 and two-session check | Planned |
| FR-08 | Check blanks and approved markers before conversion. Preserve zero and count missing cells per column and overall. | validator, analyzer, app · M3/M5 | T04, T07 and all-text check | Planned |
| FR-09 | Flag non-numeric and non-finite measurement cells only, retaining raw values. | validator, analyzer · M3 | T04, T07 | Planned |
| FR-10 | Flag finite readings under the applied rule with criterion, bounds and reason. Preserve outliers. | outliers, analyzer · M3 | T05, T06, T08 | Planned |
| FR-11 | One primary status per logical record with every issue retained. | models, analyzer · M3 | T07, T16 and priority fixtures | Planned |
| FR-12 | Count, mean, minimum and maximum for all finite and unflagged groups, sample sizes and N/A for empty statistics. | statistics, analyzer, app · M3/M5 | T08, T10, T12 | Planned |
| FR-13 | Display dimensions, cell counts by issue and unique affected and valid rows. | analyzer, app · M3/M5 | T07, T12, T16 and count reconciliation | Planned |
| FR-14 | Filter by column, status and issue type. Show row, column, raw value, reason and separate statuses without alternatives. | app, models · M5 | T07, T16 and filter interaction | Planned |
| FR-15 | Plot against record or approved time/numeric axis with distinct markers, colors, limits and honest gaps. | visualization, app · M5 | T09, T16 and chart inspection | Planned |
| FR-16 | Link each applicable note to row, column, original value and issue. Include optional value, method, rationale and limitations. | recommendations, models, app · M4/M5 | T10–T12 | Planned |
| FR-17 | Unambiguous formatting, optional estimates or source/instrument review. No automatic outlier replacement. | recommendations · M4 | T10, T11, T14 | Planned |
| FR-18 | Separate copyable section with issue and method filters. No apply, editing or alternative values in the table or annotated CSV. | app, reporting · M5/M6 | T10, T12, T16 | Planned |
| FR-19 | Annotated CSV preserves raw table and only adds disclosed, collision-free status and reasons. Warn about spreadsheet formulas. | reporting, app · M6 | T12, T16 and full reparse | Planned |
| FR-20 | Download escaped standalone HTML with identity, structure, time, version, settings, criteria, indicators, statistics, issues, separate notes and limitations. | reporting, app · M6 | T12, T16 and offline inspection | Planned |
| FR-21 | Handle absent data, parse failure, insufficient evidence and export failure with safe messages and recovery paths. | loader, config, analyzer, app, reporting · M2–M6 | T02, T05, T11, T16 and forced failures | Planned |

## Business rules

| ID | Invariant | Planned modules and milestones | Verification | Status |
|---|---|---|---|---|
| BR-01 | Immutable source, separate numeric representation, no edits, dropped records or imputation. | models, loader, analyzer, reporting · M2–M6 | T01, T10, T12, T14 | Planned |
| BR-02 | Exclude missing tokens, use ≥80% finite conversions with identifier/time safeguards. Surface mixed columns and undetermined empties. | profiler, config · M2 | T03 and exact threshold checks | Planned |
| BR-03 | Blanks, whitespace and configured `NaN`, `NULL` and `—` precede conversion. Missing and invalid are disjoint. | config, profiler, validator · M2/M3 | T03, T04 | Planned |
| BR-04 | Single-pass linear quartiles at 25% and 75%, n ≥ 8, IQR > 0, inclusive 1.5 × IQR fences. | outliers · M3 | T05 and fence equality fixtures | Planned |
| BR-05 | Researcher range replaces IQR. Show supplied provenance. No assumed scientific range. | config, outliers, app, reporting · M2/M3/M5/M6 | T03, T06, T12 | Planned |
| BR-06 | Estimates off by default. Median needs ≥5 unflagged values. Interpolation needs an approved increasing ordered axis and valid bracketing points. No extrapolation or statistical reuse. | recommendations, config, statistics · M4 | T10, T11, T14 | Planned |
| BR-07 | Same input, settings and version reproduce analytical outputs. Expose criteria independently of varying metadata. | models, analyzer, recommendations, reporting · M2–M6 | T12–T14 | Planned |

## Non-functional requirements

| ID | Acceptance target | Planned components and milestones | Verification | Status |
|---|---|---|---|---|
| NFR-01 | Unchanged fingerprint, original headers, logical values, counts and order after export. | loader, models, reporting · M2/M6 | T01, T12, T14 and byte checks | Planned |
| NFR-02 | Independently calculated answers, relative or absolute tolerance 1e-9 where appropriate. | validator, outliers, statistics, recommendations · M3/M4 | T04–T08, T11 and worked expectations | Planned |
| NFR-03 | 10,000 × 20 analysis within 5 s on documented hardware, excluding upload and rendering. | analyzer, benchmark · M7 | T15 and timing protocol below | Planned |
| NFR-04 | Accept up to 20 MB, 100,000 data records and 100 columns. Reject each excess before analysis. | loader, config.toml, app · M1/M2/M5 | T15 at each boundary | Planned |
| NFR-05 | Specified cases avoid crashes and give actionable errors. | loader, config, app, reporting · M2–M7 | T02, T16 and failure recovery | Planned |
| NFR-06 | Local-only processing, no automatic saving or transmission of uploads. | config.toml, app, reporting · M1/M5–M7 | T13, T16 and runtime privacy audit | Planned |
| NFR-07 | Clear preview, settings feedback, labels, filters and responsive guided workflow. | app, visualization · M5–M7 | T09, T16 and manual accessibility checks | Planned |
| NFR-08 | UI-independent logic, documented interfaces, analysis rules and testable functions. | sdqc package, tests, docs · M1–M8 | Dependency review and core tests without Streamlit UI | Planned |
| NFR-09 | Documented Windows setup and isolated Python environment. | requirements.txt, README, .venv · M1/M8 | Clean setup, import and launch rehearsal | Planned |
| NFR-10 | Inert CSV, safe HTML, Excel warning and no sensitive logging or paths. | loader, app, reporting · M2/M5–M7 | T02, T12, T16 and adversarial fixtures | Planned |
| NFR-11 | Deterministic results with applied criteria documented in report. | models, analyzer, reporting · M3–M6 | T12, T14 and metadata comparison | Planned |

## SRS scenarios and acceptance checks

The requirement column preserves the primary links from §10. The matrices above add supporting links. Core checks precede UI verification. The first milestone named owns the initial check and later milestones close integration gaps. Run all scenarios again at M7.

| Scenario | SRS links | Planned modules and gates | Method and pass criterion | Status |
|---|---|---|---|---|
| T01 | FR-01–FR-03 | loader, app · M2/M5 | Upload valid CSVs covering supported encodings and delimiters. Verify metadata, limited preview, exact bytes, dimensions, order, literal tokens and logical numbering. | Not run |
| T02 | FR-02, FR-21 | loader, app · M2/M5 | Reject empty files, blank or duplicate headers, bad quotes, wrong widths and bad decoding clearly. Distinguish header-only input. Check manual dialect recovery and no skipped rows. | Not run |
| T03 | FR-04–FR-06 | profiler, config, app · M2/M5 | Use two unrelated schemas. Inspect evidence and ratios, change types, measurements, markers, decimal, bounds, axis and required columns. Reject conflicts. Cover all-text and all-missing data. | Not run |
| T04 | FR-08, FR-09 | validator, analyzer · M3 | Test blanks, whitespace, configured tokens, literal `NA`, zero, non-numeric text and `Inf`. Verify type scope, raw strings, disjoint categories and totals. | Not run |
| T05 | FR-10, BR-04 | outliers, analyzer · M3 | Check quartiles, inclusive fences and one-pass flags by hand. With fewer than eight finite readings or zero IQR require no automatic judgment, explanation and manual option. | Not run |
| T06 | FR-06, FR-10 | config, outliers · M2/M3 | Manual bounds supersede automatic rules. Check endpoints, values just outside, source note, reversed bounds and disabled checking. | Not run |
| T07 | FR-11, FR-13, FR-14 | analyzer, app · M3/M5 | Verify every reason, priority, separate cell and row counts and all three issue filters on multi-issue rows. | Not run |
| T08 | FR-12 | statistics, analyzer · M3 | Compare both groups to hand calculations, retaining finite outliers in the first group. Empty group has no readings and N/A statistics. | Not run |
| T09 | FR-15 | visualization, app · M5 | Inspect Plotly traces and visible charts for logical and selected axes, color plus shape, applicable limits, genuine zero and gaps without bridging. | Not run |
| T10 | FR-16–FR-18 | recommendations, app, reporting · M4/M5/M6 | Test unambiguous formatting, ambiguous abstention, default-off estimates, opt-in estimates, outlier review and separate filters. Compare data, statuses, statistics and CSV before and after. | Not run |
| T11 | FR-16, FR-17, BR-06 | recommendations · M4 | Check four versus five donors, excluded flags, unequal axis spacing, ordered time, duplicate/decreasing or unapproved axes, invalid neighbors, unsupported targets and endpoints. No extrapolation. | Not run |
| T12 | FR-19, FR-20 | reporting, app · M6 | Reparse actual CSV downloads as text. Verify all source fields, quotes, newlines, leading zeros, collisions, only two annotations and no alternatives. Check Excel warning and safe offline HTML against result. | Not run |
| T13 | FR-07 | models, config, app, reporting · M2/M5/M6 | Replace file, including same bytes under a new name. Change rules, fail a rerun and try stale downloads. Require reset or blocking until successful reanalysis. | Not run |
| T14 | NFR-01, NFR-11 | loader, analyzer, recommendations, reporting · M2–M6 | Compare bytes and digest before and after. Repeat identical analyses and compare criteria, issues, statuses, statistics and notes excluding variable metadata. | Not run |
| T15 | NFR-03, NFR-04 | loader, app, benchmark · M2/M5/M7 | Test exactly at and one unit beyond each cap independently. Require rejection before analysis on excess. Time the workload below and report the measured outcome. | Not run |
| T16 | FR-01–FR-21 | app and all layers · M5/M6/M7 | Run clean and mixed synthetic flows from upload through settings, review, charts, recommendations and both downloads. Reconcile dimensions, indicators, statuses and criteria across outputs. | Not run |

## Independent expected results

These are hand-derived oracles for future tests. They are not observations from a running program.

| Fixture | Expected result |
|---|---|
| T03 · `1, 2, 3, 4, bad` plus a blank in one column | 4/5 = 80% after exclusion. Propose numeric absent identifier or time evidence. Replacing 4 with text gives 3/5 and review. All missing gives undetermined and N/A. |
| T05 · `0, 1, 2, 3, 4, 5, 6, 11` | Q1 = 1.75, Q3 = 5.25, IQR = 3.5, limits [−3.5, 10.5]. Only 11 flagged. Overall mean 4 and unflagged mean 3. |
| T05 · Replace the preceding endpoints with −3.5 and 10.5 | Quartiles stay fixed. Both endpoints accepted. Separately, seven finite readings fail the size condition. Seven ones and 100 give IQR = 0 and no automatic flags. |
| T04–T08 · SRS §7.2, Signal approved with [0, 100] | Four rows ordered VALID, MISSING, INVALID, NEEDS_REVIEW. One valid, three affected, one issue of each type. Signal (count, mean, min, max) = (2, 222.05, 24.1, 420) and (1, 24.1, 24.1, 24.1). With estimates off, rows 2–4 get review guidance only. |
| T07 · Three measurements in one row containing `bad`, a blank and `101` under [0, 100] | Three issues with reasons, one affected row and primary INVALID. Repeat without `bad` to verify MISSING outranks NEEDS_REVIEW. |
| T10–T11 · `1, 2, 3, 4, 5, 99` plus a blank under [0, 5] | Enabled median suggests 3 for the blank only. Removing 5 leaves too few donors. Never substitute for 99. Trimming ` 24.1 ` to `24.1` separately adds no error. |
| T11 · Approved axis `0, 2, 5` and values 10, blank, 30 under [0, 40] | Enabled interpolation gives `10 + (30 − 10) × 2 / 5 = 18`. An endpoint gap, invalid neighbor or duplicate coordinate gives no estimate. |

## Additional release evidence

- **Integrity and recovery.** Assert exact fields, order and row counts after independent CSV decoding. Include an empty logical row of the correct width, a blank physical record, quoted newlines, literal formula prefixes and multiple derived-name collisions. Force upload, configuration and export errors. Check recovery and absence of stale outputs, paths or tracebacks.
- **Privacy and security.** Inspect loopback binding, telemetry setting and outbound requests during offline operation. Exercise two isolated sessions using different synthetic sentinels. Inspect local writes, caches, logs and error displays for leakage. Use inert HTML-like strings in filenames, headers, cells and notes. Verify escaped text, absence of executable markup or remote assets, warning visibility and identical formula-like CSV fields.
- **UI and portability.** Use Streamlit AppTest where suitable and a local browser for real downloads, keyboard use, text plus color, contrast, mobile widths, empty/loading/stale/error states and offline report viewing. Inspect chart data directly. Record manual and automated outcomes separately. Rehearse documented Windows setup in a fresh virtual environment, inspect module dependencies and run domain tests without a UI.
- **Evidence discipline.** Use the project interpreter and `.\.venv\Scripts\python.exe -m pytest -q` when available. In M7 record commands, fixture configurations, versions, observed pass/fail/skip counts, manual outcomes, timings and unresolved gaps in `docs/TEST_REPORT.md`. The brief's three-test minimum does not replace the full milestone gates. A skipped or blocked check remains open.

## Performance protocol

Proposed M7 method for T15. Generate a fixed synthetic UTF-8 comma CSV with a header and 10,000 × 20 numeric observations using a documented seed. Include deterministic blanks, malformed numbers and finite extremes at recorded rates. Record generator version, byte size, digest, expected issue mix, all columns approved, default IQR and estimates off. Ensure the workload stays inside input caps.

Start a monotonic high-resolution timer with bytes already in memory. Include parsing, profiling, configuration validation, analysis, statistics and recommendation generation through a completed result. Exclude interactive review, upload, UI rendering and download serialization. Document any separate phase timings. Use one untimed warm-up and five independent measured runs without cached results. Report every timing, median and maximum. Propose requiring each measured run to finish within 5 s to claim the target. Record CPU, RAM, OS, Python, package versions and test conditions. Verify output consistency across runs. Report any miss and investigate it.

Separately test each limit with all other dimensions in range. Count data records only, including quoted multiline fields as one record. Stress dense issue lists and report memory or export limitations. There is no maximum-size latency commitment.

**Release gate.** Require all essential checks, zero silent loss or mutation, consistent UI and downloads, clear criteria and separate recommendations. Resolve integrity and security blockers. Disclose target misses and environmental limitations. Preserve evidence for owner review before advancing.
