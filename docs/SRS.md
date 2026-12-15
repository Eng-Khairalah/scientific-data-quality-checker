# Software Requirements Specification (SRS)
## Scientific Data Quality Checker — SDQC
Scientific Data Quality Checking and Correction Recommendation Platform

Version: 1.0 | Date: December 15, 2026 | Status: Baseline specification for implementation and review

## 1. Introduction and Scope
**1.1 Purpose:** Build a local web application that enables researchers to upload a CSV file, understand its structure, identify quality issues, review statistics and charts, and obtain a report and recommendations without modifying the original measurements.

**1.2 Requirements sources:** The project brief supplied as an image (a simplified scientific data quality checking platform), the preceding engineering analysis, and the user's amendment concerning variable file structures and suggested corrections without applying them. Technical details and numerical limits not stated in the brief are proposed design decisions for this version.

**1.3 Users:** Researchers, students, and experimental data users across different disciplines. One local user per session, without accounts or permissions.

**1.4 In scope:** CSV upload, structure discovery, review of validation settings, detection of missing and non-numeric values and suspicious readings, statistics, charts, row classification, separate recommendations, a report and annotated CSV, sample data, tests, and documentation.

**1.5 Out of scope:** Login, cloud databases, multiple users, a separate API, artificial intelligence and machine learning, automatic correction, deletion or imputation, in-app table editing, Excel or PDF input, and validation of scientific conclusions without a reference. A persistent change log is not required because data is not edited within the application.

**1.6 Definitions:** Missing value: a cell without a measurement according to the configured missing-value markers. Invalid value: a value that violates an approved numeric type or explicit rule. Suspicious reading: a parseable numeric value outside a declared criterion. Recommendation: a non-binding note, formatting alternative, or estimate. Annotated file: a copy of the data with status-related columns only.

**1.7 Priorities:** All FR and BR requirements below are essential for the target release unless explicitly identified as optional enhancements. The technical metrics in the NFR section are proposed acceptance targets, not actual test results.

<!-- PAGE -->
## 2. System Perspective and User Journey
**2.1 Workflow:** Upload file → validate and parse → preview structure → infer types and criteria → review settings → analyze quality → calculate statistics → view charts and table → review recommendations → download report and annotated copy.

**2.2 Use cases**
| ID | Use case | Outcome |
|---|---|---|
| UC-01 | Upload a CSV file | Preview or understandable error message |
| UC-02 | Review the file and settings | File-specific column types and rules |
| UC-03 | Run analysis | Issues, statistics, and row statuses |
| UC-04 | Inspect results | Filters, charts, and issue details |
| UC-05 | Review recommendations | Alternatives or guidance without editing |
| UC-06 | Export outputs | Annotated CSV and separate report |
| UC-07 | Change settings or file | Reanalysis or a new file session |

**2.3 Main flow:** The researcher uploads a valid file; the system displays a preview, column names, and proposed types; the researcher accepts or modifies the settings and starts analysis; results, recommendations, and the report are presented. Analysis may run directly with the proposed settings when no ambiguity prevents parsing.

**2.4 Alternative flows:** If the file is malformed, analysis stops and the reason is displayed. If no numeric columns exist, type review and missing-value checks remain available, and statistical limitations are explained. When a rule changes, previous results become stale and cannot be exported as results of the new settings until reanalysis.

**2.5 Assumptions:** The file is tabular and has a header row; each row represents an observation or measurement according to its context. The system does not assume measurement units, time, or physical bounds from a name alone. The user does not need an internet connection after the dependencies have been installed.

<!-- PAGE -->
## 3. Functional Requirements: Input and Dynamic Configuration
**FR-01 — File upload:** Support one CSV file per analysis session, displaying its name and size. Reject unsupported formats and files exceeding the declared limit. Never execute content from the file.

**FR-02 — Parsing and validation:** Detect encoding and delimiter where possible (UTF-8 and UTF-8 BOM; common delimiters such as comma, semicolon, and tab). Allow manual selection when ambiguous. Reject empty or duplicate headers and structurally inconsistent records with a clear message; never silently skip malformed rows. Inform the user when a header-only file contains no measurements.

