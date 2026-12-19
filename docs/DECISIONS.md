# SDQC technical decisions

## Post-delivery decisions · 19 December 2026

### D36 · Reuse a compatible Windows environment

[START_SDQC.cmd](../START_SDQC.cmd) checks an existing project environment before discovery. A missing launcher registration does not prove that the interpreter is absent. In a new folder, prefer an explicit trusted interpreter when supplied, otherwise probe installed candidates for 64-bit Python 3.11 before creation. Preserve an incomplete environment for the owner. Limit installation to a project virtual environment and check all pins in the [Windows lock](../requirements-win-py311.lock). Keep interpreter installation, machine settings and service registration outside the launcher.

### D37 · Open only the new local server

The [launcher](../scripts/start_local.py) prefers 8501 and checks adjacent loopback ports in order. A successful HTTP response alone could come from a different process after a port race. On Windows, verify the listening PID against the spawned process or its direct child (the virtual environment redirector) before opening the numeric loopback address. Fail closed if the owner cannot be confirmed. Preserve existing servers and tell the user which address to open. Starting a new server and reopening an existing address are separate actions.

### D38 · State the scope at the point of use

Reuse the mixed-column disclosure in Issues and Reports as well as Settings and Overview. In static reports, distinguish a selected interval from a rendered trend. If the trend cannot be drawn, retain the range and counts, explain the limitation once and omit the empty axis. These are presentation changes. The inference threshold, classification, scientific methods, engine identifiers and annotation contract stay unchanged.

## M8.1 delivery decisions · 18 December 2026

### D34 · Distinguish an unexamined column from a numeric reading

The inference threshold in BR-02 stays at 80%. A mixed column omitted from numeric checks can contain arbitrary text. Settings, Overview and the two HTML modes identify such columns and disclose the conversion counts. They do not classify text as bad data simply because it resembles a diagnostic. The researcher must approve a measurement. For SRS §7.2 a separate switch recognizes the entire four-row table, uses the documented default markers, approves Signal and applies the example bounds. Changing a value or the order removes this shortcut. CSV cells are never replaced.

### D35 · Identify the running copy

M8 is the delivery milestone. Application build 0.8.1 is separate from analysis 0.3.1, recommendations 0.4.0 and reporting 0.6.0. The application build participates in HTML report identity. The Windows launcher starts this copy on a free local port and stops only its own process. The M7 screenshots are retained as dated evidence. Licensing remains undecided.

## M7 verification decisions · 17 December 2026

### D30 · Separate the scientific file from its delivery identity

Keep source bytes and all logical cells intact. Treat the filename as untrusted metadata. Strip directory and drive components and replace control and bidirectional override characters. Guard output suffixes and reserved Windows stems. The artifact has a deterministic descriptive name. Each accepted preparation gets a fresh 96-bit random suffix for native browser delivery, stable until that preparation expires. Revalidate object identity before displaying it and again in the deferred callback. Keep this suffix outside scientific identities, report content and CSV data.

The pinned Streamlit memory store can sample large files when deriving media IDs. Two equal-size files sharing a name can collide. This was reproduced with synthetic data on an older running instance and checked with overlapping sessions on the updated server. Restart a previously running server after saving any work. A delivered link remains a sensitive local capability. Session checks cannot revoke an already saved file or enforce authentication on an emitted media URL. Use a trusted single-user desktop.

### D31 · Preserve choices during invalid edits

Render every measurement editor before validating drafts. An invalid earlier field must block analysis without unmounting later widgets. Report conversion percentages near 80% at sufficient precision to avoid implying that a below-threshold column qualified. Keep the exact count comparison and profile evidence.

### D32 · Use the documented performance boundary

Measure the full in-memory path including parser, profile, validated settings, core, statistics and default notes. Each measured reference iteration must meet five seconds. Track export cost, peak process working set and browser observations separately. The [benchmark record](M7_BENCHMARK.md) includes the initial miss, profiling evidence and repeat. Only use the optimized grammar for provably finite ASCII point decimals with bounded length after excluding exact markers. All other inputs retain the full checks. Keep the same numeric conversion, scientific rules and engine versions. Require canonical and export equivalence.

### D33 · Scope of release evidence

Use local synthetic fixtures, separate Chrome contexts, actual downloads, independent expected values, offline printing, keyboard interaction, visual inspection and axe. A scan with no reported violations still has incomplete checks. Owner acceptance, external-user studies and certification remain separate. Keep test tools in ignored locations and application pins unchanged. Public publication is authorized for verified M7 changes only. Never include download identifiers, private datasets, raw logs or generated exports in the repository.

## M6 reporting and export · 16 December 2026

### D27 · Annotated CSV

The resumed M6 contracts and collision tests already use `quality_status` and `quality_reasons`. Keep these public names for compatibility. This updates only D08's proposed spellings `SDQC_Status` and `SDQC_Reasons`. FR-19 leaves the spelling open. Compare case-folded names including already allocated ones and use the first free suffix from `_2`. Disclose names and collisions in the UI. Each reason retains the column, category and canonical explanation. The status is the original primary classification. No recommendation object participates in CSV generation.

