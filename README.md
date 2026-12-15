# Scientific Data Quality Checker

A local scientific CSV review tool under development. **M1 · Project foundation** lets you inspect four bundled synthetic files, download their original CSVs and read the accompanying guide. All displayed values come from those files.

The current application has no upload flow, schema inference, quality checks, statistics, charts, correction recommendations or result exports. The examples in the guide are expectations for future milestones. The `sdqc` package currently documents the intended boundaries of the independent analysis modules.

## Windows setup

Use 64-bit Python 3.11 (verified here with 3.11.17) with `venv` and `ensurepip`. Open PowerShell in the repository root. For an existing project `.venv`, skip creation. For a new checkout, use a local Python 3.11 executable. This example uses the location found on the development host. Substitute your interpreter path if different.

```powershell
& "$env:USERPROFILE\anaconda3\envs\ai_course\python.exe" -B -I -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c requirements-win-py311.lock
.\.venv\Scripts\python.exe -m pip check
```

Use the project interpreter explicitly. No activation, global installation, PATH or execution policy change is necessary. The base interpreter must remain available. `requirements.txt` pins the five direct dependencies. The constraints file records the resolved Windows Python 3.11 dependency set. For another compatible platform resolve its dependencies from `requirements.txt` and verify them there.

Streamlit provides the local interface. Pandas and NumPy are installed for later analysis, Plotly for charts and Pytest for verification. No remote data service or account is required.

## Start the sample browser

Run from the project root so Streamlit reads [.streamlit/config.toml](.streamlit/config.toml).

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [the local application](http://127.0.0.1:8501) in a browser. The server is headless, bound to `127.0.0.1` with usage statistics disabled. Use the URL printed in the terminal if the default port is busy, or append `--server.port 8502` for an available alternative. Stop your foreground server with Ctrl+C.

Choose a dataset, inspect the original CSV text and use **Download sample CSV**. Expand **Sample settings and expected outcomes** for the guide.

| Synthetic file | What to inspect |
|---|---|
| [SRS reference](data/samples/srs_reference_example.csv) | The four original records from SRS §7.2 with a missing marker, text and an extreme reading |
| [Physics measurements](data/samples/physics_measurements.csv) | A clean eight-point spring experiment for IQR boundary testing |
| [Environmental observations](data/samples/environmental_observations.csv) | Hourly temperature, identifiers and categories with controlled issues |
| [Data integrity cases](data/samples/data_integrity_cases.csv) | Zero padding, whitespace, quoted multiline text, Unicode and non-finite tokens |

See the [fixture guide](data/samples/README.md) for measurement roles, settings and hand-derived expectations. Only synthetic data belongs in the sample directory. Keep private inputs and generated reports out of Git.

## Verify the foundation

From the project root, run the automated checks. They include Streamlit AppTest and do not need an existing server.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

With the application running, use another terminal in the same folder for the two live HTTP checks. Pass `--port 8502` if using that port.

```powershell
.\.venv\Scripts\python.exe scripts/check_local.py
```

These checks cover the foundation only. The SRS scenarios T01–T16 remain pending. Consult the [M1 verification report](docs/M1_VERIFICATION_REPORT.md), [status](docs/IMPLEMENTATION_STATUS.md), [decisions](docs/DECISIONS.md), [traceability](docs/TRACEABILITY.md) and [SRS](docs/SRS.md) for details.
