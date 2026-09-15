-- What the fix is worth.
--
-- The recommendation is to book collection so that goods arrive roughly a
-- week before the sell date rather than months before. This query sizes
-- that, by recosting every order as if it had been collected to arrive
-- exactly 7 days early and comparing the storage bill.

with recosted as (
    select
        storage_usd                                              as storage_now,
        case when is_uncosted then null
             else pallets * min(storage_days, 7) * 2.0 end       as storage_if_7_day_buffer
    from fct_orders
)
select
    round(sum(storage_now), 0)                                            as storage_now_usd,
    round(sum(storage_if_7_day_buffer), 0)                                as storage_after_usd,
    round(sum(storage_now) - sum(storage_if_7_day_buffer), 0)             as saving_usd,
    round(100.0 * (sum(storage_now) - sum(storage_if_7_day_buffer))
          / sum(storage_now), 1)                                          as saving_pct
from recosted;
