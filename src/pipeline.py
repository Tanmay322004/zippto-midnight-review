"""Build analytics tables and auditable, portable outputs from the supplied files."""
from pathlib import Path
import re
import json
import duckdb
import pandas as pd

OUT = Path('outputs')
def save(df, name):
    df.to_csv(OUT / (name+'.csv'), index=False, float_format='%.12g')
    return df

def answers(db):
    qs = re.findall(r'^\d+\. (.+)$', Path('data/raw/questions.md').read_text(encoding='utf8'),re.M)
    sql = re.split(r'^-- Q\d+\s*\n',Path('sql/03_answers.sql').read_text(),flags=re.M)[1:]
    assert len(qs)==len(sql)==12
    lines=['# Answer table | Zippto Night Owl','',
        'Run the first two SQL scripts once in the same DuckDB session. All money is INR. '
        'Percentages are on a 0 to 100 scale. Each linked SQL block below is executed when this file is built.','',
        '| # | Business question | Result | Query |','|---:|---|---|---|']
    records=[]; blocks=[]; raw=[]
    for i,(q,s) in enumerate(zip(qs,sql),1):
        s=s.strip()
        result=db.execute(s)
        cols=[c[0] for c in result.description]
        data=result.fetchall()
        raw.append([dict(zip(cols,r)) for r in data])
        answer=' / '.join(', '.join(f'{c}={v}' for c,v in zip(cols,r)) for r in data)
        lines.append(f'| {i} | {q} | {answer.replace(" / ","<br>")} | [SQL](#q{i:02}) |')
        blocks.extend(['',f'## Q{i:02}','','```sql',s,'```'])
        records.append([i,q.replace('**','').replace('`',''),answer,s])
    (OUT/'answers.md').write_text('\n'.join(lines+blocks)+'\n',encoding='utf8')
    save(pd.DataFrame(records,columns=['id','question','answer','sql']),'answers')
    (OUT/'answers.json').write_text(json.dumps(raw,indent=2,default=float))
    return raw

def build(path=':memory:'):
    OUT.mkdir(exist_ok=True)
    db=duckdb.connect(str(path))
    db.execute("SET threads=4")
    for f in ['01_clean','02_economics','04_users']:
        db.execute(Path('sql/'+f+'.sql').read_text())
    save(db.sql(Path('sql/05_audit.sql').read_text()).df().astype({"affected":int}),'audit')
    checks={
        'normalized duplicate conflicts':"""SELECT count(*)-count(distinct order_id)
        FROM (SELECT DISTINCT * EXCLUDE(created_at,source_system,is_utc,raw_city,wall_time) FROM normalized)""",
        'bad source or time':"""SELECT count(*) FROM normalized WHERE is_utc<>(source_system='legacy_pos')
        OR ts IS NULL OR source_system NOT IN ('app','legacy_pos') OR city IS NULL""",
        'production foreign keys or city conflict':"""SELECT count(*) FROM production e LEFT JOIN customers c USING(customer_id)
        LEFT JOIN riders r USING(rider_id) LEFT JOIN assignments a USING(customer_id)
        WHERE c.city IS DISTINCT FROM e.city OR r.city IS DISTINCT FROM e.city OR a.customer_id IS NULL""",
        'wrong dimension counts':"""SELECT (SELECT count(*)-count(distinct store_id) FROM stores)
        +(SELECT count(*)-count(distinct rider_id) FROM riders)+(SELECT count(*)-count(distinct hr) FROM rates)
        +(SELECT count(*)-count(distinct customer_id) FROM customers)
        +(SELECT count(*)-count(distinct customer_id) FROM assignments)
        +(SELECT count(*) FROM customers FULL JOIN assignments USING(customer_id)
          WHERE experiment_group IS NULL OR signup_date IS NULL OR assigned_at<>DATE '2026-09-28')""",
        'refund mismatch':"""SELECT count(*) FROM production p LEFT JOIN delivered d
        ON regexp_replace(p.order_id,'-R$','')=d.order_id WHERE status='REFUNDED'
        AND (d.order_id IS NULL OR d.customer_id<>p.customer_id OR p.gmv>=0 OR d.refund>d.gmv
        OR NOT ends_with(p.order_id,'-R') OR p.store_id<>d.store_id)""",
        'bad delivery or amount':"""SELECT count(*) FROM delivered WHERE on_time IS NULL OR gmv<=0 OR
         discount<0 OR discount>gmv OR gmv IS NULL OR delivery_fee IS NULL OR discount IS NULL
         OR arm IS NULL OR (band='Night' AND (NOT night_enabled OR wk<1)) OR wk>8""",
        'missing costs or fee crossover':"""SELECT count(*) FROM fact WHERE cm IS NULL OR
        delivery_fee<>IF(band='Day',15,IF(arm='control',25,0))""",
        'missing or duplicated launches':"SELECT abs((SELECT count(*) FROM launched)-count(DISTINCT order_id))+count(*)-count(DISTINCT order_id) FROM fact",
        'unreconciled fixed cost paise':"SELECT round(abs((SELECT sum(fixed) FROM calendar)-sum(overhead))*100) FROM ledger",
        'prelaunch night transactions':"SELECT count(*) FROM delivered WHERE wk<1 AND band='Night'"
    }
    rows=[(k,db.sql(v).fetchall()[0][0],v) for k,v in checks.items()]
    save(pd.DataFrame(rows,columns=['check','exceptions','sql']),'validation')
    assert all(n==0 for _,n,_ in rows),rows
    for name,q in {
        'city_map':"SELECT raw_city,city,count(*) AS raw_rows FROM normalized GROUP BY ALL ORDER BY city,raw_city",
        'time_changes':"""SELECT countif(ts::date<>wall_time::date) AS date_moves,
        countif((hour(ts)<4)<>(hour(wall_time)<4)) AS band_moves,
        countif((ts>=date '2026-09-28')<>(wall_time>=date '2026-09-28')) AS launch_moves FROM normalized""",
        'raw_profile':"""SELECT status,is_test,count(*) AS raw_rows,count(distinct order_id) AS unique_events,
        countif(is_utc) AS utc,countif(raw_city<>city) AS city_repairs FROM normalized GROUP BY ALL ORDER BY ALL""",
        'calendar':'FROM calendar ORDER BY dt,store_id',
        'economics':'FROM economics ORDER BY band,market',
        'hour_city':"""SELECT city,hr,band,count(*) AS orders,sum(gmv) AS gmv,sum(discount) AS discount,
        sum(delivery_fee) AS fees,sum(revenue) AS revenue,sum(rider) AS rider,sum(pack) AS packaging,
        sum(overhead) AS fixed,sum(cm) AS total_cm,avg(cm) AS cm_per_order
        FROM fact GROUP BY ALL ORDER BY city,hr""",
        'fee_check':"""SELECT arm,band,delivery_fee,count(*) AS orders FROM fact GROUP BY ALL ORDER BY ALL""",
        'refund_sensitivity':"""SELECT band,sum(cm)/count(order_id) AS contract,
        sum(cm-0.22*refund)/count(order_id) AS reverse_goods_margin,
        sum(cm-refund)/count(order_id) AS full_writeoff FROM ledger GROUP BY band ORDER BY band"""
    }.items(): save(db.sql(q).df(),name)
    answers(db)
    return db
