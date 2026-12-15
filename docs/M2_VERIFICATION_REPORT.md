# M2 verification report

**15 December 2026 · Strict CSV parsing and dynamic profiling · COMPLETE**

M1 approved. The M2 gate covers ingestion, profiling, configuration and session invalidation. M3 has not started. [Traceability](TRACEABILITY.md) gives current requirement status and [D11–D13](DECISIONS.md) document algorithm choices, privacy and limitations.

## What was verified

| Area | Implementation and evidence |
|---|---|
| Isolation | Existing project Python 3.11.17 and 40 resolved package versions retained. `pip check` reported no broken requirements. No package installation or global configuration changes. |
| Input | [Models](../sdqc/models.py) and [loader](../sdqc/loader.py) check source size first, retain immutable bytes and SHA-256, and preserve ordered logical string cells. Strict UTF-8/BOM and comma, semicolon or tab parsing with header-based detection and manual recovery. Explicit quoting, blank-record, width, header and row checks. |
| Limits | Core accepted 20,000,000 bytes, 100,000 logical records and 100 columns in separate fixtures. It rejected 20,000,001 bytes, 100,001 records and 101 columns. A quoted multiline field counts once. A single large legal field was exercised without constructing a maximum-width table. |
| Profile | [Validator](../sdqc/validator.py) and [profiler](../sdqc/profiler.py) implement Q2, per-column marker replacement, explicit decimal selection and finite/non-missing counts. Exactly 4/5 qualifies. Mixed columns below threshold are reviewed. Missing-only columns yield N/A. ISO and identifier evidence can override numeric suggestions. No authoritative domain inference. |
| Settings | [Configuration](../sdqc/config.py) binds effective types, axis, measurements, required names and criteria to the input. Q3 blocks absent required names. Q6 accepts equal inclusive limits and rejects non-finite, reversed, incomplete or conflicting settings. No bounds or flags were computed from sample distributions. |
| Lifecycle | [Session](../sdqc/session.py) clears settings, profiles and output references on replacement, removal and failed intake. Failed or changed configuration invalidates prior references. Tests use opaque reference sentinels only. Automatic, manual and disabled modes are configuration choices. |
| Interface | [App](../app.py) and [review controls](../review_ui.py) retain sample downloads and add local CSV upload, ten-row textual preview, dimensions, evidence, overrides, axes, required columns, marker and rule controls. AppTest exercised valid, ambiguous, rejected, changed, header-only and text-only inputs. |
| Data handling | No application upload writes, content logging or shared private cache. Loopback binding and disabled telemetry retained. Streamlit's built-in table export controls are hidden. A 20,000,000-byte synthetic multipart test disabled file rollover by failing on any call to it. The installed parser completed the read in memory. |

## Executed results

Full suite on the final implementation before documentation changes ran **106 passed in 15.28 s**, 0 failed and 0 skipped. The 12 original M1 checks remain unchanged. The 94 additional tests are in eight new test modules. Targeted runs overlap and must not be added together.

| Run | Observed pass count | Seconds |
|---|---:|---:|
| M1 before baseline | 12 | 5.72 |
| Permanent workflow | 12 | 10.37 |
| Source model | 5 | 0.18 |
| Loader and model | 31 | 1.92 |
| Marker and number helpers | 25 | 0.23 |
| Profiler and helpers | 30 | 0.27 |
| Configuration and profiler | 25 | 0.31 |
| Lifecycle and configuration | 26 | 0.24 |
| Intake UI and foundation | 15 | 11.68 |
| Settings UI, intake UI and foundation | 18 | 11.62 |
| Transport regression, intake UI, settings UI and foundation after test correction | 19 | 15.09 |

The first transport regression run had **1 failure and 18 passes in 13.52 s**. The test attempted to use a returned Starlette `FormData` object as an asynchronous context manager. It now explicitly closes the form in `finally` and verifies a full 20,000,000-byte part. The corrected targeted and full suites passed. An AppTest bare-mode context warning appeared in the failure capture. No failed version was committed.

