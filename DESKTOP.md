# Power BI Desktop setup and verification

Open `powerbi-audited.pbix` in Windows Power BI Desktop. The saved snapshot is ready to view. Use **File → Save as → Browse this device** to keep a separate copy with your machine's source configuration.

## Refresh on another computer

1. Clone or extract the complete repository, including all six files in `data`.
2. Open the PBIX. Go to **Home → Transform data → Edit parameters**. Alternatively, open **Transform data** to launch Power Query and choose **Home → Manage Parameters**.
3. Set the current value of the text parameter **DataFolder** to the absolute path of your local `data` folder, for example `D:\portfolio\semiconductor-quality-analytics\data`. Enter the folder path without surrounding quotation marks. The saved generic path is a placeholder.
4. Select **OK**. In Power Query, select **Close & Apply**. If Desktop displays Apply Changes in the report, select it, then use **Home → Refresh**. If prompted, choose the appropriate local file data-source privacy classification.
5. Clear the line selector and check 9,490,130 tested units, 142,391 failed units, 60 complaints, and a 20.64-day mean closure duration.

All file-reading queries use the same folder parameter, including the legacy product query that shares `dim_product.csv`. The unloaded AI register expression has no file dependency. Reload from a relocated copy of the six CSVs was verified on the audit computer. A second-computer refresh was outside that test. [Microsoft Learn on Power Query parameters](https://learn.microsoft.com/en-us/power-query/power-query-query-parameters)

## Repeat the Desktop regression

1. In **DAX Query View**, paste the contents of [regression.dax](regression.dax) into a query tab and select **Run**. Result 1 should contain 15 checks with `True` in every row. Result 2 should contain eight descending defect counts, with Wire bond lift first (26,707) and final cumulative share 1.00.
2. In **Quality Overview**, repeat the Night and IGBT selections and clear each selection before changing slicer. Night should show 4,262,023 tested / 67,839 failed. IGBT should show 2,367,209 tested / 51,560 failed. A production interval from 28 February through 30 September 2026 should show 3,164,601 tested / 46,636 failed.
3. In **Defect Investigation**, select the Line C bar. The card should show 29,209 and the Pareto and mix should update. Select the same bar again to restore 142,391.
4. In **Customer Quality**, select the Open bar. The count should be 16 and the average closure card blank. Selecting Closed should give 44 cases, 20.64 days and zero open cases. Click Closed again to restore the 60-case view. The status chart retains the overall population as a cross-highlight reference in its peer charts.
5. In **Investigation Details**, scroll to the two rows with blank test date and line. `CC024` and `CC030` should remain visible with their lot IDs and receipt details.
6. To reset user selections in Desktop, deselect selected categories or use the slicer eraser. The line slicer is synchronized across the three analysis pages. The report opens with **All** lines. The extra blank page is hidden and can still appear as a hidden tab when editing.

The supplied report has no configured drill-through. Details is available as a page tab. The nearby date controls use different calendar tables. The Overview slicer limits production-test cohorts. The Customer Quality trend groups by receipt date. [Microsoft Learn on DAX Query View](https://learn.microsoft.com/en-us/power-bi/transform-model/dax-query-view)

## Measure corrections

The updated PBIX contains the applied script in **TMDL View**. The two complaint status counts use `KEEPFILTERS` and return zero for empty counts. The closure average intersects the current status with Closed and returns blank when no closed cases remain. Month-on-month yield requires both current and prior yield. The Overview product-family chart title states that the plotted metric is the target gap in percentage points. [Microsoft Learn on TMDL scripts](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-scripts)
