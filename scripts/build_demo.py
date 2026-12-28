"""Build a deterministic, fictional energy SME metadata-governance demo.

Uses only the Python standard library. All records are fabricated.
Run from any directory: python scripts/build_demo.py
"""
from pathlib import Path
import csv, json, random, sqlite3
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "metadata"
OUT = ROOT / "outputs"
DB = ROOT / "data" / "energy_demo.sqlite"
random.seed(2023)

# Domain, source system, accountable role, steward role, business purpose.
ASSETS = {
 "customer": ("Customer","CRM","Customer Services Manager","Customer Data Steward","Master record for fictional energy customers."),
 "service_site": ("Operational","CRM","Operations Manager","Operations Data Steward","Service premises linked to customers and geographic service zones."),
 "meter": ("Operational","Metering API","Operations Manager","Metering Data Steward","Meter inventory and operational status at service sites."),
 "meter_reading": ("Operational","Metering API","Operations Manager","Metering Data Steward","Interval energy consumption recorded by meters."),
 "outage_event": ("Operational","Operations Platform","Operations Manager","Operations Data Steward","Supply interruption events for service sites."),
 "product": ("Product","ERP","Commercial Manager","Product Data Steward","Energy tariffs and service products offered to customers."),
 "contract": ("Sales and Transactions","CRM","Commercial Manager","Sales Data Steward","Commercial agreement between a customer and product."),
 "sales_transaction": ("Sales and Transactions","ERP","Finance Manager","Transaction Data Steward","Fictional posted energy billing transaction records."),
 "employee": ("Employee","HR System","HR Manager","HR Data Steward","Fictional workforce identifiers, team and active status."),
 "supplier": ("Supplier","ERP","Procurement Manager","Supplier Data Steward","Supplier master records for service and equipment procurement."),
 "purchase_order": ("Supplier","ERP","Procurement Manager","Supplier Data Steward","Procurement orders raised with suppliers."),
 "purchase_order_line": ("Supplier","ERP","Procurement Manager","Supplier Data Steward","Line-level equipment or service purchase details."),
 "vw_monthly_consumption": ("Operational","Data Warehouse","Operations Manager","Metering Data Steward","Aggregates interval readings by calendar month and service zone."),
 "vw_monthly_sales": ("Sales and Transactions","Data Warehouse","Finance Manager","Transaction Data Steward","Aggregates posted transaction values by month and product.")
}
# Column, SQLite data type, SQL constraints, curated definition, security class, CDE status.
def f(name, typ, constraints, definition, classification="Internal", cde=False):
    return (name,typ,constraints,definition,classification,cde)
