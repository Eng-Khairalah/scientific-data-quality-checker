# M5 verification · Dashboard and scientific visualization

16 December 2026 · **COMPLETE for M5** · Windows, Python 3.11.17 · Analysis 0.3.1 · Recommendations 0.4.0

The approved M4 starting point was a clean, private `origin/main` with 35 commits. Local HEAD, tracking ref and live branch were `90709151672ddfcfec46ce64ddb05ff40f090d16`. The initial suite passed 342 tests in 10.37 s. Both the dependency check and 40 installed versions matched the baseline. The [SRS](SRS.md) SHA-256 remains `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE`.

## Interface and scientific behavior

See [the operator guide](../README.md), [D21–D24](DECISIONS.md) and the [requirement matrix](TRACEABILITY.md). The sidebar follows one local session. Compact tabs work with the sidebar closed. Run Analysis opens Overview. The session retains the scientific result when moving between views. The shell suppresses stale panels and points to the required input or setting.

| View | Responsibility and acceptance evidence |
|---|---|
| Upload & Preview | Source, byte count, structure, parsing and fingerprint. Ten original records per page with quoted raw text inspection. The existing 20,000,000-byte, 100,000-record and 100-column limits apply. |
| Column Profile & Settings | Suggested and approved roles, finite conversion ratios, missing counts, reasons and ambiguity. Decimal, marker, required name, axis, measurement and criterion choices remain researcher controlled. |
| Overview | File dimensions, measurement count, engine, three headline counts, four primary statuses, stacked issue bars, per-column totals, criteria and evaluated versus unevaluated readings. Every row contributes once to the donut. C1 means the first source column. Bars page by eight columns. VALID only describes the applied checks. |
| Quality Issues | Ten issues or rows per page. AND filters include literal case-insensitive search of raw value, column, rule or reason. Record and primary status constrain the row list. Cell filters leave all reasons visible in record detail. |
| Statistical Analysis | Compare selected measurements in tables and individual readouts. Both canonical groups include count, mean, minimum, maximum, limitations and criterion context. Group A includes flagged and unevaluated finite values. Group B requires evaluation without a flag. Unavailable values display N/A. |
| Visualizations | Source-ordered, contiguous windows of at most 500. The line retains nulls with `connectgaps=False`. Green circles, violet diamonds and open blue squares distinguish unflagged, suspicious and unevaluated values. Dashed bounds, hover references, exact criterion evidence, gap and flag counts and a raw table support verification. |
| Correction Recommendations | Explicit generation, method and column opt-in, separate summary, issue and method filters, 50 notes per page and a manual copy field. Evidence, rationale, limitations and abstention accompany the original value. Estimates carry “Estimated — Not an observed measurement”. |
| Reports & Export | M6 notice only. Original synthetic sample and guide downloads remain available under Upload. |

No application dependency, scientific engine, parser, session contract, sample or historical test changed. Figures cannot write back to the result. They consume the original measurement series and criterion, with no recommendation input. Equal limits draw once. No invented limits appear for unavailable or disabled checks. The full approved axis must be suitable before displaying the selected window. No sorting, downsampling or gap filling occurs. Extreme values and near-indistinguishable scales have an explicit fallback. UI error handling retains the raw table when chart construction fails.

## Browser verification

Headless desktop Chrome 159.0.8154.58 on Windows used a separate local session and synthetic data. Node 26.15.0 and a temporary, ignored `playwright-core` 1.66.0 installation drove the installed Chrome for viewport control, keyboard checks, rendered Plotly inspection and screenshots. This development tool is outside the Python environment and runtime. Browser automation targeted the loopback server. Both the root and `/_stcore/health` returned HTTP 200.

