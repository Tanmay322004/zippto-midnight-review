"""User-level inference, economic policy scenarios and short-run forecast."""
import numpy as np
import pandas as pd
from scipy.stats import norm, chi2_contingency, binomtest
from .pipeline import save

Z = norm.ppf(.975)

def contrast(frame, num, den=None):
    """Independent-arm Wald test with a customer as the independent unit.
    A ratio of sums uses the per-user linearized residual (Y - ratio * X) / mean(X).
    """
    means=[]; variances=[]
    for arm in ['control','free_delivery']:
        g=frame[frame.arm==arm]
        y=g[num].to_numpy(float)
        x=np.ones(len(y)) if den is None else g[den].to_numpy(float)
        r=y.sum()/x.sum()
        means.append(r)
        variances.append(((y-r*x)/x.mean()).var(ddof=1)/len(y))
    c,t=means; se=np.sqrt(sum(variances)); delta=t-c
    result=dict(control=c,free=t,delta=delta,low=delta-Z*se,high=delta+Z*se,
                p=2*norm.sf(abs(delta/se)),se=se)
    if min(c,t)>0 and num not in ['change','decay']:
        l=np.log(t/c); s=np.sqrt(sum(v/m**2 for v,m in zip(variances,means)))
        result.update(lift_pct=100*np.expm1(l),lift_lo=100*np.expm1(l-Z*s),lift_hi=100*np.expm1(l+Z*s))
    return result

def holm(p):
    p=np.array(p); i=np.argsort(p)
    adjusted=np.empty(len(p))
    adjusted[i]=np.minimum(1,np.maximum.accumulate(p[i]*np.arange(len(p),0,-1)))
    return adjusted

def experiment(db):
    u=db.sql('FROM users ORDER BY customer_id').df()
    assert len(u)==u.customer_id.nunique()==42000
    u['buyer']=(u.n>0).astype(int)
    u['converted_pct']=100*u.buyer
    u['repeat_pct']=100*(u.n>=2)
    u['early']=(u.w1+u.w2)/2
    u['late']=(u.w7+u.w8)/2
    u['decay']=u.late-u.early
    u['change']=u.day_orders-u.pre_orders
    adjusted_check(u)
    ct=pd.crosstab(u.city,u.arm)
    save(ct.reset_index(),'allocation')
    rows=[dict(check='50/50 exact binomial',control=ct.control.sum(),free=ct.free_delivery.sum(),
               p=binomtest(int(ct.free_delivery.sum()),len(u),.5).pvalue),
          dict(check='city composition',p=chi2_contingency(ct)[1])]
    for col in ['tenure','pre_orders','pre_gmv']:
        r=contrast(u,col)
        sd=np.sqrt(u.groupby('arm')[col].var().mean())
        rows.append(dict(check=col,smd=r['delta']/sd,**r))
    save(pd.DataFrame(rows),'balance')
    metrics=[('Night orders / assigned','n',None),('Conversion (pp)','converted_pct',None),
             ('Orders / buyer','n','buyer'),('Gross AOV (INR)','basket','n'),
             ('Variable CM / assigned','variable_cm',None),('Allocated CM / assigned','cm',None),
             ('Allocated CM / order','cm','n'),('Repeat among buyers (pp)','repeat_pct','buyer'),
             ('Post day orders / assigned','day_orders',None),('Change in day orders','change',None)]
    tab=pd.DataFrame([dict(metric=label,**contrast(u,y,x)) for label,y,x in metrics])
    tab['p_holm']=holm(tab.p)
    save(tab,'experiment')
    weeks=[]
    for w in range(1,9):
        col='w'+str(w)
        weeks.append(dict(week=w,orders=int(u[col].sum()),**contrast(u,col)))
    weeks=pd.DataFrame(weeks)
    weeks['p_holm']=holm(weeks.p)
    save(weeks,'weekly')
    save(pd.DataFrame([dict(period=k,**contrast(u,k)) for k in ['early','late','decay']]),'novelty')
    seg=u.assign(segment=np.where(u.n>0,'Night buyers','No night purchases'))
    save(seg.groupby('segment').agg(users=('n','size'),pre_day=('pre_orders','mean'),
          post_day=('day_orders','mean'),change=('change','mean')).reset_index(),'day_overlap')
    costs=db.sql('SELECT city,sum(fixed) AS fixed,count(*) AS shifts FROM calendar GROUP BY city').df().set_index('city')
    rows=[]
    for city,g in u.groupby('city'):
        m=len(g); cost=costs.loc[city,'fixed']; shifts=costs.loc[city,'shifts']
        for arm,h in g.groupby('arm'):
            # Scale the arm to the entire city and subtract the budget exactly once.
            v=h.variable_cm; est=m*v.mean()-cost; se=m*v.std()/np.sqrt(len(h))
            unit=v.sum()/h.n.sum(); vol=m*h.n.mean()
            rows.append(dict(city=city,arm=arm,assigned=m,arm_n=len(h),orders=vol,
                per_shift=vol/shifts,break_even=cost/shifts/unit,variable_per_order=unit,
                fixed=cost,projected_cm=est,se=se,low=est-Z*se,high=est+Z*se,
                avoidable_pct=100*m*v.mean()/cost))
    policy=save(pd.DataFrame(rows),'scenarios')
    totals=policy.groupby('arm').agg(orders=('orders','sum'),projected_cm=('projected_cm','sum'),
                                     se=('se',lambda x: np.sqrt((x*x).sum()))).reset_index()
    totals['low']=totals.projected_cm-Z*totals.se
    totals['high']=totals.projected_cm+Z*totals.se
    save(totals,'network_scenarios')
    forecast(weeks.orders.to_numpy(float))