**FR-03 — Original preservation and preview:** Retain the uploaded file unchanged; read raw textual values before conversion (e.g., 001 or NA), display row and column counts and a limited preview. Preserve row and column order. Result row numbers start at 1 for the first logical data record, not the physical CSV line number.

**FR-04 — Schema discovery:** Identify column names and likely types: numeric, date/time, text/category, identifier, and undetermined. Display the proposed type, conversion ratio, and reasons for the suggestion. No fixed schema or mandatory scientific column names are imposed.

**FR-05 — Schema review:** Allow the user to change column types, select measurement columns, choose an optional chart axis, and specify any columns required by the researcher's experiment. Do not automatically treat identifiers or dates as numeric measurements. Without a reference schema, absent columns cannot be inferred from the file alone; the user may optionally specify them.

**FR-06 — Validation settings:** For each measurement column, allow automatic statistical outlier detection, researcher-defined lower/upper bounds, or disabled outlier checking. Support missing-value markers and the decimal separator according to the file. Display the rules used and reasons why a criterion is unavailable when data is insufficient. Reject reversed bounds and conflicting settings.

**FR-07 — Session isolation:** Replacing the file clears its old settings and results; changing settings disables export of stale results until reanalysis. Data is not shared between files or users.

<!-- PAGE -->
## 4. Functional Requirements: Analysis and Results Presentation
**FR-08 — Missing-value detection:** Identify empty or whitespace-only cells and approved missing-value markers. Count them per column and in total. Zero is not missing. Review ambiguous markers such as NA according to the column type.

**FR-09 — Invalid-value detection:** Check numeric conversion in approved measurement columns, identifying non-numeric text and non-finite values such as Inf. Preserve the raw value. Text in an approved text column is not classified as a numeric error.

**FR-10 — Suspicious-reading detection:** Apply each column's rule only to finite numeric values. Record the criterion name, bounds, and reason for the flag. An outlier is not necessarily erroneous and is never deleted.

**FR-11 — Row classification:** Produce one primary status per row and record all cell issues and reasons. Proposed priority order: INVALID, then MISSING, then NEEDS_REVIEW, then VALID. VALID means that no issue was detected under the applied rules, not that scientific correctness is guaranteed.

**FR-12 — Statistics:** For each measurement column, display count, mean, minimum, and maximum of analyzable numeric readings, plus a separate group for readings not flagged by the criterion. Explain each group's size and exclude missing and invalid values from calculations. Display N/A for an empty group instead of an artificial zero.

**FR-13 — Results dashboard:** Display total rows and columns; counts of missing, invalid, and suspicious cells; and counts of affected and valid rows. Distinguish cell counts from row counts, since one row may contain several issues.

**FR-14 — Detailed results:** Provide a table filterable by column, status, and issue type, showing the raw value, row number, and reason. Display row statuses without adding alternative values to the data table.

**FR-15 — Charts:** Plot numeric readings against row number or a user-selected time/numeric axis; distinguish suspicious readings with a distinct color and marker and show the criterion bounds. Do not plot missing or non-numeric values as zero or connect gaps as if they were actual measurements. A distribution chart or issue comparison chart is an optional enhancement.

<!-- PAGE -->
## 5. Functional Requirements: Recommendations and Outputs
**FR-16 — Recommendation engine:** Generate separate notes for each issue for which a recommendation can be made. Display row number, column, original value, issue type, proposed value (if any), method, rationale, and limitations. The engine is not an automatic corrector.

**FR-17 — Recommendation types:** (a) Deterministic formatting correction when numeric representation is unambiguous under the file settings, such as removing whitespace or normalizing the decimal separator. (b) Optional statistical estimation for missing or non-numeric values if the researcher enables a suitable method. (c) Source or instrument review for outliers or insufficient evidence. The engine does not automatically replace an outlier with the mean.

**FR-18 — Recommendation separation:** Display an independent Correction Recommendations section with filters for issue type and suggestion method. Recommendations may be copied manually. There is no apply-correction button and no in-app cell editing. Alternative values are not added to the table or annotated CSV.

