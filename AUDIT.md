# Project audit and completion assessment

## Initial baseline

The audit started from an existing PBIX and two candidate source bundles. A source-to-cache comparison identified the authoritative six CSVs included in this repository. The other bundle has the same production, defect and dimension data, but 13 open and 47 closed complaints. The matching version has 16 open and 44 closed complaints.

The baseline SHA-256 is `aeeefdaf9c7b6dafe925cdc9c53b663744be0342f98636601e63212d20ffa846`. The Power BI archive contains 26 visual definitions across four populated pages, five page entries, 17 measures, eight visible model tables, and two system calendar tables. Report, model and M findings come from the embedded definitions. Calculations were reproduced independently from the source CSVs. The functional matrix identifies checks executed in Power BI Desktop.

## Business requirements

| ID | Requirement | Baseline evidence and scope |
|---|---|---|
| BR-01 | Track production yield and target by period, line, family and shift. | Overview has six KPIs, a monthly actual/target chart, line and family gap charts, and four slicers. |
| BR-02 | Identify which defect types and lines contribute to production losses. | Defect Investigation has a descending Pareto with an 80% line, line-level defect rates and mix, and monthly rates by defect. The historical guide also calls for a selected-line actual-yield trend and absolute monthly defect mix. Those exact views are absent on this page. Overview and the existing defect trend support the current investigation workflow. |
| BR-03 | Track complaint intake, status and resolution using receipt dates. | Customer Quality has receipt-month, status and defect charts and a production line slicer. Its separate receipt calendar is active. |
| BR-04 | Trace complaints to their lot and production line when eligible. | Investigation Details binds complaint ID, lot ID, test date, receipt date, defect, status and line. No drill-through fields or page binding exist in the supplied report. |
| BR-05 | Make preparation and validation repeatable. | Power Query contains staging, exception and reconciliation queries. The supplied sources, validation script and setup instructions support reproducibility. |

The older build guide also proposed an SPC page and an AI opportunity register. The current report and user brief prioritize the four-page quality and complaint workflow. The staged AI template, two versions of the SPC script and the generated flag CSV were reviewed as historical materials. The PBIX does not import flags into `lots`, expose an SPC page or report anomaly KPIs. Those experiments are excluded from this completion assessment.

## Prioritized issue list

| ID | Severity | Verified baseline finding | Disposition |
|---|---|---|---|
| I-01 | High | Original CSV locations depended on a local extraction folder. The other source bundle gives materially different complaint KPIs. | Packaged the matched CSVs, switched file readers to `DataFolder`, and successfully refreshed from the relocated source folder. |
| I-02 | High | Two valid complaint IDs reference excluded lots. A named line filter excludes them, and there is no named unassigned slicer option. | Preserve all 60 in the full receipt population and retain the existing complaint exception query. Report the gap as 58 assigned plus 2 unassigned. Do not invent a line value. |
| I-03 | Medium | Open Complaints and Avg Days to Close replace an incoming filter on the complaint status column. A line with no open complaints renders a dash. | Updated both measures with intersection semantics. Open Complaints now returns 0 when there are no open cases, and closure duration stays blank when a slice has no closed cases. |
| I-04 | Medium | Yield MoM Change guards a blank previous yield only. A no-production current slice with a valid prior period can report a false decline. | Guarded both current and prior yield. |
| I-05 | Medium | Baseline complaint measures have no dedicated closed count. | Added Closed Complaints. The status chart remains the graphical breakdown. |
| I-06 | Medium | Saved Line D selections on three pages can be mistaken for an all-lines view. The report opens on the details page. | Cleared the synchronized line filter and set Quality Overview as the landing page. Verified both settings in the saved PBIX. |
| I-07 | Medium | The table name and visible rate label both say Defect DPPM. The numerator is recorded defects, while the overview uses failed units. | Documented both denominators and numerator grains. Review where the visual title should say “Defects per million tested.” |
| I-08 | Low | Blank Page 1 is visible. The report has no drill-through or dedicated reset bookmark. | Hid Page 1 in reader view. Verified per-slicer reset. Investigation Details remains accessible as a tab. |
| I-09 | Medium | The Overview family chart title says “Production Yield” while its value is the gap to target. | Renamed the chart “Yield vs Target by Product Family (pp)” and checked the saved title and original field binding. |

## Data validation

