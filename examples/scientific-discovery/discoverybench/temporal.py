"""Public generic time-series and clustered standardization primitives."""
import math
import numpy as np
import pandas as pd
import scipy.stats as st
from .protocol import require


def cluster_contrast(df,outcome,factor,levels,strata,cluster,statistic,replicates,seed):
    cols=[outcome,factor,cluster]+strata
    d=df.dropna(subset=cols).copy(); d=d[d[factor].astype(str).isin(levels)]
    groups=[g.index.to_numpy() for _,g in d.groupby(cluster,sort=True)]
    require(len(groups)>=8,'At least eight clusters required')
    keys=strata or None
    def estimate(g):
        cells=[]
        for _,cell in (g.groupby(keys,sort=True) if keys else [(None,g)]):
            a=cell.loc[cell[factor].astype(str)==levels[0],outcome].to_numpy(float)
            b=cell.loc[cell[factor].astype(str)==levels[1],outcome].to_numpy(float)
            if len(a) and len(b): cells.append((np.median(b)-np.median(a)) if statistic=='median' else (b.mean()-a.mean()))
        require(len(cells)>0,'No shared strata'); return float(np.mean(cells)),len(cells)
    est,k=estimate(d); rng=np.random.default_rng(seed); values=[]
    for _ in range(replicates):
        index=np.concatenate([groups[i] for i in rng.integers(len(groups),size=len(groups))])
        values.append(estimate(d.loc[index])[0])
    return est,np.quantile(values,[.025,.975]),{'n':len(d),'supported_strata':k,'candidate_strata':int(d.groupby(strata).ngroups) if strata else 1,'clusters':len(groups),'row_ids':d['_row_id'].tolist()}


def cluster_summary(df,outcome,cluster,statistic,replicates,seed):
    d=df.dropna(subset=[outcome,cluster]); groups=[g[outcome].to_numpy(float) for _,g in d.groupby(cluster,sort=True)]
    require(len(groups)>=8); fn=np.mean if statistic=='mean' else np.median
    rng=np.random.default_rng(seed); samples=[]
    for _ in range(replicates): samples.append(fn(np.concatenate([groups[i] for i in rng.integers(len(groups),size=len(groups))])))
    return float(fn(d[outcome])),np.quantile(samples,[.025,.975]),{'n':len(d),'clusters':len(groups),'row_ids':d['_row_id'].tolist()}


def event_windows(df,timestamp,value,event,wet,window):
    """Paired onset-minus-dry changes, exact clock windows and no overlapping events."""
    d=df.copy(); ts=pd.DatetimeIndex(pd.to_datetime(d[timestamp])); require(ts.is_unique and ts.is_monotonic_increasing)
    s=d.set_index(ts); records=[]; used=set(); last=None
    def window_values(t):
        times=pd.date_range(t-pd.Timedelta(hours=window),periods=2*window+1,freq='h')
        if not times.isin(s.index).all(): return None
        w=s.reindex(times)
        if w[value].isna().any() or w[wet].isna().any(): return None
        return w
    for t,row in s.iterrows():
        if row[event]!=1 or (last is not None and t-last<=pd.Timedelta(hours=2*window)): continue
        w=window_values(t)
        if w is None or np.any(w[wet].iloc[:window].to_numpy()>0): continue
        candidates=s.index[(s.index.year==t.year)&(s.index.month==t.month)&(s.index.hour==t.hour)]
        chosen=None; dry=None
        for candidate in sorted(candidates,key=lambda z:(abs(z-t),z)):
            if candidate==t or candidate in used or abs(candidate-t)<=pd.Timedelta(hours=2*window): continue
            v=window_values(candidate)
            if v is not None and np.all(v[wet].to_numpy()==0): chosen=candidate; dry=v; break
        if chosen is None: continue
        # Exclude onset hour; compare the preceding w with following w hours.
        before=float(w[value].iloc[:window].mean()); after=float(w[value].iloc[window+1:].mean())
        dry_before=float(dry[value].iloc[:window].mean()); dry_after=float(dry[value].iloc[window+1:].mean())
        records.append({'_row_id':'event_'+str(row['_row_id']),'timestamp':t.isoformat(),'dry_timestamp':chosen.isoformat(),
            'year_month':t.strftime('%Y-%m'),'before':before,'after':after,'dry_before':dry_before,'dry_after':dry_after,
            'event_change':after-before,'dry_change':dry_after-dry_before,'change_difference':after-before-dry_after+dry_before})
        used.add(chosen); last=t
    require(len(records)>=20,'Insufficient complete matched events','unsupported_evidence')
    return pd.DataFrame(records)


