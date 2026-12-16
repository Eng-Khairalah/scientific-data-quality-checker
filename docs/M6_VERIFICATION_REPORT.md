# SDQC · M6 Reporting & Export verification

16–17 December 2026 · Windows · Python 3.11.17 · **M6 complete**

## Baseline and scope

The approved baseline was private `origin/main` at `a8e1a108a0bb93d3ee275810c1913c3729782f85` with a clean tree and 57 commits. The original regression command completed with **390 passed in 49.96 s**. Its terminal result was recovered after interruption. The previous [M5.1 report](UI_REFINEMENT_REPORT.md) recorded 72.70 s. The application root and health endpoint returned HTTP 200. All 40 installed versions matched the Windows lock.

On resumption, local HEAD, origin/main and GitHub main were already at `708de0a` with 60 commits. The HTML generator and its untracked tests were unfinished. The three published M6 changes were retained. The existing 390 tests, samples, scientific algorithms, SRS, dependency files and M5.1 screenshots were preserved. No new package was installed. The implementation followed the updated authorization, SRS and the M6 exit gate in the master prompt. The updated authorization referred to an additional historical prompt that was not attached. The SRS and the master prompt define the acceptance checks here.

## Implementation and decisions

- [Reporting](../sdqc/reporting.py) owns output settings, fingerprints, validation, flat filenames, collision handling, formula-risk disclosure and separate in-memory artifacts. [Models](../sdqc/models.py) add completion metadata without changing scientific equality. Analysis remains 0.3.1 and recommendations 0.4.0. Reporting is 0.6.0.
- [Report charts](../sdqc/report_charts.py) and [styles](../sdqc/report_style.py) create offline SVG, HTML and print styling. The document contains both statistical groups, column and record summaries, all applied criteria, limitations and a separate recommendation section. It distinguishes absent, expired, generated-empty and available recommendations. No calculation is replaced with a suggested value.
- [Session](../sdqc/session.py) checks accepted snapshots and the requested artifact on each deferred download. [Export controls](../export_ui.py) integrate with [app](../app.py), [intake](../intake_ui.py), [recommendation controls](../recommendation_ui.py), [workspace](../workspace_ui.py) and [responsive styling](../workspace.css). Exports are opt-in and ignore display filters.
- [D27–D29](DECISIONS.md) document the resumed `quality_status` and `quality_reasons` naming contract, conservative collision suffixes, bounded report detail, static chart choices, byte limits and invalidation. No SRS identifier, scientific threshold or input limit changed. See the [walkthrough](../README.md) and [traceability matrix](TRACEABILITY.md).

## Automated results and recovery

