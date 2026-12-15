# Synthetic recommendation checks

Keep the [original guide](README.md) and four earlier inputs unchanged. Use **Upload CSV** for [recommendation_examples.csv](recommendation_examples.csv). This synthetic test input is separate from the four bundled menu choices. It assumes no physical units or continuity beyond the stated examples.

Select a decimal point and default missing markers. Keep `SampleID` as an identifier. Override `Odd` to Numeric. Approve only Odd, Even, Series and Precision as measurements. Apply inclusive manual bounds [0, 5], [0, 32], [0, 40] and [−50, 50] respectively. Use Step for the numeric axis or ObservedAt for the temporal axis. The latter uses explicit UTC offsets.

| Case | Independent expectation |
|---|---|
| Disabled | Seven issue reviews and three whitespace notes. Four missing cells, two invalid cells and one flag. Four affected rows (2, 6, 7, 8). No estimates. |
| Median on Odd | Donors 1 through 5 give 3 for row 7 and the text Error in row 8. Row 6 remains a review of 99. |
| Median on Even | Six donors give (4 + 8) / 2 = 6 for each of rows 7 and 8. Neither estimate supplies the other. |
| Linear on Series with Step | At row 2, 20 + (24 − 20) × (12 − 10) / (14 − 10) = 22. |
| Linear on Series with ObservedAt | The target is one second into a four-second interval. Expect 20 + 4 × 1 / 4 = 21. |
| Linear on Even | Consecutive missing values and the endpoint have no eligible pair. Abstain for both. |
| Formatting | Retain `001` and the original text. Trim only the outer whitespace in rows 1, 3 and 4 of Precision. Preserve all digits. The ambiguous token `1,234` gets no alternative. |

Additional deterministic in-memory fixtures in [interpolation tests](../../tests/test_interpolation.py) cover duplicate and decreasing positions, missing and invalid coordinates, timezone mismatch, temporal precision and flagged or unevaluated neighbors. [Median tests](../../tests/test_median.py) include four donors, zero spread, disabled checking, extreme values and an estimate colliding with a configured marker. [Formatting tests](../../tests/test_formatting.py) include comma decimals and a padded flagged reading.
