-- The cost model, in one place.
--
-- Every figure in this project comes from this view. Putting the business
-- rules in one view rather than repeating them in each query means a rate
-- change is a one line edit, not a hunt through twelve files.
--
-- Rules, read off the reference sheet of the original workbook:
--   container holds 60 cubic metres
--   pallet holds 1.1 cubic metres
--   storage costs 2.00 USD per pallet per day
--   an order is at late risk when the time between collection and sell date
--   is less than the country's lead time
--
-- Orders with no cubic metre figure cannot be costed. They are kept in the
-- row counts and excluded from the money totals, and reported separately
-- in 08_data_quality.sql. A missing volume is not a volume of zero.

drop view if exists fct_orders;

create view fct_orders as
select
    o.order_id,
    o.product_type,
    o.sell_date,
    strftime('%Y-%m', o.sell_date)                       as sell_month,
    o.collection_date,
    o.country_of_origin,
    o.units,
    o.cubic_metres,
    o.is_uncosted,
    c.lead_time_days,
    c.lane_rate_usd_per_container,

    julianday(o.sell_date) - julianday(o.collection_date)                     as days_available,
    julianday(o.sell_date) - julianday(o.collection_date) - c.lead_time_days  as days_early,

    case when julianday(o.sell_date) - julianday(o.collection_date)
              - c.lead_time_days < 0 then 1 else 0 end                        as is_late_risk,

    case when o.is_uncosted then null
         else cast(ceil(o.cubic_metres / 60.0) as integer) end                as containers,

    case when o.is_uncosted then null
         else o.cubic_metres / 1.1 end                                        as pallets,

    case when o.is_uncosted then null
         else cast(ceil(o.cubic_metres / 60.0) as integer)
              * c.lane_rate_usd_per_container end                             as freight_usd,

    case when o.is_uncosted then null
         else max(julianday(o.sell_date) - julianday(o.collection_date)
                  - c.lead_time_days, 0) end                                  as storage_days,

    case when o.is_uncosted then null
         else (o.cubic_metres / 1.1)
              * max(julianday(o.sell_date) - julianday(o.collection_date)
                    - c.lead_time_days, 0)
              * 2.0 end                                                       as storage_usd

from stg_orders o
join raw_countries c
  on c.country_of_origin = o.country_of_origin;
