# M3 verification report

**15 December 2026 · Quality and Statistics Engine · COMPLETE**

The owner approved M2 and authorized M3 only. Recovery found 12 commits, a clean index and working tree, no untracked implementation or M3 records and no unpublished commit. The local tip, tracking ref and live private GitHub branch were `85f23f88a49265bbf268f107693b2508bc8b827c`. The analyzer, outlier and statistics modules contained declarations only. The M2 environment passed all 106 checks in 7.86 s. Development continued on `main` in the existing virtual environment.

## Implementation and scope

[Decisions D14–D16](DECISIONS.md) describe the algorithms and [traceability](TRACEABILITY.md) maps the checks. No dependency, global configuration, SRS, fixture or historical test changes. No replacement generation, automatic correction, charts, final filtering or export functionality.

| Paths | Work |
|---|---|
| `sdqc/models.py`, `sdqc/config.py` | Frozen result models, settings validation and source identity checks. `AnalysisResult` holds references to immutable inputs, column summaries, full row classifications, coverage, metrics and limitations. |
| `sdqc/validator.py`, `sdqc/profiler.py` | Shared numeric rules, exact per-column missingness and consistent range checks. Numeric errors apply only to approved measurements. |
| `sdqc/outliers.py`, `sdqc/statistics.py`, `sdqc/analyzer.py` | Independent inclusive criteria, two summary groups, full logical record analysis and reconciled issue counts. |
| `sdqc/session.py`, `app.py`, `review_ui.py`, new `analysis_ui.py` | Explicit Run Analysis action, guarded results and limited previews. |
| `tests/` | Ten new test modules listed by the targeted commands below. Nine earlier test modules unchanged. |
| `README.md`, `docs/DECISIONS.md`, `docs/TRACEABILITY.md`, `docs/IMPLEMENTATION_STATUS.md`, new `docs/M3_VERIFICATION_REPORT.md` | Operating instructions, current decisions, acceptance and evidence. Earlier engineering records retained. |

### Scientific contract

1. Check trimmed exact case-sensitive missing markers on every column. Whitespace and blanks always count. Use the configured marker list for that column, preserving the source. Literal NA remains data unless selected. Reject zero and conflicting finite negative markers. Check approved measurements for invalid text, non-finite tokens, unsupported notation, overflow and underflow to zero only after missingness.
2. Use one finite sample per measurement. For n ≥ 8 interpolate at ranks (n−1) × 0.25 and (n−1) × 0.75. For positive IQR = Q3 − Q1 use inclusive bounds Q1 − 1.5 × IQR through Q3 + 1.5 × IQR. No refitting. Manual limits replace IQR and can be equal. Never derive physical limits from names.
3. Distinguish evaluated unflagged, flagged, insufficient, zero IQR, disabled and unreliable. Missing and invalid cells have no numeric state. Retain all finite readings for group A and only evaluated unflagged readings for group B. No observations means count 0 and N/A. Q4 also excludes unscreened readings from future source eligibility.
4. Keep every issue in original order. Use INVALID > MISSING > NEEDS_REVIEW > VALID. A valid record may contain unscreened readings. Only a check under the stated criteria is claimed. The engine reconciles every issue category with column sums and counts each affected row once.
5. Binary64 conversion can round long inputs. Use exact ratios of converted floats for quartile interpolation and mean accumulation. A positive spread that collapses numerically, unrepresentable fences or a lost nonzero mean generate explicit limitations. Numeric comparisons in fixture tests use 1e−9 relative and absolute tolerance where appropriate. Decision boundaries never use that tolerance.

## Scientific evidence

The five fixture tests independently parsed the original CSVs with `csv.reader`, compared exact ordered strings, payloads and SHA-256, repeated each analysis and compared immutable results. The [M1 guide](../data/samples/README.md) supplied hand-derived expectations. No discrepancy or fixture adjustment was needed. V, M, I and R denote VALID, MISSING, INVALID and NEEDS_REVIEW. Cell triples are missing, invalid and suspicious.