Use the input delimiter unless explicitly changed. Write CRLF, UTF-8 with an optional BOM, doubled quotes and minimal quoting. Fully quote the header row when the first logical name begins with U+FEFF. A signature-aware decoder must not consume a literal header character. Preserve embedded CR, LF, tabs, whitespace, zero padding and formulas. Warn unconditionally before download and show heuristic trigger counts for headers, original cells and annotations. Negative numeric literals are exempt from the prefix heuristic. This check is advisory and has no scientific effect.

### D28 · Reproducible standalone document

The frozen result captures timezone-aware completion metadata excluded from equality. Record report creation separately. The report identity combines the engine versions, source and settings fingerprints, recommendation availability and configuration, and report settings. The artifact ID also covers actual bytes. A new run can have identical scientific outputs and distinct timestamps. The document uses static HTML, embedded CSS, inline SVG, escaped text and a restrictive content security policy. Browser printing provides the PDF route.

Detailed reports show a raw preview of up to ten records and eight columns, then bounded issue, classification and recommendation tables. Default 500 entries per table, configurable to 5,000. Summary shows counts and omits the original preview and individual findings. Each table discloses coverage or absence. Summary is not a privacy filter. Recommendations can be absent, expired, generated with zero notes, or available with notes. The report never generates recommendations.

Row status covers all records. Issue bars show up to 12 columns in original order with an accompanying complete table. Static trends use the D26 coordinates, shape encodings, criteria and real gaps. The default UI includes up to six approved measurements or a single named one. Trends and distributions share a separate window of up to 500 records. Static histograms use Sturges bins to bound memory even for extreme spreads. The descriptive box uses linear quartiles and min–max whiskers. The interactive plot's whisker convention may differ. Neither changes engine classifications. All finite observations in that measurement window, including flags and unevaluated readings, are eligible. D26 display thresholds still apply.

### D29 · Local lifecycle and resource handling

Keep separate immutable settings and in-memory preparations per session. Check the exact accepted analysis, matching identities and current recommendation revision where applicable. Revalidate the exact artifact on the native deferred download callback. Retire both on file, parsing, analysis changes or reanalysis. Retire only HTML on recommendation changes. Each output option change or failed preparation retires the corresponding prior artifact. View filters have no effect. Already saved copies remain under user control.

Repeated headers in reasons and escaped markup can expand beyond the size of an input. Incrementally enforce a 128 MiB generated-byte budget per artifact. Decline an oversized preparation with a recovery message and no partial download. This is an engineering safeguard, independent of the SRS input limits and the later M7 benchmark. It does not cap total process memory.

## M5.1 presentation refinements · 16 December 2026

D21–D24 remain in force with the display changes below. See the [UI refinement report](UI_REFINEMENT_REPORT.md).

### D25 · Compact navigation and result tables

Keep one native selection across Data, Analysis and Output so navigation cannot trigger scientific actions. The sidebar uses local Material Symbols. The group captions follow the eight-view order. Keep that order and the CSS grouping rules in sync. The compact tabs remain accessible on narrow screens. The version badge identifies the UI milestone. The analysis and recommendation versions remain independent.

Derive record shares from all logical records, and evaluation coverage from finite readings. Display N/A for a zero denominator. Avoid rounding tiny nonzero shares to 0% or partial coverage to 100%. The cell issue count has no row percentage. [Table presentation](../table_ui.py) uses status tags only for controlled result fields. Raw previews use text, independent of header names. Full reasons, quoted originals and separate copyable suggestions stay available.

### D26 · Plot labels and descriptive distributions

Keep column IDs for alignment inside Plotly. Show bounded, escaped source names on ticks and hover. Abbreviations reference the complete numbered name list. Source times default to at most three actual positions on the validated elapsed axis. Preserve fractional digits, calendar dates and explicit offsets. Keep elapsed days or seconds selectable. No browser date conversion or invented timestamp is required.

Histogram and Box plot are opt-in views of the same contiguous record window and one measurement at a time. Include every finite observation, including zero, flagged and unevaluated readings. Exclude estimates and gaps. Require at least four finite observations and two distinct values to avoid an uninformative plot. This display policy never affects analysis eligibility, automatic IQR, manual criteria or statistics. Plotly uses automatic count bins and linear box quartiles. The distribution has no authority to classify a reading.

## M5 presentation decisions · 16 December 2026

M4 was approved. D17–D20 and the scientific definitions remain in effect. See the [M5 evidence](M5_VERIFICATION_REPORT.md) for browser results and limitations.

### D21 · One session and eight views

[app.py](../app.py) keeps intake, configuration and recommendation controls mounted across reruns. Skipping the upload widget would let Streamlit discard its state. [workspace_ui.py](../workspace_ui.py) synchronizes native sidebar choices and compact tabs. It displays file context, readiness, stale states and recovery instructions. Expensive figures are built for the active view only. The session still owns the completed results. Changing views, filter pages or chart ranges does not invoke either engine. Local view choices can reset when a widget disappears.

### D22 · Bounded, read-only review

Page through source records, cell issues and row results in groups of ten. Match issues by intersection of filters with literal case-insensitive search. Apply only record and primary status to the row table to preserve all secondary reasons. Count matches independently of page size. Display both canonical statistics groups and limitations side by side by measurement. Keep suggestions in their own 50-note pages with a copyable alternative, source evidence and abstention reasons. The file, analysis and recommendations retain distinct identities.