| Flow | Observed outcome |
|---|---|
| A · SRS reference | Overrode Signal to Numeric, selected Time and inclusive manual [0, 100]. Records 1–4 were VALID, MISSING, INVALID, NEEDS_REVIEW. Means 222.05 and 24.1. The line had [24.1, null, null, 420] over 10–13, disconnected gaps, two limits and a final diamond. Median and interpolation each produced two abstentions, one source review and zero estimates. Raising the upper bound to 500 cleared results. |
| B · Environment | AirTemp_C with ObservedAt and Automatic IQR gave 7 valid, 3 affected, 8 of 8 finite evaluated, means 15.375 and 13, Q1 11.75, Q3 15.25, IQR 3.5, limits 6.5 and 20.5. Gaps at 4 and 6, a diamond at 32 and 32,400 elapsed seconds at record 10. Seven eligible donors gave two median estimates of 13. Linear interpolation used records 3 and 5 to give 12.5 only at record 4. The flag had no alternative. Filtering notes left totals and means unchanged. |
| C · Physics | Extension_mm and Force_N with Elapsed_s yielded 8 valid records, zero issues and no recommendations. The plotted series started at an observed zero and reached 14 in steps of two. |
| D · Integrity | Verified 0001, literal NA and a multiline field. Approved Offset_mV as numeric with bounds [−2, 3.5] and Current_mA with [1, 5]. Three valid, one missing and two invalid rows. Filtering Current_mA, MISSING, INVALID primary and record 5 matched one of five issues while row detail retained both the blank and -Inf reasons. Reset restored five. A separate 24-record upload with an exact column sentinel -9999 left twelve -15.7 values intact, flagged twelve missing cells and reached issue page two. |
| E · Lifecycle | Changed rules, recommendation settings, sections, theme and file. Recommendation-only changes cleared notes while retaining analysis. File replacement cleared earlier results. A malformed duplicate header at 360 px recovered with a replacement. Formula-like and HTML-like strings remained inert. |

Hovering the suspicious point in Chrome returned record 10, `2026-03-01T15:00:00Z` and 32.0. Drag zoom reduced the elapsed-axis range from [−1620, 34020] to approximately [2641, 26892]. Pan moved it to [8710, 32962]. Reset restored the original limits.

### Responsive layout, themes and accessibility

The interface uses a compact SDQC mark, sans-serif headings, tabular figures, light surfaces with navy text and blue actions, and dark navy surfaces with pale text. Green, amber, red and violet identify the four statuses alongside words, marker shapes or bar patterns. Native System, Light and Dark options avoid storing a theme in the scientific session. Dark background RGB (11, 18, 32) persisted through navigation, reruns, recommendation changes and file replacement. Returning to Light restored (247, 249, 252). Persistence across new browser sessions was not tested.

- Tested viewport widths of 360, 390, 768, 1024, 1440 and 1920 px across intake, settings, overview, results, statistics, plots and recommendations. No page or main-container horizontal overflow was observed. A detector also counted a hidden grid in a closed expander. Opening it at 360 px confirmed it fit. The measurement figure spanned x = 16–344 px there. Wide tables and compact tabs can scroll internally.
- Checked sidebar collapse, long labels including a 111-character measurement name, extreme values, narrow empty/error states and stacked controls. Native selects can shorten long labels. Text details and raw tables support inspection.
- Tested Tab, Shift+Tab, arrow keys, Space and Enter for representative sidebar navigation, analysis and compact tab transitions. Inspected visible focus. Palette tests target 4.5:1 for configured text/links and white on primary, and 3:1 for status graphics on tested surfaces. Browser inspection caught a low-contrast selected label. The final CSS restored normal text colors in both themes and caption opacity to 0.85.
- This was a targeted desktop Chrome check. Physical touchscreens, other browsers, screen readers, system preference changes and exhaustive WCAG 2.2 AA compliance remain unverified. Zoom, hover and table interaction depend on the native libraries.

### Reviewed synthetic captures

| Earlier presentation | M5 evidence |
|---|---|
| [M4 sample](screenshots/m5/before-upload.png) | [Upload and preview](screenshots/m5/upload.png) · [Profile](screenshots/m5/profile.png) |
| [M4 environmental results](screenshots/m5/before-results.png) | [Overview](screenshots/m5/overview.png) · [Issues](screenshots/m5/issues.png) · [Statistics](screenshots/m5/statistics.png) |
| Additional views | [Measurements](screenshots/m5/measurements.png) · [Recommendations](screenshots/m5/recommendations.png) · [Dark overview](screenshots/m5/dark.png) · [Dark chart](screenshots/m5/dark-chart.png) |
| Narrow viewports | [360 px overview](screenshots/m5/mobile.png) · [390 px chart](screenshots/m5/mobile-chart.png) |

All 13 PNGs were visually reviewed, verified as intact and byte-compared to the captured files. No EXIF or PNG text fields were found. Only synthetic samples are pictured. The app keeps private uploads in memory, binds to 127.0.0.1 and disables telemetry and native table exports. No private cache, external service, automatic correction or editable source grid was added.

## Automated checks and recovery

