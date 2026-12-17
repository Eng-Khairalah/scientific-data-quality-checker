# Scientific Data Quality Checker

**M6 · Reporting & Export.** Review a local CSV, approve the scientific rules, inspect the resulting observations and review suggestions separately. See the [interface guide and verification](docs/UI_REFINEMENT_REPORT.md) for comparisons, browser evidence and limitations. Download a complete annotated CSV and a printable HTML report in **Reports & Export**. See [M6 verification](docs/M6_VERIFICATION_REPORT.md).

**Upgrading an existing session** — Save any work you need, stop the old local Streamlit process and start it again from the updated checkout. An older process may still serve the wrong same-named large download across sessions. M7 adds a random suffix to each prepared browser filename to isolate delivery. It does not change scientific data. Keep generated links private and use a trusted local machine.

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

Use the Data, Analysis and Output groups in the sidebar or the compact tabs when the sidebar is collapsed. Choose Light, Dark or System from the Streamlit main menu. The sidebar shows the current dataset and analysis state. Results appear only after a successful run.

1. In **Upload & Preview**, choose **Synthetic samples** or **Upload CSV**. The app accepts one UTF-8 CSV with or without BOM, up to 20,000,000 bytes including the header and BOM, 100,000 logical data records and 100 columns.
2. Review file identity, dimensions, SHA-256 and up to ten original logical records per page. Expand **Read raw values and whitespace** for quoted strings and escaped line breaks. Choose comma, semicolon or tab manually if Auto cannot identify one unambiguous separator. Explicit UTF-8 options must agree with the BOM. Correct malformed records in the source system and select the file again.
3. In **Column Profile & Settings**, open **Decimals and missing values** to choose a decimal point or comma. Enter one marker per line. Column-specific lists replace the file defaults for those columns. Blanks are missing. Matching is case-sensitive after trimming. Zero is protected. Negative readings are data by default. To use an exact sentinel such as `-9999`, select the specific column under **Use different markers for these columns** and list it there. `-9999.0` remains distinct. `NA` remains literal by default. No thousands separators are inferred.
4. Compare suggested and approved types in the column profile. The ratio is finite conversions divided by non-missing cells across all records. Numeric suggestions start at 80% unless time or identifier evidence intervenes. Review ambiguous and mixed columns. The sample Signal column is deliberately mixed. Choose **Override column types**, select Signal and set it to Numeric to designate it as a measurement.
5. Choose measurements and an optional numeric or date/time axis. Type any required names in **Required columns** and press Enter. Missing names block configuration. Choose automatic IQR, disabled or two finite inclusive manual bounds per measurement. Enter bounds using the file decimal convention. Try [0, 100] for the SRS sample.
6. Select **Run Analysis**. This checks the entire file and opens **Overview**. Changing a scientific rule clears the previous results. Review the new settings and run again.
7. Replacing the file clears file-specific choices. Removing the upload or switching sources discards the current data from the app's session state. Reloading after a disconnect may require selecting the file again.

Do not use a public deployment for private research data. Run from the repository root with the supplied configuration. Uploads are interpreted locally in memory. The app has no private-data cache or automatic save. See [decisions and limitations](docs/DECISIONS.md) for the transport settings and scope of the checks.

## Explore the results

- **Overview** separates records, affected records and cell issues. Review primary row statuses, patterned issue bars for up to eight columns at a time, source column names, criteria and evaluation coverage. Abbreviated labels include the column position. Expand **Cell counts by column** to see complete names. The valid and affected shares use all records. Coverage uses finite readings.
- **Quality Issues** combines column, primary row status, issue category, logical record and text filters with AND. Search matches a literal substring of the raw value, column, rule or reason, ignoring case. Reset to see all issues. The separate row table uses only status and record filters, so every reason remains available in **Record details**. Both tables page by ten. Expand **Read full issues on this page** for unabridged reasons and quoted originals.
- **Statistical Analysis** compares both groups per measurement. An empty selection shows all approved measurements. Use the accompanying criteria and coverage to interpret each comparison.
- **Visualizations** starts with logical record numbers. Select **Approved axis** for an increasing numeric or time axis. Time labels default to the source date or time, including any supplied offset. Select **Elapsed** for days or seconds from the start of the window. Hover for the exact source timestamp. Unsuitable axes fall back to record numbers with an explanation.
- Choose a **Record range** of up to 500 consecutive observations. Compare visible and total suspicious counts, or find a flagged record with the issue filters. Circles show screened, unflagged readings, diamonds mark suspicious readings, and open squares mean unevaluated. Dashed lines show available inclusive limits. Breaks preserve missing and invalid cells. Use the Plotly toolbar to zoom, pan or reset. **Inspect chart data** shows original values even when the scale prevents reliable plotting.
- **Measurement distribution** offers a histogram or box plot of the selected window. Both include all finite observations of one measurement, including flagged and unevaluated values. They exclude estimates, missing and invalid cells. Choose a window with at least four finite observations and two distinct values. The box plot uses descriptive quartiles. Scientific classifications come from the applied criterion.

## Interpret an analysis

