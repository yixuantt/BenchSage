"""Private numerical pathways: weighted moments, timestamp maps and run-index gaps.

Does not call the public temporal numerical implementations.
"""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from .engine import Table


def weighted_quantile_median(y,w):
    ix=np.argsort(y); yy=y[ix]; counts=w[ix].astype(int); n=int(counts.sum())
    positions=np.cumsum(counts)
    return float((yy[np.searchsorted(positions,(n-1)//2+1)]+yy[np.searchsorted(positions,n//2+1)])/2)


def cluster_audit(df,a,seed,summary=False):
    needed=[a['outcome'],a['cluster']]+([] if summary else [a['factor']]+a['strata'])
    d=df.dropna(subset=needed)
    if not summary:d=d[d[a['factor']].astype(str).isin(a['levels'])]
    d=d.reset_index(drop=True);y=d[a['outcome']].to_numpy(float)
    cluster=[g.index.to_numpy() for _,g in d.groupby(a['cluster'],sort=True)]
    pools=[np.arange(len(d))] if summary or not a['strata'] else [g.index.to_numpy() for _,g in d.groupby(a['strata'],sort=True)]
    masks=None if summary else [d[a['factor']].astype(str).to_numpy()==level for level in a['levels']]
    def mean(ix,w):
        if a.get('statistic','mean')=='median':return weighted_quantile_median(y[ix],w[ix])
        return float(np.dot(w[ix],y[ix])/w[ix].sum())
    def calc(w):
        values=[]
        for pool in pools:
            if summary:values.append(mean(pool,w));continue
            indices=[pool[mask[pool]] for mask in masks]
            if all(w[ix].sum()>0 for ix in indices):values.append(mean(indices[1],w)-mean(indices[0],w))
        return float(np.mean(values))
    rng=np.random.default_rng(seed);draws=[]
    for _ in range(a.get('replicates',199)):
        counts=np.bincount(rng.integers(len(cluster),size=len(cluster)),minlength=len(cluster));w=np.zeros(len(d))
        for i,c in enumerate(counts):w[cluster[i]]=c
        draws.append(calc(w))
    return calc(np.ones(len(d))),np.percentile(draws,[2.5,97.5])


def lag_audit(df,a,seed):
    ts=pd.to_datetime(df[a['timestamp']]); vals=df[a['value']].to_numpy(float)
    mapping=dict(zip(ts,vals)); pairs=[(i,mapping.get(t-pd.Timedelta(hours=a['lag']),np.nan),v) for i,(t,v) in enumerate(zip(ts,vals))]
    pairs=[p for p in pairs if np.isfinite(p[1]) and np.isfinite(p[2])]
    rows=np.array([p[0] for p in pairs]);x=np.array([p[1] for p in pairs]);y=np.array([p[2] for p in pairs])
    labels=ts.iloc[rows].astype('int64').to_numpy()//(a.get('block',168)*3600*10**9)
    pools=[np.flatnonzero(labels==v) for v in np.unique(labels)]
    def corr(w):
        if a.get('method','pearson')=='spearman':
            ix=np.repeat(np.arange(len(w)),w.astype(int)); xx=rankdata(x[ix]); yy=rankdata(y[ix]); ww=np.ones(len(xx))/len(xx)
        else:xx=x;yy=y;ww=w/w.sum()
        xc=xx-np.dot(ww,xx);yc=yy-np.dot(ww,yy)
        return float(np.dot(ww,xc*yc)/np.sqrt(np.dot(ww,xc*xc)*np.dot(ww,yc*yc)))
    rng=np.random.default_rng(seed);samples=[]
    for _ in range(a.get('replicates',199)):
        # Rank ties are invariant to ordering, so count expansion agrees with
        # public cluster concatenation but follows a different computation.
        counts=np.bincount(rng.integers(len(pools),size=len(pools)),minlength=len(pools));w=np.zeros(len(x))
        for i,c in enumerate(counts):w[pools[i]]=c
        samples.append(corr(w))
    return corr(np.ones(len(x))),np.percentile(samples,[2.5,97.5]),len(rows)


def run_audit(df,a,seed):
    times=pd.to_datetime(df[a['timestamp']]).astype('int64').to_numpy();v=df[a['value']].to_numpy(float);observed=np.isfinite(v);exceed=observed&(v>a['threshold'])
    def lengths(mask):
        indices=np.flatnonzero(mask)
        if not len(indices):return np.array([],int)
        cuts=np.r_[0,np.flatnonzero(np.diff(times[indices])!=3600*10**9)+1,len(indices)]
        return np.diff(cuts)
    def statistic(mask):
        if a.get('statistic','mean_run')=='hours':return float(mask.sum())
        runs=lengths(mask)
        if not len(runs):return 0.
        return float(runs.mean()) if a.get('statistic','mean_run')=='mean_run' else float(np.mean(runs>=6))
    pools=[g.index.to_numpy() for _,g in df.reset_index(drop=True).groupby(a['strata'],sort=True)]
    rng=np.random.default_rng(seed);draws=[]
    for _ in range(a.get('replicates',199)):
        sim=np.zeros(len(v),bool)
        for pool in pools:
            ix=pool[observed[pool]]
            if a.get('method','permutation')=='permutation':sim[ix]=rng.permutation(exceed[ix])
            else:sim[ix]=rng.random(len(ix))<np.count_nonzero(exceed[ix])/len(ix)
        draws.append(statistic(sim))
    obs=statistic(exceed);q=np.percentile(draws,[2.5,97.5]); rr=lengths(exceed)
    return obs-float(np.mean(draws)),[obs-q[1],obs-q[0]],len(rr),int(exceed.sum()),int(max(rr,default=0))


def bounds_audit(df,a):
    estimates=[];lower=[];upper=[]
    for _,g in (df.groupby(a['strata'],sort=True) if a['strata'] else [(None,df)]):
        parts=[g[g[a['factor']].astype(str)==v][a['value']].to_numpy(float) for v in a['levels']]
        stats=[(np.nansum(x),np.isfinite(x).sum(),len(x)) for x in parts]
        estimates.append(stats[1][0]/stats[1][1]-stats[0][0]/stats[0][1])
        sums=[[(s+(n-k)*v)/n for v in [a['lower'],a['upper']]] for s,k,n in stats]
        lower.append(sums[1][0]-sums[0][1]);upper.append(sums[1][1]-sums[0][0])
    return float(np.mean(estimates)),[float(np.mean(lower)),float(np.mean(upper))]


def event_audit(df,a):
    ts=pd.to_datetime(df[a['timestamp']]);values=df[a['value']].to_numpy(float);wet=df[a['wet']].to_numpy(float);onset=df[a['event']].to_numpy(float);w=a.get('window',6)
    buckets={}
    for i,t in enumerate(ts):buckets.setdefault((t.year,t.month,t.hour),[]).append(i)
    used=set();last=None;records=[]
    def valid(i,dry=False):
        if i<w or i+w>=len(df):return False
        ix=np.arange(i-w,i+w+1)
        if not np.all(np.diff(ts.iloc[ix].astype('int64'))==3600*10**9):return False
        if not np.isfinite(values[ix]).all() or not np.isfinite(wet[ix]).all():return False
        return bool((wet[ix]==0).all()) if dry else bool((wet[i-w:i]<=0).all())
    for i in np.flatnonzero(onset==1):
        t=ts.iloc[i]
        if (last is not None and t-last<=pd.Timedelta(hours=2*w)) or not valid(i):continue
        candidates=[j for j in buckets[(t.year,t.month,t.hour)] if ts.iloc[j] not in used and abs(ts.iloc[j]-t)>pd.Timedelta(hours=2*w)]
        candidates.sort(key=lambda j:(abs(ts.iloc[j]-t),ts.iloc[j]))
        j=next((j for j in candidates if valid(j,True)),None)
        if j is None:continue
        before=float(np.mean(values[i-w:i]));after=float(np.mean(values[i+1:i+w+1]));db=float(np.mean(values[j-w:j]));da=float(np.mean(values[j+1:j+w+1]))
        records.append({'_row_id':'event_'+str(df.iloc[i]['_row_id']),'timestamp':t.isoformat(),'dry_timestamp':ts.iloc[j].isoformat(),'year_month':t.strftime('%Y-%m'),'before':before,'after':after,'dry_before':db,'dry_after':da,'event_change':after-before,'dry_change':da-db,'change_difference':after-before-da+db})
        last=t;used.add(ts.iloc[j])
    return pd.DataFrame(records)


def numerical_checks(session,aliases,graph,evidence,close):
    checks=[];seed=session.view['seed']
    for n in graph['nodes']:
        op=n['op'];a=n['args'];ev=evidence[n['id']]
        if op not in ('cluster_contrast','cluster_summary','lag_correlation','run_test','bounded_contrast','event_windows'):continue
        df=session.objects[aliases[a['table']]].df
        if op=='event_windows':
            actual=session.objects[aliases[n['id']]].df;expected=event_audit(df,a)
            checks.append((n['id']+'_independent_matched_windows',list(actual)==list(expected) and len(actual)==len(expected) and all(close(actual[c].tolist(),expected[c].tolist()) for c in actual)))
            continue
        if op in ('cluster_contrast','cluster_summary'):est,ci=cluster_audit(df,a,seed,op=='cluster_summary')
        elif op=='lag_correlation':
            est,ci,count=lag_audit(df,a,seed);checks.append((n['id']+'_independent_exact_pairs',ev['n']==count))
        elif op=='run_test':
            est,ci,episodes,hours,maximum=run_audit(df,a,seed)
            checks.append((n['id']+'_independent_run_census',ev['episodes']==episodes and ev['exceedance_hours']==hours and ev['maximum_run']==maximum))
        else:est,ci=bounds_audit(df,a)
        checks.append((n['id']+'_independent_estimate',close(ev['estimate'],est)))
        checks.append((n['id']+'_independent_interval',close(ev['interval'],list(ci))))
    return checks
