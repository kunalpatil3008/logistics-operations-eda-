-- The five numbers the whole analysis rests on.

select
    count(*)                                              as orders,
    sum(is_late_risk)                                     as orders_at_late_risk,
    round(100.0 * sum(is_late_risk) / count(*), 1)        as late_risk_pct,
    round(sum(freight_usd), 0)                            as freight_usd,
    round(sum(storage_usd), 0)                            as storage_usd,
    round(100.0 * sum(storage_usd) / sum(freight_usd), 1) as storage_as_pct_of_freight,
    round(avg(storage_days), 1)                           as avg_storage_days,
    sum(is_uncosted)                                      as orders_that_cannot_be_costed
from fct_orders;