SCHEMA = {
 "customer":[f("customer_id","INTEGER","PRIMARY KEY","Unique surrogate identifier for a customer.","Confidential",True),f("customer_ref","TEXT","NOT NULL UNIQUE","Stable business reference assigned to a customer.","Confidential",True),f("customer_segment","TEXT","NOT NULL CHECK(customer_segment IN ('Residential','Commercial'))","Customer segment used for service and commercial analysis."),f("status","TEXT","NOT NULL CHECK(status IN ('Active','Inactive'))","Whether the customer relationship is active.",cde=True),f("created_date","TEXT","NOT NULL","Date the customer master record was created.")],
 "service_site":[f("site_id","INTEGER","PRIMARY KEY","Unique identifier for a service location.",cde=True),f("customer_id","INTEGER","NOT NULL REFERENCES customer(customer_id)","Identifier of the customer responsible for the location.","Confidential",True),f("service_zone","TEXT","NOT NULL","Fictional service territory assigned to the site.",cde=True),f("connection_status","TEXT","NOT NULL CHECK(connection_status IN ('Connected','Disconnected'))","Current service connection status.")],
 "meter":[f("meter_id","INTEGER","PRIMARY KEY","Unique technical identifier for the installed meter.",cde=True),f("site_id","INTEGER","NOT NULL REFERENCES service_site(site_id)","Service site at which the meter is installed.",cde=True),f("meter_ref","TEXT","NOT NULL UNIQUE","Unique meter business reference.",cde=True),f("installation_date","TEXT","NOT NULL","Date the meter was installed."),f("meter_status","TEXT","NOT NULL CHECK(meter_status IN ('Active','Retired'))","Operational status of the meter.")],
 "meter_reading":[f("reading_id","INTEGER","PRIMARY KEY","Unique meter reading identifier.",cde=True),f("meter_id","INTEGER","NOT NULL REFERENCES meter(meter_id)","Meter from which the reading originated.",cde=True),f("reading_date","TEXT","NOT NULL","Calendar date of the recorded consumption interval.",cde=True),f("consumption_kwh","REAL","NOT NULL CHECK(consumption_kwh >= 0)","Non-negative energy consumed during the recorded interval, in kilowatt-hours.",cde=True),f("quality_flag","TEXT","NOT NULL CHECK(quality_flag IN ('Actual','Estimated'))","Indicates whether the consumption value is actual or estimated.",cde=True)],
 "outage_event":[f("outage_id","INTEGER","PRIMARY KEY","Unique interruption event identifier.",cde=True),f("site_id","INTEGER","NOT NULL REFERENCES service_site(site_id)","Affected service location.",cde=True),f("event_date","TEXT","NOT NULL","Calendar date when the interruption was logged."),f("duration_minutes","INTEGER","NOT NULL CHECK(duration_minutes >= 0)","Duration of the interruption in minutes.",cde=True),f("event_category","TEXT","NOT NULL","Operational reason category assigned to the interruption.")],
 "product":[f("product_id","INTEGER","PRIMARY KEY","Unique identifier of a tariff or service product.",cde=True),f("product_code","TEXT","NOT NULL UNIQUE","Stable business code for the offered product.",cde=True),f("product_name","TEXT","NOT NULL","Business-approved display name for the energy product."),f("unit_rate_cad","REAL","NOT NULL CHECK(unit_rate_cad >= 0)","Illustrative Canadian-dollar price per kWh.","Confidential",True),f("active_flag","INTEGER","NOT NULL CHECK(active_flag IN (0,1))","Whether the product is available for sale.")],
 "contract":[f("contract_id","INTEGER","PRIMARY KEY","Unique identifier of the commercial contract.","Confidential",True),f("customer_id","INTEGER","NOT NULL REFERENCES customer(customer_id)","Customer party to the commercial contract.","Confidential",True),f("product_id","INTEGER","NOT NULL REFERENCES product(product_id)","Energy product covered by the contract.",cde=True),f("start_date","TEXT","NOT NULL","Date the contract became effective."),f("contract_status","TEXT","NOT NULL CHECK(contract_status IN ('Active','Closed'))","Lifecycle status of the commercial agreement.")],
 "sales_transaction":[f("transaction_id","INTEGER","PRIMARY KEY","Unique posted transaction identifier.","Confidential",True),f("contract_id","INTEGER","NOT NULL REFERENCES contract(contract_id)","Contract against which billing was posted.","Confidential",True),f("transaction_date","TEXT","NOT NULL","Posting date for the billing transaction.",cde=True),f("billed_kwh","REAL","NOT NULL CHECK(billed_kwh >= 0)","Quantity billed in kilowatt-hours.",cde=True),f("amount_cad","REAL","NOT NULL CHECK(amount_cad >= 0)","Net posted amount in CAD, excluding tax; demonstration only.","Confidential",True),f("posting_status","TEXT","NOT NULL CHECK(posting_status IN ('Posted','Pending'))","Accounting posting status used for report inclusion.",cde=True)],
 "employee":[f("employee_id","INTEGER","PRIMARY KEY","Fictional employee identifier.","Restricted",True),f("employee_ref","TEXT","NOT NULL UNIQUE","Non-identifying fictional workforce reference.","Restricted"),f("team","TEXT","NOT NULL","Organisational function assigned to the employee.","Confidential"),f("employment_status","TEXT","NOT NULL CHECK(employment_status IN ('Active','Inactive'))","Current employment status.","Restricted"),f("hire_date","TEXT","NOT NULL","Fictional employment commencement date.","Restricted")],
 "supplier":[f("supplier_id","INTEGER","PRIMARY KEY","Unique identifier of a supplier.",cde=True),f("supplier_ref","TEXT","NOT NULL UNIQUE","Stable supplier business reference.",cde=True),f("supplier_category","TEXT","NOT NULL","Procurement category assigned to the supplier."),f("approval_status","TEXT","NOT NULL CHECK(approval_status IN ('Approved','Pending'))","Whether supplier is approved for procurement.",cde=True)],
 "purchase_order":[f("po_id","INTEGER","PRIMARY KEY","Unique procurement order identifier.",cde=True),f("supplier_id","INTEGER","NOT NULL REFERENCES supplier(supplier_id)","Supplier associated with the purchase order.",cde=True),f("requester_employee_id","INTEGER","NOT NULL REFERENCES employee(employee_id)","Fictional employee who requested the order.","Restricted"),f("order_date","TEXT","NOT NULL","Date the procurement order was raised."),f("order_status","TEXT","NOT NULL CHECK(order_status IN ('Open','Closed'))","Procurement order lifecycle status.")],
 "purchase_order_line":[f("po_line_id","INTEGER","PRIMARY KEY","Unique procurement order line identifier."),f("po_id","INTEGER","NOT NULL REFERENCES purchase_order(po_id)","Parent procurement order.",cde=True),f("item_category","TEXT","NOT NULL","Category of the purchased equipment or service."),f("quantity","INTEGER","NOT NULL CHECK(quantity > 0)","Positive ordered quantity.",cde=True),f("unit_cost_cad","REAL","NOT NULL CHECK(unit_cost_cad >= 0)","Illustrative per-unit cost in CAD.","Confidential")],
}
VIEWS = {
 "vw_monthly_consumption": """SELECT substr(r.reading_date,1,7) AS report_month,s.service_zone,
 COUNT(*) AS reading_count,ROUND(SUM(r.consumption_kwh),2) AS total_kwh,
 SUM(CASE WHEN r.quality_flag='Estimated' THEN 1 ELSE 0 END) AS estimated_count
 FROM meter_reading r JOIN meter m ON r.meter_id=m.meter_id
 JOIN service_site s ON m.site_id=s.site_id GROUP BY 1,2""",
 "vw_monthly_sales": """SELECT substr(t.transaction_date,1,7) AS report_month,p.product_code,
 COUNT(*) AS transaction_count,ROUND(SUM(t.amount_cad),2) AS posted_amount_cad,
 ROUND(SUM(t.billed_kwh),2) AS billed_kwh
 FROM sales_transaction t JOIN contract c ON t.contract_id=c.contract_id
 JOIN product p ON c.product_id=p.product_id WHERE t.posting_status='Posted' GROUP BY 1,2"""
}
VIEW_FIELDS={
"vw_monthly_consumption":[f("report_month","TEXT","","Calendar month in YYYY-MM format.",cde=True),f("service_zone","TEXT","","Service territory used to group meter readings.",cde=True),f("reading_count","INTEGER","","Number of interval readings included in the monthly aggregation."),f("total_kwh","REAL","","Sum of actual and estimated interval consumption in kWh.",cde=True),f("estimated_count","INTEGER","","Count of readings carrying the Estimated flag.")],
"vw_monthly_sales":[f("report_month","TEXT","","Posting month in YYYY-MM format.",cde=True),f("product_code","TEXT","","Product business code used for grouping.",cde=True),f("transaction_count","INTEGER","","Count of posted sales transactions."),f("posted_amount_cad","REAL","","Sum of net posted transaction amounts, excluding pending transactions and tax.","Confidential",True),f("billed_kwh","REAL","","Total energy quantity billed in posted transactions.",cde=True)]}

