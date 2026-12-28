-- Execute on data/energy_demo.sqlite, e.g. with DB Browser for SQLite.
SELECT * FROM vw_monthly_consumption ORDER BY report_month,service_zone;
SELECT * FROM vw_monthly_sales ORDER BY report_month,product_code;

-- Source-to-report reconciliation: expected delta = 0 for this synthetic dataset.
SELECT ROUND((SELECT SUM(total_kwh) FROM vw_monthly_consumption)
             -(SELECT SUM(consumption_kwh) FROM meter_reading),2) AS kwh_delta;
SELECT ROUND((SELECT SUM(posted_amount_cad) FROM vw_monthly_sales)
             -(SELECT SUM(amount_cad) FROM sales_transaction WHERE posting_status='Posted'),2) AS cad_delta;

-- Exception investigation: identify readings without a meter.
SELECT r.reading_id,r.meter_id FROM meter_reading r
LEFT JOIN meter m ON m.meter_id=r.meter_id WHERE m.meter_id IS NULL;

-- Metadata discovery.
SELECT name,type FROM sqlite_master
WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' ORDER BY name;
PRAGMA table_info('meter_reading');
PRAGMA foreign_key_list('sales_transaction');
