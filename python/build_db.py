"""Build the SQLite database from the two CSVs, then apply the SQL layers.

Run from the repo root:   python python/build_db.py
"""

import csv
import math
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "logistics.db"

if DB.exists():
    DB.unlink()

con = sqlite3.connect(DB)

# SQLite has no ceil(), so register one. The cost model needs it for
# containers, because half a container still costs a whole container.
con.create_function("ceil", 1, lambda x: None if x is None else math.ceil(x))

for step in ["01_schema.sql", "02_clean.sql", "03_cost_model.sql"]:
    con.executescript((ROOT / "sql" / step).read_text())
    print(f"applied {step}")

with open(ROOT / "data" / "orders.csv") as f:
    rows = [
        (
            int(r["order_id"]),
            r["product_type"],
            r["month_to_sell"],
            int(r["units"]) if r["units"] else None,
            float(r["cubic_metres"]) if r["cubic_metres"] else None,
            r["country_of_origin"],          # padding left in on purpose
            r["earliest_collection_date"],
        )
        for r in csv.DictReader(f)
    ]
con.executemany("insert into raw_orders values (?,?,?,?,?,?,?)", rows)
print(f"loaded {len(rows):,} orders")

with open(ROOT / "data" / "countries.csv") as f:
    rows = [
        (r["country_of_origin"], int(r["lead_time_days"]), int(r["lane_rate_usd_per_container"]))
        for r in csv.DictReader(f)
    ]
con.executemany("insert into raw_countries values (?,?,?)", rows)
print(f"loaded {len(rows)} countries")

con.commit()

# quick sanity check, the one that matters
missing = con.execute("""
    select count(*) from raw_orders o
    left join raw_countries c on c.country_of_origin = o.country_of_origin
    where c.country_of_origin is null
""").fetchone()[0]
matched = con.execute("select count(*) from fct_orders").fetchone()[0]

print()
print(f"orders that fail to join on the raw country value : {missing:,}")
print(f"orders in the cost model after trimming           : {matched:,}")
print()
print("database built at", DB)
con.close()
