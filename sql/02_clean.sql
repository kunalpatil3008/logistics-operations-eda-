-- The cleaning layer.
--
-- One job only: make the join key usable. Two country values in the order
-- feed carry a trailing space, so 1,416 orders would fail to match the
-- country reference table and silently drop out of every cost total.
--
-- TRIM is the whole fix. Finding out it was needed was the hard part.

drop view if exists stg_orders;

create view stg_orders as
select
    order_id,
    product_type,
    date(month_to_sell)                    as sell_date,
    units,
    cubic_metres,
    trim(country_of_origin)                as country_of_origin,
    country_of_origin                      as country_of_origin_raw,
    date(earliest_collection_date)         as collection_date,
    cubic_metres is null or cubic_metres = 0 as is_uncosted
from raw_orders;
