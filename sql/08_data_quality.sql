-- The data quality register, counted from the data rather than typed.
--
-- Same reason as always. A typed list of known issues is right on the day
-- you write it and wrong a month later.

select 1 as sort_order,
       'Country name with a trailing space'                       as issue,
       'Two country values arrive padded'                         as detail,
       (select count(*) from raw_orders o
         left join raw_countries c on c.country_of_origin = o.country_of_origin
         where c.country_of_origin is null)                       as rows_affected,
       (select round(sum(f.freight_usd), 0) from fct_orders f
         where f.country_of_origin in ('Sri Lanka', 'United States')) as usd_exposed,
       'Trimmed on load'                                          as decision,
       'The join drops these rows with no error. The totals just come out lower.' as why,
       'Fixed'                                                    as status

union all
select 2,
       'Order with no cubic metre figure',
       'Units are recorded, volume is not',
       (select count(*) from raw_orders where cubic_metres is null or cubic_metres = 0),
       null,
       'Kept in row counts, excluded from money totals',
       'Freight and storage cannot be calculated without a volume. A missing volume is not a volume of zero.',
       'Accepted'

union all
select 3,
       'Country present in orders but not in the reference table',
       'Would break the lead time and lane rate lookup',
       (select count(distinct trim(o.country_of_origin)) from raw_orders o
         left join raw_countries c on c.country_of_origin = trim(o.country_of_origin)
         where c.country_of_origin is null),
       null,
       'None needed after trimming',
       'Checked because a missing reference row would silently drop orders the same way padding does.',
       'Clean'

union all
select 4,
       'Missing date on either end',
       'Sell date or collection date blank',
       (select count(*) from raw_orders
         where month_to_sell is null or earliest_collection_date is null
            or month_to_sell = '' or earliest_collection_date = ''),
       null,
       'None needed',
       'Both date columns are complete across all 20,000 rows.',
       'Clean'

union all
select 5,
       'Collection date after the sell date',
       'Order collected after it was due to sell',
       (select count(*) from fct_orders where days_available < 0),
       null,
       'None needed',
       'Would be physically impossible to deliver. Checked because it is the kind of thing nobody notices until a report is wrong.',
       'Clean'

order by sort_order;
