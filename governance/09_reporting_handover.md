# Power BI-ready reporting handover

The repository provides CSV extracts, not PBIX files or a deployed report. Source rows and values are fictional. Amounts in CAD and energy quantities illustrate the modelling approach; they do not establish the client's location, pricing or tariff.

| File | Grain | Fields | Source |
|---|---|---|---|
| monthly_consumption.csv | Month × service zone | reading_count, total_kwh, estimated_count | vw_monthly_consumption |
| monthly_sales.csv | Month × product code | transaction_count, posted_amount_cad, billed_kwh | vw_monthly_sales |

## Suggested Power BI modelling

Import the CSVs with Power Query. Rename tables to Monthly Consumption and Monthly Sales. Convert `report_month` to month-start date (e.g. append "-01") and set numeric types. Keep separate fact tables; link both on a common calendar if cross-period comparison is needed; do not directly join them at incompatible grains.

```DAX
Total Consumption kWh = SUM('Monthly Consumption'[total_kwh])
Estimated Reading Count = SUM('Monthly Consumption'[estimated_count])
Reading Count = SUM('Monthly Consumption'[reading_count])
Estimated Reading Rate = DIVIDE([Estimated Reading Count], [Reading Count])
Posted Sales CAD = SUM('Monthly Sales'[posted_amount_cad])
Billed kWh = SUM('Monthly Sales'[billed_kwh])
```

Use separate charts for consumption by month/service zone and posted sales by month/product. Display units and note that estimated consumption is included. Meter consumption and billed quantities are generated independently; do not assert they reconcile. Validate totals against underlying views and the rule outputs before publishing in any environment.
