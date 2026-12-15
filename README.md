# Scientific Data Quality Checker

**M3 · Quality and statistics engine.** Review a local CSV, approve measurement columns and run a read-only quality check. The result includes cell issues, row classifications, both statistical groups, coverage and the actual outlier criteria. Recommendations, charts, full filtering and result exports remain pending.

## Windows setup

Use 64-bit Python 3.11 (verified here with 3.11.17) with `venv` and `ensurepip`. Open PowerShell in the repository root. For an existing project `.venv`, skip creation. For a new checkout, use a local Python 3.11 executable. This example uses the location found on the development host. Substitute your interpreter path if different.

```powershell
& "$env:USERPROFILE\anaconda3\envs\ai_course\python.exe" -B -I -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c requirements-win-py311.lock
.\.venv\Scripts\python.exe -m pip check
```

Use the project interpreter explicitly. No activation, global installation, PATH or execution policy change is necessary. The base interpreter must remain available. `requirements.txt` pins the five direct dependencies. The constraints file records the resolved Windows Python 3.11 dependency set. For another compatible platform resolve its dependencies from `requirements.txt` and verify them there.

Streamlit provides the local interface. Pandas presents raw previews, NumPy remains pinned, Plotly for charts and Pytest for verification. No remote data service or account is required.

## Start the application

Run from the project root so Streamlit reads [.streamlit/config.toml](.streamlit/config.toml).

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [the local application](http://127.0.0.1:8501) in a browser. The server is headless, bound to `127.0.0.1` with usage statistics disabled. Use the URL printed in the terminal if the default port is busy, or append `--server.port 8502` for an available alternative. Stop your foreground server with Ctrl+C.

## Review a CSV

1. Choose **Synthetic samples** or **Upload CSV**. The app accepts one UTF-8 CSV with or without BOM, up to 20,000,000 bytes including the header and BOM, 100,000 logical data records and 100 columns.
2. Review file identity, dimensions, SHA-256 and up to ten original logical records. Choose comma, semicolon or tab manually if Auto cannot identify one unambiguous separator. Explicit UTF-8 options must agree with the BOM. Correct malformed records in the source system and select the file again.
3. Open **Decimals and missing values** to choose a decimal point or comma. Enter one marker per line. Column-specific lists replace the file defaults for those columns. Blanks are missing. Matching is case-sensitive after trimming. Zero is protected. Negative readings are data by default. To use an exact sentinel such as `-9999`, select the specific column under **Use different markers for these columns** and list it there. `-9999.0` remains distinct. `NA` remains literal by default. No thousands separators are inferred.
4. Inspect **Column profile**. The ratio is finite conversions divided by non-missing cells across all records. Numeric suggestions start at 80% unless time or identifier evidence intervenes. Review ambiguous and mixed columns. The sample Signal column is deliberately mixed. Choose **Override column types**, select Signal and set it to Numeric to designate it as a measurement.
5. Choose measurements and an optional numeric or date/time axis. Type any required names in **Required columns** and press Enter. Missing names block configuration. Choose automatic IQR, disabled or two finite inclusive manual bounds per measurement. Enter bounds using the file decimal convention. Try [0, 100] for the SRS sample.
6. Select **Run Analysis**. All logical records are checked, including records beyond the ten-row preview. Review the cell counts, status counts, measurement statistics, criteria and the first ten records and issues. Change settings and run again to compare results. A settings change clears the old result.
7. Replacing the file clears file-specific choices. Removing the upload or switching sources discards the current data from the app's session state. Reloading after a disconnect may require selecting the file again.

Do not use a public deployment for private research data. Run from the repository root with the supplied configuration. Uploads are interpreted locally in memory. The app has no private-data cache or automatic save. See [decisions and limitations](docs/DECISIONS.md) for the transport settings and scope of the checks.

## Interpret an analysis

- Every column is checked for missing values before conversion. Only approved measurements can produce invalid numeric or suspicious reading issues. Without measurements you can still check missingness.
- Each record retains all issues. Its primary status follows `INVALID` > `MISSING` > `NEEDS_REVIEW` > `VALID`. A valid row has no detected issue under the current rules. A flag calls for review. Neither status establishes scientific truth.
- Automatic IQR needs at least eight finite readings and positive spread. The inclusive fences use linear quartiles and a multiplier of 1.5. Manual limits replace IQR. Disabled, insufficient, zero-spread and unreliable calculations leave finite readings unevaluated.
- **All finite** includes flagged and unevaluated measurements. **Evaluated and unflagged** includes only readings screened and within bounds. An empty group has count 0 and N/A statistics. Another measurement's issue never removes an eligible cell.
- To reproduce SRS §7.2 choose the reference sample, override `Signal` to Numeric, select only `Signal` as a measurement, choose `Time` as the axis and set Manual bounds to 0 and 100. Run analysis. Expect one issue of each type, three affected records, and means 222.05 and 24.1. Switch to Automatic IQR and repeat to see why two readings cannot support the criterion.

## Synthetic samples

Expand **Original sample and field guide** to see the original CSV and download the file or its Markdown guide.

| Synthetic file | What to inspect |
|---|---|
| [SRS reference](data/samples/srs_reference_example.csv) | The four original records from SRS §7.2 with a missing marker, text and an extreme reading |
| [Physics measurements](data/samples/physics_measurements.csv) | A clean eight-point spring experiment for IQR boundary testing |
| [Environmental observations](data/samples/environmental_observations.csv) | Hourly temperature, identifiers and categories with controlled issues |
| [Data integrity cases](data/samples/data_integrity_cases.csv) | Zero padding, whitespace, quoted multiline text, Unicode and non-finite tokens |

See the [fixture guide](data/samples/README.md) for measurement roles, settings and hand-derived expectations. Only synthetic data belongs in the sample directory. Keep private inputs and generated reports out of Git.

## Verify the application

From the project root, run the automated checks. They include Streamlit AppTest and do not need an existing server.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -ra
```

With the application running, use another terminal in the same folder for the two live HTTP checks. Pass `--port 8502` if using that port.

```powershell
.\.venv\Scripts\python.exe scripts/check_local.py
```

The M3 suite covers the engine, four scientific samples, session invalidation and local review alongside the unchanged earlier checks. See [M3 verification](docs/M3_VERIFICATION_REPORT.md), [M2 verification](docs/M2_VERIFICATION_REPORT.md), [coverage](docs/TRACEABILITY.md), [current status](docs/IMPLEMENTATION_STATUS.md), the [M1 report](docs/M1_VERIFICATION_REPORT.md) and the [SRS](docs/SRS.md). The full acceptance and performance gates remain open.