### D23 · Preserve observation geometry

[Plotly helpers](../sdqc/visualization.py) consume the completed analysis. Plot one measurement at a time to avoid mixing units. Select 1–500 consecutive records in source order. Show the window, total size, gaps and visible versus total flags. Never sample or interpolate. Keep empty coordinates in the line with gap connection and simplification disabled. Draw only available inclusive limits, once for equal bounds. Plot flagged diamonds last.

Use record numbers by default. Validate an approved axis over the entire series with the shared axis helper. Subtract integer time positions before conversion to elapsed days or seconds within the window. Retain the source time for inspection. Disclose a fallback to records when necessary. For a nonzero magnitude outside 1e-100 to 1e100 or a relative separation at or below 1e-12 between distinct adjacent sorted scale values, avoid that scale. Unsafe readings or limits produce a warning and raw table. These are display safeguards and do not change scientific classifications.

### D24 · Native themes and local rendering

[Theme configuration](../.streamlit/config.toml) defines light and dark surface, text, link, border and sidebar colors. Use Streamlit's menu and bundled typography. [Static CSS](../workspace.css) handles layout, active controls, wrapping, caption opacity and focus. Recheck selectors when upgrading Streamlit. Redundant labels, patterns, symbols and numeric tables complement status colors. Keep uploaded content out of custom markup, use read-only grids and disable their built-in exports. Only original synthetic examples and the guide are downloadable in M5.

## M4 recommendation decisions · 15 December 2026

M3 approved subject to D17 below. D10–D16 and Q1–Q6 continue to apply with that marker clarification. Later release checks remain in [traceability](TRACEABILITY.md).

### D18 · Independent recommendation identity and ordering

[RecommendationConfig](../sdqc/recommendations.py) binds the exact completed AnalysisResult, method, ordered measurement selection and formatting flag. Estimation is disabled until one method and explicit columns are selected. The version `0.4.0` recommendation digest includes the analysis engine version, source and effective config digests and recommendation settings. Stable note identity combines this digest, logical row number, original column name and kind. A recommendation keeps the raw string and either its original issue reference or the cell coordinates of a formatting note. No numeric confidence is inferred.

Generate one response per issue and optional independent format notes. Validate snapshot structure, source and config identities, series alignment, manual criterion evidence and issue references. Merge already ordered streams by row and header position, issue first on a tie. The separate frozen result shares the analysis and stores notes, evidence and independent summary counts. The pure function requires a completed analysis from the engine. The session is responsible for checking that this object is still current.

### D19 · When to suggest an alternative

- Trim only outer whitespace in approved, already finite measurements. Require the shared parser to recover the same finite value with the approved decimal separator. Preserve the original token, including significant zeros and exponent. Never guess punctuation, units or identifier formatting. A flagged cell can have a separate formatting note while the flag itself always receives source review.
- Q4 eligibility requires a finite observation evaluated and unflagged in that measurement. Q5 additionally requires explicit opt-in. Cache one sorted-donor median per selected column within a generation only. Require at least five eligible readings. Target missing values and plain nonnumeric measurement text. Abstain for non-finite tokens, ambiguous notation and malformed numeric text containing digits. No fallback between methods.
- Interpolate only a missing cell at an interior record with two immediately adjacent eligible observations from the same column. Validate the [axis](../sdqc/axis.py) once without sorting. Reject missing, invalid, flagged, repeated or decreasing positions anywhere. Numeric positions use the approved decimal convention. Require consistent ISO calendar dates, timestamps or clock times. Retain up to six fractional second digits. Compare explicit offsets by instant using integer microseconds. Reject mixed offset awareness, unknown `-00:00` offsets and unsupported precision. A uniformly naive axis represents calendar or wall time only. Never infer a timezone, daylight-saving transition or midnight rollover.
- Compute the even median midpoint and linear weight with exact ratios of the interpreted values. Reject missing criteria, failed inclusive bounds, overflow, nonzero-to-zero underflow or a round-trip spelling that conflicts with the selected markers or decimal. No clipping, inferred unit conversion, outlier substitution, estimate chaining or mutation. A proposed zero is distinct from an absent alternative.

### D20 · Session freshness and read-only review

Separate recommendation revision from analysis revision. Invalidate notes and dependent report references on recommendation setting changes or failed generation. Keep the scientific result current. File replacement, interpretation or analysis changes and reruns clear both the prior notes and estimation selection. Recheck accepted object identity, version and revision before presentation. Filtering changes display only. The [Streamlit adapter](../recommendation_ui.py) shows all matching notes in pages of 50 with details and a copyable value when available. No editing or application action exists.

## M4 compatibility correction · D17 · 15 December 2026

The owner approved M3 with a clarification to D15 and Q2. Analysis version `0.3.1` accepts exact negative numeric sentinels in explicitly named column overrides. Retain ordinary negatives by default and reject numeric zero markers everywhere. The file default still rejects finite negative markers. An override replaces the file list for its column. Match after trimming with exact case and spelling, so `-9999` does not match `-9999.0`. Keep the original text. Profile and measurement validation use the same options. The earlier M3 test rejecting file-wide negative markers still applies. Its historical evidence and D15 remain below.

## M3 implementation decisions · 15 December 2026

