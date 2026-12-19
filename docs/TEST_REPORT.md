# SDQC test report

## Post-delivery verification

19 December 2026 · Windows · synthetic data only. See [setup and recovery](../README.md#windows-quick-start) and [engineering decisions](DECISIONS.md#post-delivery-decisions--19-december-2026).

### Source and scope

The clean local main at M8 `4d99625` was nine commits behind. A fast-forward to `eae3429` brought in 11 new and 20 changed files. The GitHub source ZIP for [v0.8.1](https://github.com/Eng-Khairalah/scientific-data-quality-checker/releases/tag/v0.8.1) matched all 171 tagged blobs. The [release workflow](https://github.com/Eng-Khairalah/scientific-data-quality-checker/actions/runs/50369631928) passed 499 tests in 19.06 s and the Chrome reference check before publishing that commit. The release has no custom binary asset. No separate launcher patch archive was used.

The actual local baseline passed **499 tests in 43.55 s**. After the corrections, `.\.venv\Scripts\python.exe -B -m pytest -q -ra` passed **511 tests in 66.98 s**, with no failures or skips. Python 3.11.17, all 40 locked versions and pip consistency were verified. New tests include real Windows virtual environment creation, so the suite durations include different work. Analysis 0.3.1, recommendations 0.4.0, reporting 0.6.0 and application 0.8.1 remain distinct. No scientific engine, existing test expectation, sample input, dependency lock or SRS change was required. The [read-only workflow](https://github.com/Eng-Khairalah/scientific-data-quality-checker/actions/runs/50419188651) at `e80d3b9` also passed 511 tests, opened and printed the reference report, and verified all four records on port 8501.

### Windows operation

- Reproduced the original CMD failure in an extracted copy. The launcher registered only Python 3.9 and the PATH entry was a WindowsApps alias. The existing project environment used a separate Conda Python 3.11.17. The corrected CMD discovered it without a personal path, created a new environment in a directory with spaces and reused the original project environment for a separate startup.
- The [bootstrap tests](../tests/test_bootstrap.py) exercise an explicit path and preservation of an incomplete environment. A separate Windows process with a restricted search path and isolated profile also rejected 3.9 without creating an environment. This simulated missing discovery on a host that still had 3.11 installed.
- Two existing Streamlit processes from the project occupied 8501 and 8502. Both were preserved. The corrected launcher started 8503, printed the actual port, opened a browser automatically and served both endpoints. The visible browser title matched. A real temporary Windows listener accepted the correct owner check and rejected a foreign PID. Unit tests simulate the fallback sequence, probe timeout and browser refusal. The [Windows runner](https://github.com/Eng-Khairalah/scientific-data-quality-checker/actions/runs/50418130958) used 8501 successfully with the same startup helper. It was not necessary to terminate a local session to free that port.

### Scientific and browser checks

Chrome 159.0.8154.59, Playwright Core 1.66.0 and axe-core 4.11.1 exercised the actual server. Run [the browser script](../scripts/release_browser.cjs) with no scenario arguments for the full pass. Set `SDQC_QA_PORT` to the verified launcher's port. Use a disposable copy because the browser checks write synthetic outputs under `tmp/m7-qa`. Then run [the independent reader](../scripts/check_downloads.py). The shorter workflow in the [README](../README.md#verify-the-application) covers the reference path.

- The four-record Signal check preserved Error and returned VALID, MISSING, INVALID, NEEDS_REVIEW. Means were 222.05 and 24.1. The 2/3 conversion ratio correctly requires approval. Before the change only Settings and Overview warned about omitted mixed measurements in the live UI. Repeating the test in Chrome confirmed that Issues and Reports now disclose the same scope and the notice clears when Signal is approved.
- The environmental workflow showed seven valid and three affected records, limits 6.5–20.5 and means 15.375 and 13.0. The two optional median estimates were 13. Interpolation gave 12.5 for the gap at record 4 and abstained for the invalid text at 6. Record 10 retained its source-review note. Physics retained eight valid records including zero, with means 7 and 1.75.
- A separate two-measurement check used 11 records including zero, negative readings, infinities, text, missing markers and inclusive endpoints. Independent quartiles, bounds, means, row priorities and column totals matched. Ten issues affected eight records. Three optional medians left the source, statistics and annotated CSV unchanged.
- Independent readers confirmed that real downloads preserved original field order, statuses and reasons across 31 records in four fixtures. Offline reference, physics, environmental and edge reports each loaded with one request and printed to A4 PDF in memory. Two new HTML tests cover all-gap and extreme-scale windows. They require a selected range, one explanation and no blank axis.
- Two simultaneous sessions used identical filenames and equal input lengths. Independently parsing both 1,288,039-byte annotated downloads confirmed 8,000 records each, one difference at logical record 1,235 and no foreign marker. Changing notes retired HTML. Reanalysis, rule changes and file replacement invalidated both downloads. Removing the upload also cleared the prepared CSV. Formula warnings, HTML escaping, malformed input and unchanged raw fields were exercised.
- A separate synthetic 95,000-row run exposed the loading indicator and completed in the browser. The eight views were checked in light and dark mode, including keyboard navigation, issue filters, time axes, histogram, box plot, recommendation details and download preparation. The 102 layout checks found no overflow of the tested containers or controls. The 35 axe scans reported no violations. Incomplete contrast and ARIA checks need manual review. No external browser request or page error was detected in the recorded workflows. This is engineering verification, without external-user acceptance or formal accessibility certification.

### Performance and maintainability

`.\.venv\Scripts\python.exe -B -m scripts.benchmark --case reference` used the [M7 protocol](M7_BENCHMARK.md) on 10,000 × 20 observations. Five measured runs per case followed one warm-up. Analysis through default notes excludes rendering, upload and export. Both cases met the five-second target here.

| Data | Minimum (s) | Median (s) | Maximum (s) | Process peak (MiB) |
|---|---:|---:|---:|---:|
| Clean | 0.4507 | 0.4704 | 0.5141 | 83.46 |
| Mixed | 0.6012 | 0.7499 | 0.9839 | 86.95 |

These timings and process peaks depend on the machine and workload. They do not predict maximum-size latency or memory. The Python suite still includes file, record, column and export limits.

The domain stays independent of Streamlit. Static review of 33 Python application and script modules found an unused chart import and a deeply nested report renderer. Splitting target selection and window presentation within the same module reduced the largest local branch indicator in that path from 18 to 10 and nesting indicator from 44 to 10. The audit counted one plus conditional, loop, handler, comprehension and extra Boolean branches for the first indicator. The second summed one plus nesting depth per decision and one per Boolean group. These AST heuristics approximate control flow and nesting. Standardized cyclomatic and cognitive complexity tools were unavailable. The larger profiler and SVG renderer retain tested domain-specific branches. No framework, persistent service or dependency was added.

## M8.1 reference workflow

On 18 December 2026, [Windows job 155389186523](https://github.com/Eng-Khairalah/scientific-data-quality-checker/actions/runs/50368571821/job/155389186523) at `afa3e9d77340` passed all **499 tests** in 31.79 seconds, zero skips. The 40 package pins matched and pip found no broken requirements. The eight added tests cover mixed columns, reference settings and startup. Use [the documented commands](../README.md#verify-the-application) to reproduce this run.

Chrome 159 opened a fresh loopback instance after both health and root returned HTTP 200. The [saved overview](screenshots/m8/reference-overview.png) shows one valid, missing, invalid and flagged row each. The browser exercised the opt-in settings and downloaded CSV and HTML. The independent CSV reader confirmed all four original records, including the literal Error in Signal at logical record 3. The extracted HTML means were 222.05 and 24.1. No external browser requests or page errors were detected for this workflow.

This run covers the full Python suite and the focused browser path. Earlier M7 browser coverage, accessibility checks and performance results retain their original dates. The Windows launcher itself has automated port and process tests. The browser workflow launches through the same server helper, without manually double-clicking a batch file.

## Original M7 verification

17 December 2026 · Windows · Engineering verification and agent-executed UAT.

## Exit gate

**M7 COMPLETE · 17 December 2026.** The owner authorized replacement of the obsolete primary server. D7-01 passed on the new process at [127.0.0.1:8501](http://127.0.0.1:8501/). This closes the last deployment condition for the 16 M7 scenarios. M8 requires separate approval.

### Primary endpoint verification

The old 8501 process had returned the same synthetic marker to both sessions. The fix was first verified on 8502. Before restart, the clean checkout and live public main both pointed to `639fc5efc083b24ef6643b439f06bc1a8d383ece` (84 commits). The listener address, PID, start time, launch command and project virtual environment parent were matched before stopping only the obsolete 8501 listener. The current project was started from its root with the existing virtual environment. The 8502 process was left intact. The new listener stayed on loopback and retained its identity through verification. Both root and health returned HTTP 200 and passed the HTML and health body checks.

| Check on the new primary process | Result |
|---|---|
| Two independent Chrome contexts (D7-01) | Both sessions prepared same-name, equal-length files before either download. The browser checked all 8,000 rows in each file. Each download contained its own marker once and the other marker zero times. |
| Independent isolation check | A separate standard-library Python check, without SDQC imports, checked the test-run timestamps, parsed both downloads with strict CSV decoding and reconstructed all expected bytes. Both files were 1,288,039 bytes, with four fields per record. Exactly logical record 1,235 differed. All 16,000 statuses were VALID and all reasons empty. |
| Stale downloads | Changing estimation settings removed HTML and kept CSV. A changed outlier rule, reanalysis, file replacement and a malformed replacement removed both controls. Session tests also rejected expired and foreign callbacks. Already saved files remain under user control. |
| End-to-end | Actual environmental, physics and edge uploads produced six fresh downloads. The independent decoder checked all 27 records, statuses and reasons, HTML source hashes, both statistical groups, bounds and median estimates. Each offline HTML opened with only its own file request and printed to an in-memory A4 PDF. All 102 layout checks and 35 axe scans completed with no reported violations. Incomplete scanner assessments remain as noted below. |
| Locality | Chrome 159.0.8154.59 recorded 617 GET, 6 PUT and 2 DELETE requests on loopback HTTP and 4 loopback WebSockets, all on 8501. No off-origin attempts or page errors were observed. Neither stream contained the tested upload markers or synthetic filenames. See the local transport diagnostic below. |
| Regression | **491 passed in 110.59 s**, zero failures or skips, concurrent with the browser run. Pip found no broken requirements and 40/40 installed pins matched. SRS and lock digests matched the baseline below. The three real 128 MiB boundary tests accounted for 29.62 s of calls. They also passed in 29.22 s as a focused run. The longer suite time cannot be assigned to browser load alone. No executable code changed since the previous 45.15 s run. This is test runtime, separate from NFR-03. |

SHA-256 values of the two synthetic downloads in session order were `5258d4a14f802f6b30952a6e90813dc26b9b746a0e95a28f19a9eb143334d3c7` and `cc6bbafd61d77bd1ec083dbdfe7aa8e7195ad9d627b2863d11ef2916f0407470`. The independent comparison generated the expected header and all rows with Python's CSV writer. The values in both inputs were identical except for a session-specific character inside the fixed-width note on row 1,235. No uploaded files, download URLs, prepared filenames or logs were committed.

**Local transport diagnostic.** A separate log check initially flagged one Windows `asyncio` disconnect (`ConnectionResetError`, WinError 10054) in the locally redirected standard error stream. Its two traceback frames included local Python installation paths. No application frame, tested upload marker, browser page error or failed download accompanied it. The QA stream is excluded from Git. Keep it private and redact host paths before sharing diagnostics. A second run of `node scripts/release_browser.cjs isolation` on 8501 completed with two new contexts, the same independently verified file hashes, no foreign marker and no additional traceback. Both HTTP checks still passed on the same listener. This diagnostic did not block the deployment check.

The closure run used the Node module paths in the setup below. The launch command runs in a separate terminal on a free port. Running the browser script with no scenario argument includes the isolation case.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
.\.venv\Scripts\python.exe -B scripts/check_local.py --port 8501
$env:SDQC_QA_PORT='8501'
node scripts/release_browser.cjs
.\.venv\Scripts\python.exe -B scripts/check_downloads.py
.\.venv\Scripts\python.exe -m pytest -q -ra --durations=5
.\.venv\Scripts\python.exe -m pip check
```

The original measurements below remain the evidence for the full M7 review. Only deployment verification and regression checks were repeated for closure.

## Baseline and regression

- Recovered clean `main` at `77e4c940a0da310c225c50c09078f4c9d10abad4` (68 commits). Local, tracking and live main agreed. GitHub was public, consistent with the explicit M7 publication authorization.
- Windows 11 Pro 10.0.26300, i7-13620H, 10 cores and 16 logical processors, 16,473,604 KiB visible RAM. Project venv Python 3.11.17. Analysis 0.3.1, recommendations 0.4.0, reporting 0.6.0. NumPy 2.4.6, Pandas 3.1.2, Plotly 7.2.0, Streamlit 1.68.0, pytest 9.2.0. All [40 exact versions](../requirements-win-py311.lock) matched before and after. Pip found no broken requirements.
- Baseline **444 passed in 68.64 s**. First full updated run **490 passed in 36.58 s**. After adding the final AppTest acceptance case **491 passed in 45.15 s**. Zero failed or skipped on each run. Wall time varied with host conditions. The earlier tests, fixtures, scientific rules and formulas remain intact. The 47 added pytest cases cover delivery isolation (2), metadata (10), benchmark protocol (3), settings (8), numerical equivalence (2), limits (6), independent oracles (7), lifecycle (8) and manual workflow (1). Chrome and advisory checks are separate.
- SRS SHA-256 `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE`. Lock SHA-256 `2649CA76FF63C5728497F530EE2AC42A5656A04DA88005DD02880078FDF280A4`. Both unchanged. HTTP GET returned 200 for root and health on both ports. The existing environment was checked. Other OSes and a clean-machine install remain unverified.

### Reproduction from the project root

Use PowerShell and an installed local Chrome. Existing Playwright Core was reused. The temporary install below was for axe only. If starting without Playwright Core, first put `playwright-core@1.66.0` under `tmp/m5-browser` with the same npm options. Do not run the browser script against an unrelated service. It writes synthetic evidence under ignored `tmp/m7-qa`. Use that directory only for these checks.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -ra
.\.venv\Scripts\python.exe -m pytest -q -ra --durations=8
if ($LASTEXITCODE) {throw 'Regression suite failed'}
.\.venv\Scripts\python.exe -m pip check
if ($LASTEXITCODE) {throw 'Dependency check failed'}
.\.venv\Scripts\python.exe -B -c "from pathlib import Path; from importlib.metadata import version; pins=Path('requirements-win-py311.lock').read_text().splitlines(); assert len(pins)==40 and all(version(p)==v for p,v in (x.split('==') for x in pins)); print('40/40 installed versions matched')"
if ($LASTEXITCODE){throw 'Pins failed'}
Get-FileHash docs/SRS.md,requirements-win-py311.lock | Format-List
.\.venv\Scripts\python.exe -B -m scripts.benchmark
npm install --prefix ./tmp/m7-qa --ignore-scripts --no-save --package-lock=false --no-fund --no-audit axe-core@4.11.1
# Start the updated app in a separate terminal on a free loopback port.
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8502
.\.venv\Scripts\python.exe scripts/check_local.py
.\.venv\Scripts\python.exe scripts/check_local.py --port 8502
$env:SDQC_QA_PORT='8502'
$env:NODE_PATH = (Resolve-Path tmp/m5-browser/node_modules).Path + ';' + (Resolve-Path tmp/m7-qa/node_modules).Path

node scripts/release_browser.cjs
if ($LASTEXITCODE){throw 'Browser verification failed'}
.\.venv\Scripts\python.exe -B scripts/check_downloads.py
if ($LASTEXITCODE){throw 'Download comparison failed'}
```

For the designated server after restart use `$env:SDQC_QA_PORT='8501'` and `node scripts/release_browser.cjs isolation`. For focused pytest checks append the indicated files in [traceability](TRACEABILITY.md) to `.\.venv\Scripts\python.exe -m pytest -q --tb=short`. The benchmark appendix includes all comparison commands and timings.

## Acceptance and scientific evidence

The [dated traceability matrix](TRACEABILITY.md) maps all 21 functional requirements, seven business rules, eleven non-functional requirements and sixteen scenarios to implementations, test files, observations and residual limits. The matrix applies to a fresh process on the M7 tree. The table below summarizes the release checks. See the separate deployment assessment before using a long-running instance.

| Scenario | Actual outcome on updated code | Result and boundary |
|---|---|---|
| T01 | File upload showed original strings including environmental record 4 with an empty reading, record 6 with Error, and source dimensions. | Pass · paged preview |
| T02 | Bad quotes produced a record-specific message and no current downloads. Empty, malformed, duplicate, inconsistent and encoding cases rejected. Header-only remained distinguishable. | Pass · UTF-8 and optional BOM |
| T03 | Physics and environment offered different roles. Override and decimal tests included an unseen semicolon schema. | Pass · review remains necessary |
| T04 | Zero and negatives counted, whitespace and approved markers missing, text and infinity invalid only as readings. | Pass · no double counting |
| T05 | Independent linear quantiles matched. Environmental limits 6.5–20.5 flagged 32. Seven finite values and zero spread prevented automatic screening. | Pass · flags are review prompts |
| T06 | Equal endpoints accepted. Reversed bounds rejected. A bad draft left subsequent disabled rules intact. | Pass · manual domain authority remains with researcher |
| T07 | Four affected rows and five issues in Flux, with INVALID and MISSING reasons on one record. Priority remained INVALID. | Pass · all reasons retained |
| T08 | SRS Signal fixture gave means 222.05 and 24.1. Environmental means 15.375 and 13.0 agreed across views and report. Empty groups returned N/A. | Pass · finite and evaluated populations distinguished |
| T09 | Plotly trace had nulls at 4 and 6, gap connection false, suspicious marker at 10. Selected axis, histogram, box plot and five report graphics exercised. | Pass · ranges disclosed |
| T10 | Formatting, review, estimates and abstention remained separate. Preparing suggestions left the analysis and annotated CSV unchanged. | Pass · no automatic edits |
| T11 | Median 13.0 for two eligible issues. Fewer than five usable readings abstained. Numeric/time interpolation, bad, repeated and decreasing axes, endpoints and adjacent gaps covered. | Pass · no extrapolation |
| T12 | Three CSV files matched every expected cell, status and reason. Three offline HTML documents printed. Header collisions and summaries also tested. | Pass · separate detail caps and output budget |
| T13 | Replacement, removal, parse, profile, required columns, roles, criteria, reanalysis and failed analysis retired prior preparations. Independent settings and failures were tested. | Pass on 8501 · see D7-01 |
| T14 | Repeated analysis, input SHA-256 and result checks agreed. Only delivery identifiers and documented timestamps may vary. | Pass · scientific identity preserved |
| T15 | All post-change reference runs met five seconds. Each resource limit was tested independently. | Pass after optimization · see initial miss below |
| T16 | Actual uploads, approved settings, review, notes, both file types and independent byte checks completed. | Pass on 8501 · engineering UAT |

### Numerical controls and stress

- Independent references include the SRS four-record hand calculation, original M3 and M4 fixtures, six seeded arrays of 8, 9, 13, 24, 53 and 88 finite readings, NumPy linear quantiles and the standard library mean and median. Use absolute or relative tolerance 1e-9 where applicable. Compare counts, status, issue order, raw fields, scientific identity and bytes exactly. Existing tests cover extreme and subnormal magnitudes, cancellation and unrepresentable results. The decimal differential test switches off the shortcut for a second pass, including signed zero, numeric sentinels, long tokens, Unicode, ambiguous formats and underflow.
- The [performance appendix](M7_BENCHMARK.md) is part of this report. It gives raw phase timings, all repetitions, generator and input hashes, output digests, throughput and memory. In the original matrix 8/10 reference totals exceeded 5 s. After optimization all ten passed, worst 0.6816363 s. In an additional same-host comparison all ten optimized runs passed, worst 3.5374173 s. Paired clean median 5.8974412 → 2.3456174 s, mixed 4.6022092 → 2.6664211 s. Host load varied. Do not extrapolate these ratios to other files or machines.
- Post-change Windows peak process working set was 83.59 / 87.35 MiB for clean / mixed reference and 324.60 / 329.58 MiB for 100,000 × 20. This includes interpreter, generation and exports. Large clean and mixed totals of 4.8743371 and 6.4256678 s at 100,000 rows have no SRS latency threshold.

| Independent limit | Below / at / above | Observed behavior |
|---|---|---|
| Source bytes | 19,999,999 / 20,000,000 / 20,000,001 | Lower two accepted. Above rejected before analysis. Long cell, UTF-8 BOM, Unicode, leading zeros and quoted CRLF verified |
| Logical records | 99,999 / 100,000 / 100,001 | First two accepted, last rejected. Multiline fields counted once |
| Columns | 99 / 100 / 101 | First two accepted, last rejected. Separately 1,000 × 100 benchmark completed |
| Generated bytes | 134,217,727 / 134,217,728 / 134,217,729 | Real annotated CSV accepted through 128 MiB. One extra byte rejected without a partial file. Same writer for HTML. Oversized detailed HTML retired a prior summary, then a new summary succeeded |

`test_release_limits.py` also exercised 50,000 issues in 10,000 rows, 50,000 independent notes, a disclosed first 500 detailed issues, two reanalyses and all five reasons on every CSV record. The guard constrains generated bytes. Total process RAM may be higher. Maximum dimensions and dense issues together can consume substantially more memory. They were not assumed to fit simultaneously.

## Defensive review and privacy

- Scope was the local application, local synthetic data and public dependency metadata. Reviewed all 26 application Python modules, including an AST call inventory and manual handling of raw strings, generated markup, upload transport, exceptions, state and configuration. No app path found evaluating CSV values, deserializing arbitrary objects, opening a user-supplied path, posting data to an API or caching uploads globally. The app uses fixed bundled sample paths, native text widgets, escaped HTML/SVG and static workspace styles. The project test suite's internal fixtures are separate from the upload path.
- An uploaded tag resembling a script stayed literal and the page flag remained unset. Independent parsing rejected active tags and event or resource attributes. Each offline document made only its initial local file request. Formula-like cells survived exactly with a visible Excel warning. Import columns as text. Quoting does not neutralize spreadsheet formula evaluation. Invalid input did not disclose the synthetic marker, trace or drive path in the rendered error.
- Both servers listened on 127.0.0.1. Usage statistics were disabled, error details hidden and disconnected session TTL zero. Verified the multipart spool threshold of 21 MiB in app startup, above the transport cap of 20 MiB and domain cap of 20,000,000 bytes. No automatic application dataset persistence was found. Neither redirected stream from the initial 8502 verification server contained the checked source markers, filenames, columns, path fragment or traceback. Browser console checks and Git tracking checks also passed. This is not forensic inspection of OS paging, browser caches, crash dumps or all possible logs.
- The full updated Chrome run on 8502 recorded 613 GET, 6 PUT and 2 DELETE requests to `http://127.0.0.1:8502`, and 4 WebSockets to `ws://127.0.0.1:8502`. Request events were counted **before** the loopback restriction. No off-origin attempt or page error appeared in the observed workflows. Earlier 8501 runs also observed only the corresponding loopback HTTP and WS origins. No external systems were probed. Counters cover test contexts, not all machine traffic.
- Two independent simultaneous browser contexts used identical names and equal-length 8,000-row inputs larger than 1 MiB, differing inside one record. On the updated process every output row and sentinel matched its owner and the foreign sentinel was absent. Cross-session artifact references and stale callbacks were refused. File or scientific changes invalidate both preparations. Recommendation generation, configuration or failure invalidates HTML only. CSV and HTML option changes or preparation failures retire their respective preparations. Filters are view-only. A user-controlled copy cannot be recalled. Native download URLs issued after a click must remain private. This is a trusted single-user local application, without access control for anyone who obtains a live media link.
- Checked all 40 pinned PyPI name/version pairs against [OSV QueryBatch](https://api.osv.dev/v1/querybatch) on 16 December 2026 at 22:31:58 UTC (17 December locally). HTTP 200, 40 responses, zero returned matches. The Python standard library request below sent only public package metadata. This is a point-in-time advisory search. Unpublished vulnerabilities, OS, Chrome, build provenance and optional QA tools are outside that result. No runtime packages, Streamlit configuration or lock pins changed.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -c @"
from pathlib import Path
from datetime import datetime, timezone
import json,urllib.request
print('OSV QueryBatch',datetime.now(timezone.utc).isoformat(),flush=True)
pairs=[l.split('==') for l in Path('requirements-win-py311.lock').read_text().splitlines()]
assert len(pairs)==40
body={'queries':[{'package':{'ecosystem':'PyPI','name':name},'version':version} for name,version in pairs]}
request=urllib.request.Request("https://api.osv.dev/v1/querybatch", data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
with urllib.request.urlopen(request,timeout=25) as resp:
    print(resp.status,resp.headers.get('Date'))
    rows=json.load(resp)['results']
assert len(rows)==40
for (n,v),r in zip(pairs,rows):
    if r: print(n,v,r)
print('reviewed',len(rows))
"@
if ($LASTEXITCODE){Write-Output 'OSV query unavailable'}
```

## Browser, accessibility and user acceptance

Chrome 159.0.8154.59 headless on Windows, Node 26.15.0, Playwright Core 1.66.0, axe-core 4.11.1. The earlier reproduction used Chrome 159.0.8154.58. The Node packages are local QA tools outside the Python lock. See [release browser checks](../scripts/release_browser.cjs) and [independent download checks](../scripts/check_downloads.py).

- Actual session startup to dataset chooser took 2,123 and 2,213 ms in the environment and physics runs. The two overlapping session starts took 2,876 and 2,907 ms. Click to first visible Plotly figure took 1,580, 1,582, 1,682 and 1,798 ms respectively. These are single end-to-end browser observations, including transport and reruns. They are outside NFR-03.
- Six widths (360, 390, 768, 1024, 1440, 1920 CSS px) × eight views × two themes, plus six dark prepared-download layouts. All 102 checks passed the measured page overflow and visible control bounds checks. All three offline reports also fit the page at each width. The reports view passed 200% CSS zoom and separate 200% root text scaling checks for main overflow. CSS simulation is narrower than testing every browser zoom mode.
- Used [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/) as an evaluation reference. Axe scanned the eight views in each theme at 360 and 1440, two prepared views and one rejection (35 scans). No reported rule violations after D7-06. Automated decisions remained incomplete for color contrast in all 35 and prohibited ARIA attributes in 13. These require human judgment. Keyboard checks returned visible solid focus after Tab and Shift+Tab, moved with left and right arrows and activated with Space and Enter. Locators verified accessible names for key controls. Direct review covered the heading hierarchy, grouping, warning and recovery text, non-color status labels, chart legend, gaps and table alternatives.
- Reviewed the [overview](screenshots/m7/Light-Overview-1440.png), [statistics](screenshots/m7/Light-Statistics-1440.png), [mobile chart](screenshots/m7/Dark-Charts-360.png), [mobile export warning](screenshots/m7/Dark-Reports-360.png), [parse rejection](screenshots/m7/rejected.png) and [offline report](screenshots/m7/offline.png). Wide grids need internal horizontal scrolling. Text summaries, full reasons and underlying data views help interpretation. This is not certification. Screen-reader combinations, physical touch devices, alternative browsers and all print layouts were not assessed. The M6 badge and report engine identify the existing feature release.
- Browser PDF generation returned valid PDF signatures for environment (359,306 bytes), physics (162,079) and edge cases (371,529). No PDFs or raw downloads were published. The independent checker imports no SDQC modules. It checks every decoded source field and annotation, original file hash in the HTML, exact statistics for each group, actual environmental criteria and separate median proposals.

### Agent-executed UAT

These are scripted researcher tasks plus visual review. No external participant or owner acceptance is implied.

| Preconditions | User action | Expected | Observed / usability finding | Result and evidence |
|---|---|---|---|---|
| Physics sample, eight rows | Select extension and force, elapsed axis, run, generate notes | All valid and zero recommendations | Means 7 and 1.75 in both groups. Clear empty state | Pass · Chrome physics and decoded CSV / HTML |
| Ten environmental readings | Review inferred roles, approve temperature and time, run | One missing, one invalid and one suspicious | Seven valid, three affected. Dashboard separates issues from rows | Pass · Chrome environment and overview image |
| Blank and Error in same series | Read raw strings, filter missing and open detail | One missing of three issues | Record 4 blank, 6 text. The row list retains complete explanations | Pass · Chrome filter and issue tests |
| High reading 32 | Review limits, chart and distributions | Flag without removal or filling gaps | Flag above 20.5, two real gaps, mean with flags differs from screened mean. Window caption visible | Pass · Chrome trace and HTML |
| Unseen CoreID, Flux, Site | Upload semicolon data, choose decimal comma, set Flux marker −9999, override numeric | Keep identifiers, decimal interpretation and literal NA | Identifier and undetermined suggestions required explicit choices | Pass · AppTest release UAT |
| Manual Flux limits | Start incomplete draft then supply [−1.5, 2.5] and a source note | Block incomplete draft and include endpoints | Five issues in four rows. Source note carried into HTML. Mean 2.25, screened mean 1/3 | Pass · release UAT and independent oracles |
| Only three unflagged Flux readings | Request median estimates | Abstain with no candidate | No estimates, abstentions present. Sufficient evidence in environment yielded 13 twice | Pass · AppTest and Chrome |
| Complete analysis | Prepare and download both formats, print offline, change settings, replace or remove input | Original values retained, outdated controls retired | 27 rows compared across three downloads. Both removed-file callbacks expired. Excel caution visible | Pass · Chrome, independent decoder and AppTest |

## Defects and corrections

| ID and severity | Requirements and reproduction | Expected and observed before correction | Cause and change | Regression result and commit |
|---|---|---|---|---|
| D7-01 high privacy | FR-07, FR-19, FR-20, NFR-06. In two contexts prepare same-named large CSVs differing at row 1,235, then download both | Expected independent files. The old running process lacked the suffix. Both returned the first synthetic marker, reproduced twice | Shared native memory store sampled large payloads when deriving an ID. Scope the native filename per preparation and revalidate callbacks. The original process was replaced with owner authorization | Closed on 8501. `test_delivery.py`, `test_release_lifecycle.py` and Chrome comparison of 16,000 rows. `e3186e40bb37c8ffb538ccf3d3260bb4e7a80dda` |
| D7-02 medium privacy | FR-01, FR-20, NFR-10. Supply a synthetic directory and reserved basename or invalid suffix | Expected a safe leaf. Path text reached metadata and a reserved prefix survived | Source metadata was not normalized consistently. Keep the leaf, guard controls, suffix and reserved stems | Pass · `test_filename_privacy.py` and report escaping tests. `40d33b3bb491e3d87202e26fb5924ca1e5f6e127` |
| D7-03 high correctness | FR-06, FR-07, BR-05. Disable the second physics rule, start an incomplete first bound, then complete it | Expected the second rule to stay disabled. It reverted to automatic | Early validation skipped later widgets. Render all drafts before validation | Pass · `test_release_settings.py`. `3e006c76cddfb651891da5db246da38033f5905e` |
| D7-04 low usability | FR-04, BR-02. Display 79,999 of 100,000 conversions | Expected a below-threshold indication. It displayed 80.00% despite correct inference | Rounded text hid the boundary. Use inequalities near cutoffs | Pass · seven labeled cases and empty denominator in `test_release_settings.py`. `3e006c76cddfb651891da5db246da38033f5905e` |
| D7-05 high performance | NFR-03. Run both reference cases on the recorded machine | Expected ≤5 s each. Initial maximum 8.435562 s | Profiling found redundant temporal and numeric grammar checks. Use a provably finite decimal subset | Pass · benchmark, equivalence and scientific tests. `c523d39a3bbd24224b6e5170c56bd664279e9f98` |
| D7-06 medium usability | NFR-07. Hover an inactive tab with dark theme at 360 px | Expected readable text. Axe reported 3.62 against a 4.5 reference | Primary blue used as small text. Inherit theme foreground with an underline on hover and keyboard focus | Pass · computed foreground matched the workspace and axe rescan was clear. `3e26f04b9e342ce7951f0ca75d791797d1886c20` |

## Publication evidence

The owner explicitly authorized verified M7 commits to public `origin/main`. Visibility was checked and left unchanged. Each entry below is a local Conventional Commit followed by a successful push and live GitHub branch SHA comparison before the next change. No private uploads, session URLs, build environments, raw logs or generated downloads were included.

| Local SHA | Change | Live main after push |
|---|---|---|
| `e3186e40bb37c8ffb538ccf3d3260bb4e7a80dda` | fix(privacy): isolate prepared file deliveries across sessions and repeated exports | Matched |
| `40d33b3bb491e3d87202e26fb5924ca1e5f6e127` | fix(privacy): keep directory paths and reserved filenames out of exported documents | Matched |
| `4eb567baec12d9695c60ec2a428afa188881d348` | test(performance): measure the agreed end-to-end analysis boundary and peak memory | Matched |
| `3e006c76cddfb651891da5db246da38033f5905e` | fix(settings): preserve later rules during validation and show threshold precision | Matched |
| `c523d39a3bbd24224b6e5170c56bd664279e9f98` | perf(analysis): avoid redundant parsing for bounded decimal readings | Matched |
| `3072df95aa9c005ae0e9055e6333912816225847` | test(limits): exercise real export caps, dense issues and near-limit inputs | Matched |
| `2f64dd59e5d8237f44f690ea25cc37241d6c6161` | test(science): compare independent quartiles, statistics and estimates on new schemas | Matched |
| `7d85e0ac3c57a13316b9da04deb18096f09d9fc2` | test(session): verify download invalidation after changes and simulated failures | Matched |
| `32af4a3679b810033dabca636c2d5557fbee053a` | docs(qa): record raw benchmark timings, memory and equivalence before and after optimization | Matched |
| `3e26f04b9e342ce7951f0ca75d791797d1886c20` | fix(a11y): preserve theme contrast for hovered and focused navigation tabs | Matched |
| `8c6b7cddc17d5eddd29e30e409bed1439da3e9c8` | test(browser): verify actual downloads, overlapping sessions, accessibility and offline reports | Matched |
| `a7560de218479c35576810931523a0cfb598e9c1` | docs(qa): capture synthetic dashboard, mobile, rejection and offline evidence | Matched |
| `2416c5283532a7b3a3efcad7c9a5546f8405baff` | docs(privacy): explain delivery isolation, safe server upgrade and M7 decisions | Matched |
| `82745a1512586eaa064a8ff9cb78281579c97604` | test(uat): exercise manual schema review and retiring both exports after removal | Matched |

The original report and deployment gate were published as `a349a20` and `639fc5e`. The owner handoff records the two closure documentation commits. To verify the current tip and list the complete milestone history, use the following commands.

```powershell
git log --reverse --format="%H %s" 77e4c94..HEAD
git status --short --branch
git diff --check 77e4c94..HEAD
git rev-parse HEAD
git ls-remote origin refs/heads/main
```
