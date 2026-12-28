import csv, json, sqlite3, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(name): 
    with (ROOT/name).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
class DemoValidation(unittest.TestCase):
    def setUp(self):
        self.c=sqlite3.connect(ROOT/"data/energy_demo.sqlite")
        self.c.execute("PRAGMA foreign_keys=ON")
    def tearDown(self): self.c.close()
    def test_integrity(self):
        self.assertEqual(self.c.execute("PRAGMA integrity_check").fetchone()[0],"ok")
        self.assertEqual(self.c.execute("PRAGMA foreign_key_check").fetchall(),[])
    def test_catalogue_matches_schema(self):
        assets=read("metadata/data_catalogue.csv")
        found={r[0] for r in self.c.execute("SELECT name FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'")}
        self.assertEqual({a["asset_name"] for a in assets},found)
        self.assertEqual(len({a["domain"] for a in assets}),6)
        for a in assets:
            self.assertTrue(a["business_description"] and a["owner_role"] and a["steward_role"])
            self.assertEqual(int(a["synthetic_row_count"]),self.c.execute("SELECT count(*) FROM "+a["asset_name"]).fetchone()[0])
    def test_dictionary_matches_schema(self):
        rows=read("metadata/data_dictionary.csv")
        found={(r[0],col[1]) for r in self.c.execute("SELECT name FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'") for col in self.c.execute("PRAGMA table_info('"+r[0]+"')")}
        self.assertEqual({(r["asset_name"],r["field_name"]) for r in rows},found)
        self.assertEqual(len(rows),len(found))
        self.assertTrue(all(r["business_definition"] and r["classification"] and r["steward_role"] for r in rows))
        extracted=read("outputs/technical_metadata_extract.csv")
        self.assertEqual({(r["asset_name"],r["column_name"]) for r in extracted},found)
        for m in read("metadata/report_source_to_target.csv"):
            self.assertIn(tuple(m["source"].split(".")),found)
            self.assertIn(tuple(m["target"].split(".")),found)
    def test_lineage_references(self):
        payload=json.loads((ROOT/"metadata/metadata_snapshot.json").read_text())
        ids={n["id"] for n in payload["systems"]}
        self.assertTrue(all(e["source"] in ids and e["target"] in ids for e in payload["lineage"]))
    def test_quality(self):
        for r in read("metadata/data_quality_rules.csv"):
            n=self.c.execute(r["sql"]).fetchone()[0]
            self.assertLessEqual(n,int(r["max_exceptions"]),r["rule_id"])
        # Demonstrate that a rule can fail, rather than asserting a hard-coded result.
        self.c.execute("INSERT INTO meter_reading VALUES (999999,1,'2023-06-01',5,'Actual')")
        dq05=next(r for r in read("metadata/data_quality_rules.csv") if r["rule_id"]=="DQ05")
        self.assertGreater(self.c.execute(dq05["sql"]).fetchone()[0],0)
        self.c.rollback()
    def test_exports(self):
        for table,file in [("vw_monthly_sales","monthly_sales.csv"),("vw_monthly_consumption","monthly_consumption.csv")]:
            rows=read("outputs/"+file)
            self.assertEqual(len(rows),self.c.execute("SELECT count(*) FROM "+table).fetchone()[0])
            # Compare each exported value including every measure.
            cursor=self.c.execute("SELECT * FROM "+table+" ORDER BY 1,2")
            fields=[d[0] for d in cursor.description]
            self.assertEqual(rows,[dict(zip(fields,map(str,r))) for r in cursor])
if __name__=="__main__": unittest.main()