M2 approved. Q1–Q6 and D10–D13 remain in force. Historical sections describe their original milestones.

### D14 · One result per completed analysis

[AnalysisResult](../sdqc/models.py) shares the immutable dataset and approved settings and retains the columns in source order, logical rows, issue reasons, metrics and limitations. The session also supplies the existing profiles. A direct [analyze](../sdqc/analyzer.py) call can omit profile metadata. The input contract requires a loader-produced Dataset. Check its source SHA-256, shape and settings before evaluation. Reuse its decoded rows without reparsing. Version `0.3.0` identifies these M3 rules. Session and time metadata stay outside reproducible calculations.

A measurement has row-aligned numeric and evaluation tuples. Entries for missing or invalid cells are `None`. Other columns have no measurement arrays. Issue coordinates are the 1-based record number and exact column name within a result. The issue iterator traverses row-owned issues in original order. The canonical result contains no replacement fields. Future consumers must read the same issues, counts and groups. Only `MeasurementSeries.eligible(record)` readings meet Q4, subject to additional Q5 checks in M4.

### D15 · Classification and numerical limits

- Check Q2 missingness on every column. The M3 instruction protecting negative readings is implemented by rejecting conflicting finite negative numeric markers in the chosen decimal convention. Zero forms remain protected. Other configured markers take precedence over conversion. D12 conversion failures in measurements yield a single invalid issue. Preserve every raw string and keep per-cell statistics independent of other issues on the same record.
- [Criteria](../sdqc/outliers.py) use one sorted working list of finite values, zero-based ranks `(n−1)/4` and `3(n−1)/4`, and rational interpolation of the converted binary64 endpoints. Compute spread and both fences before conversion to finite binary64 results. Flag strictly outside the returned inclusive fences without tolerance or refitting. Manual ranges retain their note and replace automatic bounds. Report unavailable calculations on overflow, underflow to zero or collapsed distinct limits. Preserve computable intermediate evidence. Never substitute a range.
- Record each evaluated flag or pass separately from insufficient data, zero spread, disabled checking and numerical failure. Coverage divides evaluated by finite, with no fraction for a zero denominator. Primary row priority is INVALID, MISSING, NEEDS_REVIEW, VALID. Reconcile per-column counts with row-owned issues and distinguish affected records from total issues.
- [Statistics](../sdqc/statistics.py) accumulate integer numerators by power-of-two denominator, divide the exact sum by count and round the mean once. This controls overflow and cancellation after parsing. An unrepresentable nonzero mean has a limitation. Empty groups have no mean or extrema. Binary64 may still round the original token. Preserve raw values. For efficiency, unsigned ASCII integers of at most 308 digits are known finite during profiling. Longer integers still use the shared parser. This shortcut guarantees range only, with no extra precision claim.

### D16 · Completed results and local review

[Session](../sdqc/session.py) discards previous completions before each run. Its guarded accessor checks the accepted result object, generation, revision, source, dataset, profile and config objects, configuration digest and engine version. A replacement with identical bytes or a return to earlier settings requires a fresh run. The button key uses file generation and effective configuration identity so consecutive clicks work. The [review panel](../analysis_ui.py) uses text and native read-only tables. Ten-record and ten-issue limits apply only to presentation. Final filters, graphics, recommendations and outputs remain pending. See [verification](M3_VERIFICATION_REPORT.md).

## M2 implementation decisions · 15 December 2026

D10 and Q1–Q6 continue to apply. The sections below the current implementation notes retain earlier approvals and proposals.

### D11 · Intake and immutable representation

- [Source and Dataset](../sdqc/models.py) retain exact immutable bytes, SHA-256, exact headers and tuples of textual rows. Apply Q1 before decoding. Reject non-CSV extensions, empty payloads, invalid UTF-8 and NUL characters. Auto detects the BOM, while explicit encoding choices must match it. No repair or legacy encoding fallback.
- [Loader](../sdqc/loader.py) looks for unquoted comma, semicolon and tab in the logical header. Multiple choices, or a delimiter-free header with supported separators elsewhere, require confirmation. A file with no such separators is readable as a single column. A manual delimiter is authoritative. Inspect the preview since a wrong choice can produce an apparently valid single column.
- Strict `csv.reader` receives newline-preserving physical lines. An extra quote and width check rejects bare inner quotes and stops at column 101. Record 100,001 stops reading. The process-wide field ceiling is raised once when necessary so a legal large cell fits. Ignore no blank records. Reject whitespace-only and exactly duplicated headers. Case and surrounding spaces remain significant for non-empty names. Header-only tables have no observations.
- A Pandas table is constructed for the first ten logical records only. Row labels start at 1 and avoid collisions with the header. The preview never supplies classification inputs. A 20 MB cap does not bound the in-memory cost of millions of individual fields.

### D12 · Interpretation and profile evidence

[Reading options](../sdqc/validator.py) implement Q2 on temporary tokens. The case-sensitive defaults after trimming are `NaN`, `NULL` and `—` plus blanks. Override per column when necessary. Reject zero-valued markers. The file-wide decimal convention permits signed ASCII decimal numbers and optional base-ten exponents. Grouping and mixed punctuation are never repaired. Ambiguous forms need review. Infinities, NaN tokens outside configured missingness and overflow do not count as finite. Underflow to a spurious zero requires review. Float conversions may round long significands. Raw strings remain authoritative.