**FR-19 — CSV export:** Download a copy containing all records, columns, and raw values in the same order, with derived columns for row status and issue reasons only. If added column names conflict with original names, choose non-conflicting names and disclose them. Export quoting and encoding may differ, but logical cell values must remain unchanged. Warn about opening formula-like values in Excel; never execute formulas or silently change values.

**FR-20 — Report:** Provide a downloadable standalone HTML report (the proposed first-release format) containing file identity and structure, analysis time, engine version, settings and criteria, quality indicators, statistics, issue details, recommendations in a separate section, and analysis limitations. The report can be printed to PDF from a browser; native PDF generation is optional. Escape uploaded text in HTML to prevent its interpretation as code.

**FR-21 — Error states:** Provide clear messages when data is absent, parsing fails, the sample is insufficient, or export cannot be completed. Offer an action to return to settings or upload a different file. Do not expose stack traces or local paths in the normal user interface.

<!-- PAGE -->
## 6. Business Rules and Proposed Algorithms
**BR-01 — Original immutability:** Analyze a separate in-memory copy without modifying uploaded bytes or deleting records. The annotated file retains original cell values; numeric conversion is internal and for calculations only.

**BR-02 — Type inference:** After excluding missing-value markers, propose a numeric type if at least 80% of values can be converted to finite numbers, unless there is evidence of an identifier or time column. If the ratio is lower but numeric readings exist, present the column for review instead of ignoring the possibility that it is a measurement. An entirely empty column is undetermined. The threshold is a proposed, reviewable default, not a scientific rule.

**BR-03 — Missing-value markers:** Empty strings, whitespace, NaN, NULL, and an em dash according to column settings. Preserve raw text until classification is approved. Check missingness before numeric conversion; the same cell is not both missing and invalid.

**BR-04 — Automatic outlier criterion:** Apply the IQR method independently to each measurement column. Q1 and Q3 are the 25th and 75th percentiles using linear interpolation; IQR = Q3 − Q1; bounds are Q1 − 1.5 × IQR and Q3 + 1.5 × IQR. Proposed default: at least 8 finite numeric readings and IQR greater than zero. If these conditions are not met, do not issue an automatic judgment; show why and offer manual bounds. The bounds themselves are accepted; only values outside them are flagged. Do not iteratively exclude outliers when estimating the bounds.

**BR-05 — Domain bounds:** If the researcher provides a scientific range, use it instead of IQR for that column, displaying the source/note if supplied. The system does not infer definitive physical, medical, or chemical bounds from a column name or distribution alone.

**BR-06 — Estimation policy:** Disable numeric estimates by default until the researcher chooses to use them. The median is a general option when at least 5 unflagged readings are available. Linear interpolation is an option only for an ordered series, between two valid points surrounding a missing value, with an approved increasing numeric/time axis and no endpoint extrapolation. If calculation is not possible, show no alternative value. An estimate is not described as a real measurement and is not included in statistics.

**BR-07 — Reproducibility:** The same file, settings, and engine version produce the same classifications, statistics, and recommendations, except metadata such as report time. Display all applied criteria for review.

<!-- PAGE -->
## 7. Data Model and Worked Example
**7.1 Logical data model (in memory)**
| Entity | Contents |
|---|---|
| Dataset | Name, fingerprint, headers, raw values, record order |
| ColumnProfile | Column name, inferred and approved types, conversion ratio |
| AnalysisConfig | Parsing, missing-value and type settings, bounds per column |
| QualityIssue | Row number, column, raw value, type, rule, reason |
| RowResult | Row number, primary status, list of issues |
| ColumnStatistics | Count, mean, minimum and maximum for each numeric group |
| Recommendation | Issue reference, method, optional alternative, rationale |
| AnalysisResult | Structure, settings, indicators, statistics, recommendations |

**7.2 Example:** The Signal, Temperature, and Time columns are illustrative only. Signal is manually approved as a numeric measurement; the small sample is insufficient for default IQR, so assume the researcher sets a Signal range from 0 to 100. This range is not a universal scientific criterion.
| Time | Signal | Temperature | Status |
|---|---|---|---|
| 10 | 24.1 | 20 | VALID |
| 11 | — | 21 | MISSING |
| 12 | Error | 22 | INVALID |
| 13 | 420 | 20 | NEEDS_REVIEW |

