# Start here · Scientific Data Quality Checker

SDQC is a local, read-only CSV review application for Windows. Use synthetic data on your first run. Keep research data and reports on a trusted computer.

## First run on Windows

Extract the source ZIP in full. With 64-bit Python 3.11 installed, open [START_SDQC.cmd](START_SDQC.cmd) in the directory containing [app.py](app.py). The launcher uses a local .venv and an unused loopback port. Keep the terminal open. Confirm **M8** in the sidebar and **v0.8.1** in the browser title. If you see an earlier version, use the new address printed by the launcher. Save downloads before closing a session.

The first dataset is the [SRS reference example](README.md#four-record-reference-example). Open **Settings**, enable **Use SRS example settings** and select **Run Analysis**. The expected sequence is VALID, MISSING, INVALID, NEEDS_REVIEW. The source text Error stays intact. For a report, generate recommendations if desired, then choose **Reports & Export → Prepare HTML report → Download HTML report**.

## Review a dataset

1. Extract the complete source ZIP. If it came with a separate examples folder, open `environment.html` there for a preview of a finished report. The app runs from the source folder containing `app.py` and `.streamlit`.
2. Follow the [Windows quick start](README.md#windows-quick-start) to create the Python 3.11 environment, install the locked dependencies and launch the app. Open the loopback address printed in the terminal.
3. In **Upload & Preview**, choose **Synthetic samples → Environmental observations**. In **Column Profile & Settings**, select only `AirTemp_C` under **Measurement columns** and `ObservedAt` under **Axis (optional)**. Keep **Automatic IQR** and select **Run Analysis**.
4. Check **Overview** for seven valid and three affected records. In **Quality Issues**, inspect the blank, the text entry and the high reading. [Compare the means and limits](README.md#environmental-observations).
5. Use **Correction Recommendations** for optional review notes and estimates. Use **Reports & Export** to prepare and then download a CSV copy and an offline HTML report. The original fields remain intact. Import CSV columns as text to avoid spreadsheet formula execution. Even a summary report may identify the dataset.

Save the files you need before ending the session. Press **Ctrl+C** in the server terminal to stop your instance. For new data, review column roles and criteria again. A statistical flag alone cannot establish that a measurement is wrong.

## Maintain the application

- Read [AGENTS.md](AGENTS.md), the [requirements](docs/SRS.md), [engineering brief](docs/MASTER_PROMPT.md) and [latest handoff](docs/IMPLEMENTATION_STATUS.md) before editing. The dated milestone reports record the evidence available at each stage.
- Follow the [architecture](README.md#architecture) from original bytes to the canonical result. Preserve [scientific decisions](docs/DECISIONS.md), original logical fields and the separation of suggestions from annotations.
- Run the [tests and health checks](README.md#verify-the-application). Use [traceability](docs/TRACEABILITY.md) to find scenario coverage. Review the [test report](docs/TEST_REPORT.md) and [benchmark](docs/M7_BENCHMARK.md) before comparing results.
- Keep uploads, reports, local diagnostics, virtual environments and credentials outside commits. Confirm the scope of any new work and publication with the owner.
