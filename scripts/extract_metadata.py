"""Extract technical metadata from any SQLite database into CSV (read-only)."""
import argparse, csv, sqlite3
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--database",type=Path,default=Path(__file__).resolve().parents[1]/"data/energy_demo.sqlite")
p.add_argument("--output",type=Path,default=Path(__file__).resolve().parents[1]/"outputs/technical_metadata_extract.csv")
a=p.parse_args()
if not a.database.is_file(): p.error(f"Database not found: {a.database}")
c=sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro",uri=True); c.row_factory=sqlite3.Row
assets=c.execute("SELECT name,type FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
a.output.parent.mkdir(parents=True,exist_ok=True)
fields=["asset_name","asset_type","ordinal","column_name","declared_type","not_null_constraint","primary_key_ordinal","references"]
with a.output.open("w",newline="",encoding="utf-8") as h:
    w=csv.DictWriter(h,fieldnames=fields); w.writeheader(); count=0
    for obj in assets:
        name=obj["name"]; quoted=name.replace("'","''")
        fks={r["from"]:r["table"]+"."+r["to"] for r in c.execute(f"PRAGMA foreign_key_list('{quoted}')")}
        for r in c.execute(f"PRAGMA table_info('{quoted}')"):
            w.writerow(dict(asset_name=name,asset_type=obj["type"],ordinal=r["cid"]+1,column_name=r["name"],declared_type=r["type"],not_null_constraint=r["notnull"],primary_key_ordinal=r["pk"],references=fks.get(r["name"],"")))
            count+=1
c.close(); print(f"Extracted {count} columns from {len(assets)} assets into {a.output}")
