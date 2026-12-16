# SDQC · M5.1 UI refinement report

16 December 2026 · **Complete within M5.1** · Windows · Python 3.11.17

## Baseline and scope

The starting checkout was clean at `9e8c11ebbc32dc17c4c67a0bbfbffe00bb2f657b` (48 commits). Local HEAD, origin/main and the live private GitHub branch agreed. The 374 existing tests passed in 89.58 s, the dependency check was clean, and 40 of 40 installed versions matched the Windows lock. Both the application root and health endpoint returned HTTP 200. The [M5 report](M5_VERIFICATION_REPORT.md) and earlier evidence remain available.

This refinement retains Streamlit, Plotly, the local session and the existing scientific engines. The application label M5.1 identifies the interface. Analysis remains 0.3.1 and recommendations 0.4.0. The source SRS SHA-256 is `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE`. There was no CSV or HTML result export in the starting checkout. Reports & Export still explains the M6 boundary. No export evidence is claimed.

## Before and after

The following captures show the local application with synthetic samples only. Compare the same environmental analysis across the two versions. The recommendation screenshots show a separate opt-in generation.

| Area | M5 | M5.1 | Observable difference |
|---|---|---|---|
| Workspace | [Upload](screenshots/m5/upload.png) | [Upload](screenshots/ui-refinement/upload.png) | Compact product line, prominent page title, local icons and grouped navigation |
| Dashboard | [Overview](screenshots/m5/overview.png) | [Light](screenshots/ui-refinement/overview.png) · [Dark](screenshots/ui-refinement/dark.png) | Record shares, finite coverage and source column labels |
| Tables | [Issues](screenshots/m5/issues.png) | [Light](screenshots/ui-refinement/issues.png) · [Dark](screenshots/ui-refinement/dark-table.png) | Pinned record numbers, labeled status tags and access to full reasons |
| Statistics | [Comparison](screenshots/m5/statistics.png) | [Comparison](screenshots/ui-refinement/stats.png) | Right-aligned numbers and spaced headers, same two scientific groups |
| Observations | [Elapsed time](screenshots/m5/measurements.png) | [Source time](screenshots/ui-refinement/time.png) · [Dark](screenshots/ui-refinement/dark-chart.png) | Original date and clock labels with the elapsed representation still selectable |
| Distribution | No distribution panel | [Histogram](screenshots/ui-refinement/histogram.png) · [Box plot](screenshots/ui-refinement/box.png) | Optional views of one bounded sample |
| Recommendations | [Detail](screenshots/m5/recommendations.png) | [Light](screenshots/ui-refinement/notes.png) · [Dark](screenshots/ui-refinement/dark-notes.png) | Record, category and method in the picker. Quoted original beside the proposed value, followed by evidence and the page table |
| Narrow screens | [Overview](screenshots/m5/mobile.png) | [Overview](screenshots/ui-refinement/mobile-overview.png) · [Issues](screenshots/ui-refinement/mobile-issues.png) · [Time plot](screenshots/ui-refinement/chart-detail.png) · [Estimate](screenshots/ui-refinement/note-detail.png) | Two rows of tabs and a compact four-card grid. Paired values stack vertically |

## Decisions and constraints

- [D25–D26](DECISIONS.md) record the boundaries. One native single-select `st.pills` group and synchronized compact tabs preserve state. Native Material Symbols and bundled fonts require no remote font service. Streamlit themes use a 17 px base, differentiated surfaces and table headers. The theme hint points to the main menu. Static CSS handles grouping, wrapping, selection and focus.
- Record shares divide by all logical records. Coverage divides evaluated readings by finite readings. A zero denominator displays N/A. Rounding avoids false endpoints. There is no quality score. Record status totals use primary classifications. Affected records can have multiple cell issues.
- Plotly keeps stable internal column coordinates. The visible labels use escaped names. Long or normalized labels carry a source position linked to the complete numbered list. A synthetic HTML-like header appeared literally as `<b>Q</b>` in Chrome with zero bold elements. A long second name appeared as “a very long… (2)”. A 109-character synthetic filename wrapped within the sidebar.
- The time scale keeps elapsed numeric coordinates computed from validated integer differences. Source ticks use actual positions, with original offsets and fractional seconds. Hover and chart data retain source references. Invalid axes still fall back to logical records with an explanation. The optional elapsed view is useful when zooming between sparse source ticks.
- Each distribution takes **all finite readings in a selected window of 1–500 consecutive records for one measurement**. Zero, flagged and unevaluated readings stay in the sample. Missing, invalid and estimated values stay out. The display threshold of four finite readings with at least two distinct values is a UI choice. Unsafe scales get a message. Plotly counts automatically binned values and uses linear box quartiles. Box whiskers have no role in the engine's flag decisions.
- Result tables use 41 px rows and field-specific widths. The renderer only interprets generated status columns. Uploaded fields named Category, Record or Mean remain raw. Scientific summaries retain engine values and N/A. Full text inspection distinguishes spaces and empty strings. Native tables stay read-only with preview export disabled.
- Recommendation pages retain the 50-note limit and direct page input. Detail selection shows the position in the filtered results. Estimates remain disabled by default and carry “Estimated — Not an observed measurement”. Source review and abstention give reasons without editing the scientific record.

