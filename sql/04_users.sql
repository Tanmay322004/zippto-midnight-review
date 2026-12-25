-- One row per assignment. Start with assignment to retain zero-order customers.
CREATE OR REPLACE TABLE users AS
WITH totals AS (
 SELECT customer_id,
 countif(wk<1) AS pre_orders, sum(gmv) FILTER(wk<1) AS pre_gmv,
 countif(wk>=1 AND band='Day') AS day_orders
 FROM delivered GROUP BY 1
), night AS (
 SELECT customer_id,count(*) AS n,sum(gmv) AS basket,sum(cm) AS cm,
 sum(variable_cm) AS variable_cm,
 countif(wk=1) w1,countif(wk=2) w2,countif(wk=3) w3,countif(wk=4) w4,
 countif(wk=5) w5,countif(wk=6) w6,countif(wk=7) w7,countif(wk=8) w8
 FROM fact WHERE band='Night' GROUP BY 1
)
SELECT customer_id,c.city,a.experiment_group AS arm,
 date_diff('day',c.signup_date,a.assigned_at) AS tenure,
 coalesce(pre_orders,0) AS pre_orders,coalesce(pre_gmv,0) AS pre_gmv,
 coalesce(day_orders,0) AS day_orders,coalesce(n,0) AS n,
 coalesce(basket,0) AS basket,coalesce(cm,0) AS cm,coalesce(variable_cm,0) AS variable_cm,
 coalesce(w1,0) w1,coalesce(w2,0) w2,coalesce(w3,0) w3,coalesce(w4,0) w4,
 coalesce(w5,0) w5,coalesce(w6,0) w6,coalesce(w7,0) w7,coalesce(w8,0) w8
FROM assignments a JOIN customers c USING(customer_id)
LEFT JOIN totals USING(customer_id) LEFT JOIN night USING(customer_id);