- Every column is checked for missing values before conversion. Only approved measurements can produce invalid numeric or suspicious reading issues. Without measurements you can still check missingness.
- Each record retains all issues. Its primary status follows `INVALID` > `MISSING` > `NEEDS_REVIEW` > `VALID`. A valid row has no detected issue under the current rules. A flag calls for review. Neither status establishes scientific truth.
- Automatic IQR needs at least eight finite readings and positive spread. The inclusive fences use linear quartiles and a multiplier of 1.5. Manual limits replace IQR. Disabled, insufficient, zero-spread and unreliable calculations leave finite readings unevaluated.
- **All finite** includes flagged and unevaluated measurements. **Evaluated and unflagged** includes only readings screened and within bounds. An empty group has count 0 and N/A statistics. Another measurement's issue never removes an eligible cell.
- To reproduce SRS §7.2 choose the reference sample, override `Signal` to Numeric, select only `Signal` as a measurement, choose `Time` as the axis and set Manual bounds to 0 and 100. Run analysis. Expect one issue of each type, three affected records, and means 222.05 and 24.1. Switch to Automatic IQR and repeat to see why two readings cannot support the criterion.

## Correction Recommendations

After **Run Analysis**, use the separate **Correction Recommendations** section.

1. Leave **Estimation method** on **Disabled** and select **Generate Recommendations** for source review and optional whitespace notes. The reference example above produces three source reviews and no estimates.
2. For an optional estimate select **Median** or **Linear interpolation** and explicitly choose the measurements. One method applies to the selected measurements for that generation. Other columns receive review guidance only. Generate again after changing any recommendation setting.
3. Filter by issue type and method. Browse up to 50 notes per page and select a note by record, issue and method. Compare the quoted original with the separate suggestion and review the rationale, evidence and limitations. You can copy an alternative manually. No change is applied or included in statistics.
4. Use **Run Analysis** again to refresh the analysis and reset estimation to Disabled. Changing recommendation settings alone clears old notes and retains the current analysis.

Median needs at least five finite, evaluated, unflagged observations from the same measurement. It can address missing values or plain nonnumeric text. Linear interpolation needs a strictly increasing approved numeric or ISO date/time axis and two eligible immediate neighbors around one missing cell. No extrapolation or filling consecutive gaps. Suspect readings warrant review. The engine never estimates an outlier. Every numerical alternative carries the label **Estimated — Not an observed measurement**. Check the scientific assumptions before using it.

For a quick walkthrough choose **Environmental observations**, select only `AirTemp_C` and the `ObservedAt` axis, leave Automatic IQR enabled and run analysis. With estimation disabled expect three source reviews. Choose Median for `AirTemp_C` to see 13 for the missing and text entries. Switch to Linear interpolation for the same column to see 12.5 for the gap only. The reading 32 remains under review.

For controlled numeric and time examples use **Upload CSV** with the [M4 synthetic fixture](data/samples/recommendation_examples.csv) and follow the [expected results](data/samples/M4_FIXTURES.md).

## Export the current analysis

After **Run Analysis**, open **Reports & Export**. Each file is prepared on demand in the current local session. Preparing a file does not save a copy to disk. Click the matching download button to save it. Downloads may contain sensitive observations. Review their contents before sharing.

- **Prepare CSV** includes every original field in order, then `quality_status` and `quality_reasons`. The interface discloses the actual names if a case-insensitive collision requires a suffix such as `_2`. Each logical record retains all its issue reasons. Estimates and formatting alternatives stay out. The default output uses the source delimiter, UTF-8 without a BOM, double quotes when needed and CRLF record endings. CSV options allow a comma, semicolon or tab and an optional UTF-8 BOM. Quoting and the serialized file hash can change while the original logical values remain identical.
- **Excel safety.** Spreadsheets may execute formula-like text even when quoted. SDQC warns about common triggers and leaves the cells untouched. Avoid opening untrusted CSV files directly. Use a text import wizard and set every column to Text. Keep this precaution even when the detector reports zero triggers.
- **Prepare HTML report** includes analysis and generation times, identities, settings, applied rules, results, limitations and a separate recommendation section. Generate recommendations first if desired. Detailed mode includes an original preview of up to ten records by eight columns and the first 500 entries in each detail table by default. Choose up to 5,000 per table. Summary omits individual entries and the preview. Both modes can include charts and identifying information. Neither mode anonymizes the data.
- **Report options** configure static charts independently of the on-screen views. Trends and optional distributions share a consecutive window of up to 500 records. Choose one approved measurement or the first six. Chart captions indicate coverage. Report statistics cover all records. Open the downloaded HTML offline and use the browser's **Print → Save as PDF** for a PDF copy.
- Changing file or scientific settings retires both downloads. A recommendation change retires HTML only. Changing an export option retires its corresponding file. Prepare again after changes. No partial file is offered if the 128 MiB per-output memory guard is reached. Try a smaller report or a smaller input. Keep the original CSV as the source of record.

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

The M6 suite adds output integrity, standalone charts, session expiry and export interaction checks. See [M6 verification](docs/M6_VERIFICATION_REPORT.md) and [M5.1 verification](docs/UI_REFINEMENT_REPORT.md). See [M5 verification](docs/M5_VERIFICATION_REPORT.md), [M4 verification](docs/M4_VERIFICATION_REPORT.md), [M3 verification](docs/M3_VERIFICATION_REPORT.md), [M2 verification](docs/M2_VERIFICATION_REPORT.md), [coverage](docs/TRACEABILITY.md), [current status](docs/IMPLEMENTATION_STATUS.md), the [M1 report](docs/M1_VERIFICATION_REPORT.md) and the [SRS](docs/SRS.md). See the [M7 measurements](docs/M7_BENCHMARK.md) and [delivery and verification decisions](docs/DECISIONS.md).