def lag_correlation(df,timestamp,value,lag,method,block,replicates,seed):
    ts=pd.DatetimeIndex(pd.to_datetime(df[timestamp])); require(ts.is_unique and ts.is_monotonic_increasing)
    source=pd.Series(df[value].to_numpy(float),index=ts)
    x=source.reindex(ts-pd.Timedelta(hours=lag)).to_numpy(); y=source.to_numpy()
    ok=np.isfinite(x)&np.isfinite(y); x=x[ok]; y=y[ok]; times=ts[ok]
    require(len(x)>100)
    # Fixed clock blocks preserve missing-time boundaries; no compressed-row lags.
    labels=times.asi8//(block*3600*10**9); groups=[np.flatnonzero(labels==k) for k in np.unique(labels)]
    def stat(i):
        return float(st.spearmanr(x[i],y[i]).statistic if method=='spearman' else np.corrcoef(x[i],y[i])[0,1])
    rng=np.random.default_rng(seed); samples=[]
    for _ in range(replicates):
        ix=np.concatenate([groups[i] for i in rng.integers(len(groups),size=len(groups))]); samples.append(stat(ix))
    return stat(np.arange(len(x))),np.quantile(samples,[.025,.975]),{'n':len(x),'lag_hours':lag,'clock_block_hours':block,'blocks':len(groups),'pair_row_ids':df.loc[ok,'_row_id'].tolist()}


def runs(ts,x):
    adjacency=np.r_[False,np.diff(ts.asi8)==3600*10**9]
    starts=x & ~(np.r_[False,x[:-1]] & adjacency)
    ends=x & ~(np.r_[x[1:],False] & np.r_[adjacency[1:],False])
    return np.flatnonzero(ends)-np.flatnonzero(starts)+1


def run_test(df,timestamp,value,threshold,strata,method,statistic,replicates,seed):
    ts=pd.DatetimeIndex(pd.to_datetime(df[timestamp])); require(ts.is_unique and ts.is_monotonic_increasing)
    v=df[value].to_numpy(float); observed=np.isfinite(v); exceed=observed & (v>threshold)
    pools=[g.index.to_numpy() for _,g in df.reset_index(drop=True).groupby(strata,sort=True)]
    def stat(x):
        rr=runs(ts,x)
        if statistic=='hours': return float(x.sum())
        if statistic=='mean_run': return float(np.mean(rr)) if len(rr) else 0.
        return float(np.mean(rr>=6)) if len(rr) else 0.
    rng=np.random.default_rng(seed); null=[]
    for _ in range(replicates):
        sim=np.zeros(len(v),dtype=bool)
        for pool in pools:
            ix=pool[observed[pool]]
            sim[ix]=rng.permutation(exceed[ix]) if method=='permutation' else rng.random(len(ix))<exceed[ix].mean()
        null.append(stat(sim))
    rr=runs(ts,exceed); obs=stat(exceed); quant=np.quantile(null,[.025,.975])
    return obs-float(np.mean(null)),[obs-quant[1],obs-quant[0]],{'n':int(observed.sum()),'observed_statistic':obs,'null_mean':float(np.mean(null)),
        'exceedance_hours':int(exceed.sum()),'episodes':len(rr),'maximum_run':int(max(rr,default=0)),
        'runs_at_least_6h':int(sum(rr>=6)),'threshold':threshold,'null_method':method,
        'interval_meaning':'Observed statistic minus central 95% independent-null simulation range; not an effect confidence interval',
        'monte_carlo_probability_se':float(math.sqrt(.025*.975/replicates))}


def bounded_contrast(df,value,factor,levels,strata,lower,upper):
    require(lower>=0 and upper>lower)
    cells=[]; observed=[]
    for _,g in (df.groupby(strata,sort=True) if strata else [(None,df)]):
        pieces=[g.loc[g[factor].astype(str)==level,value].to_numpy(float) for level in levels]
        require(all(len(v)>0 and np.isfinite(v).any() for v in pieces),'Unsupported sensitivity stratum')
        means=[np.nanmean(v) for v in pieces]; bounds=[]
        for v in pieces:
            count=np.isfinite(v); total=np.nansum(v); missing=np.sum(~count)
            bounds.append(((total+missing*lower)/len(v),(total+missing*upper)/len(v)))
        cells.append((bounds[1][0]-bounds[0][1],bounds[1][1]-bounds[0][0])); observed.append(means[1]-means[0])
    return float(np.mean(observed)),np.mean(cells,axis=0),{'n':len(df),'assumed_missing_range':[lower,upper],
        'interval_meaning':'Identification range under the declared bound for each unobserved value; sampling uncertainty is separate',
        'missing':int(df[value].isna().sum()),'strata':len(cells)}
