# M4 verification report

**15 December 2026 · Independent Correction Recommendation Engine · COMPLETE**

M3 approved with the negative-sentinel clarification. M4 ends at recommendation review. No automatic correction, applied estimates, editable data, final dashboard, charts, report or result export. See [decisions](DECISIONS.md), [coverage](TRACEABILITY.md) and the [synthetic examples](../data/samples/M4_FIXTURES.md).

## Baseline and scope

- Verified the clean working tree, 23 commits, private repository ownership by Eng-Khairalah, default branch main and live remote SHA `239b43bc8714924cef3eade306b994672bb82baa` matching HEAD and origin/main. Analysis version 0.3.0. All 225 baseline tests passed in 9.79 s.
- Used the existing local Python 3.11.17 environment. No packages installed. All 40 locked versions matched and `pip check` found no broken requirements. Lock SHA-256 `2649CA76FF63C5728497F530EE2AC42A5656A04DA88005DD02880078FDF280A4`.
- SRS SHA-256 `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE` remained unchanged. Compared the earlier tests, original four CSVs and guide, M1–M3 verification reports, configuration and dependency files against the baseline. No differences.

| Files | Changes |
|---|---|
| `sdqc/validator.py`, `sdqc/profiler.py`, `sdqc/config.py`, `sdqc/models.py`, `review_ui.py` | Column-scoped negative markers, identity checks, shared ISO parsing and analysis version 0.3.1 |
| `sdqc/recommendations.py`, new `sdqc/axis.py` | Immutable recommendation config, evidence, notes, summary and result, method prerequisites and ordered generation |
| `sdqc/session.py`, `app.py`, new `recommendation_ui.py` | Separate revision checks, controls, filters, summary, pagination and manual copy |
| `data/samples/recommendation_examples.csv` and `M4_FIXTURES.md` in the same directory | Dedicated synthetic input and hand-derived expectations accessible through Upload CSV |
| `tests/conftest.py` and nine new test modules | Synthetic builders and behavioral checks in the command record below |
| `README.md`, `docs/DECISIONS.md`, `docs/TRACEABILITY.md`, `docs/IMPLEMENTATION_STATUS.md` and this report | Current instructions, D17–D20 and acceptance evidence. Previous milestone records preserved |

### Compatibility correction

The earlier D15 rejection is now limited to file-wide negative numeric markers. A researcher can explicitly list `-9999` for one column. Trim for comparison only and preserve the original string. Neither `-9999.0` nor the same reading in another column matches that override. Decimal comma and exponent spelling tests also passed. Every valid zero form remains protected. The earlier file-scope test remains valid and unchanged. The UI test restored all three finite values on removing the override.

## Scientific contract

`generate_recommendations(analysis, config)` consumes the completed M3 snapshot. Omitting config defaults to source review plus optional whitespace notes and zero estimation. Recommendation version 0.4.0 binds the original analysis, effective settings, dataset fingerprint and version. A note includes its source coordinates, original text, issue when applicable, kind, method, rationale, limitation, evidence, alternative or explicit absence, and reason when absent. Stable identity and source order support repeat generation. There is no shared cache.

- **Formatting** requires an approved finite measurement and an equivalent reparse. Only remove surrounding whitespace. Keep the digits, signs, exponent, decimal convention and padding. Never rewrite IDs. An optional whitespace note on a flagged cell has no effect on its independent source review.
- **Median** needs at least five evaluated, unflagged finite readings in the same column. Prepare it once per requested column. Use the middle observation or arithmetic midpoint of the two central observations. Missing values and plain nonnumeric measurement text qualify. Non-finite, ambiguous and malformed numeric tokens require review.
- **Linear interpolation** applies only to isolated missing observations. Check the full approved numeric or temporal axis in source order. Use immediately adjacent eligible measurements. Compute `y1 + (y2 − y1) × (x − x1) / (x2 − x1)`. Keep both record numbers, original positions, numeric anchors and target position. No extrapolation, sorting, chained estimates or interpolation of invalid text. Uniform naive times use wall time only. Explicit offsets use instant order. Mixed awareness, repeated or decreasing positions, ambiguous dates and precision beyond microseconds cause abstention.
- **Guards** use exact ratios of the M3 converted numeric readings and integer temporal coordinates. Reject unavailable criteria, unrepresentable values, failed inclusive limits and marker collisions. The original binary64 conversion may already have rounded long significands. A median assumes a representative center. Interpolation assumes local linear behavior. Neither method establishes the original measurement.
- **Guidance** asks the researcher to check the source, instrument, units, criterion or calibration without alleging a fault. Display `No reliable alternative available` for absent values. Display `Estimated — Not an observed measurement` for estimates. One issue response and optional formatting notes have independent counts. Suggestions do not enter the measurements or statistics.