Result: 4 rows, 1 valid, 3 affected, 1 missing cell, 1 non-numeric cell, 1 suspicious cell. Signal's numeric statistics include 24.1 and 420 (count 2, mean 222.05). The unflagged group includes only 24.1 (count 1).

Independent recommendations section: Rows 2 and 3: review the source; no default estimate due to insufficient sample size and disabled estimation. Row 4: review the reading of 420, the instrument, and the unit of measurement; no assumed numeric alternative. Additional formatting example: the value ` 24.1 ` may be suggested as `24.1` when displaying a formatting note, without changing the cell. Whitespace alone is not a numeric error if conversion succeeds; formatting notes are optional and separate from error counters.

<!-- PAGE -->
## 8. Architecture, Interfaces, and Technologies
**8.1 Architecture:** A modular local application within a single Python process. The Streamlit interface calls analysis logic independent of the UI. Pandas for table processing, Plotly for charts, and Pytest for testing. No separate backend or API, and no database. Compatible dependency versions are selected and pinned in the requirements file during implementation.

**8.2 Modules and responsibilities**
| Proposed path | Responsibility |
|---|---|
| app.py | User interface and analysis workflow orchestration |
| sdqc/loader.py | CSV parsing and structural error handling |
| sdqc/profiler.py | Type inference and column profiles |
| sdqc/config.py | Validation settings and their validation |
| sdqc/validator.py | Missingness, conversion, and numeric rules |
| sdqc/outliers.py | IQR and manual bounds |
| sdqc/analyzer.py | Validation orchestration and row classification |
| sdqc/statistics.py | Independent statistics |
| sdqc/recommendations.py | Suggestions without data modification |
| sdqc/visualization.py | Charts and markers |
| sdqc/reporting.py | CSV and HTML report |
| sdqc/models.py | Data and result models |
| data/ ; tests/ ; docs/ | Samples, tests, and documentation |

**8.3 User interface:** English is proposed as the application language; the original version of this specification was written in Arabic (this is its English translation). A responsive scientific interface includes Upload & Preview, Column Profile & Settings, Overview, Issues & Statistics, Visualizations, Correction Recommendations, and Export. Distinguish statuses with text and color, not color alone. Provide a preview before analysis and a message when no results exist. Light and dark themes are optional enhancements.

**8.4 External interfaces:** Local CSV input; CSV and HTML outputs. No external connectivity is required during analysis. The interface does not call AI services or databases. Use Streamlit session state to retain file and configuration state.

<!-- PAGE -->
## 9. Non-Functional Requirements and Quality Criteria
| ID | Requirement and proposed verification criterion |
|---|---|
| NFR-01 | Data integrity: identical original-file fingerprint before and after analysis; identical original logical cell values and record counts in the annotated CSV. |
| NFR-02 | Accuracy: validation and statistics agree with manually calculated fixtures; relative or absolute numeric tolerance of 1e-9 in suitable tests. |
| NFR-03 | Performance: target analysis of 10,000 rows × 20 columns within 5 seconds, excluding upload and rendering time, on a reference machine documented during testing. |
| NFR-04 | Resource limits: initial limits of 20 MB per file, 100,000 records, and 100 columns; clearly reject any limit exceeded before analysis. No runtime guarantee at maximum limits. |
| NFR-05 | Reliability: no application crashes for the input cases specified by the tests; actionable error messages. |
| NFR-06 | Privacy: local processing without transmitting data or automatically saving user files to disk; bind the application to the local machine. |
| NFR-07 | Usability: clear workflow, preview, filters, readable labels, and invalid-setting messages. |
| NFR-08 | Maintainability: logic separate from Streamlit, testable functions, documented interfaces and analysis rules. |
| NFR-09 | Portability: documented Windows operation with Python and a virtual environment; other systems supported to the extent that dependencies are compatible. |
| NFR-10 | Security: do not execute CSV content; escape values in reports; warn about Excel formula risks; do not log file contents or sensitive paths. |
| NFR-11 | Reproducibility: deterministic results for the same inputs, settings, and version, with criteria documented in the report. |

