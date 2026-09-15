-- Where the money goes, and whether long lead times explain late risk.
--
-- The interesting column is late_risk_pct next to lead_time_days. If long
-- lead time countries were the late ones, the fix would be to source
-- elsewhere. They are not, so the fix is to book collection earlier.

select
    f.country_of_origin,
    c.lead_time_days,
    count(*)                                         as orders,
    sum(f.is_late_risk)                              as at_late_risk,
    round(100.0 * sum(f.is_late_risk) / count(*), 1) as late_risk_pct,
    round(sum(f.freight_usd), 0)                     as freight_usd,
    round(sum(f.storage_usd), 0)                     as storage_usd
from fct_orders f
join raw_countries c on c.country_of_origin = f.country_of_origin
group by f.country_of_origin, c.lead_time_days
order by freight_usd desc
limit 10;