GLOSSARY=[
 ("Customer","A party receiving an energy service.","Customer","Customer Services Manager","customer.customer_id"),
 ("Service zone","An illustrative geographic service territory.","Operational","Operations Manager","service_site.service_zone"),
 ("Meter","Equipment that records energy consumption at a service site.","Operational","Operations Manager","meter.meter_ref"),
 ("Interval consumption","Energy consumed during a recorded metering interval, measured in kWh.","Operational","Operations Manager","meter_reading.consumption_kwh"),
 ("Estimated reading","Consumption value estimated rather than obtained as an actual measurement.","Operational","Operations Manager","meter_reading.quality_flag"),
 ("Outage duration","Time in minutes associated with an interruption event.","Operational","Operations Manager","outage_event.duration_minutes"),
 ("Energy product","A tariff or energy service made available for purchase.","Product","Commercial Manager","product.product_code"),
 ("Active contract","Commercial agreement whose recorded lifecycle status is Active.","Sales and Transactions","Commercial Manager","contract.contract_status"),
 ("Posted transaction","Billing transaction with posting_status equal to Posted.","Sales and Transactions","Finance Manager","sales_transaction.posting_status"),
 ("Posted amount","Net posted billing amount in CAD; excludes tax and pending transactions.","Sales and Transactions","Finance Manager","vw_monthly_sales.posted_amount_cad"),
 ("Active employee","Workforce record whose employment status is Active.","Employee","HR Manager","employee.employment_status"),
 ("Approved supplier","Supplier whose procurement approval status is Approved.","Supplier","Procurement Manager","supplier.approval_status"),
 ("Purchase order","Order requesting goods or services from a supplier.","Supplier","Procurement Manager","purchase_order.po_id"),
 ("Critical data element","An element requiring enhanced governance because its quality or protection supports a critical business process.","Cross-domain","Data Governance Lead","metadata/data_dictionary.csv"),
]
SYSTEMS=[
 {"id":"crm","name":"CRM","layer":"Source","purpose":"Customer, service-site and contract records"},
 {"id":"meter","name":"Metering API","layer":"Source","purpose":"Meter and interval reading records"},
 {"id":"ops","name":"Operations platform","layer":"Source","purpose":"Outage and service events"},
 {"id":"erp","name":"ERP","layer":"Source","purpose":"Product, transactions and procurement"},
 {"id":"hr","name":"HR system","layer":"Source","purpose":"Workforce master records"},
 {"id":"excel","name":"Controlled Excel files","layer":"Source","purpose":"Supplementary reference metadata"},
 {"id":"lake","name":"Cloud data lake","layer":"Ingestion","purpose":"Raw and staged source records"},
 {"id":"warehouse","name":"SQL Server data warehouse","layer":"Curated","purpose":"Conformed entities and reporting models"},
 {"id":"pbi","name":"Power BI","layer":"Consumption","purpose":"Operations and commercial reporting"},
 {"id":"purview","name":"Microsoft Purview","layer":"Governance","purpose":"Catalogue, glossary and supported lineage metadata"},
 {"id":"sharepoint","name":"SharePoint + Jira / Confluence","layer":"Governance","purpose":"Approvals, change control and issues"},
]
LINEAGE=[
 ("L01","Customer","crm","lake","Customer / site / contract extracts","Batch/API ingestion; preserve source IDs","Conceptual"),
 ("L02","Operational","meter","lake","Meter and interval readings","API ingestion; preserve timestamp and meter ID","Conceptual"),
 ("L03","Operational","ops","lake","Outage events","Batch/API ingestion; retain event category","Conceptual"),
 ("L04","Product; Sales and Transactions; Supplier","erp","lake","Product, transactions, supplier and purchasing extracts","Batch ingestion; preserve business keys","Conceptual"),
 ("L05","Employee","hr","lake","Restricted workforce feed","Minimise fields; restricted access","Conceptual"),
 ("L06","Cross-domain","excel","lake","Approved reference metadata","Manual controlled import; version check","Conceptual"),
 ("L07","Cross-domain","lake","warehouse","Staged raw data","Validate keys, types, domains and reconcile counts","Conceptual"),
 ("L08","Operational","warehouse","pbi","Monthly consumption and service-zone measures","Aggregate meter_reading → meter → service_site","Implemented locally as SQLite view + CSV; Power BI conceptual"),
 ("L09","Sales and Transactions","warehouse","pbi","Monthly posted sales metrics","Filter Posted; join contract/product; aggregate by month","Implemented locally as SQLite view + CSV; Power BI conceptual"),
 ("L10","Cross-domain","warehouse","purview","Asset and schema metadata","Supported scans or curated metadata import; validate lineage coverage","Conceptual"),
 ("L11","Cross-domain","pbi","purview","Report/dataset metadata","Supported integration subject to connector and permissions","Conceptual"),
 ("L12","Cross-domain","purview","sharepoint","Stewardship and issue references","Human review; link approved glossary and issue tickets","Conceptual"),
]
BUSINESS=[
 {"process":"Customer onboarding","input":"Customer and service-site master","activity":"Validate identifiers, assign service zone and link agreement","output":"Approved customer/service relationship","consumer":"Customer Services / Operations","owner":"Customer Services Manager","systems":"CRM → lake → warehouse"},
 {"process":"Energy consumption reporting","input":"Meter interval readings","activity":"Validate meter linkage, flag estimates, aggregate by month and zone","output":"Monthly energy consumption (kWh)","consumer":"Operations analysts","owner":"Operations Manager","systems":"Metering API → lake → warehouse → Power BI"},
 {"process":"Revenue reporting","input":"Posted billing transactions and product reference","activity":"Exclude pending items; join contract/product; aggregate net amounts","output":"Monthly posted sales in CAD","consumer":"Finance analysts","owner":"Finance Manager","systems":"ERP / CRM → lake → warehouse → Power BI"},
 {"process":"Supply interruption monitoring","input":"Outage events and service sites","activity":"Validate service linkage and duration; review categories","output":"Operational interruption register","consumer":"Operations team","owner":"Operations Manager","systems":"Operations platform → lake → warehouse"},
 {"process":"Supplier procurement","input":"Supplier and procurement orders","activity":"Check approval status, authorised requester and order references","output":"Traceable purchase records","consumer":"Procurement team","owner":"Procurement Manager","systems":"ERP / HR → lake → warehouse"},
 {"process":"Workforce master management","input":"Restricted employee references","activity":"Minimise fields, validate status and maintain restricted access","output":"Governed workforce reference","consumer":"Authorised HR/Procurement staff","owner":"HR Manager","systems":"HR → lake → warehouse"},
]

