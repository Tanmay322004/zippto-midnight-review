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

CREATE OR REPLACE TABLE costs AS SELECT
 gross_margin_on_goods::DECIMAL(6,4) AS take_rate,
 packaging_cost_per_order::DECIMAL(8,2) AS pack,
 night_store_cost_per_store_per_night_inr::DECIMAL(10,2) AS fixed
FROM read_json_auto('data/raw/cost_sheet.json');
CREATE OR REPLACE TABLE rates AS SELECT hour AS hr,
 rider_cost_per_order::DECIMAL(8,2) AS rider FROM read_csv_auto('data/raw/cost_rider_by_hour.csv');

-- The observation window is eight full launch weeks from the supplied brief.
CREATE OR REPLACE TABLE calendar AS
WITH n AS (SELECT store_id,dt,count(*) AS orders FROM launched
           WHERE band='Night' GROUP BY ALL)
SELECT s.store_id,s.city,t.dt::DATE AS dt,coalesce(n.orders,0) AS orders,c.fixed
FROM stores s CROSS JOIN generate_series(DATE '2026-09-28',DATE '2026-11-22',
     INTERVAL 1 DAY) AS t(dt) CROSS JOIN costs c
LEFT JOIN n ON s.store_id=n.store_id AND t.dt=n.dt WHERE s.night_enabled;

-- Accounting contribution follows the supplied cost contract exactly.
-- Refunds are used for net GMV and refund rates. Do not double-count them.
CREATE OR REPLACE TABLE fact AS
WITH x AS (
 SELECT l.*,r.rider,c.pack,l.gmv-l.refund AS net_gmv,
        c.take_rate*(l.gmv-l.discount)+l.delivery_fee AS revenue,
        CASE WHEN l.band='Night' THEN k.fixed/nullif(k.orders,0) ELSE 0 END AS overhead
 FROM launched l LEFT JOIN rates r USING(hr) CROSS JOIN costs c
 LEFT JOIN calendar k ON l.store_id=k.store_id AND l.dt=k.dt)
SELECT *,revenue-rider-pack AS variable_cm, revenue-rider-pack-overhead AS cm FROM x;

-- One entry per unoccupied shift, with no order or buyer. Use this ledger
-- for P&L; use the fact table for order/user metrics and causal analysis.
CREATE OR REPLACE VIEW ledger AS
SELECT * FROM fact
UNION ALL BY NAME
SELECT city,store_id,dt,1+(date_diff('day',DATE '2026-09-28',dt)//7) AS wk,
       'Night' AS band,fixed AS overhead,-fixed AS cm,0 AS variable_cm,
       0 AS gmv,0 AS refund,0 AS net_gmv,0 AS revenue,0 AS discount,0 AS delivery_fee,
       0 AS pack,0 AS rider
FROM calendar WHERE orders=0;

CREATE OR REPLACE VIEW economics AS
SELECT coalesce(city,'All') AS market,band,count(order_id) AS orders,
 sum(gmv) AS gmv,sum(refund) AS refunds,sum(discount) AS discounts,
 sum(delivery_fee) AS fees,sum(revenue) AS revenue,sum(rider) AS rider,
 sum(pack) AS packaging,sum(variable_cm) AS before_store,sum(overhead) AS store_cost,
 sum(cm) AS total_cm,sum(cm)/count(order_id) AS cm_per_order
FROM ledger GROUP BY GROUPING SETS ((city,band),(band));

-- Q01
SELECT count(*) AS delivered_orders FROM delivered;

-- Q02
SELECT rank() OVER(ORDER BY sum(net_gmv) DESC) AS position,city,
       sum(net_gmv) AS net_gmv_inr
FROM fact GROUP BY city ORDER BY position;

-- Q03
SELECT round(100.0*countif(band='Night')/count(*),4) AS night_pct
FROM fact;

-- Q04
SELECT band,round(avg(gmv),2) AS aov_inr
FROM fact GROUP BY band ORDER BY band DESC;

-- Q05
SELECT band,round(100.0*avg(on_time),4) AS on_time_pct
FROM fact GROUP BY band ORDER BY band DESC;

-- Q06
SELECT band,round(sum(cm)/count(order_id),2) AS cm_per_order_inr
FROM ledger GROUP BY band ORDER BY band DESC;

-- Q07
SELECT city,round(sum(cm)/count(order_id),2) AS cm_per_order_inr
FROM ledger WHERE band='Night'
GROUP BY city ORDER BY sum(cm)/count(order_id) LIMIT 1;

-- Q08
WITH buyers AS (
  SELECT customer_id,count(*) AS n FROM fact
  WHERE band='Night' GROUP BY customer_id
)
SELECT countif(n>=2) AS repeat_buyers,count(*) AS buyers,
       round(100.0*countif(n>=2)/count(*),4) AS repeat_pct
FROM buyers;

-- Q09
SELECT band,round(100.0*sum(refund)/sum(gmv),4) AS refund_pct
FROM fact GROUP BY band ORDER BY band DESC;

-- Q10
SELECT count(*)-count(DISTINCT order_id) AS duplicate_rows FROM raw;

-- Q11
SELECT count(*) AS utc_rows FROM raw WHERE is_utc;

-- Q12
WITH users AS (
 SELECT a.customer_id,a.experiment_group,count(f.order_id) AS n
 FROM assignments a LEFT JOIN fact f
 ON a.customer_id=f.customer_id AND f.band='Night'
 GROUP BY 1,2
), means AS (
 SELECT avg(n) FILTER(experiment_group='free_delivery') AS treatment,
        avg(n) FILTER(experiment_group='control') AS baseline FROM users
)
SELECT round(treatment,6) AS free_per_assigned,
       round(baseline,6) AS control_per_assigned,
       round(100.0*(treatment/baseline-1),4) AS lift_pct FROM means;