| Input and settings | Ordered primary statuses | Valid / affected | Cell counts | Evaluated / finite |
|---|---|---|---|---|
| SRS §7.2 · Time axis, Signal numeric override [0, 100] | VMIR | 1 / 3 | 1 / 1 / 1 | 2 / 2 |
| SRS · same, automatic | VMIV | 2 / 2 | 1 / 1 / 0 | 0 / 2 |
| Physics · Elapsed_s axis, two automatic measurements | VVVVVVVV | 8 / 0 | 0 / 0 / 0 | 16 / 16 |
| Environment · ObservedAt time axis, automatic AirTemp_C | VVVMVIVVVR | 7 / 3 | 1 / 1 / 1 | 8 / 8 |
| Integrity · Offset_mV [−2, 3.5], Current_mA [1, 5] | VVVIIM | 3 / 3 | 2 / 2 / 1 | 8 / 8 |

Each tuple gives count, mean, minimum and maximum.

| Measurement | A · All finite | B · Evaluated and unflagged | Automatic Q1, Q3, IQR and limits |
|---|---|---|---|
| Signal · manual | (2, 222.05, 24.1, 420) | (1, 24.1, 24.1, 24.1) | Manual |
| Signal · automatic | (2, 222.05, 24.1, 420) | (0, N/A, N/A, N/A) | Insufficient sample |
| Extension_mm | (8, 7, 0, 14) | (8, 7, 0, 14) | 3.5, 10.5, 7, [−7, 21] |
| Force_N | (8, 1.75, 0, 3.5) | (8, 1.75, 0, 3.5) | 0.875, 2.625, 1.75, [−1.75, 5.25] |
| AirTemp_C | (8, 15.375, 10, 32) | (7, 13, 10, 16) | 11.75, 15.25, 3.5, [6.5, 20.5] |
| Offset_mV | (3, 0.5, −2, 3.5) | (3, 0.5, −2, 3.5) | Manual |
| Current_mA | (5, 3.8, 1, 9) | (4, 2.5, 1, 4) | Manual |

Signal rows 2–4 retained the em dash, Error and 420. The last integrity row kept a missing offset and suspicious current despite one primary MISSING label. Current 4 in row 4 still contributed despite an invalid offset. Another test reconciled 11 issues across six affected records. A separate test detected the invalid last record of 100,000.

## Verification commands and observed results

