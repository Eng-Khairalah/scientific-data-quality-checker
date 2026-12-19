# Scientific Data Quality Checker

SDQC helps researchers and students review scientific CSV files before interpreting the measurements. Choose the columns and rules for your experiment, inspect questionable readings and export an annotated copy or a printable report. The original observations stay intact.

Run SDQC on a trusted local computer. Processing stays in the local Streamlit session. There is no login, remote analysis service, automatic correction or automatic saving of uploads. The public repository contains code and synthetic examples. Keep real data, downloads, media links and diagnostic logs private.

[Four-row example](#four-record-reference-example) · [More examples](#try-two-scientific-examples) · [Reading the results](#interpret-an-analysis) · [Export](#export-the-current-analysis) · [Architecture](#architecture) · [Tests](#verify-the-application) · [Delivery status](docs/IMPLEMENTATION_STATUS.md)

## Windows quick start

**M8 · v0.8.1** · Use the complete, updated source folder. Double-click [START_SDQC.cmd](START_SDQC.cmd) and keep its terminal open. Allow time for the first installation. The browser opens automatically once the launcher checks the server and verifies its Windows process. Look for **SDQC M8 · v0.8.1** in the browser title.

- **Start a server** by running the launcher once. It prefers port **8501** on this computer only. If a port is unavailable, it tries the next port in order, up to 19 more. It prints the actual port and URL and leaves existing sessions alone. If the browser does not open, copy that URL.
- **Return to a running server** by visiting its printed address. On port 8501, [localhost](http://localhost:8501/) normally reaches [127.0.0.1](http://127.0.0.1:8501/). Prefer the exact numeric address from the terminal, especially with multiple installations. Opening a URL does not start the server. A new tab can create a new session.
- **Choose a preferred port** from PowerShell with `.\START_SDQC.cmd --port 8510` (1024–65535). If the printed port differs, use the printed one. Save your downloads before stopping your server with **Ctrl+C** in its own terminal.
- **Check the copy.** The original [v0.8.1 tag](https://github.com/Eng-Khairalah/scientific-data-quality-checker/releases/tag/v0.8.1) predates these launcher corrections. The application version is unchanged. Use the delivered archive or updated main and compare the commit in the delivery manifest. Earlier tabs and saved HTML reports can still show old labels. Regenerate reports in the new session.

### Python discovery and troubleshooting

The launcher reuses the project's compatible `.venv`. For a new environment it accepts an explicit interpreter or tries the Windows launcher, active Conda environment, Python executables on PATH outside WindowsApps and environments listed in your user Conda registry. It checks for **64-bit Python 3.11** before creating `.venv`. It installs from the [Windows lock](requirements-win-py311.lock) when versions are missing or different and runs `pip check`. The first install needs access to those packages. It does not install a system interpreter.

If `py -0p` lists only 3.9, another Python can still be available. In a new extracted folder, open PowerShell and use a trusted 3.11 interpreter. Enter its full path without surrounding quotes. An explicit path takes precedence over automatic discovery when creating an environment.

```powershell
$env:SDQC_PYTHON = Read-Host 'Full path to 64-bit Python 3.11 python.exe'
& $env:SDQC_PYTHON --version
.\START_SDQC.cmd
```

- **No compatible interpreter.** Check the path or install 64-bit Python 3.11 with venv and pip support through a trusted installer. Other Python versions can stay installed.
- **Existing environment incomplete or incompatible.** Keep it intact. Extract the project to a new writable directory and try again. Do not copy a virtual environment between folders.
- **Creation or package check failed.** Check available disk space, write access, pip and access to the pinned packages. Use the manual steps below to isolate the failing command.
- **Port ownership could not be confirmed.** The launcher stops its own new process. Check that Windows PowerShell can query local TCP listeners and processes, then retry with another port. Never end an unidentified server.

### Manual setup

Use 64-bit Python 3.11 with `venv` and `ensurepip`. Extract the entire source ZIP or clone [the repository](https://github.com/Eng-Khairalah/scientific-data-quality-checker). Open PowerShell in the directory containing `app.py`, `requirements.txt` and `.streamlit/` so that Streamlit reads the [loopback and privacy settings](.streamlit/config.toml).

**1. Create a new environment.** If the Windows launcher lists Python 3.11 (`py -0p`), run the following command.

```powershell
py -3.11 -m venv .venv
```

**Alternatively**, if the launcher is absent or does not list 3.11, enter the full path of an installed Python 3.11 executable at the prompt without surrounding quotes. Check the version before creating the environment. This route was exercised with 64-bit Python 3.11.17.

```powershell
$Python311 = Read-Host 'Full path to Python 3.11 python.exe'
& $Python311 --version
& $Python311 -m venv .venv
```

**2. Install and start.** Run each command from the same directory and resolve any errors before continuing. Installation needs access to the pinned packages. Using the environment's interpreter directly avoids activation or changes to the system execution policy.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c requirements-win-py311.lock
.\.venv\Scripts\python.exe -m pip check
$Port = 8501
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port $Port
```

If a Python command is missing, check that you are in the extracted root and that `.venv\Scripts\python.exe` exists. For dependency errors, check the interpreter version and install from both supplied dependency files in a fresh environment.

**3. Open [SDQC on this computer](http://127.0.0.1:8501/).** If that port is busy, choose an unused port, for example `$Port = 8503`, repeat the launch command and use the matching URL. The server runs in the foreground. Save any needed outputs before pressing **Ctrl+C** in its terminal. A disconnect can discard in-memory state.

**Updating an existing installation.** Keep the base interpreter installed. Reuse your project environment only if it belongs to this checkout. Stop the old server after saving work, install against the supplied lock and restart from the updated project root. An older process can deliver the wrong large file when two sessions prepare same-named downloads. The current app adds a random suffix to each prepared browser filename for isolation.

## Four-record reference example

Choose **SRS reference example** or upload the [same CSV](data/samples/srs_reference_example.csv). In **Settings**, turn on **Use SRS example settings**, then select **Run Analysis**. The switch checks every header and field. It works for the same data with a different filename. It never assigns the example range to another experiment.

| Record | Time | Signal | Temperature | Expected status | Reason |
|---|---|---|---|---|---|
| 1 | 10 | 24.1 | 20 | VALID | In range |
| 2 | 11 | — | 21 | MISSING | Configured missing marker |
| 3 | 12 | Error | 22 | INVALID | A numeric reading was expected |
| 4 | 13 | 420 | 20 | NEEDS_REVIEW | Above the illustrative upper bound of 100 |

The [worked example](docs/SRS.md#7-data-model-and-worked-example) uses **Signal** as the only measurement, **Time** as the axis and **Temperature** as context. Its inclusive bounds are 0 to 100. The two finite readings average 222.05. The only unflagged reading is 24.1. The CSV keeps every original cell.

Without the switch, only two of three non-missing Signal values convert to numbers (66.67%). That falls below the 80% suggestion threshold. Unselected columns receive missing-value checks only. **Settings**, **Overview**, **Quality Issues**, **Reports & Export** and both HTML report modes flag mixed columns omitted from numeric checks. For other datasets, use **Override column types → Numeric**, then select the column in **Measurement columns**. Choose limits only with evidence. Automatic IQR needs eight finite readings and a positive spread. A valid status covers the rules actually applied.

![SDQC M8 overview of the four reference records showing one valid row and one of each issue type](docs/screenshots/m8/reference-overview.png)

## Try two scientific examples

Choose **Upload & Preview → Synthetic samples** and use **Choose a dataset**. You can also select **Upload CSV** with the linked file. Check the original strings before opening **Column Profile & Settings**. Select the measurements and axis separately. Keep **Automatic IQR** for each measurement, then select **Run Analysis**.

### Physics measurements

Use the [spring experiment](data/samples/physics_measurements.csv). Set **Axis (optional)** to `Elapsed_s` and **Measurement columns** to `Extension_mm` and `Force_N`.

- **Overview** shows eight valid records, zero affected records and 16 evaluated readings. The zeros at the start are real observations.
- **Statistical Analysis** shows means of 7 mm and 1.75 N in both groups. The automatic ranges are [−7, 21] and [−1.75, 5.25]. These limits describe this dataset. They do not establish physical laws.

### Environmental observations

Use the [hourly observations](data/samples/environmental_observations.csv). Set **Axis (optional)** to `ObservedAt` and select only `AirTemp_C` as a measurement.

1. **Overview** shows ten records, seven valid and three affected. In **Quality Issues**, record 4 is missing, record 6 contains invalid text (`Error`) and record 10 has 32 °C, above the inclusive interval [6.5, 20.5].
2. **Statistical Analysis** shows 15.375 °C for all eight finite readings and 13.0 °C for the seven evaluated, unflagged ones. In **Visualizations**, choose **Approved axis** to see the timestamps and the two true gaps.
3. In **Correction Recommendations**, choose **Median**, select `AirTemp_C` under **Estimate only these measurements** and select **Generate Recommendations**. The two estimates are 13 °C. Record 10 remains a prompt for source review.
4. In **Reports & Export**, use **Prepare CSV** then **Download annotated CSV**. Use **Prepare HTML report** then **Download HTML report**. The CSV keeps the blank, `Error` and 32 unchanged. The report presents the recommendations separately. [Review the export safety notes](#export-the-current-analysis) before opening a CSV in a spreadsheet.

## Review your own CSV

Use the Data, Analysis and Output groups in the sidebar or the compact tabs when the sidebar is collapsed. Choose Light, Dark or System from the Streamlit main menu. The sidebar shows the current dataset and analysis state. Results appear only after a successful run.

1. In **Upload & Preview**, choose **Synthetic samples** or **Upload CSV**. The app accepts one UTF-8 CSV with or without BOM, up to 20,000,000 bytes including the header and BOM, 100,000 logical data records and 100 columns.
2. Review file identity, dimensions, SHA-256 and up to ten original logical records per page. Expand **Read raw values and whitespace** for quoted strings and escaped line breaks. Choose comma, semicolon or tab manually if Auto cannot identify one unambiguous separator. Explicit UTF-8 options must agree with the BOM. Correct malformed records in the source system and select the file again.
3. In **Column Profile & Settings**, open **Decimals and missing values** to choose a decimal point or comma. Enter one marker per line. Column-specific lists replace the file defaults for those columns. Blanks and whitespace-only fields are always missing. The other defaults are `NaN`, `NULL` and `—` (em dash). Marker matching is case-sensitive after trimming. Zero is protected. Negative readings are data by default. To use an exact sentinel such as `-9999`, select the specific column under **Use different markers for these columns** and list it there. `-9999.0` remains distinct. `NA` remains literal by default. No thousands separators are inferred.
4. Compare suggested and approved types in the column profile. The app accepts variable column names and order. It proposes Numeric, Date/Time, Identifier, Text/Category or Undetermined. The ratio is finite conversions divided by non-missing cells across all records. Numeric suggestions start at 80% unless time or identifier evidence intervenes. Review ambiguous and mixed columns. The sample Signal column is deliberately mixed. Choose **Override column types**, select Signal and set it to Numeric to designate it as a measurement.
5. Choose measurements and an optional numeric or date/time axis. Type any required names in **Required columns** and press Enter. Missing names block configuration. Choose automatic IQR, disabled or two finite inclusive manual bounds per measurement. Enter bounds using the file decimal convention. Try [0, 100] for the SRS sample.
6. Select **Run Analysis**. This checks the entire file and opens **Overview**. Changing a scientific rule clears the previous results. Review the new settings and run again.
7. Replacing the file clears file-specific choices. Removing the upload or switching sources discards the current data from the app's session state. Reloading after a disconnect may require selecting the file again.

Do not use a public deployment for private research data. Run from the repository root with the supplied configuration. Uploads are interpreted locally in memory. The app has no private-data cache or automatic save. See [decisions and limitations](docs/DECISIONS.md) for the transport settings and scope of the checks.

## Explore the results

- **Overview** separates records, affected records and cell issues. Review primary row statuses, patterned issue bars for up to eight columns at a time, source column names, criteria and evaluation coverage. Abbreviated labels include the column position. Expand **Cell counts by column** to see complete names. The valid and affected shares use all records. Coverage uses finite readings.
- **Quality Issues** combines column, primary row status, issue category, logical record and text filters with AND. Search matches a literal substring of the raw value, column, rule or reason, ignoring case. Reset to see all issues. The separate row table uses only status and record filters, so every reason remains available in **Record details**. Both tables page by ten. Record 1 is the first logical record after the header, even if a quoted field spans several lines. Expand **Read full issues on this page** for unabridged reasons and quoted originals.
- **Statistical Analysis** compares both groups per measurement. An empty selection shows all approved measurements. Use the accompanying criteria and coverage to interpret each comparison.
- **Visualizations** starts with logical record numbers. Select **Approved axis** for a strictly increasing numeric or ISO date/time axis in source order. Keep time formats and timezone presence consistent, with at most six fractional second digits. Time labels default to the source date or time, including any supplied offset. Select **Elapsed** for days or seconds from the start of the window. Hover for the exact source timestamp. Unsuitable axes fall back to record numbers with an explanation.
- Choose a **Record range** of up to 500 consecutive observations. Compare visible and total suspicious counts, or find a flagged record with the issue filters. Circles show screened, unflagged readings, diamonds mark suspicious readings, and open squares mean unevaluated. Dashed lines show available inclusive limits. Breaks preserve missing and invalid cells. Use the Plotly toolbar to zoom, pan or reset. **Inspect chart data** shows original values even when the scale prevents reliable plotting.
- **Measurement distribution** offers a histogram or box plot of the selected window. Both include all finite observations of one measurement, including flagged and unevaluated values. They exclude estimates, missing and invalid cells. Choose a window with at least four finite observations and two distinct values. The plots are descriptive. Bin boundaries and whiskers may differ between interactive and static charts. Scientific classifications come from the applied criterion.

## Interpret an analysis

- Every column is checked for missing values before conversion. One row can have several issues. For example, the integrity sample has five cell issues across three affected rows. Only approved measurements can produce invalid numeric or suspicious reading issues. Without measurements you can still check missingness.
- Each record retains all issues. Its primary status follows `INVALID` > `MISSING` > `NEEDS_REVIEW` > `VALID`. A valid row has no detected issue under the current rules. A flag calls for review. Neither status establishes scientific truth.
- Automatic IQR needs at least eight finite readings and positive spread. Using linear quartiles, `IQR = Q3 − Q1`. The inclusive limits are `Q1 − 1.5 × IQR` and `Q3 + 1.5 × IQR`. Equality is accepted. Manual limits replace IQR. Disabled, insufficient, zero-spread and unreliable calculations leave finite readings unevaluated.
- **All finite** includes flagged and unevaluated measurements. **Evaluated and unflagged** includes only readings screened and within bounds. An empty group has count 0 and N/A statistics. Another measurement's issue never removes an eligible cell.
- To reproduce SRS §7.2 choose the reference sample, override `Signal` to Numeric, select only `Signal` as a measurement, choose `Time` as the axis and set Manual bounds to 0 and 100. Run analysis. Expect one issue of each type, three affected records, and means 222.05 and 24.1. Switch to Automatic IQR and repeat to see why two readings cannot support the criterion.

## Correction Recommendations

After **Run Analysis**, use the separate **Correction Recommendations** section.

1. Leave **Estimation method** on **Disabled** and select **Generate Recommendations** for source review and optional whitespace notes. The reference example above produces three source reviews and no estimates.
2. For an optional estimate select **Median** or **Linear interpolation** and explicitly choose the measurements. One method applies to the selected measurements for that generation. Other columns receive review guidance only. Generate again after changing any recommendation setting.
3. Filter by issue type and method. Browse up to 50 notes per page and select a note by record, issue and method. Compare the quoted original with the separate suggestion and review the rationale, evidence and limitations. You can copy an alternative manually. No change is applied or included in statistics.
4. Use **Run Analysis** again to refresh the analysis and reset estimation to Disabled. Changing recommendation settings alone clears old notes and retains the current analysis.

Median needs at least five finite, evaluated, unflagged observations from the same measurement. It can address missing values or plain nonnumeric text. Linear interpolation needs a strictly increasing approved numeric or ISO date/time axis and two eligible immediate neighbors around one missing cell. No extrapolation or filling consecutive gaps. Suspect readings warrant review. The engine never estimates an outlier. If screening is disabled or unavailable there are no eligible observations for that criterion. The note explains why the engine abstained. Every numerical alternative carries the label **Estimated — Not an observed measurement**. Check the scientific assumptions before using it.

For a quick walkthrough choose **Environmental observations**, select only `AirTemp_C` and the `ObservedAt` axis, leave Automatic IQR enabled and run analysis. With estimation disabled expect three source reviews. Choose Median for `AirTemp_C` to see 13 for the missing and text entries. Switch to Linear interpolation for the same column to see 12.5 for the gap only. The reading 32 remains under review.

For controlled numeric and time examples use **Upload CSV** with the [M4 synthetic fixture](data/samples/recommendation_examples.csv) and follow the [expected results](data/samples/M4_FIXTURES.md).

## Export the current analysis

After **Run Analysis**, open **Reports & Export**. Each file is prepared on demand in the current local session. Preparing a file does not save a copy to disk. Click the matching download button to save it. Downloads may contain sensitive observations. Review their contents before sharing.

- **Prepare CSV** includes every original field in order, then `quality_status` and `quality_reasons`. `quality_status` gives the primary status per record. `quality_reasons` lists every issue in source column order. The interface discloses the actual names if a case-insensitive collision requires a suffix such as `_2`. Each logical record retains all its issue reasons. Estimates and formatting alternatives stay out. The default output uses the source delimiter, UTF-8 without a BOM, double quotes when needed and CRLF record endings. CSV options allow a comma, semicolon or tab and an optional UTF-8 BOM. Quoting and the serialized file hash can change while the original logical values remain identical.
- **Excel safety.** Spreadsheets may execute formula-like text even when quoted. SDQC warns about common triggers and leaves the cells untouched. Avoid opening untrusted CSV files directly. Use a text import wizard and set every column to Text. Keep this precaution even when the detector reports zero triggers.
- **Prepare HTML report** includes analysis and generation times, identities, settings, applied rules, results, limitations and a separate recommendation section. Generate recommendations first if desired. Detailed mode includes an original preview of up to ten records by eight columns and the first 500 entries in each detail table by default. Choose up to 5,000 per table. Summary omits individual entries and the preview. Both modes can include charts and identifying information. Neither mode anonymizes the data.
- **Report options** configure static charts independently of the on-screen views. Trends and optional distributions share a consecutive window of up to 500 records. Choose one approved measurement or the first six. Chart captions indicate coverage. An unavailable trend identifies the selected window and explains why no figure is shown. Report statistics cover all records. Open the downloaded HTML offline and use the browser's **Print → Save as PDF** for a PDF copy.
- Changing file or scientific settings retires both downloads. A recommendation change retires HTML only. Changing an export option retires its corresponding file. Prepare again after changes. No partial file is offered if the 128 MiB per-output memory guard is reached. Try a smaller report or a smaller input. Keep the original CSV as the source of record.

## Synthetic samples

Expand **Original sample and field guide** to see the original CSV and download the file or its Markdown guide. The M1 label identifies the sample library and M6 identifies the reporting feature in the UI and reports. The current project milestone is recorded in [implementation status](docs/IMPLEMENTATION_STATUS.md).

| Synthetic file | What to inspect |
|---|---|
| [SRS reference](data/samples/srs_reference_example.csv) | The four original records from SRS §7.2 with a missing marker, text and an extreme reading |
| [Physics measurements](data/samples/physics_measurements.csv) | A clean eight-point spring experiment for IQR boundary testing |
| [Environmental observations](data/samples/environmental_observations.csv) | Hourly temperature, identifiers and categories with controlled issues |
| [Data integrity cases](data/samples/data_integrity_cases.csv) | Zero padding, whitespace, quoted multiline text, Unicode and non-finite tokens |

See the [fixture guide](data/samples/README.md) for measurement roles, settings and hand-derived expectations. Only synthetic data belongs in the sample directory. Keep private inputs and generated reports out of Git.

## Architecture

[START_SDQC.cmd](START_SDQC.cmd) handles interpreter discovery. The [local launcher](scripts/start_local.py) checks package versions, selects the port and owns the Streamlit process. [app.py](app.py) coordinates the Streamlit panels. One [Session](sdqc/session.py) per browser session owns the source, configuration and currently accepted output objects. The domain modules can run directly in Python without Streamlit.

1. [CSV intake](sdqc/loader.py) checks structure before conversion and retains the original bytes and ordered text fields. [Profiling](sdqc/profiler.py) proposes types. [Configuration](sdqc/config.py) records researcher overrides, markers, roles and limits.
2. [Analysis](sdqc/analyzer.py) combines [cell checks](sdqc/validator.py), [outlier criteria](sdqc/outliers.py) and [statistics](sdqc/statistics.py) into one immutable [analysis result](sdqc/models.py). The tables and [Plotly views](sdqc/visualization.py) read that result.
3. [Recommendations](sdqc/recommendations.py) use the analysis as evidence and keep suggestions separate. [Reporting](sdqc/reporting.py) writes annotations from the original fields and issues. HTML may also use current notes and [static charts](sdqc/report_charts.py). Neither branch writes back to the source.

## Verify the application

The read-only [Windows workflow](.github/workflows/windows.yml) runs on main pushes and pull requests. It checks the locked environment, the full pytest suite, both served endpoints, the SRS workflow in Chrome, exported files and offline A4 printing. Only the synthetic overview is retained as a workflow artifact. No research files are needed.

To reproduce locally in PowerShell, start in the project directory after the manual setup. The browser check additionally needs Node.js, npm and Chrome. Omit the npm commands and the `--browser` flag to run only the Python checks.

```powershell
npm install --prefix ./tmp/browser --ignore-scripts --no-save --package-lock=false --no-fund --no-audit playwright-core@1.66.0 axe-core@4.11.1
$env:NODE_PATH = (Resolve-Path .\tmp\browser\node_modules).Path
.\.venv\Scripts\python.exe -B -m scripts.verify_release --browser
```

From the project root, run the full suite, including Streamlit AppTest. No running server is required.

```powershell
.\.venv\Scripts\python.exe -m pytest -q -ra
```

With the app running, open a second PowerShell terminal at the same root and set the port to match the server. This checks the root page and health response. For a functional check, repeat the two walkthroughs and inspect the downloaded files.

```powershell
$Port = 8501
.\.venv\Scripts\python.exe scripts/check_local.py --port $Port
```

Run the synthetic benchmark separately. The command exercises clean and mixed workloads up to 100,000 records. Use `--case reference` to run just the two 10,000 × 20 cases.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.benchmark
```

The [M8.1 test report](docs/TEST_REPORT.md#m81-reference-workflow) records 499 passing tests and the four-record Chrome walkthrough with real downloads.

The original M8 rehearsal on Windows used a fresh directory and virtual environment with the explicit Python 3.11.17 path. The Windows launcher on this host listed only Python 3.9. All 40 locked versions matched, `pip check` found no broken requirements and 491 tests passed in 124.14 s. The install used cached packages. A different machine or operating system needs its own verification.

The [M7 test report](docs/TEST_REPORT.md) records 491 passing tests and verification of real browser downloads. The [M7 performance measurements](docs/M7_BENCHMARK.md) cover parsing through default recommendations, excluding upload, rendering and export. After optimization all reference runs met the five-second target on the recorded Windows desktop. The slowest was 0.682 s in the full matrix and 3.537 s in the additional comparison. Full-suite elapsed time includes unrelated tests. Neither benchmark establishes a latency guarantee at the resource limits.

For the current installation evidence and delivery checklist, see [implementation status](docs/IMPLEMENTATION_STATUS.md). Review [traceability](docs/TRACEABILITY.md), the [SRS](docs/SRS.md) and [technical decisions](docs/DECISIONS.md) for the exact rules and remaining limitations. The browser exercises are engineering checks. They do not certify accessibility or replace validation by the intended users. Keep local diagnostics private as an operating-system disconnect can include interpreter paths.

### Earlier milestones

Historical screenshots record the builds tested at the time. Older badges in these records may differ from the running version.

[Foundation](docs/M1_VERIFICATION_REPORT.md) · [Intake](docs/M2_VERIFICATION_REPORT.md) · [Analysis](docs/M3_VERIFICATION_REPORT.md) · [Recommendations](docs/M4_VERIFICATION_REPORT.md) · [Dashboard](docs/M5_VERIFICATION_REPORT.md) · [UI refinement](docs/UI_REFINEMENT_REPORT.md) · [Export](docs/M6_VERIFICATION_REPORT.md)