| Check | Executed result |
|---|---|
| Source numeric and date types | Dates parse as ISO dates. Quantities and closure times parse as whole numbers. Product targets parse as numeric percentages. Imported types match the model dictionary. |
| Lot duplicates and required values | 3,256 raw rows. 45 exact duplicate rows removed. Standardization introduced zero additional duplicates. Remaining 3,211 lot keys are unique. |
| Lot exceptions | 48 rows are missing units failed. Six rows have failed units greater than tested. Zero nonpositive tested values and zero negative failed values. 3,157 valid lots remain, with zero missing required values. |
| Line, product and defect dimensions | 6 lines, 8 products and 8 defect codes. Unique keys and no missing dimension values. Raw line and shift spelling variation normalizes to six known lines and Day/Night. |
| Lot defects | 22,857 source rows at lot/code grain. No duplicates, missing fields, nonpositive counts, unknown codes or unknown raw-lot IDs. 384 rows belong to excluded lots. The 22,473 eligible rows reconcile by lot and in aggregate. |
| Defect reconciliation | 142,391 recorded defects and 142,391 failed units. Zero per-lot mismatches. The source does not contain unit-level event IDs. |
| Complaints | 60 distinct IDs, 44 closed and 16 open. Open cases have blank closure days. Closed duration is 3–39 days. No invalid matched receipt order or unknown defect key. |
| Complaint-to-lot integrity | Exception `CC024 → LOT00369` is Closed, 26 days. `CC030 → LOT02708` is Open. Their IDs exist in raw lots but fail the valid-lot join. The exception query is a left anti join. |
| Calendars | 638 production calendar days and 730 receipt calendar days are unique and contiguous. All in-scope fact dates are covered. |
| Source-to-cache | Six imported source tables matched row for row after reproducing M cleaning and eligibility filters. |

`Data_Quality_Exceptions`, `Defect_Exceptions`, `Complaint_Exceptions` and `Reconciliation_Check` are stored as Power Query expressions. The PBIX caches the report-facing model tables. The exception results above were reconstructed from the raw CSVs. The independent script has strict type, key, validity and coverage checks, emits lot/complaint exception IDs, and optionally verifies the cached rows.

## KPI and DAX verification

The [model reference](MODEL.md) covers every baseline measure and filter relationship. Benchmarks below use the Python validator. All 17 baseline measures were inspected in the PBIX. In the corrected model, the [Desktop regression query](regression.dax) returned 15 of 15 true checks and an eight-row Pareto result ending at 1.00. The ranking, individual shares and cumulative trace matched the independent calculations at displayed precision.

| Slice | Tested | Failed | Yield | Target | DPPM |
|---|---:|---:|---:|---:|---:|
| All | 9,490,130 | 142,391 | 98.4996% | 98.3096% | 15,004.11 |
| Line C | 1,590,737 | 29,209 | 98.1638% | 98.3294% | 18,361.93 |
| Line D | 1,691,768 | 26,160 | 98.4537% | 98.3286% | 15,463.11 |
| IGBT | 2,367,209 | 51,560 | 97.8219% | 97.7509% | 21,780.92 |
| Night | 4,262,023 | 67,839 | 98.4083% | 98.3221% | 15,917.09 |
| March 2026 | 459,800 | 8,194 | 98.2179% | 98.3649% | 17,820.79 |

Defect-only selection D04 (solder voids) gives 24,363 occurrences and 2,567.19 per million with the production denominator held at 9,490,130. The source category counts are 83,332 Mechanical, 47,229 Electrical and 11,830 Visual, summing to the full defect population. In March 2026, 5 complaints were received on the receipt calendar. Selecting that receipt month left tested volume unchanged. Empty production slices have no yield rate. Count measures can show blank or zero depending on the explicit DAX definition.

## Functional tests