PowerShell at the project root, using Python 3.11.17 in the existing `.venv`. All 40 installed versions matched the Windows lock, SHA-256 `2649CA76FF63C5728497F530EE2AC42A5656A04DA88005DD02880078FDF280A4`. `pip check` reported no broken requirements. SRS SHA-256 remained `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE`.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -ra
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -c "from pathlib import Path; from importlib.metadata import version; pins=Path('requirements-win-py311.lock').read_text().splitlines(); assert len(pins)==40 and all(version(p)==v for p,v in (x.split('==') for x in pins)); print('40/40 installed versions matched')"
Get-FileHash docs/SRS.md,requirements-win-py311.lock
.\.venv\Scripts\python.exe scripts/check_local.py
```

**Full suite after optimization · 225 passed in 36.81 s** including 106 unchanged earlier tests and 119 new tests. Zero failures, skips or reported warnings. Before the performance change 222 passed in 43.95 s. The durations are independent observations. The following targeted runs overlap. Each row used `.\.venv\Scripts\python.exe -m pytest -q` followed by the indicated paths.

| Paths | Passed | Seconds |
|---|---:|---:|
| `tests/test_analysis_models.py tests/test_models.py tests/test_config.py` | 33 | 0.69 |
| `tests/test_cells.py tests/test_validator.py tests/test_profiler.py` | 59 | 0.32 |
| `tests/test_outliers.py tests/test_config.py tests/test_analysis_models.py` | 52 | 1.02 |
| `tests/test_statistics.py tests/test_outliers.py` | 37 | 0.59 |
| `tests/test_analysis_config.py tests/test_config.py tests/test_outliers.py` | 60 | 0.99 |
| `tests/test_analyzer.py tests/test_cells.py tests/test_analysis_config.py tests/test_outliers.py tests/test_statistics.py` | 90 | 6.23 |
| `tests/test_scientific_fixtures.py tests/test_analyzer.py` | 13 | 6.44 |
| `tests/test_analysis_session.py tests/test_session.py tests/test_scientific_fixtures.py` | 21 | 0.74 |
| `tests/test_analysis_ui.py tests/test_settings_ui.py tests/test_intake_ui.py tests/test_foundation.py` | 22 | 17.33 |
| `tests/test_numeric_consistency.py tests/test_validator.py tests/test_profiler.py tests/test_cells.py tests/test_outliers.py tests/test_statistics.py tests/test_scientific_fixtures.py` | 104 | 1.49 |

The first UI run had 1 failure and 21 passes in 27.33 s. The Streamlit button key changed after success, losing the next click. The simulated failed rerun still displayed prior metrics. The key now binds to file generation and config digest. The unchanged test passed after the fix. A bare-mode ScriptRunContext warning appeared in the failure capture. No failing revision was published.

### Live checks and privacy

The older M2 process returned HTTP 200 but the browser showed a redacted Streamlit error even after reload. No cause was inferred from the redacted text. After matching launcher, executable, parent, command line, loopback listener and port, only the old project listener was stopped. A hidden restart used `.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501`. An initial listener query after seven seconds was too early. A subsequent check found launcher 28620 and listener 10100 solely on `127.0.0.1:8501`. Health and root both returned 200.

The live browser showed M3. Selecting Environmental observations, AirTemp_C and Automatic IQR produced the metrics, both means and fences above, with record 10 flagged. Removing the measurement removed results and displayed reanalysis guidance. AppTest checked the SRS and physics flows, uploads, text-only and header-only files, invalid drafts, consecutive runs and error recovery. Tests also rejected superseded completions and results from another session with identical bytes. No stale result downloads are implemented.

M2 transport safeguards and configuration are unchanged. No runtime API, shared dataset cache, private content logging or automatic upload/result file writes were added. This evidence covers the tested configuration and paths. It does not include a complete OS, traffic or security audit.

## Preliminary timing · NFR-03 pending M7

Windows 11 Pro build 10.0.26300, Intel Core i7-13620H, 16 logical processors, 16,473,604 KiB visible RAM. Existing Python 3.11.17 lock. Synthetic 10,000 × 20 ASCII CSV, 582,503 bytes, SHA-256 `868e5780342e5f4955f455f063f01af8686070ab89a29fb36d078688d15e162c`. All measurements automatic. One warm-up then five fresh runs per version using `time.perf_counter`. Core includes boundary checks, criteria, classification and statistics. Total starts with bytes in memory and adds CSV load, full profiling and configuration. Excludes generation, upload, UI, export and future recommendations.

| Seconds | 1 | 2 | 3 | 4 | 5 | Median | Max |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original core | 4.337862 | 4.546973 | 3.030201 | 3.275795 | 4.484272 | 4.337862 | 4.546973 |
| Original total | 10.470616 | 10.489455 | 7.743554 | 8.379892 | 10.296106 | 10.296106 | 10.489455 |
| Optimized core | 1.867990 | 1.912404 | 1.881656 | 1.603620 | 1.700620 | 1.867990 | 1.912404 |
| Optimized total | 2.891089 | 2.745019 | 2.765193 | 2.443823 | 2.475523 | 2.745019 | 2.891089 |

The first totals exceeded five seconds. A separate timed probe found 4.641 s profiling and 4.386 s analyzing. A 1,000-row cProfile probe identified repeated token conversion and regular expression calls. The optimized path skips redundant work for guaranteed finite integers. Each version checked repeat metrics, issues and statistics against its warm-up. Both produced 199,598 evaluated, 201 missing, 201 invalid and 201 flagged cells, 9,779 valid and 221 affected records.

This integer-heavy workload does not represent every scientific format, dense issues or maximum sizes. System load varied. There is no formal NFR-03 acceptance or maximum-size runtime guarantee. Up to ten million cells and one issue per affected cell can consume significant memory. Peak memory was not measured.

### Reproduce the preliminary probe

```powershell
.\.venv\Scripts\python.exe -B -c @"
import gc, platform, statistics, time
from hashlib import sha256
from sdqc.loader import load_csv
from sdqc.profiler import profile_dataset
from sdqc.config import build_config
from sdqc.analyzer import analyze

