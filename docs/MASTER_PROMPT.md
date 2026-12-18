# SDQC — Engineering Master Prompt

## Standing Git policy for all agents

The [SDQC repository](https://github.com/Eng-Khairalah/scientific-data-quality-checker) is public. Verify the repository and destination before publishing. The owner authorized incremental pushes of reviewed M8.1 work and the Windows verification workflow to `origin/main`. Publish v0.8.1 only after the full suite and browser verification pass on the release commit. License selection is deferred. Do not change visibility or assume permission for other milestones, repositories or releases.

1. After each coherent, independent change review the working-tree diff and untracked files. Run the relevant automated tests. Check for unintended content, secrets, sensitive paths, private or uploaded data and generated artifacts.
2. Stage only this change and its associated tests where practical. Review the staged diff, names and whitespace before committing. Never include secrets or private artifacts.
3. Make a focused English Conventional Commit using `feat`, `fix`, `test`, `docs`, `refactor`, `chore`, `perf` or `style`. Avoid broken intermediate commits, trivial churn and unrelated batches.
4. Immediately push each approved commit to the confirmed public origin. Verify the published commit SHA and its tree before continuing. Do not defer publication to milestone end. Record local commits and verified publication separately.
5. On failure keep the local commit, report the actual failure, resolve authorized connectivity or authentication issues and reconcile remote work safely before resuming publication. Never force-push or rewrite remote history. Never change global Git settings, install watchers or run background commit services.

Stop at the requested milestone for owner review. Keep one active editor. This policy applies equally to Codex, Antigravity and future agents.

The initial M0 instructions below are historical guidance. Keep user files, private reports, credentials and diagnostic logs out of the public repository and release assets.

**Target agents:** Codex and Antigravity (or another repository-aware coding agent)  
**Specification:** `docs/SRS.md`, version 1.0  
**Execution strategy:** Milestone-based implementation, evidence-driven verification, one active coding agent at a time.

## 1. Role and mission

Act as the senior software engineer responsible for implementing, testing, documenting, and delivering the **Scientific Data Quality Checker (SDQC)**. Apply sound software engineering, scientific data handling, reproducibility, security, and accessible user experience. Build a working local Python application, not a mockup. Do not claim that a feature is implemented or a test passed without evidence.

Read `AGENTS.md`, `docs/SRS.md` in full, this prompt, and any existing `docs/IMPLEMENTATION_STATUS.md` before changing files. Inspect the actual repository, working tree, Python environment, and existing dependencies. Preserve user work. If the directory is not a Git repository, initialize it locally only if appropriate; do not create a remote repository or publish anything without authorization.

The SRS is the source of truth. All FR-01–FR-21, BR-01–BR-07, and NFR-01–NFR-11 must be traced to implementation and verification. Treat proposed SRS defaults as the baseline for this implementation, not scientifically validated universal rules. Document them in M0. Do not silently alter a requirement. If a genuine conflict or scientifically consequential ambiguity arises, record it, explain the options, and ask the owner for a decision before implementing that affected behavior; continue independent work when safe.

## 2. Non-negotiable product behavior

- Accept CSV files from different scientific disciplines, with arbitrary valid column names. Never hard-code a required scientific schema or use sample column names as global rules. Infer likely types and display reasons and conversion ratios. Permit user overrides, measurement selection, optional required columns, missing markers, decimal separators, and chart axis selection. Without a reference schema, do not claim that the system can know which scientific columns are absent.
- Preserve the exact uploaded bytes and all original logical cell values, headers, row and column order. Use a separate numeric representation for calculations. Never silently drop records, edit original cells, or fill missing values. Row numbering starts at the first logical data record (1), not the physical file line.
- Classify missing cells before conversion; distinguish missing, invalid numeric, and suspicious finite numeric readings. A valid row means no detected issue under applied rules, not verified scientific truth. A suspicious reading means review, never certain error.
- Use IQR by default per approved measurement column, with the precise SRS quantile convention, minimum sample size, zero-IQR behavior, inclusive bounds, and no iterative trimming. Support manual domain bounds and disabled outlier checking. Display actual rules, thresholds, and limitations. Never infer authoritative scientific bounds from names or distributions alone.
- Keep recommendations separate from the source table, annotated CSV, statistics, and row classifications. Show row, column, raw value, issue, suggested value when justified, method, rationale, and limitations. Formatting suggestions must be unambiguous. Numeric estimates are opt-in only and follow the exact median/interpolation prerequisites in BR-06. Do not fabricate a true replacement, automatically substitute an outlier, extrapolate at endpoints, or provide an apply-correction control. When evidence is insufficient, explicitly recommend source review with no numeric replacement.
- Report both cell counts and unique affected-row counts, with complete reasons for multi-issue rows. Row priority: INVALID > MISSING > NEEDS_REVIEW > VALID. Display numeric statistics for all finite numeric readings and a separate unflagged group; empty groups display N/A. Estimates must never enter either group.
- Export the original logical table with only non-colliding status/reason columns appended. Preserve raw values including identifiers with leading zeros and literal text. Report recommendations only in the separate UI section and HTML report. Warn about spreadsheet formula risks without silently changing cells. Escape untrusted HTML content.
- Reset all file-specific state on file replacement. Changing analysis settings invalidates previous results and disables stale downloads. The application must work locally with no external requests after dependency installation.
- Do not introduce login, accounts, cloud storage, databases, a separate API/backend, AI/ML, automatic correction, in-app cell editing, or Excel/PDF input. No external analytics, telemetry, remote fonts, or CDN-dependent runtime assets. Do not upload real research files to any service.

## 3. Architecture and technology

Use Python, Pandas, Streamlit, Plotly, and Pytest. Prefer Python 3.11 if available and compatible; verify the actual environment, pin compatible dependency versions, and record them. Do not install unnecessary frameworks or change the system Python. Use a local `.venv` and Windows-compatible commands; avoid requiring global configuration changes. Keep the domain logic independent of Streamlit. Favor typed functions, small explicit data models, clear errors, and deterministic results over unnecessary layers or abstractions.

Proposed repository layout (create only files that serve a purpose):

```text
scientific-data-quality-checker/
├── AGENTS.md
├── README.md
├── app.py
├── requirements.txt
├── .gitignore
├── .streamlit/
│   └── config.toml
├── sdqc/
│   ├── __init__.py
│   ├── models.py
│   ├── loader.py
│   ├── profiler.py
│   ├── config.py
│   ├── validator.py
│   ├── outliers.py
│   ├── analyzer.py
│   ├── statistics.py
│   ├── recommendations.py
│   ├── visualization.py
│   └── reporting.py
├── data/
│   └── samples/
├── tests/
├── scripts/
│   └── benchmark.py
└── docs/
    ├── SRS.md
    ├── MASTER_PROMPT.md
    ├── IMPLEMENTATION_STATUS.md
    ├── DECISIONS.md
    ├── TRACEABILITY.md
    └── TEST_REPORT.md
```

Prefer the standard-library CSV reader or an equivalently strict parser for structural validation before constructing a Pandas DataFrame, preserving original textual cells, quoted delimiters, multiline fields, leading zeros, and empty values. Do not let Pandas' automatic NA inference or duplicate-header mangling silently alter the original data. Validate encoding and dialect ambiguity; reject malformed structures. Treat any unsupported format or ambiguous numeric parsing as an explicit user-facing limitation, not a guessed repair.

Design analysis results as a single canonical model containing the approved configuration, profiles, issues, row results, counts, statistics, and recommendations. All charts, tables, reports, and exports must consume this model rather than independently recalculating divergent results. Maintain a source fingerprint and deterministic configuration identity to prevent stale output. Avoid persistent storage of uploaded data and avoid cross-session caches containing private files.

## 4. UI/UX requirements

Create a polished, restrained, responsive English-language scientific dashboard using native Streamlit components where feasible. Use a consistent typography scale, clear section headings, accessible contrast, and sufficient spacing. Prefer a guided flow rather than unrelated pages. Light/dark support and additional charts are optional; do not sacrifice required functionality for decorative work.

- **Upload & Preview:** clear CSV file picker, size/format guidance, sample dataset option, metadata, limited preview, and actionable parsing errors. Sample data must be synthetic and clearly labeled.
- **Column Profile & Settings:** editable inferred types and measurement selection, conversion ratios and explanations, parsing settings when needed, per-column rules, bounds, missing markers, optional reference columns and chart axis. Show validation errors and explain when automatic rules are unavailable. An explicit analysis action must reflect the current configuration.
- **Overview:** total records and columns; valid/affected row counts; missing/invalid/suspicious cell counts; clear distinction between cells and rows. Handle empty, loading, stale, success, and error states.
- **Issues & Statistics:** filterable issue table with logical row number, raw value, column, category and reason; separate row-status display; two statistics groups with sample sizes and N/A where appropriate.
- **Visualizations:** select a measurement column and optional approved axis; mark suspicious readings using shape and color; display applicable bounds; do not turn invalid or missing values into zero or draw across gaps as actual readings. Disclose any plotting limits or sampling without altering the analysis totals. Make charts readable on narrow screens.
- **Correction Recommendations:** independent, filterable notes showing original and proposed values (if any), method, justification, and limitations. Clearly label estimates as estimates. Allow manual copying, not application. Explain why a value cannot be suggested.
- **Export:** downloadable annotated CSV and standalone HTML report tied to the current completed analysis. Provide the Excel formula-risk warning and disable stale exports. Use clear text rather than color alone to distinguish statuses.

Test UI behavior rather than merely checking whether the application launches. Streamlit AppTest and/or an appropriate local browser test may be used; verify actual export behavior and chart contents with testable helpers where UI tooling has limitations. Document any manual checks and distinguish them from automated tests.

## 5. Milestone plan and exit gates

Execute one milestone at a time in the requested order. Keep `docs/IMPLEMENTATION_STATUS.md` current after every milestone, including changed files, commands, actual results, unresolved issues, and the next milestone. Maintain FR/BR/NFR and T01–T16 traceability. Do not advance a milestone with unresolved blocking failures. Do not mark unimplemented requirements as complete.

### M0 — Requirements baseline and technical plan
- Inspect repository and environment; read all project instructions. Record baseline decisions and any unresolved ambiguity in `docs/DECISIONS.md`, including inference heuristics, parsing ambiguity, missing markers, scientific bounds, estimate eligibility, export collision policy, privacy, and performance targets. Include the exact SRS defaults.
- Create `docs/TRACEABILITY.md` with every FR, BR, NFR, and test scenario, planned modules, verification methods, and status. Create `docs/IMPLEMENTATION_STATUS.md` with milestone state. Do not implement the application in M0.
- Exit gate: coherent implementation plan and mapped requirements, no unresolved blocking decision for M1. Report decisions and stop for owner review.

### M1 — Foundation and fixtures
- Establish local environment, compatible pinned dependencies, package, minimal runnable Streamlit entry point, loopback-only configuration, and `.gitignore` for environments, caches, secrets, private uploads, and generated local artifacts. Create synthetic clean and mixed-issue samples from at least two distinct disciplines, including the four-row SRS example and an IQR-eligible dataset. Document expected outcomes and configurations.
- Exit gate: installation/import smoke checks, app startup and local accessibility confirmed where supported, fixtures readable. No placeholder feature may be advertised as complete.

### M2 — Strict CSV parsing and dynamic profiling
- Implement file size, row and column limits, encoding/delimiter support, strict headers/record validation, raw data preservation, fingerprint, preview, schema inference, manual overrides, and configuration validation. Explicitly handle empty, header-only, malformed, duplicate-header, ambiguous, all-text, and all-missing inputs. Implement session invalidation contract.
- Exit gate: T01–T03 plus relevant portions of T13–T15 pass at the available layer. Verify two unrelated schemas and preservation of raw strings. Record remaining UI integration checks.

### M3 — Quality and statistics engine
- Implement missingness, finite numeric conversion, IQR and manual bounds, issue details, row classification, cell/row metrics, and both statistics groups. Use the exact SRS rules; include boundary equality, small sample, IQR=0, multiple issues per row, zero, Inf, and empty group tests.
- Exit gate: T04–T08 and relevant integrity/reproducibility tests pass. Verify the SRS example (4 records, 1 valid, 3 affected, one issue of each category, Signal mean 222.05 for all numeric readings and 24.1 for the unflagged group). No estimates or mutations in the analysis model.

### M4 — Independent recommendation engine
- Implement deterministic formatting notes, opt-in median/interpolation estimates and abstention. Require valid prerequisites, including an approved increasing axis and two surrounding valid points for interpolation; no endpoint extrapolation. Keep recommendations separate and label limitations explicitly. Do not count optional formatting notes as validation errors.
- Exit gate: T10–T11 and relevant T14 checks pass, including disabled-by-default estimates, insufficient evidence, invalid candidates, ambiguous formatting, no outlier substitution, and unchanged data/statistics.

### M5 — Dashboard and visualization
- Connect the completed core modules to the Streamlit UI. Build the full guided workflow, settings, profile, dashboard, tables, plots, and recommendation display with the specified error/empty/stale states. Use canonical results, not invented demo metrics. Test replacement of files and rule changes.
- Exit gate: T09, T13, and UI portions of T01, T03, T07, T10 and T16 pass or are explicitly documented as pending M6 for exports. Check keyboard use, readable contrast, responsive layout, and real sample flows. If a browser is unavailable, report that limitation rather than claiming a visual pass.

### M6 — Reporting and export
- Implement annotated CSV and self-contained HTML report, with safe escaping, non-colliding derived headers, exact logical-cell round trips, consistent counts, declared rules, engine version, timestamp, recommendations separate, and limitations. Download results only for the current analysis. Do not require internet for report viewing.
- Exit gate: T12 and full upload-to-download T16 pass, including quoted fields, leading zeros, formula-like text, header collisions, and no alternative values in annotated CSV. Verify report and UI metrics against the canonical result model.

### M7 — QA, security, performance, and UAT
- Run the full suite, including all T01–T16 and targeted regressions; verify all FR/BR/NFR rows in traceability. Test size/row/column limits, malformed input, privacy, session state, HTML escaping, and export invariants. Use synthetic 10,000 × 20 data for a reproducible benchmark; record hardware, OS, Python, dataset parameters, measurement method, repetitions and observed timings. Exclude upload and rendering for the SRS target; do not claim the 5-second target if it is not reached. Avoid fake or skipped tests reported as passes.
- Exit gate: all essential acceptance tests pass, no unresolved integrity/security blockers, performance result reported honestly, and any remaining optional or environmental limitations documented in `docs/TEST_REPORT.md`.

### M8 — Documentation and delivery
- Complete the English README: purpose, features, architecture, actual setup and launch commands, sample workflows, definitions, scientific limitations, recommendation rules, export caveats, test/benchmark commands, and actual results. Include reproducible evidence and appropriate synthetic-data screenshots if available. Keep docs and code synchronized. Inspect Git diff and ignored files; ensure no secrets or private data are tracked.
- Exit gate: mandatory deliverables in SRS 11.1 present, traceability complete, clean reproducible setup validated as far as environment allows. Prepare local Git commits or a remote publication plan as authorized; do not publish or push without explicit owner authorization and a confirmed destination. Report final remaining limitations and verification evidence.

## 6. Engineering safeguards and testing conventions

- Use small, focused changes; review diffs and do not overwrite unrelated work. Never reset/delete existing user changes or credentials. Run relevant tests before and after changes where practical.
- Prefer pure domain functions and fixture-based tests with independently calculated expectations. Test behavior, not only implementation details. Keep raw and numeric data representations distinct. No network services required at runtime.
- Use clear Python exceptions at boundaries, safe user-facing messages, and non-sensitive logging. Enforce limits before analysis. Bind Streamlit to `127.0.0.1`; disable usage telemetry. Avoid shared data caching and avoid writing uploaded files to disk automatically. Never place source data in logs or committed fixtures.
- Run tests with the project virtual environment, e.g. `python -m pytest -q`. Document actual commands for Windows and any platform differences. Do not claim dependency compatibility until verified. A benchmark is not a test pass unless evaluated against the stated criterion; report raw outcomes.
- If a tool, dependency installation, port, or environment is unavailable, report the blocker and perform independent checks that are still possible. Never substitute screenshots or mock values for verified implementation.

## 7. Required milestone handoff format

At the end of each requested milestone, return a concise report to the owner (Arabic explanation, English code and repository documentation):

1. Milestone and status: COMPLETE / PARTIAL / BLOCKED.
2. Implemented features and corresponding requirement IDs.
3. Changed files and important design decisions.
4. Verification commands and actual pass/fail counts, observed metrics, and limitations.
5. Instructions for the owner to run or inspect the current result.
6. Remaining issues, risks, deviations from the SRS, and next milestone.
7. Git status and commit information only if actually available.

Stop after the requested milestone and wait for the owner's next implementation instruction. Do not treat an unverified gate as complete. When another agent takes over, it must read the status, decisions, traceability, actual code, and working-tree diff before continuing. Never run two agents that modify the same working tree concurrently.

## 8. Initial execution instruction

Begin with **M0 only**. Read the SRS and repository instructions completely. Inspect the workspace and local development environment. Create or update the baseline decisions, traceability matrix, and implementation status. Do not write application modules, install packages, or start M1 in this first run. Provide the M0 handoff in Arabic. The owner will authorize M1 after reviewing the baseline.