[Profiling](../sdqc/profiler.py) scans every record and uses the exact integer comparison `5 × finite ≥ 4 × present`. An empty denominator gives Undetermined and N/A. Recognizable ISO dates or clock times throughout take precedence, followed by identifier evidence such as fixed-width padded integers, ID labels supported by integers or repeated letter-and-digit code patterns. Unique values alone never imply identifiers. Otherwise apply the numeric threshold. Some numeric evidence below threshold gives Undetermined with review. Remaining columns default to Text/Category. Mixed formats, non-finite values and ambiguous notation are disclosed for review. ISO recognition does not establish ordering, unit, timezone consistency or suitability for interpolation. No name determines a scientific range.

### D13 · Configuration, invalidation and local transport

[Configuration](../sdqc/config.py) binds approved types, effective markers, decimal, measurement rules and notes, optional axis and exact required names to the source digest and dialect. Column order is retained, unordered marker and required sets are sorted for deterministic hashing. Measurements are opt-in. Q3 and Q6 reject missing requirements and inconsistent or incomplete ranges. No rule is evaluated yet.

[Session](../sdqc/session.py) is owned by one Streamlit session. Every replacement starts a new generation even if bytes match. A dialect change invalidates the table and its downstream profile and settings. Interpretation changes reprofile. Changed or rejected settings discard previous output references. Widget keys include the generation and structure version. No shared cache holds private data. The actual result-version check and export controls remain future work.

[Local configuration](../.streamlit/config.toml) binds loopback, disables telemetry, hides preview export controls and sets the disconnected-session TTL to zero. The transport allows 20 MiB for framing. Q1 enforces the exact decimal file limit separately. Streamlit 1.68.0 uses the installed Starlette 1.10.0 multipart parser. Before exposing uploads, the app sets the parser's process-wide memory threshold to the transport cap plus 1 MiB for framing. This avoids its smaller temporary-file rollover threshold. Recheck this integration when upgrading dependencies. There is no guarantee of instantaneous memory erasure, OS-level audit or protection from others with access to the same computer.

## D10 · Private continuous publication · 15 December 2026

M1 approved. The owner authorizes the [standing workflow](../AGENTS.md) for each explicitly approved milestone on private `Eng-Khairalah/scientific-data-quality-checker`, branch `main`. Review, test, check scope and privacy, stage and inspect, commit in English, immediately push each independent change and verify the remote SHA. This preserves reviewable history and separates local work from publication evidence. Keep unpublished commits on failure, disclose and reconcile without rewriting history. No global settings, watcher, background service or automatic milestone advancement. Historical restrictions below describe earlier approvals.

## Current record · M1 · 15 December 2026

The owner approved M0 and authorized M1 only. These six decisions supersede the options in the historical M0 review table, including its proposed treatment of unevaluated readings. The SRS is unchanged. M1 records the decisions and supplies examples. Enforcement and scientific verification belong to the indicated future milestones.

| Decision | Approved behavior | Rationale and trace |
|---|---|---|
| Q1 · File size · M2 | Accept at most **20,000,000 bytes** of source CSV including any BOM. Reject any excess before analysis. Keep the 100,000 logical data record and 100 column limits. | The exact byte count removes MB versus MiB ambiguity. Check the actual bytes even when a transport cap exists. FR-01, NFR-04, T15. |
| Q2 · Missingness · M2–M3 | Empty and whitespace-only cells are missing. Compare configured markers exactly and case-sensitively after trimming surrounding whitespace. Keep `NA` literal unless the researcher enables it. Zero can never be missing. Preserve all original strings. | Avoid erasing legitimate codes and zero readings or distorting conversion ratios. FR-03, FR-06, FR-08, BR-01–BR-03, T03–T04. |
| Q3 · Required columns · M2 | Only researcher-declared names are mandatory. Block analysis on absence, identify what is missing and offer to edit the requirement or replace the file. Never infer or invent a required field. | Required fields depend on the experiment. An actionable block avoids analyzing an incomplete requested schema. FR-04, FR-05, FR-21, T03. |
| Q4 · Evaluation coverage · M3–M4 | Distinguish evaluated and unflagged, evaluated and suspicious, and unevaluated finite readings. Report counts, coverage and why a criterion was unavailable or disabled. The general group retains all finite readings. Only evaluated, unflagged readings enter the second group or qualify as estimation sources. If none qualify, show count 0 and N/A statistics. | Absence of a flag cannot prove a test ran or establish scientific validity. FR-06, FR-10–FR-12, FR-17, BR-04, BR-06, T05, T08, T11. |
| Q5 · Estimation · M4 | Off by default. Explicit median opt-in needs ≥5 eligible readings. Interpolate only one isolated missing value between two adjacent eligible readings on a researcher-approved strictly increasing numeric or time axis. Never extrapolate, chain estimates or replace a reading just because it was flagged. Label each alternative estimate as an estimate, never a verified measurement. | Insufficient evidence can mislead researchers. Keep estimates independent of raw data, status and statistics. FR-16–FR-18, BR-01, BR-06, T10–T11. |
| Q6 · Manual bounds · M2–M3 | Require two finite numbers with lower ≤ upper. Accept both endpoints, including equality. Use the researcher's range instead of IQR for that measurement. Never infer definitive physical or scientific limits from names alone. | Explicit inclusive limits preserve domain intent without imposing a universal range. FR-06, FR-10, BR-04, BR-05, T06. |

