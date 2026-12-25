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