A separate deterministic round trip compared 1,500 logical records against Python's CSV writer, including Unicode, tabs, embedded quotes and CR/LF. All matched. This is an additional check, outside the Pytest total.

### Live verification

The previous SDQC server was running on [127.0.0.1:8501](http://127.0.0.1:8501/). In a real browser the synthetic environmental CSV was uploaded to this local endpoint. The UI displayed 394 bytes, 10 records and 4 columns. Observed suggestions were Identifier, Date/Time, Text/Category and Numeric. `AirTemp_C` showed 8 finite of 9 present, 1 missing and 88.89% conversion. Only this column was initially offered for measurement. Selecting it exposed the Automatic IQR setting. Removing the file returned to the empty uploader.

The first browser check also exposed a built-in table CSV action. Inspection of the pinned transport revealed a 1 MiB default temporary-file threshold. Both were addressed in `eec7108`. After checking the existing launcher, executable, parent and command line, only the prior SDQC listener was stopped. The server was restarted on the same port with the supplied configuration. The new listener was PID 23692 at verification. Health and root returned HTTP 200 before and after restart. The browser then showed four SRS records, Signal at 66.67% with review suggested, both synthetic download controls and no built-in CSV export.

## Publication evidence

GitHub CLI 2.106.0 authenticated as `Eng-Khairalah`. The initial restricted network probe could not resolve GitHub. The permitted host-side probe succeeded without reauthentication. The target returned 404 before creation. GitHub confirmed the new [repository](https://github.com/Eng-Khairalah/scientific-data-quality-checker) was private, owned by that account and empty before the first push. The M1 report uses `%USERPROFILE%` in place of the local user folder. Its original is kept in ignored `artifacts/local/`. The starter ZIP, caches, environment and private data remain excluded. The four synthetic CSVs are tracked.

The following is actual `git log --reverse --format="%h %s"` output before this report commit. For **each** listed commit a push succeeded and GitHub's remote `refs/heads/main` SHA matched the local full hash before the next change. No force pushes, redirects, rewritten history or global Git settings were used.

```text
add2e66 chore: establish M1 project foundation
cdbc2e1 docs: establish continuous commit and push workflow
1e0e384 feat: preserve immutable CSV sources and bound file intake
acd8108 feat: parse strict CSV records with explicit dialect and resource checks
2afb4bf feat: interpret exact missing markers and explicit decimal formats
ecc2745 feat: profile arbitrary schemas with conversion evidence and review flags
8beef7b feat: validate dataset-bound measurement settings and manual bounds
12440f8 feat: isolate sessions and invalidate stale profiles and outputs
c3378c2 feat: integrate local CSV upload and logical record previews
fd47a74 feat: review schema and researcher settings in Streamlit
eec7108 fix: keep CSV uploads in memory and disable preview exports
```

The final documentation commit cannot embed its own hash. Its push and final synchronization are verified in the owner handoff. The ongoing policy is recorded in [AGENTS.md](../AGENTS.md) and the [Master Prompt](MASTER_PROMPT.md).

## Commands executed

The relevant PowerShell invocations below are grouped by purpose. Repeated commands appear once. Run tests from the repository root. The setup and publication operations are historical evidence, not steps to repeat on an established checkout.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -c "from pathlib import Path; from importlib.metadata import version; pins=Path('requirements-win-py311.lock').read_text().splitlines(); assert len(pins)==40 and all(version(p)==v for p,v in (x.split('==') for x in pins)); print('40/40 installed versions matched')"
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q tests/test_models.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_loader.py tests/test_models.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_validator.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_profiler.py tests/test_validator.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_config.py tests/test_profiler.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_session.py tests/test_config.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_foundation.py tests/test_intake_ui.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_settings_ui.py tests/test_intake_ui.py tests/test_foundation.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_intake_ui.py tests/test_settings_ui.py tests/test_foundation.py
.\.venv\Scripts\python.exe -m pytest -q -ra
.\.venv\Scripts\python.exe -B -c @'
import csv, io, random
from sdqc.loader import load_csv
rng=random.Random(786)
for sep in (",", ";", "\t"):
    buf=io.StringIO(newline="")
    rows=[[ "".join(rng.choices('12\t;\n\r ",Δ', k=rng.randrange(14))) for _ in range(4)] for _ in range(500)]
    csv.writer(buf,delimiter=sep).writerows([list("abcd"),*rows])
    data=load_csv("synthetic.csv",buf.getvalue().encode())
    assert [list(r) for r in data.rows]==rows
print("1500 deterministic writer-reader records match")
'@
```

The verified prior server was stopped under a process identity guard. The executed launch and checks follow.

```powershell
$port = 8501
$busy = [Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners().Port
while ($busy -contains $port) { $port++ }
$server = Start-Process -FilePath (Resolve-Path -LiteralPath '.\.venv\Scripts\python.exe').Path -ArgumentList @('-m','streamlit','run','app.py','--server.port',"$port") -WorkingDirectory (Get-Location).Path -WindowStyle Hidden -PassThru
Write-Output "Launcher PID $($server.Id) on port $port"
Start-Sleep -Seconds 6
Get-NetTCPConnection -LocalPort $port -State Listen | Select-Object LocalAddress,LocalPort,OwningProcess
.\.venv\Scripts\python.exe scripts/check_local.py --port $port
```

The Git operations used explicit path lists for each change and a GitHub no-reply address for these commits. The shell variables below represent the per-change file list and message.

```powershell
git status --short --branch --untracked-files=all
git ls-files --others --ignored --exclude-standard --directory
git remote -v
git config --get user.name
git config --get user.email
gh --version
gh auth status 2>&1 | Where-Object {$_ -notmatch 'token|credential'}
gh api user --jq .login
gh repo create Eng-Khairalah/scientific-data-quality-checker --private --description 'A local scientific data quality analysis and correction recommendation platform built with Python, Pandas, Streamlit, and Plotly.'
gh repo view Eng-Khairalah/scientific-data-quality-checker --json nameWithOwner,visibility,url,isEmpty,description
git branch -m main
git remote add origin https://github.com/Eng-Khairalah/scientific-data-quality-checker.git
git -c core.autocrlf=false diff --check
git -c core.autocrlf=false add -- $files
git diff --cached --stat
git diff --cached --check
git diff --cached -U1
git write-tree
git -c user.email='209640055+Eng-Khairalah@users.noreply.github.com' commit -m $message
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push -u origin main
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push origin main
git rev-parse HEAD
gh api repos/Eng-Khairalah/scientific-data-quality-checker/git/ref/heads/main --jq .object.sha
git status --short --branch
git diff --exit-code add2e66 -- tests/test_foundation.py docs/SRS.md docs/M1_VERIFICATION_REPORT.md data/samples
```

The first push set upstream. Subsequent pushes used the second form. Existing Markdown hard breaks were retained in the baseline. Per-command LF handling avoided host line-ending conversions without changing Git settings. Staged files were compared with reviewed bytes and screened for sensitive content. SRS SHA-256 remained `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE`.

## Gate and limitations

T01, T02 and T03 passed at the intake, preview and configuration layer. T13 covers the available invalidation contract only. T14 covers input integrity and deterministic profiling and settings only. T15 covers resource boundaries only. T04–T12 and T16 are pending. No annotated export, result replay, performance, full accessibility, platform-wide privacy or production security claims follow from this evidence.

Automatic inference is advisory. Ambiguous delimiters require confirmation, numeric notation uses one selected decimal convention and unsupported calendar formats may remain text. A valid configuration is not evidence of scientific correctness. The server uses in-memory processing, so very wide files or very large values can still be costly. The parser memory threshold is version-dependent. Recheck it when updating Streamlit or Starlette.

M3 requires explicit owner authorization. Use the current dataset, profile and validated configuration, then implement the quality and statistics rules including Q4 evaluation coverage and the T04–T08 oracles. No such results have been generated in M2.