def write_csv(path, rows, fields=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not rows and not fields: return
    with path.open("w",newline="",encoding="utf-8") as h:
        w=csv.DictWriter(h,fieldnames=fields or list(rows[0]),extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

def load():
    DB.parent.mkdir(exist_ok=True)
    if DB.exists(): DB.unlink()
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute("PRAGMA foreign_keys=ON")
    ddl=[]
    for table, cols in SCHEMA.items():
        body=",\n  ".join(f"{n} {t} {con}".rstrip() for n,t,con,*_ in cols)
        stmt=f"CREATE TABLE {table} (\n  {body}\n);"
        ddl.append(stmt); c.execute(stmt)
    for name, query in VIEWS.items():
        stmt=f"CREATE VIEW {name} AS\n{query};"; ddl.append(stmt); c.execute(stmt)
    (ROOT/"sql"/"01_sqlite_schema.sql").write_text("PRAGMA foreign_keys=ON;\n\n"+"\n\n".join(ddl)+"\n")
    def ins(t,rows):
        c.executemany(f"INSERT INTO {t} VALUES ({','.join('?' for _ in SCHEMA[t])})",rows)
    ins("customer",[(i,f"DEMO-C{i:04}", "Commercial" if i%4==0 else "Residential","Active","2023-06-01") for i in range(1,37)])
    ins("service_site",[(i,i,["North","Central","South"][i%3],"Connected") for i in range(1,37)])
    ins("meter",[(i,i,f"DEMO-M{i:04}","2023-06-01","Active") for i in range(1,37)])
    days=[date(2023,m,1) for m in range(6,13)]
    rows=[]; k=0
    for dt in days:
        for i in range(1,37):
            for day in (0,7,14,21):
                k+=1; rows.append((k,i,(dt+timedelta(days=day)).isoformat(),round(random.uniform(12,230),2),"Estimated" if k%19==0 else "Actual"))
    ins("meter_reading",rows)
    ins("outage_event",[(i,(i%36)+1,(date(2023,6,1)+timedelta(days=i*6)).isoformat(),15+i*3,["Planned","Weather","Equipment"][i%3]) for i in range(1,25)])
    products=[(1,"RES-STD","Residential standard",.15,1),(2,"COM-STD","Commercial standard",.21,1),(3,"RES-FLEX","Residential flexible",.18,1)]
    ins("product",products)
    ins("contract",[(i,i,2 if i%4==0 else (3 if i%5==0 else 1),"2023-06-01","Active") for i in range(1,37)])
    rate={p[0]:p[3] for p in products}; sales=[]; k=0
    for m in range(6,13):
        for i in range(1,37):
            k+=1; pid=2 if i%4==0 else (3 if i%5==0 else 1)
            qty=round(random.uniform(100,900),2)
            sales.append((k,i,f"2023-{m:02}-25",qty,round(qty*rate[pid],2),"Pending" if k%17==0 else "Posted"))
    ins("sales_transaction",sales)
    ins("employee",[(i,f"DEMO-E{i:04}",["Operations","Finance","Procurement","HR"][i%4],"Active","2023-06-01") for i in range(1,13)])
    ins("supplier",[(i,f"DEMO-S{i:04}",["Equipment","Maintenance","Services"][i%3],"Approved" if i<8 else "Pending") for i in range(1,9)])
    ins("purchase_order",[(i,(i%7)+1,(i%12)+1,(date(2023,6,1)+timedelta(days=i*4)).isoformat(),"Closed" if i%3==0 else "Open") for i in range(1,31)])
    ins("purchase_order_line",[(i,(i-1)//2+1,["Equipment","Materials","Service"][i%3],i%5+1,round(random.uniform(20,350),2)) for i in range(1,61)])
    c.commit(); return c

def catalog(c):
    catalogue=[]; dictionary=[]
    for table, (domain,source,owner,steward,purpose) in ASSETS.items():
        cols = SCHEMA.get(table,VIEW_FIELDS.get(table))
        rows=c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        classification=max((r[4] for r in cols),key=lambda a:["Public","Internal","Confidential","Restricted"].index(a))
        catalogue.append(dict(asset_id=f"ES-{table.upper()}",asset_name=table,asset_type="View" if table in VIEWS else "Table",domain=domain,source_system=source,physical_location=f"energy_demo.sqlite::{table}",business_description=purpose,owner_role=owner,steward_role=steward,classification=classification,criticality="High" if any(r[5] for r in cols) else "Medium",refresh_frequency="Illustrative daily/batch" if table not in VIEWS else "On query",status="Demo — proposed metadata",synthetic_row_count=rows,field_count=len(cols)))
        prag={p["name"]:p for p in c.execute(f"PRAGMA table_info('{table}')")}
        fk={p["from"]:(p["table"],p["to"]) for p in c.execute(f"PRAGMA foreign_key_list('{table}')")}
        for n,t,const,desc,cl,cde in cols:
            p=prag[n]
            dictionary.append(dict(asset_name=table,domain=domain,field_name=n,data_type=p["type"] or t,nullable="Unknown (view)" if table in VIEWS else ("No" if p["notnull"] or p["pk"] else "Yes"),key="PK" if p["pk"] else ("FK" if n in fk else ("UK" if "UNIQUE" in const else "")),references=".".join(fk[n]) if n in fk else "",business_definition=desc,classification=cl,cde="Yes" if cde else "No",owner_role=owner,steward_role=steward,validation_rule=const or "Derived; validate against transformation",status="Demo — proposed metadata"))
    return catalogue,dictionary

RULES=[
 ("DQ01","customer","Completeness","Missing customer business reference","SELECT COUNT(*) FROM customer WHERE customer_ref IS NULL OR trim(customer_ref)=''","0"),
 ("DQ02","customer","Uniqueness","Duplicated customer references","SELECT COUNT(*) FROM (SELECT customer_ref FROM customer GROUP BY customer_ref HAVING count(*)>1)","0"),
 ("DQ03","meter_reading","Validity","Negative consumption values","SELECT COUNT(*) FROM meter_reading WHERE consumption_kwh<0","0"),
 ("DQ04","meter_reading","Referential integrity","Readings without a master meter","SELECT COUNT(*) FROM meter_reading r LEFT JOIN meter m ON r.meter_id=m.meter_id WHERE m.meter_id IS NULL","0"),
 ("DQ05","meter_reading","Uniqueness","Duplicate meter/date occurrences","SELECT COUNT(*) FROM (SELECT meter_id,reading_date FROM meter_reading GROUP BY meter_id,reading_date HAVING count(*)>1)","0"),
 ("DQ06","sales_transaction","Validity","Invalid posting state","SELECT COUNT(*) FROM sales_transaction WHERE posting_status NOT IN ('Posted','Pending') OR posting_status IS NULL","0"),
 ("DQ07","sales_transaction","Accuracy (internal reconciliation)","Net amount exceeds rounding tolerance against illustrative rate","SELECT COUNT(*) FROM sales_transaction t JOIN contract c USING(contract_id) JOIN product p USING(product_id) WHERE abs(t.amount_cad-round(t.billed_kwh*p.unit_rate_cad,2))>0.011","0"),
 ("DQ08","purchase_order","Conformity","Purchase orders linked to non-approved suppliers","SELECT COUNT(*) FROM purchase_order po JOIN supplier s USING(supplier_id) WHERE s.approval_status<>'Approved'","0"),
 ("DQ09","outage_event","Validity","Negative outage durations","SELECT COUNT(*) FROM outage_event WHERE duration_minutes<0","0"),
 ("DQ10","vw_monthly_sales","Reconciliation","Difference between reported and source posted amounts (cents)","SELECT cast(round(abs((SELECT sum(posted_amount_cad) FROM vw_monthly_sales)-(SELECT sum(amount_cad) FROM sales_transaction WHERE posting_status='Posted'))*100) AS INTEGER)","0"),
 ("DQ11","vw_monthly_consumption","Reconciliation","Difference between aggregated report and original kWh (hundredths)","SELECT cast(round(abs((SELECT sum(total_kwh) FROM vw_monthly_consumption)-(SELECT sum(consumption_kwh) FROM meter_reading))*100) AS INTEGER)","0"),
]
def main():
    c=load(); cat,dd=catalog(c)
    write_csv(META/"data_catalogue.csv",cat); write_csv(META/"data_dictionary.csv",dd)
    write_csv(META/"critical_data_elements.csv",[d for d in dd if d["cde"]=="Yes"])
    glossary=[dict(zip(["term","definition","domain","owner_role","linked_asset"],r)) for r in GLOSSARY]
    write_csv(META/"business_glossary.csv",glossary)
    line=[dict(zip(["lineage_id","domain","source","target","payload","transformation","evidence_status"],r)) for r in LINEAGE]
    write_csv(META/"system_lineage.csv",line); write_csv(META/"business_lineage.csv",BUSINESS)
    write_csv(META/"ownership_register.csv",[{k:r[k] for k in ["asset_id","asset_name","domain","owner_role","steward_role","status"]} for r in cat])
    rules=[]; results=[]
    for id,asset,dim,desc,q,threshold in RULES:
        rules.append(dict(rule_id=id,asset=asset,dimension=dim,description=desc,sql=q,max_exceptions=threshold,steward_role=ASSETS[asset][3]))
        n=c.execute(q).fetchone()[0]
        results.append(dict(rule_id=id,asset=asset,description=desc,exceptions=n,max_exceptions=int(threshold),result="PASS" if n<=int(threshold) else "FAIL",scope="Synthetic local demonstration"))
    write_csv(META/"data_quality_rules.csv",rules)
    write_csv(OUT/"data_quality_results.csv",results)
    for name in VIEWS:
        write_csv(OUT/(name.replace("vw_","")+".csv"),[dict(r) for r in c.execute(f"SELECT * FROM {name} ORDER BY 1,2")])
    mapping=[
      {"source":"meter_reading.reading_date","target":"vw_monthly_consumption.report_month","rule":"substr(reading_date,1,7); group by month"},
      {"source":"service_site.service_zone","target":"vw_monthly_consumption.service_zone","rule":"Join meter_reading→meter→service_site; group by zone"},
      {"source":"meter_reading.reading_id","target":"vw_monthly_consumption.reading_count","rule":"COUNT(*) after joins"},
      {"source":"meter_reading.consumption_kwh","target":"vw_monthly_consumption.total_kwh","rule":"SUM(consumption_kwh), rounded to 2 decimals"},
      {"source":"meter_reading.quality_flag","target":"vw_monthly_consumption.estimated_count","rule":"SUM(CASE quality_flag='Estimated' THEN 1 ELSE 0 END)"},
      {"source":"sales_transaction.transaction_date","target":"vw_monthly_sales.report_month","rule":"substr(transaction_date,1,7); posted only"},
      {"source":"product.product_code","target":"vw_monthly_sales.product_code","rule":"Join sales_transaction→contract→product; group by product"},
      {"source":"sales_transaction.transaction_id","target":"vw_monthly_sales.transaction_count","rule":"COUNT(*) after join; posting_status='Posted'"},
      {"source":"sales_transaction.amount_cad","target":"vw_monthly_sales.posted_amount_cad","rule":"SUM(amount_cad), 2 decimals; posted only"},
      {"source":"sales_transaction.billed_kwh","target":"vw_monthly_sales.billed_kwh","rule":"SUM(billed_kwh), 2 decimals; posted only"},
    ]
    write_csv(META/"report_source_to_target.csv",mapping)
    data=dict(catalogue=cat,dictionary=dd,glossary=glossary,systems=SYSTEMS,lineage=line,business=BUSINESS,quality=results,mapping=mapping)
    (ROOT/"docs/assets/demo-data.js").write_text("window.DEMO_DATA="+json.dumps(data,ensure_ascii=False)+";\n",encoding="utf-8")
    (META/"metadata_snapshot.json").write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    stats=dict(assets=len(cat),fields=len(dd),cdes=sum(d["cde"]=="Yes" for d in dd),domains=len({d["domain"] for d in cat}),source_tables=len(SCHEMA),views=len(VIEWS),synthetic_source_rows=sum(r["synthetic_row_count"] for r in cat if r["asset_type"]=="Table"),quality_checks=len(results),passes=sum(x["result"]=="PASS" for x in results),failures=sum(x["result"]=="FAIL" for x in results))
    (OUT/"demo_summary.json").write_text(json.dumps(stats,indent=2)+"\n")
    c.close(); print(json.dumps(stats,indent=2))
if __name__=="__main__": main()
