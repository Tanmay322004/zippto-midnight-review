# Answer table | Zippto Night Owl

Run the first two SQL scripts once in the same DuckDB session. All money is INR. Percentages are on a 0 to 100 scale. Each linked SQL block below is executed when this file is built.

| # | Business question | Result | Query |
|---:|---|---|---|
| 1 | How many **delivered orders** are there after cleaning (all 16 weeks)? | delivered_orders=316981 | [SQL](#q01) |
| 2 | What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities. | position=1, city=Bengaluru, net_gmv_inr=32123771.74<br>position=2, city=Mumbai, net_gmv_inr=29164027.49<br>position=3, city=Gurugram, net_gmv_inr=17017372.66<br>position=4, city=Hyderabad, net_gmv_inr=16815852.52 | [SQL](#q02) |
| 3 | What **share of orders** since launch are night orders (%)? | night_pct=16.8904 | [SQL](#q03) |
| 4 | What is the **average order value** (GMV) of night orders and of day orders since launch? | band=Night, aov_inr=475.08<br>band=Day, aov_inr=575.3 | [SQL](#q04) |
| 5 | What is the **on-time %** (delivered within the promised minutes) for night and for day orders since launch? | band=Night, on_time_pct=80.3122<br>band=Day, on_time_pct=66.584 | [SQL](#q05) |
| 6 | What is the **contribution margin per order** for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)? | band=Night, cm_per_order_inr=-21.52<br>band=Day, cm_per_order_inr=97.17 | [SQL](#q06) |
| 7 | Which **city** has the most negative contribution margin per night order? | city=Hyderabad, cm_per_order_inr=-52.14 | [SQL](#q07) |
| 8 | What is the **night repeat rate**: of customers with at least one night order since launch, what % placed 2 or more? | repeat_buyers=7687, buyers=8968, repeat_pct=85.7159 | [SQL](#q08) |
| 9 | What is the **refund rate** (refunded GMV as % of GMV) for night and for day orders since launch? | band=Night, refund_pct=2.7188<br>band=Day, refund_pct=1.8104 | [SQL](#q09) |
| 10 | How many **duplicate order rows** did you remove? | duplicate_rows=3702 | [SQL](#q10) |
| 11 | How many **raw rows** have timestamps stamped in UTC? | utc_rows=102224 | [SQL](#q11) |
| 12 | Experiment: how many **night orders per assigned user** did the free-delivery group and the control group place since launch, and what is the % lift? | free_per_assigned=0.746706, control_per_assigned=0.650129, lift_pct=14.855 | [SQL](#q12) |

## Q01

```sql
SELECT count(*) AS delivered_orders FROM delivered;
```

## Q02

```sql
SELECT rank() OVER(ORDER BY sum(net_gmv) DESC) AS position,city,
       sum(net_gmv) AS net_gmv_inr
FROM fact GROUP BY city ORDER BY position;
```

## Q03

```sql
SELECT round(100.0*countif(band='Night')/count(*),4) AS night_pct
FROM fact;
```

## Q04

```sql
SELECT band,round(avg(gmv),2) AS aov_inr
FROM fact GROUP BY band ORDER BY band DESC;
```

## Q05

```sql
SELECT band,round(100.0*avg(on_time),4) AS on_time_pct
FROM fact GROUP BY band ORDER BY band DESC;
```

## Q06

```sql
SELECT band,round(sum(cm)/count(order_id),2) AS cm_per_order_inr
FROM ledger GROUP BY band ORDER BY band DESC;
```

## Q07

```sql
SELECT city,round(sum(cm)/count(order_id),2) AS cm_per_order_inr
FROM ledger WHERE band='Night'
GROUP BY city ORDER BY sum(cm)/count(order_id) LIMIT 1;
```

## Q08

```sql
WITH buyers AS (
  SELECT customer_id,count(*) AS n FROM fact
  WHERE band='Night' GROUP BY customer_id
)
SELECT countif(n>=2) AS repeat_buyers,count(*) AS buyers,
       round(100.0*countif(n>=2)/count(*),4) AS repeat_pct
FROM buyers;
```

## Q09

```sql
SELECT band,round(100.0*sum(refund)/sum(gmv),4) AS refund_pct
FROM fact GROUP BY band ORDER BY band DESC;
```

## Q10

```sql
SELECT count(*)-count(DISTINCT order_id) AS duplicate_rows FROM raw;
```

## Q11

```sql
SELECT count(*) AS utc_rows FROM raw WHERE is_utc;
```

## Q12

```sql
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
```
