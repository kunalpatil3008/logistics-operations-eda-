-- Raw landing tables. Nothing is cleaned here.
-- Whatever the source sent is what lands, so the raw layer can always be
-- used to prove what arrived.

drop table if exists raw_orders;
drop table if exists raw_countries;

create table raw_orders (
    order_id                 integer primary key,
    product_type             text,
    month_to_sell            text,   -- ISO date, first of the sell month
    units                    integer,
    cubic_metres             real,
    country_of_origin        text,   -- arrives padded on two values, see 08_data_quality.sql
    earliest_collection_date text    -- ISO date
);

create table raw_countries (
    country_of_origin           text primary key,
    lead_time_days              integer,
    lane_rate_usd_per_container integer
);
