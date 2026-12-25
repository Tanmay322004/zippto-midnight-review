-- DuckDB. Run from the root of the project. Keep local timestamps timezone-free
-- after conversion. All operations on reporting dates are in IST.
SET TimeZone='UTC';
CREATE OR REPLACE TABLE stores AS FROM read_csv_auto('data/raw/stores.csv');
CREATE OR REPLACE TABLE riders AS FROM read_csv_auto('data/raw/riders.csv');
CREATE OR REPLACE TABLE customers AS FROM read_csv_auto('data/raw/customers.csv');
CREATE OR REPLACE TABLE assignments AS FROM read_csv_auto('data/raw/experiment_assignment.csv');
CREATE OR REPLACE TABLE raw AS
SELECT *, ends_with(created_at,'Z') AS is_utc
FROM read_csv('data/raw/orders.csv', types={'created_at':'VARCHAR','gmv':'DECIMAL(14,2)',
     'discount':'DECIMAL(14,2)','delivery_fee':'DECIMAL(14,2)'});
CREATE OR REPLACE TABLE normalized AS
SELECT o.* EXCLUDE(city), o.city AS raw_city, s.city, s.night_enabled,
       CASE WHEN is_utc THEN timezone('Asia/Kolkata',created_at::TIMESTAMPTZ)
            ELSE created_at::TIMESTAMP END AS ts,
       left(replace(created_at,'T',' '),19)::TIMESTAMP AS wall_time
FROM raw o LEFT JOIN stores s USING(store_id);

-- Duplicated events can differ by source and spelling. The pipeline verifies
-- agreement on the normalized commercial fields before using this ordering.
CREATE OR REPLACE TABLE events AS
SELECT * FROM normalized
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY is_utc,raw_city,created_at)=1;
CREATE OR REPLACE VIEW production AS SELECT * FROM events WHERE NOT is_test;
CREATE OR REPLACE VIEW refunds AS
SELECT regexp_replace(order_id, '-R$', '') AS order_id, -sum(gmv) AS refund
FROM production WHERE status='REFUNDED' GROUP BY 1;
CREATE OR REPLACE TABLE delivered AS
SELECT p.order_id,p.customer_id,p.store_id,p.rider_id,p.city,p.night_enabled,p.ts,
       p.ts::DATE AS dt,hour(ts) AS hr, IF(hour(ts)<4,'Night','Day') AS band,
       1+floor(date_diff('day', DATE '2026-09-28',p.ts::DATE)/7)::INT AS wk,
       p.gmv,p.discount,p.delivery_fee,coalesce(r.refund,0) AS refund,
       p.promised_minutes,p.delivered_minutes,
       (p.delivered_minutes<=p.promised_minutes)::INT AS on_time,
       a.experiment_group AS arm
FROM production p LEFT JOIN refunds r USING(order_id)
LEFT JOIN assignments a USING(customer_id) WHERE p.status='DELIVERED';
CREATE OR REPLACE VIEW launched AS
SELECT * FROM delivered WHERE ts>=TIMESTAMP '2026-09-28 00:00:00';
