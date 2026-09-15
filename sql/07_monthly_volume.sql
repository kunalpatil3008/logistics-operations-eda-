-- Volume by sell month, with each month compared to the average.
--
-- "Compared to what?" A count on its own says nothing. The ratio column is
-- what turns 3,651 orders into a planning problem.

with monthly as (
    select
        sell_month,
        count(*)            as orders,
        sum(is_late_risk)   as at_late_risk,
        sum(freight_usd)    as freight_usd
    from fct_orders
    group by sell_month
)
select
    sell_month,
    orders,
    at_late_risk,
    round(100.0 * at_late_risk / orders, 1)                as late_risk_pct,
    round(freight_usd, 0)                                  as freight_usd,
    round(1.0 * orders / (select avg(orders) from monthly), 2) as vs_average
from monthly
order by sell_month;
