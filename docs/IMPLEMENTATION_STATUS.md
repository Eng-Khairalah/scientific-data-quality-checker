# SDQC implementation status

## Post-delivery audit · 19 December 2026

Use the [updated Windows launcher](../README.md#windows-quick-start) from current main or the local delivery archive. The original [v0.8.1 release](https://github.com/Eng-Khairalah/scientific-data-quality-checker/releases/tag/v0.8.1) still points to `eae3429`. It predates these corrections. The milestone remains M8 and the application version remains 0.8.1. Use the commit ID to distinguish the two builds.

The [audit evidence](TEST_REPORT.md#post-delivery-verification) records the 499-test baseline, 511 passing tests after correction, real browser downloads, independent scientific checks and measured performance. See [decisions D36–D38](DECISIONS.md#post-delivery-decisions--19-december-2026) and the [verification matrix](TRACEABILITY.md). The [nine delivery items](#srs-111-delivery-checklist) still apply. The final package adds the launcher and three synthetic CSV/HTML pairs under `examples/`, including the reference example. The external handoff records the final commit, package hash and startup check from a separate extraction.

The [Windows workflow](../.github/workflows/windows.yml) retains verification with read access. The one-time release job was retired. No new release, tag, license or deployment is included. Keep archives, generated examples and diagnostics outside Git.

## M8.1 · 18 December 2026 · Windows build 0.8.1

The [quick start](../README.md#windows-quick-start) launches a fresh copy on a free loopback port. The [worked example](../README.md#four-record-reference-example) explains the opt-in settings and the warning when a mixed column is not selected. Existing HTML files remain static. Application build 0.8.1 is separate from the M8 milestone and reporting engine 0.6.0.

[Windows verification run 50368571821](https://github.com/Eng-Khairalah/scientific-data-quality-checker/actions/runs/50368571821) on `afa3e9d77340` passed 499 tests in 31.79 seconds with no skips. The live Chrome walkthrough preserved four source records and checked their annotations and two means. The [current screenshot](screenshots/m8/reference-overview.png) comes from that run. The [test report](TEST_REPORT.md#m81-reference-workflow) gives scope and limits. License selection is deferred.

## Original handoff · 17 December 2026 · M8 final delivery

### M8 label correction

The sidebar and both HTML report modes now read `APP_MILESTONE` from `sdqc/__init__.py`. Reporting remains 0.6.0. Restart the updated app after saving your work and prepare new reports to see the label. Previously saved reports and historical screenshots keep their original labels.

The focused check regenerated both examples and compared them with the original M8 delivery. The CSV files matched byte for byte. Only the badge and timestamps changed in the HTML. The sidebar markup was checked in isolation and the four summary and detailed reports were rendered offline. The browser script now checks both labels. The full Windows suite and live browser checks below describe the original rehearsal and were not rerun for this correction.

### Original installation rehearsal

The owner approved M7. The M8 installation and acceptance rehearsal passed on Windows. Start with [the reviewer guide](../START_HERE.md) and [Windows quick start](../README.md#windows-quick-start). The source ZIP is made from the final published commit. Its commit ID, checksum and external location belong in the local delivery manifest and owner handoff. No GitHub Release, version tag, license choice or external deployment is part of this delivery.

### SRS 11.1 delivery checklist

| Required item | Location | Verified result and limit |
|---|---|---|
| Working local application | [app.py](../app.py), [Streamlit configuration](../.streamlit/config.toml), [Windows lock](../requirements-win-py311.lock) | Pass. Fresh environment, root and health checks, upload and browser workflows on loopback. Windows 3.11 only in this rehearsal. |
| Sample with clean and erroneous cases | [Environmental observations](../data/samples/environmental_observations.csv), [field guide](../data/samples/README.md) | Pass. Seven valid and three affected records out of ten. Blank at 4, invalid text at 6 and review flag at 10. All data is synthetic. |
| Analysis report | [Report generation](../sdqc/reporting.py), [report preview](screenshots/m7/offline.png), local `examples/environment.html` and `examples/physics.html` | Pass. Opened offline, checked source hashes and both statistical groups, generated A4 browser PDFs in memory. A real report may identify its source. |
| Annotated CSV | [Export controls](../export_ui.py), local `examples/environment.csv` and `examples/physics.csv` | Pass. Independently decoded ordered fields, statuses and all reasons. No estimates in CSV. Use text import for spreadsheets. |
| Three or more tests | [Scientific fixtures](../tests/test_scientific_fixtures.py), [session lifecycle](../tests/test_release_lifecycle.py), [acceptance workflow](../tests/test_release_uat.py) | Pass. 491 tests in the fresh installation. Browser checks are separate. |
| English README | [README](../README.md), [Start here](../START_HERE.md) | Pass. Walkthroughs verified in both sample selection and upload modes. Links, case, anchors and images checked. |
| GitHub repository | [Public main](https://github.com/Eng-Khairalah/scientific-data-quality-checker/tree/main) | Pass. Owner-authorized incremental pushes with live branch comparisons. Examples and source archive are local only. |
| Varied schemas | [Physics](../data/samples/physics_measurements.csv), [environment](../data/samples/environmental_observations.csv), [manual overrides](../tests/test_release_uat.py) | Pass. Physics gave eight valid records including zero. Independent axes and measurement choices, with overrides for unfamiliar layouts. |
| Separate recommendations | [Recommendations](../sdqc/recommendations.py), [review panel](../recommendation_ui.py) | Pass. Opt-in environmental median 13 for records 4 and 6. The flag at 10 was retained. No write-back or statistical substitution. |

### M8 verification record

- Started at clean public main `4b90b8f8e2d2a8d25e80eda2e2c0c989d55392b5` (86 commits). The original checkout passed 491 tests in 112.78 s. Analysis 0.3.1, recommendations 0.4.0 and reporting 0.6.0 are unchanged. The SRS and lock still have the [M7 hashes](TEST_REPORT.md#baseline-and-regression).
- Extracted only Git-tracked files from `2b242d7` outside the checkout with line-ending conversion disabled. This includes the updated downloadable sample guide. Later changes cover only entry-point and delivery documentation. Compare the final ZIP with the tested copy and check the changed documents after extraction. Use `git -c core.autocrlf=false archive --format=zip` with a new output path outside the repository to preserve original blobs on Windows.
- The Windows launcher listed only 3.9. The README's explicit interpreter fallback created a new isolated environment with 64-bit Python 3.11.17. Before installation the five direct packages were absent. Installed using the pinned requirements and Windows constraints, with cached wheels. All 40 installed versions matched inside the new environment and `pip check` passed. The full suite passed **491 tests in 124.14 s**, zero failures or skips. This was a fresh directory and environment on the same host, without a fresh OS installation or a test of fully offline package availability.
- Both existing listeners remained intact. A temporary process used the confirmed free port 8503 with the README launch and health commands. The existing [browser checks](../scripts/release_browser.cjs) restrict ports to 8501 and 8502. A QA-only copy in memory asserted port 8503 exclusively and added a guide download comparison. The tracked script was unchanged. The 5,769 downloaded guide bytes matched the file. The temporary server was stopped after testing.
- Chrome 159.0.8154.59 completed all four browser workflows. Both built-in sample choices were also exercised. The [independent checks](../scripts/check_downloads.py) compared 27 records including an extra synthetic edge case. Environmental limits were 6.5–20.5, with means 15.375 and 13.0. Physics means were 7 and 1.75. Three HTML documents opened offline with no secondary requests. Changed notes retired HTML, changed rules or input and reanalysis retired both downloads. Separate decoding and byte reconstruction matched 8,000 records per simultaneous session. Only logical record 1,235 differed and neither file contained the other session's marker. No off-origin requests or page errors were observed.
- The 102 layout checks and 35 axe scans found no reported violations. Incomplete automated assessments still need human review. These are engineering scenarios, without external-user acceptance or accessibility certification. The isolated Windows disconnect and private diagnostic paths are documented in [M7 deployment evidence](TEST_REPORT.md#primary-endpoint-verification). No traceback was found in the checked M8 server streams. Keep diagnostic output private.
- The [M7 benchmark](M7_BENCHMARK.md) remains the source of performance evidence. M8 checked the CLI and did not rerun timing trials. Suite duration measures different work. No new latency guarantee is implied.
- The final package uses the short commit ID as a filename identifier. `SHA256SUMS.txt` covers the source ZIP and local walkthrough files. Keep the examples beside the ZIP. Git receives the English documentation only. The handoff records the actual archive inspection and final synchronization.

## Historical handoffs

## M7 closure · 17 December 2026 · COMPLETE

The owner authorized replacing the obsolete server and ending its in-memory session. The primary [SDQC application](http://127.0.0.1:8501/) now runs the corrected implementation. Two independent browser runs on 8501 passed D7-01. Strict CSV decoding and independent byte reconstruction confirmed 8,000 correct records per session with no foreign marker. The endpoint passed the upload, review, download, stale-control and offline print checks. All 16 essential scenarios have passed. Stop at M7 pending explicit M8 authorization.

- The [test report](TEST_REPORT.md) contains the [primary deployment evidence](TEST_REPORT.md#primary-endpoint-verification), reproduction commands, 16 scenario results, independent references, browser and privacy evidence, six resolved code defects and remaining limitations. [Traceability](TRACEABILITY.md) records all 39 requirements. [D30–D33](DECISIONS.md) document the decisions.
- Baseline 444 tests in 68.64 s. The implementation run passed 491 in 45.15 s. At closure 491 passed again in 110.59 s during the Chrome run, zero failed or skipped. All 40 installed pins matched and pip reported no broken requirements. Original tests, SRS hash, all 40 dependency pins and scientific versions preserved. No new application dependency. Six [synthetic screenshots](screenshots/m7/Light-Overview-1440.png) are linked in the report.
- The [benchmark](M7_BENCHMARK.md) initially missed five seconds. After optimization every reference repetition passed in both the full matrix and the additional comparison. Fingerprints and verified scientific outputs matched. Formal certification and outside user acceptance are not implied.
- A Windows transport reset appeared once in the local QA stderr stream. It included interpreter paths, with no tested upload markers. The repeat produced no further traceback. Keep these ignored diagnostics private. See the test report for scope and limitations.
- The owner authorized public incremental publication of verified M7 changes to the existing main branch only. Earlier visibility and milestone instructions below are historical for this handoff. Closure started from the verified 84-commit baseline at `639fc5e`. The deployment report was pushed and matched the live branch at `ad222b1ad0f97fde461948ddd12fd2903569466a`. The owner handoff records the final documentation SHA.

## Previous handoffs

## Current handoff · 17 December 2026 · M6 COMPLETE

M5.1 was approved. **Reports & Export** now prepares independently downloadable annotated CSV and standalone printable HTML from the current local session. The [M6 verification report](M6_VERIFICATION_REPORT.md) contains affected files, exact commands, browser checks, publication evidence, limitations and screenshots. See [D27–D29](DECISIONS.md) and [current coverage](TRACEABILITY.md). Earlier entries below are historical.

- Recovered 390 passing baseline tests in 49.96 s and three already published M6 commits. Continued the unfinished report and tests. Final implementation passed 444 tests in 22.95 s, with no failures or skips. All 40 installed versions matched the Windows lock.
- T12 and T16 passed on synthetic files. T13 includes invalidation at download time. Actual browser CSV downloads matched source fields and reference outputs. Five offline HTML downloads matched regenerated canonical reports after excluding the two timestamps. Engine versions remain 0.3.1 and 0.4.0. Reporting is 0.6.0.
- The owner authorized publishing the final M6 documentation to the public main branch on 17 December. This exception applies to these five documents only.
- Stop at M6 for review. No M7 work is authorized. After authorization, verify the checkout, destination, visibility and publication scope, run the full suite and complete the separate release QA, security, performance, accessibility and user acceptance checks. Keep the [continuous publication policy](../AGENTS.md).

## Current handoff · 16 December 2026 · M5.1 COMPLETE

The interface refinement is complete. See the [UI refinement report](UI_REFINEMENT_REPORT.md), [decisions](DECISIONS.md) and [traceability](TRACEABILITY.md). The earlier M5 handoff below is historical. Grouped navigation, responsive metric cards, safe source labels, source and elapsed time, descriptive plots, read-only grids and recommendation details use the existing scientific architecture.

- The full suite passed 390 tests, including the unchanged 374-test baseline. The 40 locked packages matched. No scientific engine or SRS change.
- Real Chrome checks covered both themes, six viewport widths, keyboard navigation and emulated touch on compact tabs. See the report for limitations.
- Stop after M5.1 for owner review. Result exports remain scheduled for M6 with explicit authorization. The existing [Git policy](../AGENTS.md) applies.

## Current handoff · 16 December 2026 · M5 COMPLETE

M4 approved. Eight guided views now cover local input through independent recommendation review. The [M5 report](M5_VERIFICATION_REPORT.md) includes actual browser captures, automated results, interim failures, plot timings, limitations and per-commit verification. See [D21–D24](DECISIONS.md) and [coverage](TRACEABILITY.md). Earlier handoffs below describe their own milestones.

- The full implementation passed 374 tests including the 342 retained tests. Python 3.11.17, all 40 locked versions, analysis 0.3.1, recommendations 0.4.0 and the SRS fingerprint are unchanged.
- T09 passed. T01, T03, T07, T10, T13, T14 and T16 passed within the M5 UI boundary. The application offers no result downloads or automatic corrections.
- Stop for owner review. M6 requires explicit authorization. Recheck the checkout, live private remote and full suite before work. Use the current analysis and separately bound recommendations for M6. T12, download invalidation and full T16 remain open. Formal performance, release QA and user acceptance remain pending. Retain the [continuous publication policy](../AGENTS.md).

## Current handoff · 15 December 2026 · M4 COMPLETE

M3 approved with the D17 column-specific negative sentinel clarification. Independent recommendations, opt-in median and interpolation, formatting, review guidance, abstention, session checks and the separate review section are implemented. The [verification report](M4_VERIFICATION_REPORT.md) records exact files, commands, corrected new test expectations, scientific controls, browser findings, timing and remote publication. [Traceability](TRACEABILITY.md) and [decisions](DECISIONS.md) define the scope.

- `.\.venv\Scripts\python.exe -m pytest -q -ra` passed 342 tests in 11.24 s on the implementation at `b69818e`. All 225 earlier checks remain unchanged. All 40 locked versions matched, `pip check` passed and the SRS is unchanged.
- T10 and T11 core passed. T13 and T14 cover analysis and recommendations. Live [loopback application](http://127.0.0.1:8501/) verified with SRS and environmental samples. No result exports or automatic corrections.
- Stop for owner review. M5 has not started. Obtain explicit authorization, recheck the current checkout, remote and regression suite, then consume the current canonical analysis and recommendation results for dashboard, issue filters and charts. Keep the [continuous Git policy](../AGENTS.md) active. T12, full T15 and T16 remain open.

## Current handoff · 15 December 2026 · M3 COMPLETE

M2 approved. Recovery confirmed a clean, synchronized `85f23f8` with no partial changes. M3 implements the quality and statistics engine, dataset-bound session results and a limited English review panel. [M3 verification](M3_VERIFICATION_REPORT.md) records the changed files, commands, corrected UI failure, local restart, benchmark limitations and verified incremental publication. See [decisions](DECISIONS.md) and [coverage](TRACEABILITY.md).

- `.\.venv\Scripts\python.exe -m pytest -q -ra` passed 225 tests in 36.81 s on the optimized implementation. All 106 baseline tests were retained. `pip check` succeeded. All 40 pins matched. No changes to the SRS, sample files or environment.
- T04–T06 and T08 passed. T07 core and analysis portions of T13–T14 passed. The live [local service](http://127.0.0.1:8501) showed the environmental sample results and cleared them on measurement removal. Resource timing is preliminary. Formal T15 remains open.
- Stop for owner review. M4 requires explicit approval. Before it starts recheck the clean tree, actual remote SHA and regression suite. Keep the [standing publication workflow](../AGENTS.md). Use Q4 eligibility and Q5 prerequisites only in an independent recommendation layer. M4 has not started.

## Current handoff · 15 December 2026 · M2 COMPLETE

M1 approved and published as `add2e66`. The [private repository](https://github.com/Eng-Khairalah/scientific-data-quality-checker) uses `main` tracking `origin/main`. The permanent [workflow](../AGENTS.md) applies to every agent and future authorized milestone. Earlier handoffs below are historical.

- Implemented `sdqc/models.py`, `loader.py`, `validator.py`, `profiler.py`, `config.py` and `session.py`. Updated package description, `app.py` and `.streamlit/config.toml`. Added `review_ui.py`, eight test modules, current README, decisions, traceability and verification report.
- `.\.venv\Scripts\python.exe -m pytest -q -ra` passed 106 tests in 15.28 seconds including all 12 original M1 checks. No failures or skips. `pip check` succeeded and all 40 package versions matched. See [M2 report](M2_VERIFICATION_REPORT.md) for the earlier failed test attempt, exact commands, publication evidence, browser results and limitations.
- The local [application](http://127.0.0.1:8501/) supports upload, samples, original preview, profiles and settings. No quality analysis, statistical summaries, flags, estimates, charts or result downloads are implemented. T01–T03 are covered at the input layer. T13–T15 remain partial. The SRS and Q1–Q6 remain authoritative.
- Stop for explicit owner approval. M3 is not started. Before resuming inspect the working tree, remote and current records, run the regression suite and review Q4 and Q6. M3 can consume the immutable dataset and validated configuration to implement T04–T08 and related integrity checks. Keep Q5 estimates in M4.

## M1 approved · M2 authorized · 15 December 2026

M1 baseline `add2e66` passed all 12 foundation tests and was verified on the private [origin](https://github.com/Eng-Khairalah/scientific-data-quality-checker) with `main` tracking `origin/main`. The owner now requires the [continuous Git workflow](../AGENTS.md) for all agents. Review and test each scoped change, inspect the staged diff, commit, push immediately and verify the remote SHA. Preserve local commits on failure, disclose blockers and reconcile safely. Do not force-push, automate background commits or advance to another milestone. Earlier handoffs are historical.

## Current handoff · 15 December 2026 · M1 COMPLETE

The owner approved M0 and resolved Q1–Q6. M1 delivers a runnable local sample browser, project environment, pinned dependencies, module boundaries, four synthetic CSVs, expected outcomes and foundation tests. **Stopped for owner review. M2 has not started.** The engineering history below is the original M0 snapshot. Its pending approvals, setup state and proposed Q4 interpretation have been superseded.

| Check | M1 evidence |
|---|---|
| Environment | Local `.venv` on Python 3.11.17 with private package paths. `.\.venv\Scripts\python.exe -m pip check` found no broken requirements. Direct imports and 40 resolved pins verified. |
| Foundation | `.\.venv\Scripts\python.exe -m pytest -q` produced 12 passed in 9.35 s, zero failures and zero skips. All four sample inputs and their raw text were inspected. No T01–T16 acceptance results. |
| Startup | Streamlit running on [127.0.0.1:8501](http://127.0.0.1:8501) at verification. Usage statistics off. `.\.venv\Scripts\python.exe scripts/check_local.py` received HTTP 200 for health and root. Browser sample switching and integrity CSV download confirmed. |
| Git | Initialized local Git with no commits, staging, remotes or publishing. Original ZIP retained and ignored. SRS v1.0 unchanged. |

Changes include `.gitignore`, `.streamlit/config.toml`, `app.py`, `README.md`, `requirements.txt`, `requirements-win-py311.lock`, `sdqc/`, `data/samples/`, `tests/test_foundation.py`, `scripts/check_local.py`, the three M0 engineering documents with historical records retained, and the [M1 verification report](M1_VERIFICATION_REPORT.md). That report records exact operational commands, observed results, file inventory and limitations.

Review [decisions](DECISIONS.md), [traceability](TRACEABILITY.md) and the [sample guide](../data/samples/README.md). No known setup blocker remains. The next milestone requires **explicit owner authorization for M2**. Recheck the working tree, interpreter, pins and tests first. Implement strict CSV intake, dynamic profiles, configuration and state invalidation only under that authorization. Enforce approved Q1–Q3 and Q6 at the applicable boundaries. Q4 and Q5 govern subsequent analysis and recommendations. No private-data, benchmark or full release claims have been made.

## Historical M0 record

**15 December 2026 · M0 COMPLETE · Owner review pending · M1 not started**

The M0 planning gate is satisfied. The [requirements](SRS.md) are mapped, [technical decisions](DECISIONS.md) are recorded and the [verification matrix](TRACEABILITY.md) defines planned checks. No technical decision blocks M1 setup or synthetic fixtures. Owner authorization is required to start M1. Completion here applies only to planning.

| Scope | Evidence at handoff |
|---|---|
| Baseline | English SRS v1.0 dated 15 December 2026. No requirement changes or approved deviations. |
| Requirements | 21 FR, 7 BR and 11 NFR mapped. All 39 remain planned. No product requirements implemented or verified. |
| Acceptance | All 16 SRS scenarios mapped. None executed. No product test counts, performance measurements, screenshots or release evidence exist. |
| Environment | Inspected existing interpreters and distribution metadata only. No project environment, dependency installation, pins, application modules, sample files or test suite created. |
| Version control | No Git working tree detected. No diff, branch or commit to report. No initialization, remote setup or publication performed. |

## Workspace and change record

The initial folder contained only `SDQC_Starter.zip` (19,247 bytes). Read all four instructions and specifications and the supplied ignore file directly from the ZIP before changing the workspace. No prior decision, status or traceability files existed. Following [START_HERE](../START_HERE.md), extracted only the five inspected entries into the workspace root without overwriting anything. Retained the original archive.

| File set | Action |
|---|---|
| `AGENTS.md`, `START_HERE.md`, `.gitignore`, `docs/SRS.md`, `docs/MASTER_PROMPT.md` | Restored byte-for-byte from the starter. Existing ignore rules remain as supplied. |
| `docs/DECISIONS.md` | Created the architecture and scientific baseline, risk analysis and Q1–Q6 for review. |
| `docs/TRACEABILITY.md` | Created requirement and scenario mappings, independent expected results, security and acceptance checks and benchmark protocol. |
| `docs/IMPLEMENTATION_STATUS.md` | Created this environment record, gate assessment and milestone plan. |

Archive SHA-256 is `1858E72137B505AB9DC7254A860A01DEBC955160AD5274BFFA3ABB7F40D88362`. SRS SHA-256 is `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE`.

## Observed environment

| Check | Observation |
|---|---|
| Host | Windows x64, NT build 10.0.26300.10251, PowerShell 7.7.0, Intel Core i7-13620H, 16 logical processors visible. M7 must document its actual reference machine. |
| Git | `git version 2.56.1.windows.1`. Status returned “not a git repository”. File inventory and starter hashes provide the local comparison. |
| Python discovery | `py -0p` found no registered installations. The PATH command `python` resolves to Anaconda Python 3.13.5. A targeted local environment scan found Anaconda Python 3.11.17 in `%USERPROFILE%\anaconda3\envs\ai_course\python.exe`. Both expose `venv` and `ensurepip`. |
| PATH Python metadata | pip 25.1, NumPy 2.1.3, Pandas 2.2.3, Plotly 5.24.1, Pytest 8.3.4, Streamlit 1.45.1. |
| Python 3.11 metadata in isolated mode | pip 26.2.1, NumPy 2.4.6, Pandas 3.0.6, Plotly 7.1.0. No Streamlit or Pytest distribution found in this scan. |

Prefer the 3.11.17 executable as the candidate for creating a separate `.venv` in M1. Do not alter or depend on packages in the existing course environment. Availability of metadata does not demonstrate successful imports, dependency compatibility or clean environment creation. Verify these in M1 and document the actual interpreter and pins. Reassess the interpreter if isolation or compatibility fails.

## M0 verification record

The following summarizes the commands and read-only checks actually used. Inline probes are described by their operations. No application command was run.

| Command or operation | Observed result |
|---|---|
| `Get-Location`, `Get-ChildItem -Force` and `Get-Item` on requested paths | Loose starter files initially absent. Archive inspection resolved the missing paths. |
| `[System.IO.Compression.ZipFile]::OpenRead`, entry listing and `StreamReader.ReadToEnd()` | Inspected all five archive members before extraction. Read the SRS, Master Prompt, repository instructions and starting instructions in full. |
| `Get-FileHash -Algorithm SHA256` on starter streams and extracted files | 5/5 hashes matched. The archive and SRS digests above were independently compared with the current files. |
| `git --version` and `git --no-optional-locks status --short --branch` | Git available, status unavailable outside a repository. |
| `$PSVersionTable.PSVersion`, OS and processor probes, `Get-Command`, `py -0p`, `python -B -V` | Versions above. An initial broad registry read raised a conversion error. A targeted `Get-ItemPropertyValue` query returned the processor name. |
| `python -B -c` and direct 3.11 `-B -I -c` probes using `importlib.metadata` and `importlib.util.find_spec` | Existing distributions and standard library module availability recorded above. No framework import or startup smoke test. |
| `python -B -I -c` inline document audit using `re`, `zipfile` and `hashlib` | Compared SRS IDs to individual matrix rows. 21/21 FR, 7/7 BR, 11/11 NFR and 16/16 scenario IDs matched once each. All 16 scenario requirement sets matched §10 after expanding ranges. No duplicate or missing IDs. |

The document audit checks coverage and structure. It provides no scientific or runtime pass evidence. Manual review covered the workflow, definitions, edge cases, proposed defaults, risks and [Master Prompt](MASTER_PROMPT.md) gates.

## Implementation plan and exit gates

Every milestone below is **pending**. Work sequentially, one authorized milestone and one editing agent at a time. At each handoff update this record and the matrix with changed files, actual commands, results, unresolved items and the next gate. Stop for owner review. Do not advance past a blocking failure.

| Milestone | Planned work | Required exit evidence |
|---|---|---|
| M1 · Foundation | Verify the interpreter, create a local virtual environment, pin compatible packages, add the minimal package and Streamlit entry point. Bind to loopback, disable telemetry and review ignore rules for local artifacts, caches, credentials and uploads. Prepare clean and mixed synthetic CSVs from at least two disciplines, including SRS §7.2 and an IQR-eligible sample. Document configurations and expected results. | Record installation and import checks, local startup and accessibility where supported, and fixture readability. Record any environment limits. Do not advertise incomplete features. |
| M2 · Input and profiling | Resolve Q1–Q3 and the range settings in Q6. Implement strict CSV limits and structure, raw preservation, fingerprint, preview, dynamic profiles, overrides and invalidation contract. | T01–T03 and available core portions of T13–T15. Verify two unrelated schemas, exact text preservation, ambiguity, malformed, header-only, all-text and all-missing cases. Track UI checks separately. |
| M3 · Analysis | Resolve Q4 group semantics. Implement missingness, numeric validity, automatic/manual/disabled criteria, complete issue and row results, counts and both statistics groups. | T04–T08 and relevant integrity and determinism checks. Reproduce §7.2, including four rows, one valid, three affected, one of each issue and Signal means 222.05 and 24.1. Verify thresholds, empty groups and immutability. |
| M4 · Recommendations | Resolve Q4 donor eligibility and Q5. Add separate formatting guidance, opt-in median and interpolation, explicit abstention and limitations. | T10–T11 and relevant T14 checks. Prove default-off behavior, rejection of unsafe estimates, no outlier substitution and unchanged source, classifications and statistics. |
| M5 · Dashboard | Connect the core to the guided English interface. Include settings, empty/error/stale states, accessible filters and charts, sample flows and separate recommendations. | T09, T13 and UI portions of T01, T03, T07, T10 and T16. Verify file replacement, setting changes, keyboard, contrast and narrow layouts. Record browser limitations and defer only export-dependent checks to M6. |
| M6 · Outputs | Deliver annotated CSV and escaped standalone HTML from the current result. Include collision handling, spreadsheet warning and stale-download protection. | T12, full T16 and deferred integration checks. Compare actual downloads with the source and canonical results. Verify quoted fields, identifiers, formula-like content, offline viewing and separate suggestions. |
| M7 · QA and user acceptance | Run T01–T16 and regressions, review all 39 requirements, validate privacy, security, recovery and usability, and benchmark 10,000 × 20. Create `docs/TEST_REPORT.md` with real evidence. | All essential checks pass with no unresolved integrity or security blockers. Record hardware, software, input parameters, repetitions, raw timings, any 5 s miss, and manual or environmental limitations. |
| M8 · Delivery | Complete English README, setup and launch rehearsal, example outputs, scientific guidance, optional synthetic screenshots, evidence and traceability. Check SRS §11.1 deliverables and inspect Git changes, ignored files, secrets and private data. | Validate reproducible setup and the mandatory application, mixed sample, report, CSV, tests, README and GitHub repository. Obtain explicit publication authorization and confirm destination. If unavailable, document the pending GitHub deliverable and keep publication on hold. |

## Review checkpoint

Review [D01–D09 and Q1–Q6](DECISIONS.md) before the affected work. Marker policy, absent required columns, unscreened values and interpolation eligibility can change scientific interpretation. Disk-free processing of dense issue sets, numerical precision, offline operation and the 5 s target require measured evidence. No reference hardware performance is assumed.

The next possible action is **M1 only**, after explicit owner approval. Before resuming, read the [repository instructions](../AGENTS.md), SRS, Master Prompt and current engineering documents. Inspect the workspace, actual code if any, Git status and diff if available. No application is available to launch at M0.