For Q4 the sum of the three category counts must equal the finite count. The two statistical groups are retained. A row with no detected issue can still contain unevaluated readings. Report that limitation wherever the applicable criteria are shown.

## Historical M0 record

The original record below captures proposals at the time of M0. For current Q1–Q6 policy use the approval above.

**M0 · 15 December 2026 · Awaiting owner review**

[SRS v1.0](SRS.md) governs requirements and acceptance. The [Master Prompt](MASTER_PROMPT.md) governs engineering and milestone gates. [Traceability](TRACEABILITY.md) defines the checks. [Implementation status](IMPLEMENTATION_STATUS.md) records evidence and the delivery plan.

The owner has approved variable schemas, file-specific settings, separate recommendations and preservation of original data (SRS §11.3). The following baseline includes proposed SRS defaults. They are reviewable engineering choices, never universal scientific rules. D01–D09 describe planned behavior. The final section separates interpretations requiring review from specified rules. No behavior has been implemented.

## D01 · Local architecture and scope

Use one local Python process with Pandas for tabular calculations, Streamlit for workflow and session state, Plotly for charts and Pytest for verification. Prefer the detected Python 3.11 interpreter if compatible. In M1 create an isolated project `.venv`, verify imports and startup and pin the working dependencies in `requirements.txt`. Do not install into the existing Conda environments or change global settings.

| Planned boundary | Responsibility and dependency direction |
|---|---|
| `app.py` and `.streamlit/config.toml` | English UI, input, explicit analysis action, safe errors, session lifecycle and downloads. Bind to `127.0.0.1` and disable usage telemetry. |
| `sdqc/models.py` | Typed, read-only snapshots and stable logical record and column identities shared by the core and its consumers. |
| `sdqc/loader.py` → `profiler.py` → `config.py` | Strict byte and record checks, raw dataset, explainable profiles and approved settings. Reparse or reprofile when the inputs to those steps change. |
| `sdqc/analyzer.py` | Call `validator.py`, `outliers.py` and `statistics.py` to derive issues, rows, indicators and groups. Complete these before calling `recommendations.py`. |
| `sdqc/visualization.py` and `reporting.py` | Consume the same completed result for chart series, annotated CSV and standalone HTML. No independent issue detection or statistics in views. |
| `data/samples/`, `tests/`, `scripts/benchmark.py`, `docs/` | Synthetic fixtures, checks, repeatable timings and evidence. Create each file at its milestone. |

Keep Streamlit out of the domain. Use small typed functions and explicit boundary errors. Exclude logins, multi-user features, databases, separate APIs or backends, cloud storage, AI/ML, Excel/PDF input, editing, deletion, automatic repair and imputation. Extra charts, themes and native PDF generation are optional. Browser printing of HTML suffices for the planned release.

## D02 · Data contract and session lifecycle

- `Dataset` retains immutable upload bytes, display filename, byte length, SHA-256, exact headers, ordered textual cells and 1-based logical record numbers. Column positions remain stable even if display labels look similar. Derived numeric arrays and masks are separate. Treat the raw table as read-only throughout.
- `ColumnProfile` records proposed and approved types, numerator, denominator, ratio and evidence. `AnalysisConfig` freezes encoding, delimiter, decimal convention, markers, types, measurements, required columns, axis, per-column rules and sources, and estimation choices.
- `AnalysisResult` references the source snapshot and includes approved config, profiles, effective criteria and availability, numeric series, `QualityIssue` entries, `RowResult` entries, indicators, `ColumnStatistics` groups, separate `Recommendation` entries, engine version and analysis time with time zone. Refer to raw values by stable coordinates where practical. Keep issues and notes in deterministic record and column order.
- Identify a result by current upload generation, source digest, digest of a canonical typed config and engine version. Use stable serialization, preserving meaningful order and sorting unordered sets. Keep session identity and timestamps out of analytical calculations. Same bytes, settings and version must reproduce classifications, statistics and recommendations.
- On replacement or removal clear file-specific state, widgets and downloads, even for identical bytes. On parse changes rebuild from bytes. On marker or decimal changes refresh profiles and review dependent settings. Any analysis-setting change, failed run or incomplete run blocks old exports. Enable both downloads only after a successful current run and recheck identity on download. Display-only filtering never changes totals or exports.

## D03 · Strict CSV intake and preservation

Accept one CSV per session. Check extension, size and structure before analysis. Show filename and size. Apply the SRS limits of **20 MB**, **100,000 logical data records** and **100 columns** inclusively. Check bytes before decoding, width at the header and count while reading. Stop on the first excess. Keep transport limits consistent with the approved byte definition. See Q1.

Decode strictly as UTF-8 or UTF-8 with BOM. Preserve the BOM in the source bytes and consume it as a signature during decoding. Try comma, semicolon and tab with quote-aware parsing. Prefer the standard library CSV reader with strict quote and width checks, including explicit checks where the reader would tolerate malformed input. Validate the entire chosen interpretation. Ambiguity requires manual selection and revalidation. Do not rescue malformed multi-column data by silently treating it as a single column. Allow genuine single-column files with explicit confirmation when dialect evidence is inconclusive.

