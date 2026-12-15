# M1 verification report

**Scientific Data Quality Checker · 15 December 2026 · Foundation gate COMPLETE**

M0 was approved by the owner. M1 scope covers setup, a sample browser, synthetic inputs and foundation verification. **M2 is pending owner approval.** All SRS scenarios T01–T16 remain unexecuted. See [current coverage](TRACEABILITY.md) and [implementation status](IMPLEMENTATION_STATUS.md).

## Decisions and boundaries

The owner approved [Q1–Q6](DECISIONS.md) with the following effects for future work.

1. Reject CSV files exceeding 20,000,000 bytes before analysis. Retain 100,000 records and 100 columns.
2. Trim for exact case-sensitive marker comparison, retain raw strings, treat blanks as missing, keep `NA` literal unless configured and protect zero.
3. Block on absent researcher-required names only and provide recovery guidance.
4. Keep finite readings in general statistics. Distinguish unevaluated, suspicious and evaluated unflagged readings. Disclose coverage and limitations. Only evaluated unflagged readings can enter the second group or supply estimates.
5. Require explicit estimation opt-in. Median requires at least five eligible observations. Interpolate only isolated missing points between eligible neighbors on an approved strictly increasing numeric or time axis. Label estimates, never extrapolate or substitute for a flagged outlier.
6. Use two finite ordered inclusive manual endpoints instead of IQR for that column. Never assume physical bounds from column names.

The core contains responsibility declarations only. Future calculations must use separate numeric representations, immutable original data and a canonical result shared by views and exports. No sample expectations are presented as analysis results.

## Environment and installation

| Item | Observation |
|---|---|
| Workspace | `E:\Scientific-Data-Quality-Checker` on Windows x64 |
| Interpreter selection | `py -0p` reported no registered Python installations. The PATH interpreter is Anaconda 3.13.5. The explicitly selected interpreter below succeeded. |
| Base | `%USERPROFILE%\anaconda3\envs\ai_course\python.exe`, Python 3.11.17, 64-bit |
| Environment | `E:\Scientific-Data-Quality-Checker\.venv`, system site packages excluded, user site disabled, prefix distinct from base |
| Project Python | `E:\Scientific-Data-Quality-Checker\.venv\Scripts\python.exe` |
| Package tooling | pip 24.0 from `.venv\Lib\site-packages` and setuptools 79.0.1 |
| Direct pins | NumPy 2.4.6, Pandas 3.1.2, Plotly 7.2.0, Pytest 9.2.0, Streamlit 1.68.0 |
| Resolution | All five modules imported from the project environment. `pip check` printed `No broken requirements found.` All 40 package versions matched the recorded constraints. |

[Direct dependencies](../requirements.txt) and [Windows Python 3.11 constraints](../requirements-win-py311.lock) record the five direct and 35 transitive packages. The two package tooling versions are recorded separately above. The constraints capture the versions observed here. No fresh second machine or cross-platform install was attempted. The existing Conda environment supplied the base executable. All package installation targeted the project virtual environment. No global Python, PATH, execution policy or Git settings were changed.

## Verification evidence