| Test ID | Functionality | Procedure | Expected result | Actual result / status | Evidence |
|---|---|---|---|---|---|
| FT-01 | Quality Overview wiring | Read bindings for production date, line, family, shift and KPI cards. | Four slicers scoped to production and six production metrics. | Pass, saved configuration. | Page definition and model relationships. |
| FT-02 | Overview slicers, cards and trends | Select IGBT, Night and the 28 February–30 September 2026 range separately, clearing each selection. Check Line C with the engine query. | Cards and trend follow the selected cohort. | Pass. IGBT showed 2,367,209 tested and 51,560 failed. Night showed 4,262,023 and 67,839. The date range showed 3,164,601 and 46,636. The Line C engine check returned true. | Desktop interactions, independent CSV calculations and engine query. |
| FT-03 | Defect Pareto, defect mix and interactions | Select Line C in the rate chart, clear the selection, then choose Solder voids in the defect slicer. Inspect the separate Pareto query. | Card, ranked counts and distribution respond. Cumulative trace ends at 100%. | Pass. Line C displayed 29,209 and changed the ranking and mix. Solder voids displayed 24,363 and its single-defect Pareto reached 100%. Clearing restored 142,391. The full Pareto query ended at 1.00. | Desktop chart click, defect slicer and DAX Query View. |
| FT-04 | Customer Quality cards and trend | Open with baseline Line D. | Eight complaints, all closed, average 21.125 days. | Pass. Eight displayed, Closed bar 8, average 21.13. The baseline Open card rendered a dash. | Desktop rendering observed before measure edits. |
| FT-05 | Complaint status cross-filter | Select Open in the status chart with line cleared, then Closed. | Closure average is blank for Open. Open count is 0 under Closed. | Pass. Open showed 16, 16 open and a blank mean. Closed showed 44, zero open and 20.64 days. Peer charts highlighted the corresponding observations. | Desktop clicks and both regression query status cases. |
| FT-06 | Details | Open Investigation Details, scroll to unmatched rows and verify row grain. | Complaint ID and lot attributes render per complaint. Unmatched records are retained. | Pass. CC024 and CC030 were present with blank test dates and lines, with receipt dates and defect values populated. | Desktop table and independent complaint anti-join. |
| FT-07 | Drill-through | Inspect the page binding and drill-through field well. | If configured, selected context reaches Details. | Not configured. | Page metadata and empty Desktop Drill through field well. |
| FT-08 | Empty slices | Query Line D on 1 March 2026. | Current yield and MoM blank even though February's same-date slice has production. | Pass in DAX Query View. Live empty-state text was also observed on Customer Quality when Open status yielded no closed duration. | Check 15 and source prior-date lot LOT01993. |
| FT-09 | Reset behavior | Clear Line D, deselect IGBT and Night, and use the date eraser. | Full-population counts and default date range restored. | Pass. Overview returned to 9,490,130 tested. Clearing the synchronized line filter restored 60 complaints and 142,391 defects. | Desktop visuals and saved slicer definitions. |
| FT-10 | Report navigation | Inspect Page 1 and set the overview as landing page. | Four reader-facing pages and Overview landing. | Pass after a baseline failure. Page 1 is hidden. | Saved report metadata for page visibility, active page and landing page. |
| FT-11 | Refresh | Refresh the audited PBIX from its original source paths, save, then compare the imported snapshot with the packaged CSVs. | Refresh finishes and all six imported tables remain in agreement. | Pass. Report returned to the overview with benchmark totals, and the saved cache matched every in-scope source row. | Desktop refresh and Python PBIX comparison. |

## Five business insights

1. **The production portfolio exceeded its weighted target, while March missed it.** Across 9.49 million tested units, yield was 98.4996%, 0.1900 pp above target. March 2026 was 98.2179%, 0.1470 pp below target and 0.2390 pp below February's yield. Investigate March cohorts by line and product before drawing conclusions from the period average. Figures are from valid lots and synthetic targets.
2. **Line C had the only full-period line yield shortfall.** Its 98.1638% yield fell 0.1656 pp below target, with 29,209 failed units from 1,590,737 tested. Match product and shift cohorts against stronger lines, then examine equipment or material records if available. Line-level rates combine product mixes and do not establish a line effect.
3. **Three recorded defect types account for just over half of the defect volume.** Wire bond lift (26,707), leakage current (25,901) and solder voids (24,363) total 76,971 of 142,391, or 54.06%. Prioritize the three for review and segment by line and month. Volume rankings omit severity and cost.
4. **Line D’s March–April decline coincided with a change in its recorded defect mix.** Yield fell from 98.6388% in February to 96.6470% in March and 97.0875% in April. Solder voids rose from 125/767 recorded defects in February (16.3%) to 1,380/3,065 in March (45.0%) and 880/2,064 in April (42.6%). Check reflow profiles, equipment maintenance and materials for affected lots. Exposure differs by month and the records establish no causal mechanism.
5. **Closure performance and receipt volume describe different populations.** Of 60 received cases, 16 remained open. The 44 closed cases averaged 20.64 days, with a median of 21 and a range of 3–39. February, March and April 2026 each recorded five receipts. Review open case age and link the two lot exceptions to their source records. The data has no service target, shipment volume or customer identifier, and the closed-case mean excludes outstanding cases.

## Implementation and release assessment

Desktop applied three measure corrections and added one measure. The audited report retains the eight business relationships, four populated pages and data-cleaning transformations. It opens on Overview with all lines selected, a corrected product-family chart title and a hidden blank page. The original PBIX and pre-release copy were backed up locally.

**Completion assessment.** The audited report meets the essential checks for the four-page portfolio workflow on the audit machine. The source-to-cache reconciliation, model relationship review, engine checks and observed visual interactions passed. Raw lot exceptions and two missing valid-lot attributions remain visible in the audit trail. A new location requires setting `DataFolder`. A second-computer refresh, drill-through and the older guide's additional visuals are outside the completed checks. Four cropped Desktop screenshots are included. See [Desktop setup and verification](DESKTOP.md) for the refresh and regression procedures.