Reject empty files, empty or whitespace-only headers, duplicate headers, malformed quotes and records with inconsistent widths. Proposed header comparison uses exact decoded text, preserving case and spacing. Warn about lookalike labels. Treat a physical blank record with no fields as a structural error. A correctly shaped record of empty fields is data. Keep escaped quotes, quoted delimiters and embedded newlines. Record 1 follows the header even when fields span physical lines. A header-only file gets a no-measurements message and a route to upload another file.

Construct the raw table only after structural checks. Disable automatic NA recognition, type coercion, header rewriting and row skipping. Show dimensions and a limited, clearly labeled preview. Retain `001`, `NA`, whitespace and formula-like strings literally. Give safe errors with a logical location when known and a recovery action. Never include a traceback, private path or uploaded content in diagnostic logs.

## D04 · Dynamic schema and numeric interpretation

1. Profile every column across the full dataset. Test missingness first for **all** columns. Empty and whitespace-only cells are missing. The baseline markers include `NaN`, `NULL` and `—` according to column settings. Review `NA` explicitly. Zero is a reading. Keep raw text unchanged. See Q2.
2. For profiling and later measurement validation, use the same numeric conversion. Propose a trimmed token with optional sign, decimal point or comma as selected for the file, and optional base-10 exponent. Require a digit, reject grouping, embedded units and mixed decimal conventions. Never guess a locale. Exclude non-finite conversions. A decimal comma inside comma-delimited data needs valid CSV quoting. Block conflicting settings and disclose unsupported or ambiguous representations.
3. Compute `finite conversions / non-missing cells`. Show counts, ratio, proposed type and reasons. An empty denominator yields **undetermined** and N/A. At **≥80%** propose numeric unless identifier or temporal evidence intervenes. Below 80% with some finite values, highlight for review. With no numeric or other evidence propose text/category.
4. Propose date/time for consistent, unambiguous calendar or timestamp forms. Repeated fixed-width zero padding, code patterns or an identifier-like label with supporting value evidence suggest identifiers. A name, unique values or increasing numbers alone cannot establish a type, unit or time order. Surface conflicting hints for review. Never silently map numeric dates, identifiers or row indices to measurements.
5. Allow explicit type overrides, measurement selection, optional numeric/time axis and optional required-column list. Validate referenced columns, type compatibility and rule conflicts. Report absent columns only against the supplied reference. Never synthesize them. Without approved measurements retain preview, type review and missing checks, and explain unavailable statistics and charts.

## D05 · Classification and outliers

Apply the following sequence per column. One cell cannot be both missing and invalid.

1. Record missing cells under D04. In approved measurements only, classify remaining non-numeric or non-finite values such as `Inf` as invalid. Ordinary text in a text column is allowed. Whitespace around a successfully parsed number is no error.
2. Select one mode per measurement. **Automatic** is the default. **Manual** replaces IQR and retains supplied source or note. Reject reversed or non-finite bounds and conflicting modes. **Disabled** skips outlier checks only. Never derive physical limits from names, units or a distribution.
3. For automatic mode use all finite readings in that column once. Require **n ≥ 8**. In ascending order use zero-based position `(n − 1)p` with linear interpolation between adjacent ranks at `p = 0.25` and `0.75`. Set `IQR = Q3 − Q1`. Require **IQR > 0**. Use `[Q1 − 1.5 × IQR, Q3 + 1.5 × IQR]`. Never trim and recompute. If unavailable, give the reason, flag nothing automatically and offer manual bounds.
4. Compare unrounded finite readings. Both endpoints are accepted. Flag only `x < lower` or `x > upper` as suspicious. Record mode, actual bounds, reason, raw value and location. A flag calls for review. Keep the observation. Surface numerical overflow or unusable criteria explicitly.
5. Preserve every issue. Assign one primary row status using **INVALID > MISSING > NEEDS_REVIEW > VALID**. VALID means no issue detected under the applied rules. Show missing counts by column and overall, separate cell counts by category, unique affected rows and valid rows. Status totals must equal the number of records.

## D06 · Statistics and scientific interpretation

For each approved measurement, compute count, mean, minimum and maximum separately for all finite readings (including suspicious values) and the unflagged subset. Exclude missing and invalid cells and all suggested values. Membership is per cell, so an issue in another column cannot remove a usable reading. Show sample sizes and N/A for unavailable statistics in empty groups, with zero observations disclosed. Keep full precision for decisions and round only for display. Label evaluated, unavailable and disabled criteria distinctly. See Q4 for interpreting an unevaluated group.

## D07 · Independent recommendations

Only a completed analysis supplies evidence. Reference the issue and show record, column, original value, issue type, optional proposed value, method, rationale and limitations. Allow separate informational formatting notes. Never feed a suggestion back into another calculation, row status, issue counter, raw or annotated table. No apply control or editable cells.

