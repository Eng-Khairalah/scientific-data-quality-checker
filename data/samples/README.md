# Synthetic CSV sample guide

All four files are fixed, hand-authored inputs. No random generator or external data is needed. These **expected outcomes** are calculated by hand for future analysis tests. M1 only reads the original fixtures and checks their structure and text. No analysis engine is active.

Use UTF-8, comma delimiters, double-quoted fields, a decimal point and a header. Match configured `NaN`, `NULL` and `—` case-sensitively after trimming. Empty or whitespace-only cells are missing. Keep zero and literal `NA`. Preserve raw text. Estimates are off. Only the listed measurements are approved. The bounds below apply exclusively to these examples.

| File | Records | Expected valid / affected rows | Expected missing / invalid / suspicious cells |
|---|---:|---:|---:|
| [SRS reference](srs_reference_example.csv) | 4 | 1 / 3 | 1 / 1 / 1 |
| [Physics](physics_measurements.csv) | 8 | 8 / 0 | 0 / 0 / 0 |
| [Environment](environmental_observations.csv) | 10 | 7 / 3 | 1 / 1 / 1 |
| [Integrity](data_integrity_cases.csv) | 6 | 3 / 3 | 2 / 2 / 1 |

Statistics below use the order **(count, mean, minimum, maximum)**. The first group covers all finite readings, the second covers only evaluated, unflagged readings. Evaluation covers all finite readings under these specified settings. The automatic criterion uses linear quartiles on all finite readings once.

## A · SRS reference example

[Specification §7.2](../../docs/SRS.md) supplies the three input columns. Status is derived and therefore absent from the CSV. Approve `Signal` alone with manual inclusive bounds [0, 100]. Use `Time` as a numeric axis and keep `Temperature` as context. No units are assumed.

| Logical row | Signal | Expected primary status | Reason |
|---:|---|---|---|
| 1 | 24.1 | VALID | Inside the manual range |
| 2 | — | MISSING | Configured em dash |
| 3 | Error | INVALID | Non-numeric text |
| 4 | 420 | NEEDS_REVIEW | Above 100 |

Signal gives (2, 222.05, 24.1, 420) from `(24.1 + 420) / 2` and (1, 24.1, 24.1, 24.1) after screening. Rows 2–4 call for source review with no numeric alternatives.

**Separate coverage check for Q4.** Switching to automatic IQR would leave two finite readings unevaluated because eight are required. General statistics would stay the same. The evaluated, unflagged group would have count 0 and N/A summaries. Neither reading could support an estimate.

## B · Physics measurements

A synthetic spring loading experiment uses `Elapsed_s` as the numeric axis in seconds. Approve `Extension_mm` in millimetres and `Force_N` in newtons with automatic IQR. Each column has exactly eight finite readings. The two equally spaced sequences give the following expectations.

| Measurement | Q1 / Q3 | IQR | Inclusive limits | Both groups |
|---|---|---:|---|---|
| Extension_mm | 3.5 / 10.5 | 7 | [−7, 21] | (8, 7, 0, 14) |
| Force_N | 0.875 / 2.625 | 1.75 | [−1.75, 5.25] | (8, 1.75, 0, 3.5) |

Every row is expected to be VALID. Both zero readings at the start are real numerical values.

## C · Environmental observations

Treat `ObservationID` as an identifier, `ObservedAt` as a UTC time axis and `Habitat` as a text category. Approve only `AirTemp_C` (degrees Celsius) with automatic IQR.

- Row 4 has an empty field (MISSING). Row 6 contains `Error` (INVALID). The eight finite values are 10 through 16 and 32.
- Q1 = 11.75 and Q3 = 15.25 give IQR = 3.5 and inclusive limits [6.5, 20.5]. Only row 10 (32) needs review. The other seven rows are VALID.
- The finite sum is 91 + 32 = 123. Expect (8, 15.375, 10, 32) and (7, 13, 10, 16). A suspicious reading warrants investigation, never automatic replacement.

## D · Data integrity cases

Preserve `SampleID` as a zero-padded identifier, `Group` as a category and `Note` as text. Approve `Offset_mV` (millivolts) with [−2, 3.5] and `Current_mA` (milliamperes) with [1, 5]. Use inclusive manual bounds.

- Rows 1–3 are VALID. Preserve `0001`, literal `NA`, zero, the negative endpoint, the spaces in `" 3.5 "`, a quoted comma, Unicode `Δ` and `°C` and the decoded note `Probe "A"`. Formatting whitespace has no effect on issue counts.
- Row 4 is INVALID because of `Inf`. Row 5 is INVALID with two issues, `-Inf` and three spaces in the current field. Its quoted note spans two physical lines and belongs to one record.
- Row 6 is MISSING with two issues, the em dash and a suspicious current of 9. Five cell issues affect only three rows.
- Offset gives (3, 0.5, −2, 3.5) in both groups. Current gives (5, 3.8, 1, 9) and (4, 2.5, 1, 4). Count the finite current in row 4 even though the offset is invalid.
