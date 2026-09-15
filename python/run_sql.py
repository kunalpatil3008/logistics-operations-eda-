"""Run every analysis query and print the results as a readable table.

Run from the repo root:   python python/run_sql.py
Or one file:              python python/run_sql.py sql/06_top_countries.sql
"""

import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "logistics.db"

if not DB.exists():
    sys.exit("No database. Run python python/build_db.py first.")

con = sqlite3.connect(DB)
con.create_function("ceil", 1, lambda x: None if x is None else math.ceil(x))

if len(sys.argv) > 1:
    files = [Path(sys.argv[1])]
else:
    files = sorted((ROOT / "sql").glob("0[4-9]_*.sql"))


def fmt(v):
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:,.1f}" if abs(v) < 1000 else f"{v:,.0f}"
    if isinstance(v, int):
        return f"{v:,}"
    return str(v)


for path in files:
    sql = path.read_text()
    title = next((l.strip("- ").strip() for l in sql.splitlines() if l.startswith("--")), path.name)
    print()
    print("=" * 100)
    print(f"{path.name}   {title}")
    print("=" * 100)

    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = [[fmt(v) for v in r] for r in cur.fetchall()]

    widths = [max(len(c), *(len(r[i]) for r in rows)) if rows else len(c) for i, c in enumerate(cols)]
    print("  ".join(c.ljust(w) for c, w in zip(cols, widths)))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print("  ".join(v.ljust(w) for v, w in zip(r, widths)))

con.close()
print()