| Evidence and user choice | Action |
|---|---|
| Unambiguous numeric formatting under selected settings | May show trimming or decimal normalization preserving numeric meaning. No guessing separators or rewriting identifiers. Keep optional formatting notes outside error counts. |
| Missing or non-numeric measurement, estimates off | Default to source review with no numeric value. |
| Median explicitly selected | Require at least **5 unflagged** usable readings from the same measurement. Use the middle value or mean of the two middle values. Exclude the target, flagged readings and estimates. |
| Interpolation explicitly selected for an ordered series | A missing target must lie strictly between two valid measured points on an approved increasing numeric/time axis. Use `yL + (yR − yL) × (x − xL) / (xR − xL)` with consistent elapsed units. No extrapolation, sorting to force order or chaining. See Q5. |
| Suspicious reading, ambiguous formatting, failed prerequisites or unsafe calculation | Explain the limitation and recommend checking the source, instrument or units. Leave the alternative absent. Never replace an outlier with a mean or switch methods silently. |

Clearly label every estimate as an estimate with its supporting evidence. A proposed value never establishes a true measurement.

## D08 · Presentation, export and privacy

- Guide users through Upload & Preview, Column Profile & Settings, Overview, Issues & Statistics, Visualizations, Correction Recommendations and Export. Offer clearly labeled synthetic samples. Cover empty, loading, stale, successful and error states, keyboard use, readable contrast, text status labels and narrow screens.
- Show read-only row statuses and filter issues by column, status and type. Show record, raw value and reason. Filter the separate, manually copyable recommendation section by issue type and method.
- Plot finite measurements in original order against logical record number or the approved numeric/time axis. Keep gaps for invalid or missing readings or unusable coordinates. Never connect across gaps or substitute zero. Use both color and marker shape for suspicious values. Show effective bounds. Disclose any display sampling without changing totals.
- Annotated CSV uses UTF-8 with explicit CSV quoting and a declared dialect. Preserve every original logical field, header and position. Append only `SDQC_Status` and `SDQC_Reasons`. For each collision choose the first free suffix `_2`, `_3`, … against original and already allocated names, conservatively comparing case-insensitively. Disclose chosen names. Include all reasons without alternatives. Warn before download that spreadsheets may execute formula-like text. Do not prefix or alter cells.
- Standalone HTML includes file identity and structure, analysis time, engine version, profiles, settings, effective criteria and availability, indicators, statistics, issue details, separate recommendations and limitations. Escape all untrusted strings including filenames, headers, rule notes and recommendations. Use a static, locally printable document without active content or remote assets.
- Treat all input as data. Keep upload and generated outputs in session memory until an explicit download. No shared private caches, automatic disk persistence, source logging, telemetry, external analytics, remote fonts, CDNs or outbound runtime requests. Use safe text rendering and non-sensitive errors with a return to settings or upload. Never publish private data.

## D09 · Verification and performance policy

Use independently calculated fixtures, exact string and count comparisons and appropriate absolute or relative tolerance **1e-9** for numeric tests. Never use test tolerance to change an inclusive decision boundary. The target is **10,000 records × 20 columns within 5 seconds** excluding upload and rendering on a documented machine. There is no runtime promise at the input limits. The [verification plan](TRACEABILITY.md#performance-protocol) defines the proposed timed phases and evidence. Record missed targets explicitly.

## Owner review and engineering risks

No item below prevents isolated setup or synthetic fixture design in M1. Confirm consequential choices with the owner before implementing the affected behavior. Record the outcome here. A change to the SRS itself needs explicit approval.

| Item and decision point | Proposed interpretation | Alternative and consequence |
|---|---|---|
| Q1 · M2 · 20 MB | Use 20,000,000 source bytes, including any BOM. Accept equality. | 20 MiB permits 20,971,520 bytes. The UI, transport and core must agree on the advertised cutoff. |
| Q2 · M2 · Marker collisions | Match configured tokens exactly after trimming, case-sensitive. Keep `NA` literal until approved per column. Reject markers conflicting with zero. | Case-insensitive matching or treating `NA` as missing by default changes text categories, conversion ratios and counts. |
| Q3 · M2 · Missing required column | Block analysis with a named schema discrepancy until the user revises the reference or file. | An acknowledged warning permits analysis of an incomplete experiment. Never create missing cells for an absent column. |
| Q4 · M3/M4 · Unevaluated rules | If disabled or unavailable, show all finite readings as unflagged with an explicit “not evaluated” qualification. Require an evaluated criterion for estimate donors pending confirmation. | Mark the second group unavailable or allow unscreened donors with disclosure. The choice affects comparisons and estimates for small samples. |
| Q5 · M4 · Estimate eligibility | Median for missing or non-numeric targets. Interpolate only an isolated missing cell on a complete, strictly increasing approved axis with adjacent finite unflagged neighbors. Abstain on non-finite tokens. | Allow runs of missing values between measured endpoints or widen eligible invalid targets for median. Broader eligibility changes the assumptions and risk of misleading estimates. |
| Q6 · M2/M3 · Domain range | Require two finite endpoints and allow equal endpoints, since only reversed bounds are prohibited. | One-sided limits need explicit UI and reporting conventions. Rejecting equality would preclude exact-value ranges. |

Watch for biased profiles when most readings are malformed, scientifically genuine extremes, loss of precision at numeric limits and oversized issue lists. Show the evidence and allow review. Exercise extreme numbers and dense issue loads before release. At the shape limits up to ten million cells may need attention. Reuse raw coordinates, page presentation and measure memory pressure. Fail clearly on incomplete analysis or export, never truncate evidence silently.
