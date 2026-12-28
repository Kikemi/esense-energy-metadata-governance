PRAGMA foreign_keys=ON;

CREATE TABLE customer (
  customer_id INTEGER PRIMARY KEY,
  customer_ref TEXT NOT NULL UNIQUE,
  customer_segment TEXT NOT NULL CHECK(customer_segment IN ('Residential','Commercial')),
  status TEXT NOT NULL CHECK(status IN ('Active','Inactive')),
  created_date TEXT NOT NULL
);

CREATE TABLE service_site (
  site_id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES customer(customer_id),
  service_zone TEXT NOT NULL,
  connection_status TEXT NOT NULL CHECK(connection_status IN ('Connected','Disconnected'))
);

CREATE TABLE meter (
  meter_id INTEGER PRIMARY KEY,
  site_id INTEGER NOT NULL REFERENCES service_site(site_id),
  meter_ref TEXT NOT NULL UNIQUE,
  installation_date TEXT NOT NULL,
  meter_status TEXT NOT NULL CHECK(meter_status IN ('Active','Retired'))
);

CREATE TABLE meter_reading (
  reading_id INTEGER PRIMARY KEY,
  meter_id INTEGER NOT NULL REFERENCES meter(meter_id),
  reading_date TEXT NOT NULL,
  consumption_kwh REAL NOT NULL CHECK(consumption_kwh >= 0),
  quality_flag TEXT NOT NULL CHECK(quality_flag IN ('Actual','Estimated'))
);

CREATE TABLE outage_event (
  outage_id INTEGER PRIMARY KEY,
  site_id INTEGER NOT NULL REFERENCES service_site(site_id),
  event_date TEXT NOT NULL,
  duration_minutes INTEGER NOT NULL CHECK(duration_minutes >= 0),
  event_category TEXT NOT NULL
);

CREATE TABLE product (
  product_id INTEGER PRIMARY KEY,
  product_code TEXT NOT NULL UNIQUE,
  product_name TEXT NOT NULL,
  unit_rate_cad REAL NOT NULL CHECK(unit_rate_cad >= 0),
  active_flag INTEGER NOT NULL CHECK(active_flag IN (0,1))
);

CREATE TABLE contract (
  contract_id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES customer(customer_id),
  product_id INTEGER NOT NULL REFERENCES product(product_id),
  start_date TEXT NOT NULL,
  contract_status TEXT NOT NULL CHECK(contract_status IN ('Active','Closed'))
);

CREATE TABLE sales_transaction (
  transaction_id INTEGER PRIMARY KEY,
  contract_id INTEGER NOT NULL REFERENCES contract(contract_id),
  transaction_date TEXT NOT NULL,
  billed_kwh REAL NOT NULL CHECK(billed_kwh >= 0),
  amount_cad REAL NOT NULL CHECK(amount_cad >= 0),
  posting_status TEXT NOT NULL CHECK(posting_status IN ('Posted','Pending'))
);

CREATE TABLE employee (
  employee_id INTEGER PRIMARY KEY,
  employee_ref TEXT NOT NULL UNIQUE,
  team TEXT NOT NULL,
  employment_status TEXT NOT NULL CHECK(employment_status IN ('Active','Inactive')),
  hire_date TEXT NOT NULL
);

CREATE TABLE supplier (
  supplier_id INTEGER PRIMARY KEY,
  supplier_ref TEXT NOT NULL UNIQUE,
  supplier_category TEXT NOT NULL,
  approval_status TEXT NOT NULL CHECK(approval_status IN ('Approved','Pending'))
);

CREATE TABLE purchase_order (
  po_id INTEGER PRIMARY KEY,
  supplier_id INTEGER NOT NULL REFERENCES supplier(supplier_id),
  requester_employee_id INTEGER NOT NULL REFERENCES employee(employee_id),
  order_date TEXT NOT NULL,
  order_status TEXT NOT NULL CHECK(order_status IN ('Open','Closed'))
);

CREATE TABLE purchase_order_line (
  po_line_id INTEGER PRIMARY KEY,
  po_id INTEGER NOT NULL REFERENCES purchase_order(po_id),
  item_category TEXT NOT NULL,
  quantity INTEGER NOT NULL CHECK(quantity > 0),
  unit_cost_cad REAL NOT NULL CHECK(unit_cost_cad >= 0)
);

CREATE VIEW vw_monthly_consumption AS
SELECT substr(r.reading_date,1,7) AS report_month,s.service_zone,
 COUNT(*) AS reading_count,ROUND(SUM(r.consumption_kwh),2) AS total_kwh,
 SUM(CASE WHEN r.quality_flag='Estimated' THEN 1 ELSE 0 END) AS estimated_count
 FROM meter_reading r JOIN meter m ON r.meter_id=m.meter_id
 JOIN service_site s ON m.site_id=s.site_id GROUP BY 1,2;

CREATE VIEW vw_monthly_sales AS
SELECT substr(t.transaction_date,1,7) AS report_month,p.product_code,
 COUNT(*) AS transaction_count,ROUND(SUM(t.amount_cad),2) AS posted_amount_cad,
 ROUND(SUM(t.billed_kwh),2) AS billed_kwh
 FROM sales_transaction t JOIN contract c ON t.contract_id=c.contract_id
 JOIN product p ON c.product_id=p.product_id WHERE t.posting_status='Posted' GROUP BY 1,2;
