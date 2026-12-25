"""Export sufficient statistics for the two notebooks. Never export a customer row."""
import json
from pathlib import Path

def export_inputs(db):
    def records(sql):
        return json.loads(db.sql(sql).df().to_json(orient='records',double_precision=13))
    data={
        'events':records("""SELECT status,is_test,count(*) AS rows_in,
          count(DISTINCT order_id) AS events,countif(is_utc) AS utc_rows
          FROM raw GROUP BY ALL ORDER BY 1,2"""),
        'orders':records("""SELECT city,band,count(*) AS orders,sum(gmv) AS gmv,
          sum(refund) AS refunds,sum(discount) AS discounts,sum(delivery_fee) AS fees,
          sum(rider) AS riders,sum(pack) AS packaging,sum(on_time) AS on_time
          FROM fact GROUP BY ALL ORDER BY 1,2"""),
        'calendar':records("""SELECT city,count(*) AS shifts,countif(orders=0) AS empty_shifts,
          sum(fixed) AS fixed FROM calendar GROUP BY ALL ORDER BY 1"""),
        'costs':records('SELECT * FROM costs')[0],
        'cities':records("""SELECT city,arm,count(*) AS assigned,sum(n) AS orders,
          countif(n>0) AS buyers,countif(n>=2) AS repeats,sum(variable_cm) AS variable_cm,
          stddev_samp(variable_cm) AS sd_variable_cm
          FROM users GROUP BY ALL ORDER BY 1,2"""),
    }
    # Per-assignee totals preserve within-user dependence for ratio estimators.
    # All expressions below are fixed by the project, never supplied by visitors.
    pairs={
        'orders':('n','1'), 'conversion_pct':('100*(n>0)::INT','1'),
        'frequency':('n','(n>0)::INT'), 'aov':('basket','n'),
        'variable_cm':('variable_cm','1'), 'cm_per_order':('cm','n'),
        'pre_orders':('pre_orders','1'),'tenure':('tenure','1'),
        'day_orders':('day_orders','1'),
        'early':('(w1+w2)/2','1'), 'late':('(w7+w8)/2','1'),
        'decay':('(w7+w8-w1-w2)/2','1'),
        **{f'w{i}':(f'w{i}','1') for i in range(1,9)}
    }
    data['moments']=[]
    for label,(y,x) in pairs.items():
        data['moments']+=records(f"""
            WITH members AS (SELECT arm,({y})::DOUBLE AS y,({x})::DOUBLE AS x FROM users)
            SELECT '{label}' AS metric,arm,count(*) AS users,sum(y) AS sy,
                   sum(x) AS sx,sum(y*y) AS syy,sum(x*x) AS sxx,sum(x*y) AS sxy
            FROM members GROUP BY arm ORDER BY arm""")
    Path('outputs/notebook_inputs.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