## Independent fixture results

All original sample settings followed the [M1 guide](../data/samples/README.md). For each mode the tests compared the complete in-memory analysis before and after generation, independently decoded headers and logical cells in order, compared original payloads and SHA-256, checked every issue reference and repeated generation. No original input, criterion, classification, issue count, statistical group or eligibility changed.

| Fixture | Observed results |
|---|---|
| SRS §7.2, Signal [0, 100], Time axis | Record 1 unchanged. Rows 2–4 have source review for the em dash, Error and 420. Both opt-in methods yield two abstentions and one review. Median has just one donor. Interpolation lacks a right anchor and rejects invalid text. Zero estimates under all settings. |
| Physics | No issues or notes with any tested method. |
| Environmental | Disabled gives 3 reviews. Median gives 13 for rows 4 and 6 from 7 eligible readings. Interpolation at 09:00 gives 12.5 between 12 and 13. Invalid text receives no interpolation. The flag on 32 receives only review. |
| Integrity | 5 issue reviews plus a separate trim note for ` 3.5 ` by default. No estimates under either opt-in mode. Padded identifier, spaces and embedded newline retained. |
| New numeric and temporal input | 7 issues and 3 formatting notes by default. The odd median is 3 from 5 observations. The even median is 6 from 6. Both targets in each selected column received the same independent estimate. Series at Step 12 gives 22. The same gap at elapsed second 1 of 4 gives 21. Consecutive gaps and ambiguous punctuation abstain. |

The SRS classifications remain VALID, MISSING, INVALID, NEEDS_REVIEW in order. Four records, one valid, three affected, one cell per problem type. Signal retains all-finite mean 222.05 and evaluated-unflagged mean 24.1. The new input preserves the exact high-precision token `1.234567890123456789` when trimming. Extreme tests include the maximum finite double, cancellation across opposite signs, subnormal underflow and microsecond differences in year 9998.

## Session, browser and privacy verification

A recommendation-only change clears notes while retaining the analysis. A new file, changed analysis settings or rerun invalidates the old recommendations and resets estimation. Rejected settings, failed generation, identical-content cross-session results, old versions, changed criteria and detached issue references cannot be presented as current. The page offers issue and method filters, 50-note pages and selectable details. Original tables have no alternatives or editing actions.

The live service was refreshed only after matching SDQC launcher, environment path, parent, command line and loopback listener. The final hidden launch used `.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501`. Launcher 11260, listener 17756 on 127.0.0.1 only. Root and health returned HTTP 200.

- In the browser, selected Environmental observations, ObservedAt and AirTemp_C with Automatic IQR. Checked Disabled by default, required column selection, three reviews, the two median estimates, one interpolation with records 3 and 5, both filters and unchanged quality counts. Filtering NEEDS_REVIEW showed 32 with no alternative. Rerunning reset estimation and removed old notes. Corrected singular count wording after this check.
- On the final implementation, selected the SRS sample, manually approved Signal, selected Time, entered [0, 100] and verified the counts and means. Generated recommendations in all three modes. Observed three reviews by default, then two abstentions and one review in each opt-in mode. The screen showed one eligible reading for median and the missing neighbor prerequisite for interpolation.
- AppTest included upload, marker addition and removal, copyable suggestion text, filtering, pagination, disabled defaults, changed settings, failed-run messages and empty states. No clipboard transfer was needed. No new app networking, storage or content logging. Telemetry remains disabled. This evidence does not cover a complete OS, network or release security audit.

## Test evidence

**342 passed in 11.24 s** at `b69818e` including all 225 earlier tests and 117 new tests. No final failures, skips or reported warnings. An earlier integrated check passed 335 tests in 14.95 s before the final UI and evidence checks. Targeted runs overlap. Apply these arguments after `.\.venv\Scripts\python.exe -m pytest -q`.

