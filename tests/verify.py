"""Recompute the answer key in pandas without using DuckDB's cleaned output."""
from pathlib import Path
import json
import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import ttest_ind

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
from src.pipeline import build

def equal(a,b,tol=1e-6):
    assert np.allclose(a,b,atol=tol,rtol=0),(a,b)

def verify():
    path=Path('data/raw')
    raw=pd.read_csv(path/'orders.csv')
    assignment=pd.read_csv(path/'experiment_assignment.csv').set_index('customer_id')
    stores=pd.read_csv(path/'stores.csv').set_index('store_id')
    hourcost=pd.read_csv(path/'cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
    cost=json.loads((path/'cost_sheet.json').read_text())
    key=json.loads(Path('outputs/answers.json').read_text())
    def q(i):return key[i-1][0]
    assert len(key)==12
    assert raw.duplicated('order_id').sum()==q(10)['duplicate_rows']
    assert raw.duplicated().sum()==1133
    assert (raw.source_system=='legacy_pos').sum()==q(11)['utc_rows']
    # Keep the last physical copy, independently of the preferred SQL source.
    clean=raw.drop_duplicates('order_id',keep='last')
    clean=clean.loc[~clean.is_test]
    ref=clean[clean.status=='REFUNDED'].copy()
    refunds=pd.Series(-ref.gmv.to_numpy(),index=ref.order_id.str[:-2])
    d=clean[clean.status=='DELIVERED'].copy()
    assert len(d)==q(1)['delivered_orders']==d.order_id.nunique()
    d['refund']=d.order_id.map(refunds).fillna(0)
    equal(d.refund.sum(),refunds.sum())
    d['ts']=pd.to_datetime(d.created_at.str.slice(0,19).str.replace('T',' '),format='%Y-%m-%d %H:%M:%S')+pd.to_timedelta(330*(d.source_system=='legacy_pos').astype(int),unit='m')
    x=d[d.ts>=pd.Timestamp('2026-09-28')].copy()
    x['market']=x.store_id.map(stores.city)
    # Use a lookup keyed by IST order time. Take store costs directly from
    # the calendar length, without allocating them to individual sales.
    x['var']=cost['gross_margin_on_goods']*(x.gmv-x.discount)+x.delivery_fee-x.ts.dt.hour.map(hourcost)-cost['packaging_cost_per_order']
    x['net']=x.gmv-x.refund
    cities=x.groupby('market').net.sum().sort_values(ascending=False)
    assert list(cities.index)==[r['city'] for r in key[1]]
    equal(cities.to_numpy(),[r['net_gmv_inr'] for r in key[1]],.005)
    night=x[x.ts.dt.hour.between(0,3)]
    day=x[x.ts.dt.hour>=4]
    equal(len(night)*100/len(x),q(3)['night_pct'],.00005)
    fixed=stores[stores.night_enabled].groupby('city').size()*56*cost['night_store_cost_per_store_per_night_inr']
    for band,g in [('Night',night),('Day',day)]:
        amounts={4:('aov_inr',g.gmv.mean()),5:('on_time_pct',100*(g.delivered_minutes<=g.promised_minutes).mean()),
         6:('cm_per_order_inr',(g['var'].sum()-(fixed.sum() if band=='Night' else 0))/len(g)),
         9:('refund_pct',100*g.refund.sum()/g.gmv.sum())}
        for i,(field,actual) in amounts.items():
            expected=next(r[field] for r in key[i-1] if r['band']==band)
            equal(actual,expected,.005 if i in [4,6] else .00005)
    city_cm=(night.groupby('market')['var'].sum()-fixed)/night.groupby('market').size()
    assert city_cm.idxmin()==q(7)['city']
    equal(city_cm.min(),q(7)['cm_per_order_inr'],.005)
    counts=night.customer_id.value_counts()
    equal(100*counts.ge(2).mean(),q(8)['repeat_pct'],.00005)
    assert len(counts)==q(8)['buyers'] and counts.ge(2).sum()==q(8)['repeat_buyers']
    freq=counts.reindex(assignment.index,fill_value=0)
    means=freq.groupby(assignment.experiment_group).mean()
    equal([means.free_delivery,means.control],[q(12)['free_per_assigned'],q(12)['control_per_assigned']])
    equal(100*(means.free_delivery/means.control-1),q(12)['lift_pct'],.00005)
    print('PASS  All 12 answers independently reproduced')
    t=assignment.experiment_group.eq('free_delivery')
    exp=pd.read_csv('outputs/experiment.csv')
    for i,v in [(0,freq),(1,100*freq.gt(0).astype(int)),(4,night.groupby('customer_id')['var'].sum().reindex(assignment.index,fill_value=0))]:
        equal(v[t].mean()-v[~t].mean(),exp.loc[i,'delta'])
        test=ttest_ind(v[t],v[~t],equal_var=False)
        equal(test.confidence_interval().low,exp.loc[i,'low'],.001)
    print('PASS  User-level effect and Welch confidence interval cross-check')
    doc=Path('docs/index.html').read_text(encoding='utf8')
    data=json.loads(doc.split('const DATA=',1)[1].split(';</script>',1)[0])
    assert 'C000000' not in doc
    for k,v in data['cube'].items():
        z=dict(zip(data['fields'],v))
        assert z['orders']>=z['buyers']>=z['repeats'] and z['orders']>=z['ontime']
        equal(z['revenue']-z['rider']-z['pack']-z['overhead'],z['cm'],.0001)
    print('PASS  Aggregate identities for',len(data['cube']),'dashboard slices')
    db=build()
    # Add one extra empty night in memory only. Its cost must affect the
    # numerator and leave count(order_id) unchanged. The original files stay intact.
    def summary():
        return db.sql("SELECT count(order_id),sum(cm) FROM ledger WHERE band='Night'").fetchall()[0]
    before=summary()
    db.execute("INSERT INTO calendar VALUES ('DUMMY','Mumbai',DATE '2026-09-28',0,2300)")
    after=summary()
    assert before[0]==after[0]
    equal(before[1]-after[1],2300)
    db.close()
    print('PASS  Zero-order store-night contributes its full expense once')
if __name__=='__main__':
    verify()