From the repository root, using the existing virtual environment, with the server running for the last command only.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -ra
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/check_local.py
```

The combined implementation at `9510eff` passed **374 tests in 64.17 s**, including 342 unchanged checks and 32 new cases across nine files listed in [traceability](TRACEABILITY.md). No failures or skips. The dependency check reported no broken requirements. All 40 pins matched the installed packages. Lock SHA-256 was `2649CA76FF63C5728497F530EE2AC42A5656A04DA88005DD02880078FDF280A4`. Tests include canonical fixtures, raw data preservation, isolation, failure recovery, stale results, absence of recomputation on navigation, disabled criteria, late flags, equal bounds, unsafe scales, and exclusion of estimates from observed plots.

Interim failures were kept separate from the passing result. Two early navigation assertions failed because sidebar text displaced the validation reason. Adjusting the invalid state restored all 30 focused checks without changing the old tests. A development rerun showed an older layout and a redacted error. Restarting only the identified local app and exercising the workflows again resolved the observed mismatch. After resuming, the stopped listener was restored. A 40-second AppTest startup timeout affected one of 22 checks while a browser startup also timed out. The same 22 checks passed in isolation in 18.37 s with no timeout changes. The separate Chrome interaction check succeeded. PNG verification needed a fresh image handle after metadata reading. None of these events established a change in the scientific output.

## Preliminary chart cost

Synthetic x = i, y = i mod 100 for i from 0 through 99,999. Approved numeric x and inclusive manual y bounds [0, 89]. Timed figure creation and UTF-8 JSON serialization from an existing analysis using `perf_counter`, one warm-up then three runs per mode. Records 99,501–100,000 contained 50 of 10,000 flags including the final record. The window contained 500 positions without sampling.

| Axis | Seconds | Median seconds | JSON bytes |
|---|---|---|---|
| Record | 0.066034, 0.060850, 0.061162 | 0.061162 | 30,382 |
| Numeric including full axis validation | 0.253198, 0.247644, 0.279141 | 0.253198 | 33,369 |

Filtering may scan the issue collection, and approved axis validation examines the whole series. These timings exclude analysis, upload, memory use, browser transport and rendering. M7 performance acceptance remains open.

## Git publication and acceptance

Each change below was reviewed and tested, committed on main, pushed immediately to the private origin and matched to the live GitHub branch SHA. Test counts overlap. The documentation commit containing this report is verified separately in the owner handoff.

| Local commit | Focus | Tests passed | Live SHA |
|---|---|---:|---|
| `193c64f83f186225252ed4370f465a190772fe20` | Plot preparation | 63 | Matched |
| `7afc27aefe54b149c095ecbb1cceb612322aa5fc` | Session navigation | 30 | Matched |
| `f211a5be89c08d032dcd4cc9de0076fd1a58ee9f` | Themes and controls | 7 and 3 | Matched |
| `35b9107fd7dc35a9b7fe822691aaaa29673454bf` | Source and profile | 23 | Matched |
| `c2b18a82d9701afa2fe14bb84e002475be77e05d` | Overview | 24 | Matched |
| `410f1bb068be28a8efedc87299f83a8afe7595db` | Issue review | 15 | Matched |
| `f7abb4cdeb874f27ee41563ca56174a79abdab2b` | Comparison | 23 | Matched |
| `8dc7edfec20d09af65c68efd6ad6758e55230327` | Measurement UI | 23 | Matched |
| `e2e9975d6f3fcd5d61131eb2e3d8570d05830ed1` | Recommendation UI | 18 | Matched |
| `b796023d066b36c03627bd50490b3c0090ba1a2e` | Responsive layout and recovery | 15 | Matched |
| `9510effcbfff2be1a21f12a6eaef548904b5ee64` | Contrast | 374 | Matched |
| `06ee62da35cd1d52282535705c4a6fe815aebc0f` | Synthetic screenshots | 22 | Matched |

**M5 gate passed.** T09 is verified. T01, T03, T07, T10, T13, T14 and T16 passed through review. Both statistics groups, all issue pages, observation gaps, actual bounds, independent opt-in notes, invalidation and immutable data were checked. Optional enhancements include two overview charts and native themes. A histogram and common-scale comparison of unrelated measurements were omitted.

Stop for owner approval. M6 must independently verify current-result downloads, collision-safe derived headers, exact logical CSV round trips, formula warnings, safe offline HTML, separate recommendations and agreement with the UI. FR-19, FR-20, T12, download-specific invalidation and full T16 remain pending.