| Arguments | Passed | Seconds |
|---|---:|---:|
| `tests/test_sentinels.py tests/test_cells.py tests/test_profiler.py tests/test_validator.py tests/test_analysis_config.py tests/test_analyzer.py tests/test_settings_ui.py` | 94 | 4.19 |
| `tests/test_recommendation_config.py tests/test_analysis_models.py tests/test_config.py` | 39 | 0.16 |
| `tests/test_formatting.py tests/test_recommendation_config.py tests/test_cells.py` | 47 | 0.17 |
| `tests/test_median.py tests/test_outliers.py tests/test_statistics.py` | 51 | 0.18 |
| `tests/test_interpolation.py tests/test_median.py tests/test_profiler.py tests/test_scientific_fixtures.py` | 57 | 0.28 |
| `tests/test_recommendations.py tests/test_median.py tests/test_interpolation.py tests/test_formatting.py tests/test_recommendation_config.py` | 77 | 0.38 |
| `tests/test_recommendation_session.py tests/test_session.py tests/test_analysis_session.py tests/test_recommendations.py` | 39 | 0.51 |
| `tests/test_recommendation_ui.py tests/test_analysis_ui.py tests/test_settings_ui.py tests/test_intake_ui.py tests/test_foundation.py --tb=short` | 27 | 13.24 |
| `tests/test_recommendation_fixtures.py tests/test_scientific_fixtures.py tests/test_recommendations.py --tb=short` | 26 | 0.23 |
| `tests/test_recommendation_ui.py tests/test_sentinels.py tests/test_analysis_ui.py --tb=short` | 17 | 5.70 |
| `tests/test_recommendations.py tests/test_recommendation_fixtures.py tests/test_recommendation_session.py --tb=short` | 38 | 0.17 |

Three early targeted test runs failed before publication. All corrections were in new M4 tests and preserved the original samples and M3 oracles.

- Session setup had 11 failures and 28 passes in 1.68 s. Five finite observations under automatic IQR supplied zero eligible donors. Assigned explicit [0, 6] manual bounds to that synthetic setup so its five readings could qualify. The same suite passed 39.
- UI had 1 failure and 26 passes in 11.47 s. Eligible observations were 1, 2, 4, 5, 6, 7, 8 and 9. Corrected the new expected median from 5 to (5 + 6) / 2 = 5.5 and donor count from 7 to 8. Bare-mode Streamlit emitted a missing ScriptRunContext warning in the failure capture. All 27 passed on rerun.
- Fixture verification had 1 failure and 25 passes in 0.47 s. The environmental target is halfway between 12 and 13. Corrected the new interpolation expectation from 13 to 12.5. All 26 passed on rerun.

## Preliminary generation performance

Windows 11 Pro on the existing i7-13620H workstation with the Python 3.11.17 project lock. One warm-up per method, three `perf_counter` timings and a separate `tracemalloc` run on completed analyses at `b69818e`. Times in seconds include generation, checking the output counts and constructing the immutable results. Input generation, parsing, prior analysis and rendering are excluded. Formatting enabled with no whitespace changes. The allocation peak is additional traced Python memory during generation only, excluding the input snapshot and total process working set.

| Shape and method | Issues / notes | Estimates / reviews | Three times | Median | Peak bytes |
|---|---:|---:|---|---:|---:|
| 10,000 × 20 · Disabled | 603 / 603 | 0 / 603 | 0.028797, 0.025902, 0.027213 | 0.027213 | 117,366 |
| 10,000 × 20 · Median | 603 / 603 | 402 / 201 | 0.066904, 0.068091, 0.070223 | 0.068091 | 152,784 |
| 5,000 × 20 · Disabled | 75,000 / 75,000 | 0 / 75,000 | 0.341925, 0.341448, 0.341271 | 0.341448 | 12,558,952 |
| 5,000 × 20 · Median | 75,000 / 75,000 | 50,000 / 25,000 | 0.405714, 0.393496, 0.395410 | 0.395410 | 12,565,152 |

The first workload reused the M3 synthetic bytes and automatic rules. The second cycles observed, blank, invalid and flagged rows under manual [0, 100]. High issue density grows retained note memory. This is preliminary evidence on two distributions. It does not certify maximum limits, interpolation throughput or NFR-03. M7 must include the complete workflow and security checks.

### Reproduction in PowerShell

