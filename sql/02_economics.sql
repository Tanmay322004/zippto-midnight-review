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
