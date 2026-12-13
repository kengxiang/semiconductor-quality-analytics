# Data model and KPI definitions

## Data dictionary

| Model table | Grain and key | Columns and types |
|---|---|---|
| `lots` | One valid test lot per `lot_id` | `lot_id`, `line`, `product_id`, `shift`, `dq_status` are text. `test_date` is a date. `units_tested` and `units_failed` are whole numbers. Every imported row has `dq_status = Valid`. |
| `lot_defects` | One defect count per `lot_id` and `defect_code` | Both keys are text. `defect_count` is a positive whole number. Source rows for excluded lots are available through an exception query. |
| `customer_complaints (2)` | One complaint per `complaint_id` | `complaint_id`, `lot_id`, `defect_code`, `status` are text. `complaint_date` is a receipt date. `days_to_close` is a nullable whole number, populated for closed complaints. |
| `dim_product (3)` | One row per `product_id` | `product_id`, `product_name`, `product_family` are text. `target_yield_pct` is a decimal in percent units such as 98.5. |
| `dim_line (2)` | One row per `line_id`, with unique `line_name` | `line_id`, `line_name`, `area` are text. The relationship uses the normalized line name. |
| `dim_defect (2)` | One row per `defect_code`, with unique `defect_name` | `defect_code`, `defect_name`, `defect_category` are text. |
| `Date` | One day per `Date`, 2025-01-01 to 2026-09-30 | `Date` is a date. `Year`, `MonthNumber`, `YearMonthSort` are integers. `YearMonth` is text in YYYY-MM format. |
| `ComplaintDate` | One day per `Date`, 2025-01-01 to 2026-12-31 | `Date` is a date. `Year` is an integer. `YearMonth` is text in YYYY-MM format. |

## Verified relationships

Each business relationship below is active, one-to-many and single direction from left to right. The PBIX also stores one active, single-direction, many-to-one system relationship from `ComplaintDate[Date]` to a hidden auto date table. The calendar relationships below were confirmed directly in the embedded relationship metadata, including rows omitted by PBIXRay’s simplified relationship view. No inactive relationships or competing active filter paths were found.

| One | Many |
|---|---|
| `dim_product (3)[product_id]` | `lots[product_id]` |
| `dim_line (2)[line_name]` | `lots[line]` |
| `Date[Date]` | `lots[test_date]` |
| `lots[lot_id]` | `lot_defects[lot_id]` |
| `dim_defect (2)[defect_code]` | `lot_defects[defect_code]` |
| `ComplaintDate[Date]` | `customer_complaints (2)[complaint_date]` |
| `dim_defect (2)[defect_code]` | `customer_complaints (2)[defect_code]` |
| `lots[lot_id]` | `customer_complaints (2)[lot_id]` |

Use `Date` for test cohorts and `ComplaintDate` for receipt trends. A production-date, product, shift or line filter can reach complaints through the lot relationship. Receipt-date selections do not reach production. The line slicer on Customer Quality and the lot attributes on Investigation Details depend on the lot relationship. Keep it active and keep production-date controls scoped to production pages. Defect selections filter defect and complaint facts. They leave the tested-unit denominator at the selected production volume.

The lots-to-defects relationship has multiple defect rows per lot and the complaints relationship may have multiple complaints per lot. Aggregate production directly from `lots`, complaint records from the complaint table and defects from `lot_defects`. Joining all three detail tables into one extract can multiply rows. Two complaints lack a valid lot match. Both remain part of the receipt totals, while a named-line selection excludes them.

## Existing measures

| Measure | Definition and audit result |
|---|---|
| Units Tested | Sum of valid-lot units tested. Whole-report benchmark 9,490,130. |
| Units Failed | Sum of valid-lot failed units. Benchmark 142,391. |
| Yield % | (Tested minus failed) divided by tested. 98.499589%. |
| DPPM | Failed units per million tested. 15,004.114801. |
| Target Yield % | Sum of lot units tested times the product target divided by total units tested, converting from percent to fraction. 98.309551%. The build guide supports volume weights. The simple eight-product mean is 98.3125%. |
| Yield vs Target (pp) | Actual minus target times 100. +0.190037 percentage points. |
| Yield Previous Month % | Yield under the preceding month date context via DATEADD. March 2026 reference is February's 98.456900%. January 2025 has no prior production in the calendar. |
| Yield MoM Change (pp) | Current minus previous yield in points. March 2026 is −0.238979 pp. Returns blank when either yield is missing. |
| Yield Gap Color | Gray for missing, red for below target and green for zero or above. Expected red for Line C and green for Line B. |
| Defect Count | Sum of eligible lot–defect counts. 142,391. |
| Defect Share % | Count divided by total over selected defect names. Wire bond lift is 26,707 / 142,391 = 18.7561% with all names selected. |
| Pareto Cumulative % | Running share over selected defect names ranked by descending count, including all names tied at the current count. Top three total 76,971 (54.0561%). The final category reaches 100% when a positive count exists. |
| Pareto 80% Reference | Constant 0.8. |
| Defect DPPM | Recorded defect count per million tested. At all defects this equals 15,004.114801 in the synthetic snapshot, while a defect slice uses its own numerator. Label as defects per million tested. |
| Complaint Count | Distinct complaint IDs received. 60 across the full snapshot. |
| Avg Days to Close | Mean closure duration under the selected status intersected with Closed. 20.6364 days across 44 cases. |
| Open Complaints | Distinct complaints under the selected status intersected with Open. 16 across the full snapshot. |
| Closed Complaints | Distinct complaints under the selected status intersected with Closed. 44 across the full snapshot. |

A separate Closed Complaints measure is absent from the baseline. The audited copy adds it and retains the status chart. The corrected complaint status counts use intersecting filters and display zero for empty counts. The closure average stays blank in slices with no closed cases, and the month-on-month yield change stays blank when either yield is missing.

Source observations and saved DAX expressions were verified offline. Power BI Desktop returned true for all 15 numeric and filter-context assertions. The [Desktop tests](DESKTOP.md) show how to reproduce the engine and visual results.
