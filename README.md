# Logistics Operations Analysis

SQL · Python · SQLite

20,000 freight orders across 26 countries. The question was where the money goes and why a third of orders are at risk of arriving late.

The answer turned out to be the same thing in both cases. Goods are being collected far too early, which costs $17.4M in warehouse storage, and the collection dates are booked without reference to how long the journey actually takes.

![Monthly volume](charts/01-monthly-volume.png)

## The headline numbers

| | |
|---|---|
| Orders | 20,000 |
| Freight cost | $23,176,600 |
| Storage cost | $17,428,020 |
| Storage as a share of freight | 75% |
| Orders at risk of late delivery | 6,673, which is 33.4% |
| Average time sitting in a warehouse | 16.2 days |
| Orders that cannot be costed | 77 |

Every one of those comes from `sql/04_headline_numbers.sql`. Nothing here is typed by hand.

## What the data is

Two tables.

**Orders.** 20,000 rows. Product type, units, cubic metres, country of origin, the month the goods need to be on sale, and the earliest date they can be collected from the supplier.

**Countries.** 26 rows. Lead time in days and lane rate per container.

Everything else, freight cost, storage cost, late risk, is derived. The rules live in one view, `sql/03_cost_model.sql`, so a rate change is a one line edit rather than a hunt through twelve files:

- a container holds 60 cubic metres
- a pallet holds 1.1 cubic metres
- storage costs $2.00 per pallet per day
- an order is at late risk when the gap between collection and sell date is shorter than the country's lead time

## The defect that cost $1.5M of the total

This started as an Excel analysis. Rebuilding it in SQL immediately found something the spreadsheet had been quietly forgiving.

Two country values arrive with a **trailing space**. `'Sri Lanka '` and `'United States '`. That is 1,416 orders, or 7% of the file.

A SQL join on that column does not match them. No error, no warning. The orders simply vanish from every total, and the freight bill comes out $1.5M lower than it should. It looks like a perfectly normal report.

```sql
select count(*)
from raw_orders o
left join raw_countries c on c.country_of_origin = o.country_of_origin
where c.country_of_origin is null;
-- 1416
```

The fix is one `trim()` in `sql/02_clean.sql`. Finding out it was needed was the part that mattered.

The raw CSV in this repo keeps the padding, so the defect is reproducible rather than described.

## What it caught

`sql/08_data_quality.sql` counts every issue straight from the data rather than from a typed list, for the same reason a typed list is right the day you write it and wrong a month later.

| Issue | Rows | Decision | Status |
|---|---|---|---|
| Country name with a trailing space | 1,416 | Trimmed on load | Fixed |
| Order with no cubic metre figure | 77 | Kept in counts, excluded from money totals | Accepted |
| Country missing from the reference table | 0 | None needed after trimming | Clean |
| Missing date on either end | 0 | None needed | Clean |
| Collection date after the sell date | 0 | None needed | Clean |

The 77 orders with no volume are the interesting judgement call. Freight and storage cannot be calculated without cubic metres, so they are kept in the row counts and left out of the money. A missing volume is not a volume of zero, and treating it as zero would understate the bill while making the report look complete.

## Long lead times are not the problem

The obvious theory is that orders from far away arrive late. The data says otherwise.

![Late risk against lead time](charts/02-late-risk-vs-lead-time.png)

Lead times run from 50 days to 77. Late risk sits between 25% and 40% across all of them, with no real trend. Bangladesh has the longest lead time in the file at 77 days and a 37.4% late risk rate. Japan, at 70 days, sits at 28.8%.

If distance were the cause, that chart would slope. It does not, which means the cause is upstream: collection dates are being booked without accounting for the journey.

The same conclusion falls out of the product breakdown. All four categories sit within one percentage point of each other.

![Freight against storage](charts/04-freight-vs-storage.png)

Storage is roughly three quarters of freight in every single category. A problem that shows up identically everywhere is not a category problem.

## Where the $17.4M goes

![Storage days](charts/03-storage-days.png)

Goods sit for an average of 16 days before their sell date, and the tail runs past 50. Seven days of buffer would be comfortable for almost any order.

Recosting every order as if it had been collected to arrive exactly seven days early:

| | |
|---|---|
| Storage cost today | $17,428,020 |
| Storage cost with a 7 day buffer | $4,630,256 |
| Difference | **$12,797,764, a 73% reduction** |

That is `sql/09_the_prize.sql`. It is a modelled figure, not a promise. It assumes collection dates can actually be moved, which in practice depends on supplier terms. But it sizes the prize, and the prize is large enough to be worth the argument.

## What I would do about it

**Book collection from the sell date backwards.** Collection date should be sell date minus lead time minus seven days, calculated rather than chosen. This is the whole finding in one sentence.

**Plan November before August.** 3,651 orders in one month, more than twice the average, with 1,201 of them already at late risk. Freight and warehouse capacity booked late in a peak month is booked expensively.

**Fix the 77 blank volumes at source.** A mandatory field check at order entry stops it recurring. Until then those orders cannot be planned or costed at all.

**Look at Bangladesh specifically.** Longest lead time in the file and still a 37.4% late risk rate. That combination means buyers are not accounting for the 77 days when they place the order.

## Running it

No setup beyond Python. SQLite comes with it.

```bash
python python/build_db.py     # builds logistics.db from the CSVs
python python/run_sql.py      # runs every analysis query and prints the results
python python/make_charts.py  # regenerates the four charts
```

To run one query on its own:

```bash
python python/run_sql.py sql/06_top_countries.sql
```

## What is in here

| Folder | Contents |
|---|---|
| `data/` | The two source CSVs, with the trailing spaces left in |
| `sql/` | Schema, cleaning, the cost model, and one file per question |
| `python/` | Database build, query runner, chart generation |
| `charts/` | The four PNGs used above |
| `Kunal_Logistics_EDA_.xlsx` | The original Excel workbook this started as |

The SQL files are numbered in the order they run. `01` to `03` build the model, `04` onwards answer questions.

## Honest limits

The dataset is a single year with no actuals, so late risk is a modelled flag rather than a record of what actually arrived late. The $12.8M saving assumes collection dates are movable. The storage rate and container capacity come from the reference sheet and are treated as fixed, where in reality both are negotiable.

---

Built by **Kunal Patil** · [LinkedIn](https://www.linkedin.com/in/kunal3008) · [GitHub](https://github.com/kunalpatil3008)
