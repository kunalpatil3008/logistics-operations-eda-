"""Build the four charts used in the README.

Run from the repo root:   python python/make_charts.py
Writes PNGs into charts/.
"""

import math
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
GRID = "#e4e3df"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
RED = "#e34948"

plt.rcParams.update({
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "text.color": INK,
    "axes.labelcolor": INK_2,
    "xtick.color": INK_2,
    "ytick.color": INK_2,
    "axes.edgecolor": GRID,
})

con = sqlite3.connect(ROOT / "logistics.db")
con.create_function("ceil", 1, lambda x: None if x is None else math.ceil(x))


def dress(ax, title, subtitle=None):
    """Recessive axes, horizontal grid only, title left aligned above the plot."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.xaxis.grid(False)
    ax.set_axisbelow(True)
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=30 if subtitle else 12)
    if subtitle:
        ax.text(0, 1.035, subtitle, transform=ax.transAxes, fontsize=10, color=INK_2, va="bottom")


# ---------------------------------------------------------------- 1. volume
rows = con.execute("""
    select sell_month, count(*) from fct_orders group by sell_month order by sell_month
""").fetchall()
months = [r[0] for r in rows]
counts = [r[1] for r in rows]
avg = sum(counts) / len(counts)
peak = max(range(len(counts)), key=lambda i: counts[i])

fig, ax = plt.subplots(figsize=(9, 4.2))
colors = [RED if i == peak else BLUE for i in range(len(counts))]
ax.bar(months, counts, color=colors, width=0.62)
ax.axhline(avg, color=INK_2, linewidth=1, linestyle=(0, (4, 3)))
ax.text(0.2, avg + max(counts)*0.02, f"average {avg:,.0f}", va="bottom", fontsize=9, color=INK_2)
ax.annotate(f"{counts[peak]:,} orders, {counts[peak]/avg:.1f}x average",
            xy=(peak, counts[peak]), xytext=(peak - 0.3, counts[peak] * 1.06),
            fontsize=10, color=RED, fontweight="bold", ha="center")
ax.set_ylim(0, max(counts) * 1.2)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
dress(ax, "One month carries twice the load",
      "Orders by sell month, July 2025 to June 2026")
fig.tight_layout()
fig.savefig(OUT / "01-monthly-volume.png", dpi=140)
plt.close(fig)

# ------------------------------------------- 2. late risk vs lead time
rows = con.execute("""
    select f.country_of_origin, c.lead_time_days,
           100.0 * sum(f.is_late_risk) / count(*) as late_pct, count(*)
    from fct_orders f
    join raw_countries c on c.country_of_origin = f.country_of_origin
    group by 1, 2
""").fetchall()

fig, ax = plt.subplots(figsize=(9, 4.6))
xs = [r[1] for r in rows]
ys = [r[2] for r in rows]
ax.scatter(xs, ys, s=70, color=BLUE, edgecolor=SURFACE, linewidth=2, zorder=3)
overall = con.execute("select 100.0*sum(is_late_risk)/count(*) from fct_orders").fetchone()[0]
ax.axhline(overall, color=INK_2, linewidth=1, linestyle=(0, (4, 3)), zorder=2)
ax.text(max(xs) - 0.5, overall - 1.1, f"programme average {overall:.1f}%", fontsize=9, color=INK_2, ha="right")

for name, lead, pct, n in rows:
    if name in ("Bangladesh", "Japan", "China"):
        dx, ha = (-8, "right") if name == "Bangladesh" else (8, "left")
        ax.annotate(name, (lead, pct), xytext=(dx, 4), textcoords="offset points",
                    fontsize=9, color=INK_2, ha=ha)

ax.margins(x=0.08)
ax.set_xlabel("Country lead time, days")
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
dress(ax, "Long lead times are not the reason orders run late",
      "Each dot is a country. Late risk barely moves as lead time doubles.")
fig.tight_layout()
fig.savefig(OUT / "02-late-risk-vs-lead-time.png", dpi=140)
plt.close(fig)

# ------------------------------------------------ 3. storage days spread
rows = con.execute("""
    select storage_days from fct_orders where is_uncosted = 0
""").fetchall()
days = [r[0] for r in rows]

fig, ax = plt.subplots(figsize=(9, 4.2))
ax.hist(days, bins=range(0, 66, 2), color=BLUE, edgecolor=SURFACE, linewidth=1.5)
ax.axvline(7, color=RED, linewidth=2)
ax.text(8, ax.get_ylim()[1] * 0.92, "  7 days is enough", color=RED, fontsize=10, fontweight="bold")
ax.set_xlabel("Days sitting in the warehouse before the sell date")
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
dress(ax, "Goods arrive months early, not days early",
      f"Average {sum(days)/len(days):.1f} days. Every day past seven is a bill nobody needed to pay.")
fig.tight_layout()
fig.savefig(OUT / "03-storage-days.png", dpi=140)
plt.close(fig)

# ------------------------------------------------ 4. freight vs storage
rows = con.execute("""
    select product_type, sum(freight_usd), sum(storage_usd)
    from fct_orders group by 1 order by 2 desc
""").fetchall()
cats = [r[0] for r in rows]
freight = [r[1] / 1e6 for r in rows]
storage = [r[2] / 1e6 for r in rows]

fig, ax = plt.subplots(figsize=(9, 4.2))
x = range(len(cats))
w = 0.36
ax.bar([i - w / 2 - 0.01 for i in x], freight, w, color=BLUE, label="Freight")
ax.bar([i + w / 2 + 0.01 for i in x], storage, w, color=ORANGE, label="Storage")
for i, (f, s) in enumerate(zip(freight, storage)):
    ax.text(i - w / 2 - 0.01, f + 0.12, f"${f:.1f}M", ha="center", fontsize=9, color=INK_2)
    ax.text(i + w / 2 + 0.01, s + 0.12, f"${s:.1f}M", ha="center", fontsize=9, color=INK_2)
ax.set_xticks(list(x))
ax.set_xticklabels(cats)
ax.set_ylim(0, max(freight) * 1.22)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:.0f}M"))
leg = ax.legend(frameon=False, loc="upper right", ncol=2)
for t in leg.get_texts():
    t.set_color(INK_2)
dress(ax, "Storage is three quarters of what freight costs",
      "By product type. The same ratio in every category, so the cause is not the product.")
fig.tight_layout()
fig.savefig(OUT / "04-freight-vs-storage.png", dpi=140)
plt.close(fig)

con.close()
print("charts written to", OUT)
for p in sorted(OUT.glob("*.png")):
    print(" ", p.name)