## Verification

### Browser evidence

Chrome on Windows was driven headlessly using the existing ignored Playwright setup and the loopback server. No runtime package was added. A first inspection after a code change showed an old imported workspace module alongside newer CSS. The verified SDQC server was restarted using the project interpreter before recording the updated interface.

1. Environmental observations with AirTemp_C, ObservedAt and Automatic IQR yielded 7 valid and 3 affected records out of 10. Coverage was 8 of 8 finite. Mean values remained 15.375 and 13.0. The inclusive limits were 6.5 and 20.5.
2. The rendered observed trace contained `[10, 11, 12, null, 13, null, 14, 15, 16, 32]` with gap connection disabled. The flag at 32 remained a diamond. Switching the time display left the traces unchanged, with elapsed coordinates 0 through 32,400 seconds. Both distributions contained exactly `[10, 11, 12, 13, 14, 15, 16, 32]`.
3. Median produced two estimates of 13.0 from seven eligible readings. Linear interpolation produced 12.5 at record 4 from records 3 and 5. The label and evidence survived navigation and theme changes. Replacing the file with Physics measurements removed the previous analysis.
4. Tested Upload, Settings, Overview, Issues, Statistics, Charts and Recommendations at 360, 390, 768, 1024, 1440 and 1920 CSS pixels. Measured zero document or main-area horizontal overflow. No checked visible plot, table, metric, input or primary action extended outside the page. Wide grids permit internal scrolling.
5. Narrow resizing initially left later tabs outside the visible strip. After wrapping them, repeated the seven-view checks at 360 and 390 px. Verified all eight tab bounds and simulated taps across all eight at 360 px, followed by keyboard navigation. On desktop, ArrowRight and Space reached Settings, Tab and Shift+Tab moved focus, and Enter ran analysis. The focused sidebar item had a solid outline.
6. Verified Light and Dark with native theme selection. Dark survived reruns, navigation and file replacement. The 16 evidence PNGs were visually reviewed, verified for integrity and compared byte-for-byte with their local synthetic captures. No EXIF or PNG text fields were detected.

### Automated checks

```powershell
.\.venv\Scripts\python.exe -m pytest -q -ra
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/check_local.py
```

The full suite at `2930d52` (implementation `5152591`) passed **390 tests in 72.70 s**, including the original 374 and 16 additions in six files. No failures or skips. The existing scientific fixtures, stale-state tests and session isolation checks were retained. The dependency check found no broken requirements and all 40 versions matched the lock. See [traceability](TRACEABILITY.md) for the new test names.

## Publication

Each row records a focused local commit and an immediate push to private origin/main. The remote main SHA was independently matched after each push. Counts from focused runs overlap. The containing documentation commit and the final live comparison are recorded separately in the owner handoff.

| Local commit | Change | Tests passed | Remote SHA |
|---|---|---:|---|
| `a2a7f1060a13c173ceb5041443623db39d1286be` | Navigation and themes | 27 | Matched |
| `663652bb1098d5173c1be13d2793959c1fc9a027` | Dashboard and column names | 25 | Matched |
| `9a013ec4c374014391116fe2b81edad5d1b8ed4d` | Temporal labels | 54 | Matched |
| `bcdb80c4d2516afe354425e56a733149db36311d` | Distributions | 28 | Matched |
| `73bdb629399c9fc34cd41172bd69be17f6c1e5b0` | Tables | 22 | Matched |
| `7be376105a18984861bce9910ab44aae1684a305` | Recommendation detail | 20 | Matched |
| `5152591965ca92e8897928911dbe082a59a42960` | Mobile tabs | 5 | Matched |
| `2930d5266dbf4ca57aa560423364d4a974926934` | Browser evidence | 390 | Matched |

## Limitations and handoff

The mobile checks used Chrome viewports and emulated touch. Physical devices, other browsers, screen readers and full WCAG certification were outside this verification. Theme persistence after closing the browser remains untested. Long table cells may need scrolling, the full-text inspector or column resizing. Source time labels are sparse to protect readability. Recheck native widget layout when upgrading Streamlit.

M5.1 ends here. No later milestone has started. T12, download-related invalidation and full T16 remain open for M6. Formal performance and release QA remain open for M7.