```powershell
.\.venv\Scripts\python.exe -B -c @"
from hashlib import sha256
from statistics import median
from time import perf_counter
import gc, tracemalloc
from sdqc.loader import load_csv
from sdqc.profiler import profile_dataset, ColumnType
from sdqc.config import build_config, Rule, Mode
from sdqc.analyzer import analyze
from sdqc.recommendations import RecommendationConfig, RecommendationMethod, generate_recommendations

def run(dense):
    n = 5000 if dense else 10000
    def cell(i):
        ordinary = str((i * 37 + 17) % 101)
        if dense:
            return (ordinary, "", "bad", "9999")[i // 20 % 4]
        return {0: "", 1: "bad", 2: "9999"}.get(i % 997, ordinary)
    header = ",".join(f"m{i}" for i in range(20))
    raw = (header + "\n" + "".join(",".join(cell(i+j) for j in range(20))+"\n"
                                 for i in range(0,n*20,20))).encode("ascii")
    data = load_csv("synthetic.csv", raw)
    profiles = profile_dataset(data)
    rule = Rule(Mode.MANUAL, 0, 100) if dense else Rule()
    config = build_config(data, profiles, measurements=data.headers,
                          types=dict.fromkeys(data.headers, ColumnType.NUMERIC),
                          rules=dict.fromkeys(data.headers,rule))
    analysis = analyze(data,config,profiles=profiles)
    print(data.shape,len(raw),sha256(raw).hexdigest(),analysis.metrics.total_issues,flush=True)
    for method in (RecommendationMethod.DISABLED, RecommendationMethod.MEDIAN):
        cfg = RecommendationConfig(analysis,method,() if method == RecommendationMethod.DISABLED else data.headers)
        def generate():
            result = generate_recommendations(analysis,cfg)
            assert result.summary.total == analysis.metrics.total_issues
            assert result.summary.estimates == (0 if method == RecommendationMethod.DISABLED else (50000 if dense else 402))
            return result
        reference = generate().summary
        times = []
        for _ in range(3):
            gc.collect()
            t = perf_counter()
            notes = generate()
            times.append(round(perf_counter()-t,6))
            assert notes.summary == reference
            del notes
        gc.collect()
        tracemalloc.start()
        notes = generate()
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        del notes
        print(method,reference,times,median(times),peak,flush=True)
run(False)
run(True)
"@
```

## Verification and publication

```powershell
.\.venv\Scripts\python.exe -m pytest -q -ra
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -c "from pathlib import Path; from importlib.metadata import version; pins=Path('requirements-win-py311.lock').read_text().splitlines(); assert len(pins)==40 and all(version(p)==v for p,v in (x.split('==') for x in pins)); print('40/40 installed versions matched')"
Get-FileHash docs/SRS.md,requirements-win-py311.lock
$old=git ls-tree -r --name-only 239b43b tests data/samples
git diff --exit-code 239b43b -- $old docs/SRS.md docs/M1_VERIFICATION_REPORT.md docs/M2_VERIFICATION_REPORT.md docs/M3_VERIFICATION_REPORT.md .streamlit/config.toml requirements.txt requirements-win-py311.lock
.\.venv\Scripts\python.exe scripts/check_local.py
git status --short --branch
git log --oneline
git rev-parse HEAD
git rev-parse origin/main
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' ls-remote origin refs/heads/main
git rev-list --left-right --count HEAD...origin/main
gh api repos/Eng-Khairalah/scientific-data-quality-checker/git/ref/heads/main --jq .object.sha
```

Each change below passed its targeted checks before publication. Reviewed scope, content, privacy and the explicit staged paths. Every commit was pushed immediately to private [origin/main](https://github.com/Eng-Khairalah/scientific-data-quality-checker) and its full SHA matched the live GitHub ref before the next unit. No force push or history rewrite. The closing documentation commit cannot include its own hash. Its push verification and final synchronization are in the owner handoff.

```text
f598b3c207ee153a2312a2565a707ef3bfe7bf04 fix: support explicit negative scientific missing-value sentinels
de56205a0796b9891025a7fda5e0d25e29df11ba feat: define immutable recommendation evidence and opt-in settings
cb8465a70dc83ffd6832a0db579cfc275a3df685 feat: suggest verified whitespace trimming without rewriting numeric tokens
0b64b5520a97701a3db8a3cb8e80a8ac5be5c222 feat: compute screened column medians with guarded numeric alternatives
b24bb6b234357d02107d2a3c1a759fd3674fc3f8 feat: interpolate isolated gaps on validated numeric and temporal axes
e8bf4e12d4fc3e3d2225ac1e0f39dd6132e137e7 feat: generate ordered recommendations with explicit review and abstention
c31e307bfb9d98808ca2996af116ca688b9ba2cd feat: isolate recommendation revisions and discard stale completions
aa387998621be8bb8383e8a0a5acac6d4ce77bdf feat: expose separate filtered recommendation review in Streamlit
cb3208880251621bb45316d5a46d6c8f336a3ea6 test: verify recommendation fixtures and immutable scientific results
3111ae11afffa2cfc6875e34ef955ef4e05e113e fix: clarify recommendation counts and verify sentinel review in the UI
b69818e2dae74215e41ba293c120ba2a5a357bd0 fix: reject detached issue references and changed criterion evidence
```

## Gate and next milestone

Core T10 and T11 passed. T13 and T14 passed for analysis and recommendations. M5 guided UI and chart acceptance, M6 download and report consistency and M7 formal performance and security remain open. Stop for explicit M5 authorization. Recheck baseline, approvals, regressions and private remote before continuing. Reuse the current analysis and independent recommendation snapshots and preserve their distinct invalidation rules.