| Check | Result | Scope |
|---|---|---|
| [Pytest suite](../tests/test_foundation.py) | **12 passed in 9.35 s**, 0 failed, 0 skipped. No warnings in this test output. | Fresh core imports without Streamlit, five imports and pins, project layout, four parameterized CSV structure checks, three source-content checks, effective configuration and AppTest. |
| Streamlit script | AppTest ran the entry point and selected all four files. | Verified title, foundation notice, absent uploader, original preview text and download controls. |
| Live server | Default port 8501 available. Launcher PID 13836, listener PID 10892. Only `127.0.0.1:8501` appeared for this port. | The hidden local server was left running for review. PIDs are observations for this run only. No unrelated process was stopped. |
| [HTTP probe](../scripts/check_local.py) | GET `/_stcore/health` returned HTTP 200 with `ok`. GET `/` returned HTTP 200 containing HTML. | Actual loopback requests independent of AppTest. |
| Browser check | Opened [the local app](http://127.0.0.1:8501/), viewed the SRS sample, selected Data integrity cases and expanded the guide section. | The preview changed to the selected original text, including the quoted multiline field. The notice disclosed the missing analytical features. |
| Download check | Downloaded `data_integrity_cases.csv` to the user's Downloads folder. The source and downloaded copy shared SHA-256 `2ED01786C5214EB19FEE795A94F825CC5AD56AC82E76AB2CF6DBE547DCE68DC8`. | One synthetic source download verified byte-for-byte. This does not cover annotated CSV export. |
| Privacy configuration | Effective server address and browser server address were `127.0.0.1`. Headless mode was true, `browser.gatherUsageStats` false, error details `none`. | No remote runtime assets or external services added by the application. No complete network, security, accessibility or performance audit was conducted. |

A restricted-shell listener query initially returned access denied. A permitted host-side inspection established availability and later verified the actual socket. The launcher discovery limitation and that inspection restriction did not prevent any M1 gate check.

### Fixture checks

| Synthetic input | Columns | Logical records | Verified content |
|---|---:|---:|---|
| `srs_reference_example.csv` | 3 | 4 | Exact original source rows, em dash, `Error` and 420 |
| `physics_measurements.csv` | 3 | 8 | Numerical spring series, zero starting values and final observation |
| `environmental_observations.csv` | 4 | 10 | Identifier, UTC time, text category, blank, text error and temperature sequence |
| `data_integrity_cases.csv` | 5 | 6 | `0001`, `NA`, zero, negative, spaces, Unicode, escaped quotes, multiline field, `Inf` and `-Inf` |

The [fixture guide](../data/samples/README.md) contains the future expected statistics, classifications, units, settings and issue counts. For example, the Signal means 222.05 and 24.1 are hand-derived expectations. M1 verified file structure and text only.

An initial document audit counted two M1 summary labels as duplicate matrix rows (NFR-08 and NFR-09). Descriptive scope labels now distinguish the summary from the formal rows. This was a documentation issue independent of the 12 passing tests. All three historical M0 records matched their original SHA-256 digests after excluding the new sections.

## File and Git record

- Created local `.git/` and `.venv/` and extended `.gitignore`. Preserved the original archive, instructions and authoritative SRS. SHA-256 for `docs/SRS.md` remained `D2FDFE94A694C31C53EC0F3388554447A84B64B52CB02098FCD89FC354A65CDE`.
- Added `app.py`, `.streamlit/config.toml`, `README.md`, `requirements.txt` and `requirements-win-py311.lock`.
- Added `sdqc/__init__.py` and module declarations for `models`, `loader`, `profiler`, `config`, `validator`, `outliers`, `analyzer`, `statistics`, `recommendations`, `visualization` and `reporting`.
- Added the four CSVs and guide under `data/samples/`, `tests/test_foundation.py` and `scripts/check_local.py`.
- Added this report and inserted dated current sections in `DECISIONS.md`, `IMPLEMENTATION_STATUS.md` and `TRACEABILITY.md` while retaining their M0 records.
- Git 2.56.1 initialized the local `master` branch with no commits. No remote, staged content, commits or pushes. Project files remain untracked. Ignore checks covered the starter ZIP, environment, bytecode, caches, local secrets, builds, private inputs and output locations. All four synthetic inputs remain visible to Git.

## Command record

PowerShell commands used for discovery, setup and verification are grouped by purpose below. Run from the workspace root. This is a record, not a reinstall script. The first status check preceded initialization. The two files containing pins were saved after the successful imports and before the local constraint check. Use the [README](../README.md) for routine operation.

```powershell
Get-Location
Get-ChildItem -LiteralPath . -Force -Recurse | Select-Object FullName,Length
git --no-optional-locks status --short --branch
Get-Content -Encoding UTF8 -Raw -LiteralPath AGENTS.md,START_HERE.md,docs/SRS.md
Get-Content -Encoding UTF8 -Raw -LiteralPath docs/MASTER_PROMPT.md,docs/DECISIONS.md
Get-Content -Encoding UTF8 -Raw -LiteralPath docs/TRACEABILITY.md,docs/IMPLEMENTATION_STATUS.md,.gitignore
Get-FileHash -Path docs/*.md | Select-Object Hash,Path | Format-List
Get-Command python,py,pip,git -All | Select-Object Name,Source
py -0p
python -B -V
& "$env:USERPROFILE\anaconda3\envs\ai_course\python.exe" -B -I -c "import sys,venv,ensurepip;print(sys.version,sys.executable,ensurepip.version())"
git --version
git init
& "$env:USERPROFILE\anaconda3\envs\ai_course\python.exe" -B -I -m venv .venv
.\.venv\Scripts\python.exe -B -c "import sys, site, ssl, pip; from pathlib import Path; print(sys.executable, sys.prefix, sys.base_prefix, site.ENABLE_USER_SITE, ssl.OPENSSL_VERSION, pip.__file__, sep=' | '); assert Path(sys.prefix)==Path('.venv').resolve() and sys.prefix!=sys.base_prefix and not site.ENABLE_USER_SITE and Path(pip.__file__).is_relative_to(sys.prefix)"
.\.venv\Scripts\python.exe -m pip --version
.\.venv\Scripts\python.exe -m pip --disable-pip-version-check install --only-binary=:all: pandas numpy streamlit plotly pytest
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -B -c "import pandas,numpy,streamlit,plotly,pytest,sdqc,sys; from pathlib import Path; packages=(pandas,numpy,streamlit,plotly,pytest); assert all(Path(m.__file__).is_relative_to(sys.prefix) for m in packages); print(sys.version); print(sdqc.__file__); print('\n'.join(m.__name__+'=='+m.__version__ for m in packages))"
.\.venv\Scripts\python.exe -B -c "from streamlit import config; print({k:config.get_option(k) for k in ('server.address','server.headless','browser.serverAddress','browser.gatherUsageStats','client.showErrorDetails','client.toolbarMode')})"
.\.venv\Scripts\python.exe -m pip freeze --all
.\.venv\Scripts\python.exe -m pip --disable-pip-version-check install --no-index -r requirements.txt -c requirements-win-py311.lock
.\.venv\Scripts\python.exe -B -c "from pathlib import Path; from importlib.metadata import version; pins=Path('requirements-win-py311.lock').read_text().splitlines(); assert len(pins)==40 and all(version(p)==v for p,v in (x.split('==') for x in pins)); print('40/40 installed versions matched')"
.\.venv\Scripts\python.exe -m pytest -q
```

### Launch and inspection

The following launch was performed once. The HTTP probe followed startup. Port 8501 was free. The download comparison followed browser interaction.

```powershell
$port = 8501
$busy = [Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners().Port
while ($busy -contains $port) { $port++ }
$server = Start-Process -FilePath (Resolve-Path -LiteralPath '.\.venv\Scripts\python.exe').Path -ArgumentList @('-m','streamlit','run','app.py','--server.port',"$port") -WorkingDirectory (Get-Location).Path -WindowStyle Hidden -PassThru
Write-Output "Launcher PID $($server.Id) on port $port"
Get-NetTCPConnection -State Listen -LocalPort 8501 | Select-Object LocalAddress,LocalPort,OwningProcess | Format-Table
.\.venv\Scripts\python.exe scripts/check_local.py
Get-FileHash -LiteralPath "$env:USERPROFILE\Downloads\data_integrity_cases.csv",'data/samples/data_integrity_cases.csv' -Algorithm SHA256 | Format-List
Get-FileHash -LiteralPath docs/SRS.md | Format-List
git status --short --branch --untracked-files=all
git remote -v
git diff --stat
git diff --cached --stat
git check-ignore -v .venv/Scripts/python.exe .pytest_cache/v/cache/nodeids sdqc/__pycache__/x.pyc .streamlit/secrets.toml .env uploads/private.csv reports/private.html exports/file.csv private_data/test.csv dist/file.tmp SDQC_Starter.zip
git ls-files --others --exclude-standard data/samples
```

## Acceptance and next action

All M1 gate items are satisfied. Environment isolation, package consistency, application startup, loopback access, disabled usage statistics, documented synthetic inputs, foundation tests, local Git initialization and engineering records are in place. The authoritative SRS is preserved and the UI explains its current scope.

No full FR, BR or NFR has been accepted. No upload engine, schema profiler, validation, outlier or recommendation engine, chart dashboard or result exports are implemented. Benchmark and full end-to-end evidence are deferred. After explicit authorization, M2 can use this environment and fixture baseline for strict CSV intake, dynamic profiles, settings and session invalidation. Review the current documents, files and Git state and rerun foundation checks before editing.