def forecast(y):
    # Expanding-window one-step validation. Reserve weeks 5-8 in order.
    methods={'Last week':lambda x:x[-1],'Last 3 mean':lambda x:x[-3:].mean(),
             'Expanding mean':np.mean,'Linear trend':lambda x:np.polyval(np.polyfit(np.arange(len(x)),x,1),len(x))}
    rows=[]
    for i in range(4,len(y)):
        for m,fn in methods.items():
            pred=fn(y[:i])
            rows.append(dict(week=i+1,model=m,prediction=pred,actual=y[i],abs_error=abs(y[i]-pred)))
    bt=save(pd.DataFrame(rows),'backtest')
    ranking=bt.groupby('model').abs_error.mean().sort_values()
    save(ranking.rename('mae').reset_index(),'forecast_mae')
    model=ranking.index[0]; path=list(y); forecasts=[]
    # Planning scenarios use the largest one-step miss and widen with horizon.
    # They are deliberately not labelled calibrated prediction intervals.
    err=bt.loc[bt.model==model,'abs_error'].max()
    for j,dt in enumerate(pd.date_range('2026-11-23',periods=4,freq='7D'),1):
        point=methods[model](np.array(path)); path.append(point)
        forecasts.append(dict(week=8+j,start=dt.date(),model=model,orders=round(point),
               downside=max(0,round(point-err*np.sqrt(j))),upside=round(point+err*np.sqrt(j))))
    save(pd.DataFrame(forecasts),'forecast')

def adjusted_check(u):
    """OLS sensitivity with baseline data only. User-level HC1 sandwich covariance."""
    cov=u[['tenure','pre_orders','pre_gmv']].astype(float)
    cov=(cov-cov.mean())/cov.std()
    x=np.column_stack((np.ones(len(u)),(u.arm=='free_delivery').astype(float),
                       cov,pd.get_dummies(u.city,drop_first=True,dtype=float)))
    inv=np.linalg.inv(x.T@x)
    out=[]
    for col in ['n','converted_pct','variable_cm','day_orders']:
        y=u[col].to_numpy(float)
        coef=np.linalg.lstsq(x,y,rcond=None)[0]
        scores=x*(y-x@coef)[:,None]
        hc1=inv@(scores.T@scores)@inv*len(y)/(len(y)-x.shape[1])
        se=np.sqrt(hc1[1,1]); b=coef[1]
        out.append(dict(outcome=col,adjusted=b,se=se,low=b-Z*se,high=b+Z*se,p=2*norm.sf(abs(b/se))))
    save(pd.DataFrame(out),'adjusted')
