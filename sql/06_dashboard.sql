-- Compute repeat at each slice, including totals. A customer with one order in
-- each of two weeks is a repeat buyer in the combined period, not in either week.
-- Store is the drill level below city. No user IDs leave this query.
WITH per_buyer AS (
 SELECT coalesce(city,'All') AS area,coalesce(store_id,'All') AS outlet,
        coalesce(band,'All') AS period,coalesce(wk,0) AS week_id,coalesce(arm,'All') AS cohort,
        customer_id,count(*) AS n,sum(gmv) AS g,sum(cm) AS m,sum(on_time) AS ot,
        sum(refund) AS rf,sum(discount) AS ds,sum(delivery_fee) AS fees,sum(rider) AS rd,
        sum(pack) AS pk,sum(overhead) AS oh,sum(revenue) AS rev
 FROM fact
 GROUP BY customer_id,ROLLUP(city,store_id),CUBE(band,wk,arm)
)
SELECT area,outlet,period,week_id,cohort,sum(n) AS orders,sum(g) AS gmv,sum(m) AS cm,
       count(*) AS buyers,countif(n>=2) AS repeats,sum(ot) AS ontime,sum(rf) AS refunds,
       sum(ds) AS discounts,sum(fees) AS fees,sum(rd) AS rider,sum(pk) AS pack,
       sum(oh) AS overhead,sum(rev) AS revenue
FROM per_buyer GROUP BY ALL ORDER BY ALL;
