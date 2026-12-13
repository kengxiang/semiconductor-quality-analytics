# Semiconductor Quality Analytics in Power BI

This personal portfolio project uses **synthetic semiconductor assembly and test data**. The report helps a quality engineer or analyst see where production yield falls short, prioritize defect investigations, and trace customer complaints back to production lots.

![Quality Overview showing yield, weighted target, DPPM and production comparisons](screenshots/quality-overview.jpg)

## Dashboard preview

| Report page | What it shows |
|---|---|
| Quality Overview | Yield, volume-weighted target and failed units per million tested, with date, line, family and shift filters. |
| [Defect Investigation](screenshots/defect-investigation.jpg) | Ranked defects, cumulative Pareto, line-level defect mix and monthly defect rates. |
| [Customer Quality](screenshots/customer-quality.jpg) | Complaint receipts by month, open and closed counts, and mean time to close. |
| [Investigation Details](screenshots/investigation-details.jpg) | Complaint and production dates, lot IDs, defect types and production lines where available. |

## Key findings

- **Yield exceeded target overall.** Across 9,490,130 tested units, yield was **98.4996%** against a **98.3096%** weighted target. Line C was the only line below its full-period target, by **0.1656 percentage points**. Compare product and shift cohorts before investigating line-specific causes.
- **Three defect types accounted for 54.06% of recorded defects.** Wire bond lift, leakage current and solder voids accounted for 76,971 of 142,391 occurrences. Use the Pareto to prioritize volume and consider severity separately.
- **Line D changed sharply in March and April 2026.** Its February yield was 98.64%, followed by 96.65% in March and 97.09% in April. Solder voids increased from 16.3% to 45.0% of its defects between February and March. Lot-level process records would help investigate the association.
- **16 of 60 complaints remained open.** The 44 closed cases averaged **20.64 days** to close. Review outstanding cases and the two complaint records without a valid lot match.

## Technical implementation

Power Query standardizes line and shift labels, deduplicates lots, and holds invalid or missing quantities in exception queries. The semantic model relates production, defects and complaints to their appropriate dimensions, with distinct test-date and receipt-date calendars. DAX calculates volume-weighted yield targets, failed-unit and defect rates, Pareto shares and complaint KPIs. A separate Python calculation reconciles the source rows to the report, and DAX Query View checks the Power BI results under different filters.

## Data quality and validation

Of 3,256 source lot rows, 45 were duplicate rows, 48 had missing failure quantities and six had invalid quantities. The resulting **3,157 valid lots** and **22,473 eligible lot–defect rows** reconcile to **142,391 failed units**, both by lot and in total. The audit records the retained exceptions, relationship checks, and the outcomes of the [15 DAX assertions](regression.dax). See the [audit](AUDIT.md), [model and KPI definitions](MODEL.md), and [Power BI Desktop guide](DESKTOP.md).

## How to run

1. Clone this repository or choose **Code → Download ZIP** on GitHub and extract it.
2. From the repository folder, run `python validate.py data` with Python 3.10 or newer.
3. To check the imported PBIX cache, run `python -m pip install -r requirements.txt` and then `python validate.py data --pbix powerbi-audited.pbix`.
4. Open [powerbi-audited.pbix](powerbi-audited.pbix) in Power BI Desktop. The saved data is ready to view. For refresh, set the Power Query `DataFolder` parameter to the absolute path of the repository's `data` folder. The [Desktop guide](DESKTOP.md#refresh-on-another-computer) gives the exact steps.
5. In **DAX Query View**, open or paste [regression.dax](regression.dax) and select **Run**.

## Limitations

The data and thresholds are synthetic. The analysis supports prioritization and does not establish causal root causes, cost savings or production improvement. Complaint rates lack shipment exposure and the data has no service-level target. SPC, machine learning and drill-through are outside the release scope. Refresh on a new computer requires setting `DataFolder`.

## Development and AI assistance

The portfolio owner supplied the existing report, synthetic source files and project requirements. AI assistance was used for the audit, independent Python checks, DAX corrections and regression checks, source-path migration and release documentation.