**9.1 Constraints and risks:** Type inference may be wrong when most measurements are malformed or when numeric values are identifiers; mitigate through type preview and override. IQR may flag genuine phenomena; mitigate with neutral flags and domain rules. Missing-value estimates may be misleading; mitigate by disabling them by default and separating them from calculations. Performance varies with the machine and file structure; test it before accepting the target.

<!-- PAGE -->
## 10. Testing, Acceptance Criteria, and Traceability
The official minimum is three tests; the following suite is proposed to assure quality for the full release. No actual implementation results exist yet.
| Test | Requirements | Pass criterion |
|---|---|---|
| T01 | FR01–03 | Valid CSV upload and correct preview, with original preserved |
| T02 | FR02,21 | Clear rejection of malformed CSV, duplicate headers, or empty file |
| T03 | FR04–06 | Discover two different schemas and override types and bounds |
| T04 | FR08–09 | Distinguish missingness from non-numeric text, zero, and Inf |
| T05 | FR10, BR04 | Correct IQR bounds; no judgment for small samples or IQR=0 |
| T06 | FR06,10 | Inclusive manual bounds; reject reversed range |
| T07 | FR11,13–14 | Multi-issue row: complete reasons and separate counts |
| T08 | FR12 | Correct statistics for both groups; empty group N/A |
| T09 | FR15 | Distinguish outliers and do not represent missing values as zero |
| T10 | FR16–18 | Formatting suggestion, optional estimate, or abstention; no modification |
| T11 | FR16–17, BR06 | Median and interpolation obey prerequisites; no extrapolation |
| T12 | FR19–20 | Complete export without alternatives; correct and safe standalone report |
| T13 | FR07 | File or rule changes invalidate previous results |
| T14 | NFR01,11 | Stable fingerprint and deterministic reanalysis |
| T15 | NFR03–04 | Measure performance and reject exceeded resource limits |
| T16 | FR01–21 | End-to-end workflow from upload to download |

**10.1 Acceptance gate:** All essential tests pass; no silent loss or alteration of data; UI, report, and annotated copy agree; and applied criteria and recommendations are clear. Document any missed performance target rather than claiming success. Test the UI flow with clean data and data containing varied issues.

<!-- PAGE -->
## 11. Implementation and Delivery Plan
| Milestone | Deliverables and exit criteria |
|---|---|
| M0 | Establish SRS, analysis rules, and project structure; confirm decisions |
| M1 | Environment, files, and CSV fixtures; a minimal application runs |
| M2 | CSV parsing, schema discovery, and settings; input tests pass |
| M3 | Quality engine, row classification, and statistics; manually calculated tests |
| M4 | Independent recommendation engine; test estimation, abstention, and immutability |
| M5 | Streamlit interface, charts, and filters; main workflow passes |
| M6 | HTML report and annotated CSV; verify data and output consistency |
| M7 | Comprehensive testing, performance, security, and user experience; actual results report |
| M8 | English README, documentation, GitHub repository, and final delivery |

**11.1 Mandatory deliverables from the brief:** A working local application, a sample file containing clean and erroneous cases, an analysis report, CSV export, at least three tests, an English README, and a GitHub repository. Under the approved amendments, the application must also support varied files and display recommendations separately without applying them.

**11.2 Proposed additional engineering deliverables:** SRS in docs, sample datasets from at least two scientific disciplines, requirements.txt and .gitignore, documented validation rules, actual test results, and UI screenshots. Do not include private research data or user files in GitHub without permission.

**11.3 User-approved decisions:** No fixed schema, settings that adapt to the file, separate correction recommendations, and no modification of original data. English UI, HTML report, IQR and its bounds, type inference rules, median/interpolation estimates, and resource limits remain proposed engineering decisions that may be adjusted before implementation. Do not claim scientific accuracy that cannot be established from the data.

**11.4 Next step:** Convert this document into a Master Prompt for Codex and Antigravity, covering implementation milestones, stop and verification conditions, scope control, testing, and documentation. This specification does not contain a software implementation or claimed test results.