Run from the repository root. The HTTP check requires the running application.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -ra
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/check_local.py
```

The final implementation at `34aaf9a` passed **444 tests in 22.95 s**, with zero failures and zero skips. This includes 54 added cases in six modules. The package check reported no broken requirements. All 40 pinned versions matched again. The SRS SHA-256 remained `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE`. Both observed suite times were below the historical 72.70 s. These elapsed times include environment and test-run variability. They measure neither throughput nor the M7 benchmark.

| Added test module | Evidence |
|---|---|
| [Contracts](../tests/test_reporting_contracts.py) | Stable settings, safe filenames, name collisions and foreign recommendations |
| [CSV](../tests/test_reporting_csv.py) | Independent decoding, BOM, delimiters, precise strings, estimates excluded, multiple reasons, potentially active prefixes and output budget |
| [HTML](../tests/test_reporting_html.py) | Fixtures, timestamps, deterministic identities, absent/expired/empty notes, marker overrides, bounded detail, escaping and active-content rejection |
| [Charts](../tests/test_report_charts.py) | True gaps, inclusive bounds, timestamps, record ticks, escaped names, flags and bounded bins |
| [Lifecycle](../tests/test_export_session.py) | Identical inputs in distinct sessions, old callbacks, settings changes, replacement, interrupted generation and errors |
| [Streamlit](../tests/test_export_ui.py) | Actual widget reruns, availability, exceptions without sensitive messages and retry |

The first resumed focused run had 18 passes and five failures. A draft assertion treated the SVG namespace as a remote request. The revised parser checks executable elements, attributes, resource references and CSS, with positive and negative controls. Escaped source text remains visible. A bounded detailed preview makes original sample fields inspectable. A new override test initially used an incorrect keyword and was fixed. An early browser wait used the wrong accessible label. The completed flows below waited for the rendered dashboard and actual downloads. No pre-M6 test was edited or excluded.

## T12 and T16 · browser outcomes

Chrome 159.0.8154.58 was driven headlessly with the existing local Playwright Core installation. The application ran on loopback with external requests blocked by the test harness. Synthetic inputs were selected through the actual file picker. The browser download events saved test copies under ignored local scratch space, never in version control. The browser actions below are separate from the Pytest counts.

| Synthetic upload | Records × columns | Affected / issues | Result |
|---|---:|---:|---|
| Physics measurements | 8 × 3 | 0 / 0 | Both measurements and Elapsed_s, charts reviewed, zero recommendations, all CSV statuses VALID with empty reasons |
| Environmental observations | 10 × 4 | 3 / 3 | AirTemp_C and ObservedAt, 7 valid, 8/8 finite evaluated, means 15.375 and 13.0, bounds 6.5 and 20.5. Two median estimates remained separate from the observed readings |
| Collision and quoting fixture | 9 × 5 | 2 / 4 | Suffixes `quality_status_3` and `quality_reasons_2`, three possible triggers. Leading zeros, CRLF in a quoted cell, escaped quotes, Unicode, literal formulas and script-like input preserved |
| Range and truncation fixture | 720 × 2 | 3 / 3 | Records 701–720 selected. All three plots disclosed 18 finite readings. The trend showed two gaps and one flagged reading. Row detail disclosed 500 shown and 220 omitted. CSV retained all 720 records |

For the 720-record check use x = 1 through 720 and y = 10 + ((x − 1) mod 9), with a blank at 716, text bad at 717 and 10000 at 720. Choose y, automatic IQR and x. In Report options start at 701 and set the length to 20. For the collision check include original headers `quality_status`, `QUALITY_REASONS`, `quality_status_2`, `<b>Subject</b>` and `reading`. The first three headers exercise consecutive suffixes and mixed case. A text field containing a literal script tag tested inert display.

- All four actual CSV downloads matched byte-for-byte with independently prepared canonical exports. Strict CSV decoding also matched every original logical field, order and status. All associated reasons were present. The environmental series retained its empty and invalid cells and the flagged 32. Neither median estimate was inserted.
- Four detailed HTML files and one summary (collision fixture) matched regenerated reports after normalizing only analysis completion and report creation timestamps. The original source hashes and settings identities matched. The unchanged SRS fixture tests retained means 222.05 and 24.1. M4 formatting, median, interpolation and abstention checks remained green.
- Opened all five downloaded reports as local files in offline browser contexts. Each requested only its own document. No external resource requests, active elements, console errors or page errors were observed. Script-shaped text appeared literally. Print emulation showed no horizontal table or section overflow at 690 px. A4 browser printing produced in-memory PDFs of 6, 7, 6, 18 and 5 pages for physics, environment, collision, range and summary respectively. Page counts depend on the print environment. Native PDF generation is not part of SDQC.
- The prepared environmental page kept its cards and download actions in bounds at 360, 390, 768, 1024, 1440 and 1920 CSS pixels. The five offline reports showed zero document overflow at those widths. Both application themes were inspected. Changing recommendations retired HTML while retaining CSV. Changing a rule or replacing a file retired both. Summary selection retired only HTML.

## Evidence

| Stage | Captures |
|---|---|
| Local preparation and downloads | [Before preparation](screenshots/m6/initial.png) · [Both ready](screenshots/m6/ready.png) · [Dark](screenshots/m6/dark.png) |
| Mobile layout | [360 px](screenshots/m6/narrow.png) · [Collision disclosure](screenshots/m6/collision.png) |
| Standalone report | [Identification and configuration](screenshots/m6/offline.png) · [Trend, distributions and coverage](screenshots/m6/graphics.png) |

All seven PNGs were visually reviewed and checked against the original synthetic captures. No EXIF or text metadata was present. Reports and CSV test downloads remain untracked.

## Git publication

The M6 implementation and screenshot commits went to [origin/main](https://github.com/Eng-Khairalah/scientific-data-quality-checker/tree/main). The first three commits were recovered from the local branch, push reflog and GitHub history at resumption. The remaining rows show separate immediate push and live main checks. Focused test counts overlap. The owner handoff records the containing documentation commit and final remote comparison.

| Local SHA | Scope | Tests observed | Publication evidence |
|---|---|---:|---|
| `aa852fb69784546a28a09462c06f836bebbf20c5` | Artifact contracts | Included in full run | Push reflog and live history confirmed |
| `7b9cb965db591a1342c05397fb9ddb1fcc8ba5fd` | Annotated CSV | Included in full run | Push reflog and live history confirmed |
| `708de0ac23fd14927632c2323ece86eafde71198` | Report SVG | Included in full run | Push reflog and live history confirmed |
| `c2d9dbc22fb82842151c9c381014dbe5b1eb1621` | HTML and completion time | 51 | Live SHA matched after push |
| `3c6dedc203574e9fc2d1ec86de7edbe88c53a665` | Ticks and bounded bins | 62 | Live SHA matched after push |
| `dcfa2db598ca2fbd4e9b2d50390de7355495e485` | Header integrity and memory guard | 82 | Live SHA matched after push |
| `1fdf5a257a281661aa1bce50c0e2a350d715230a` | Session lifecycle | 99 | Live SHA matched after push |
| `6284c0e44c775c6f1cb9b7a51958f6d3908bc173` | UI downloads | 49 | Live SHA matched after push |
| `34aaf9a3a6a63b6a86a51d7fae6c0361f6d139c1` | Section and style separation | 103 | Live SHA matched after push |
| `341b38c24d73e8cf79eaeede477d723d4823e17c` | Screenshots | 444 | Live SHA matched after push |

On 17 December the final publication check found the repository public at `341b38c`. The owner explicitly authorized publishing the five M6 documentation files to the public main branch and retaining public visibility. This authorization covers only that documentation change. The standing policy for later work remains unchanged.

## Remaining limitations

CSV formula detection is heuristic. Import untrusted values as text. Reports can expose identifying content even in Summary mode. Detail tables, previews and charts have disclosed limits while CSV is complete or generation fails. A single generated output may not exceed 128 MiB. Already saved files cannot be recalled. Chrome viewport and print checks are not a guarantee of physical device behavior, print pagination in other browsers or accessibility certification.

M6 ends here. T12 and the full upload-to-download T16 passed for these synthetic cases, including download invalidation under T13. Release performance, wider security and accessibility verification, and user acceptance remain for M7 after approval. No formal M7 result is claimed.