def cell(i):
    r = i % 997
    return {0: "", 1: "bad", 2: "9999"}.get(r, str((i * 37 + 17) % 101))

header = ",".join(f"m{i}" for i in range(20))
raw = (header + "\n" + "".join(",".join(cell(i+j) for j in range(20))+"\n"
                             for i in range(0, 200000, 20))).encode("ascii")
print(platform.platform(),platform.python_version(),len(raw),sha256(raw).hexdigest())
def run():
    start = time.perf_counter()
    data = load_csv("synthetic.csv", raw)
    profiles = profile_dataset(data)
    config = build_config(data, profiles, measurements=data.headers)
    ready = time.perf_counter()
    result = analyze(data, config, profiles=profiles)
    end = time.perf_counter()
    m = result.metrics
    assert (m.total_rows, m.total_columns) == (10000,20)
    assert (m.missing_cells,m.invalid_cells,m.suspicious_cells) == (201,201,201)
    assert m.coverage.finite == m.coverage.evaluated == 199598
    signature = (m, tuple(c.statistics for c in result.columns), tuple(result.issues()))
    return end-ready, end-start, signature

_,_,reference = run()
print(reference[0])
runs=[]
for i in range(5):
    gc.collect()
    core, total, observed = run()
    assert observed == reference
    runs.append((core,total))
    print(i+1,round(core,6),round(total,6),flush=True)
for phase in zip(*runs):
    print("median/max",round(statistics.median(phase),6),round(max(phase),6))
"@
```

## Incremental publication

The authorized target was private [Eng-Khairalah/scientific-data-quality-checker](https://github.com/Eng-Khairalah/scientific-data-quality-checker), `origin/main`. Each commit below was reviewed, tested, screened, staged by explicit paths, reviewed again and pushed immediately. The live GitHub branch SHA matched the full local SHA on every listed push before the next work unit. No force push or history rewrite. The closing documentation commit and its own remote identity are recorded in the owner handoff.

```text
e8f5c391e6a753c7da412a2f70d0409e21cd0277 feat: define immutable quality results and evaluation coverage
7d4866472f60e171011cc5113c83fde6dbc6ec59 feat: check missing cells and validate approved numeric readings
c547bd796d12abbc01538db19aebd66acec6fe5b feat: apply inclusive IQR and manual criteria with explicit evaluation states
bb429715121f681bdc118a73b5c72532d280041f feat: summarize finite and evaluated readings with exact accumulation
08f425970eddcf7a9b0cce025601f6b59a59a6af feat: verify dataset identity and reject inconsistent analysis settings
f73096cf23ebbe1ad4d01455be1bbea574c1bc41 feat: analyze all records and reconcile row and cell quality metrics
f19600aeeeff965b305dfbb3a3daafed6850849d test: verify scientific fixtures and deterministic source preservation
ed33a80a1768e371dc0275fd75fdf293e4398ded feat: bind completed analyses to active session revisions
6c3821fe2396d8e1753bbe4925b5a8090dfeb024 feat: run analysis and preview current scientific results in Streamlit
c2990b3c8e19599f82c1ceaf9a44ac31796299d6 perf: avoid redundant numeric and temporal checks for finite integers
```

```powershell
git status --short --branch --untracked-files=all
git diff --check
git diff --cached --check
git log --oneline
git rev-parse HEAD
git rev-parse origin/main
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' ls-remote origin refs/heads/main
git rev-list --left-right --count HEAD...origin/main
gh api repos/Eng-Khairalah/scientific-data-quality-checker/git/ref/heads/main --jq .object.sha
```

## Acceptance and next gate

T04, T05, T06 and T08 passed. T07 core passed with the full issue filters pending M5. T13 and T14 passed for completed analysis only. Recommendations, stale export guards and output round trips require later evidence. Formal T15 and T16 remain pending. No SRS changes. Stop here for owner review. Before M4 obtain explicit authorization, confirm the current synchronized baseline and re-run regressions. Preserve independent Q4/Q5 eligibility checks, opt-in behavior and the immutable M3 result.
