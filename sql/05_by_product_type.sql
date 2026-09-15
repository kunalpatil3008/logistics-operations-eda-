-- Is late delivery risk a category problem or a programme problem?
--
-- If one category were much worse than the others you would go and look at
-- that category. If they are all the same, the cause sits upstream of
-- category, in how collection dates are booked.

select
    product_type,
    count(*)                                       as orders,
    sum(is_late_risk)                              as at_late_risk,
    round(100.0 * sum(is_late_risk) / count(*), 1) as late_risk_pct,
    round(sum(freight_usd), 0)                     as freight_usd,
    round(sum(storage_usd), 0)                     as storage_usd
from fct_orders
group by product_type
order by freight_usd desc;
