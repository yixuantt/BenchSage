"""Evaluator-only numerical cross-checks, separate from engine fitting code.

QR/lstsq and direct sandwich identities check statsmodels outputs. The E02 raw
CSV oracle separately builds its designs without pandas or engine helpers.
"""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.linalg import lstsq
from scipy.interpolate import BSpline
from scipy.optimize import minimize
from scipy.special import expit


def propensity_scores(frame,args):
    """Direct penalized likelihood and analytic gradient/Hessian; no sklearn."""
    observed=frame[args['group']].notna().to_numpy(); values=frame[args['features']].to_numpy(float)
    medians=np.nanmedian(values[observed],axis=0); values=np.where(np.isnan(values),medians,values)
    mean=values[observed].mean(axis=0); scale=values[observed].std(axis=0); scale[scale==0]=1
    X=np.column_stack([np.ones(len(values)),(values-mean)/scale]); train=X[observed]
    levels=sorted(frame.loc[observed,args['group']].astype(str).unique()); y=(frame.loc[observed,args['group']].astype(str)==levels[1]).to_numpy(float)
    penalty=np.diag([0]+[args.get('alpha',1)]*len(args['features']))
    def loss(b):
        eta=train@b; return float(np.sum(np.logaddexp(0,eta)-y*eta)+.5*b@penalty@b)
    def gradient(b): return train.T@(expit(train@b)-y)+penalty@b
    def hessian(b):
        p=expit(train@b); return train.T@((p*(1-p))[:,None]*train)+penalty
    fit=minimize(loss,np.zeros(X.shape[1]),jac=gradient,hess=hessian,method='trust-exact',options={'gtol':1e-6,'maxiter':300})
    probability=expit(X@fit.x); weights=np.where(frame[args['group']].astype(str)==levels[1],1-probability,probability); weights[~observed]=np.nan
    return probability,weights,float(np.max(np.abs(gradient(fit.x))))


def design_matrix(frame,args,training=None):
    """Independent categorical/polynomial/SciPy B-spline construction, no patsy."""
    training=frame if training is None else training
    columns={}
    def add(name,values):
        if name in columns: raise ValueError('Ambiguous design column name')
        columns[name]=values
    effects={c:[c] for c in args.get('numeric',[])}
    if args.get('intercept',True): add('intercept',np.ones(len(frame)))
    for c in args.get('numeric',[]): add(c,frame[c].to_numpy(float))
    for c in args.get('categorical',[]):
        levels=sorted(training[c].dropna().astype(str).unique())
        effects[c]=[c+'__'+level for level in levels[1:]]
        for level in levels[1:]: add(c+'__'+level,(frame[c].astype(str).to_numpy()==level).astype(float))
    for p in args.get('powers',[]):
        for degree in range(2,p['degree']+1): add(p['column']+'__power'+str(degree),frame[p['column']].to_numpy(float)**degree)
    for p in args.get('spline',[]):
        c=p['column']; x=training[c].to_numpy(float); inner=p['df']-3
        knots=np.r_[[np.min(x)]*4,np.quantile(x,np.linspace(0,1,inner+2)[1:-1]),[np.max(x)]*4]
        matrix=BSpline.design_matrix(frame[c].to_numpy(float),knots,3).toarray()[:,1:]
        for j in range(p['df']): add(c+'__spline'+str(j+1),matrix[:,j])
    for a,b in args.get('interactions',[]):
        left=effects[a]
        right=effects[b]
        for ca in left:
            for cb in right: add(ca+'__X__'+cb,columns[ca]*columns[cb])
    return np.column_stack(list(columns.values())),list(columns)


def stratified_interval(table,args,seed):
    needed=[args['outcome'],args['factor']]+args['strata']
    d=table.dropna(subset=needed); d=d.loc[d[args['factor']].astype(str).isin(args['levels'])]
    grouped=list(d.groupby(args['strata'],dropna=False,sort=True)) if args['strata'] else [((),d)]
    pairs=[]
    for key,g in grouped:
        values=[g.loc[g[args['factor']].astype(str)==level,args['outcome']].to_numpy(float) for level in args['levels']]
        if all(len(v)>=2 for v in values): pairs.append(values)
    weights=np.array([sum(len(v) for v in pair) for pair in pairs],float) if args.get('weights','empirical')=='empirical' else np.ones(len(pairs))
    weights/=weights.sum(); rng=np.random.default_rng(seed); estimates=[]
    def sample_stat(values):
        ids=rng.integers(0,len(values),size=len(values)); counts=np.bincount(ids,minlength=len(values))
        if args.get('statistic','mean')=='mean': return float(counts@values/len(values))
        order=np.argsort(values); cumulative=np.cumsum(counts[order]); n=len(values)
        return float((values[order[np.searchsorted(cumulative,(n-1)//2+1)]]+values[order[np.searchsorted(cumulative,n//2+1)]])/2)
    for _ in range(args.get('replicates',299)):
        differences=[]
        for lower,upper in pairs:
            hi=sample_stat(upper); lo=sample_stat(lower); differences.append(hi-lo)
        estimates.append(float(weights@differences))
    return np.quantile(estimates,[.025,.975])


def least_squares(X,y,covariance='HC3',groups=None,lags=24):
    X=np.asarray(X,float); y=np.asarray(y,float)
    beta=lstsq(X,y,lapack_driver='gelsy')[0]
    residual=y-X@beta
    bread=np.linalg.inv(X.T@X)
    if covariance=='HC3':
        h=np.sum((X@bread)*X,axis=1)
        scores=X*(residual/(1-h))[:,None]
        cov=bread@(scores.T@scores)@bread
    elif covariance=='cluster':
        unique=np.unique(groups)
        scores=np.stack([np.sum(X[np.asarray(groups)==g]*residual[np.asarray(groups)==g,None],axis=0) for g in unique])
        correction=len(unique)/(len(unique)-1)*(len(X)-1)/(len(X)-X.shape[1])
        cov=correction*bread@(scores.T@scores)@bread
    elif covariance=='HAC':
        scores=X*residual[:,None]; meat=scores.T@scores
        for lag in range(1,lags+1):
            lagged=scores[lag:].T@scores[:-lag]; meat+=(1-lag/(lags+1))*(lagged+lagged.T)
        cov=bread@meat@bread
    else:
        cov=bread*np.sum(residual**2)/(len(X)-X.shape[1])
    return beta,cov


def huber(X,y):
    X=np.asarray(X,float); y=np.asarray(y,float); n,k=X.shape
    beta=lstsq(X,y,lapack_driver='gelsy')[0]
    for _ in range(100):
        residual=y-X@beta; scale=np.median(np.abs(residual))/.6744897501960817
        z=residual/max(scale,1e-15); weight=np.minimum(1,1.345/np.maximum(np.abs(z),1e-15))
        updated=lstsq(X*np.sqrt(weight)[:,None],y*np.sqrt(weight),lapack_driver='gelsy')[0]
        if np.max(np.abs(updated-beta))<1e-9: beta=updated; break
        beta=updated
    residual=y-X@beta; scale=np.median(np.abs(residual))/.6744897501960817
    z=residual/scale; psi=np.clip(z,-1.345,1.345); derivative=(np.abs(z)<=1.345).astype(float)
    m=np.mean(derivative); correction=1+k/n*np.var(derivative)/m**2
    multiplier=correction**2*np.sum(psi**2)/(n-k)*scale**2/m**2
    return beta,multiplier*np.linalg.inv(X.T@X)


def e02_raw(root):
    with (root/'data/raw/penguins.csv').open() as f: rows=list(csv.DictReader(f))
    out={}
    for label,cats in [('pooled',[]),('within',['species']),('sex_conditioned',['species','sex'])]:
        use=[r for r in rows if all(r[c] not in ('','NA') for c in ['flipper_length_mm','body_mass_g']+cats)]
        lv={c:sorted({r[c] for r in use}) for c in cats}
        X=np.array([[1,float(r['flipper_length_mm'])]+[float(r[c]==v) for c in cats for v in lv[c][1:]] for r in use])
        y=np.array([float(r['body_mass_g']) for r in use])
        b,cov=least_squares(X,y)
        se=np.sqrt(cov[1,1]); out[label]={'estimate':b[1],'interval':[b[1]-1.959963984540054*se,b[1]+1.959963984540054*se],
                                        'n':len(use),'standard_error':se}
    return out


def independent_bootstrap(table,args,seed):
    # Index-draw counts -> weighted moments. No resampled DataFrames or engine
    # statistic functions are used; this is a distinct numerical pathway.
    needed=[args['y']]+([args['x']] if args.get('x') else [])+(args.get('strata') or [])+(args.get('adjust_by') or [])
    if args.get('factor'): needed.append(args['factor'])
    if args.get('cluster'): needed.append(args['cluster'])
    d=table.dropna(subset=needed).reset_index(drop=True)
    n=len(d); y=d[args['y']].to_numpy(float); x=d[args['x']].to_numpy(float) if args.get('x') else None
    statistic=args['statistic']; strata=args.get('strata')
    pools=[g.index.to_numpy() for _,g in d.groupby(strata,dropna=False)] if strata else [np.arange(n)]
    clusters=[g.index.to_numpy() for _,g in d.groupby(args['cluster'],sort=True)] if args.get('cluster') else None
    rng=np.random.default_rng(seed); values=[]
    adjusted=[g.index.to_numpy() for _,g in d.groupby(args['adjust_by'],dropna=False)] if args.get('adjust_by') else None
    for _ in range(args.get('replicates',299)):
        if args.get('block'):
            block=args['block']; starts=rng.integers(0,n,size=int(np.ceil(n/block)))
            ids=np.concatenate([(start+np.arange(block))%n for start in starts])[:n]
        elif clusters:
            ids=np.concatenate([clusters[i] for i in rng.integers(0,len(clusters),size=len(clusters))])
        else: ids=np.concatenate([rng.choice(pool,size=len(pool),replace=True) for pool in pools])
        w=np.bincount(ids,minlength=n).astype(float); w/=w.sum()
        my=w@y
        if statistic=='mean': v=my
        elif statistic=='slope':
            if adjusted:
                numerator=0; denominator=0
                for group in adjusted:
                    wg=w[group]; total=wg.sum()
                    if total==0: continue
                    mxg=wg@x[group]/total; myg=wg@y[group]/total
                    numerator+=wg@((x[group]-mxg)*(y[group]-myg))
                    denominator+=wg@((x[group]-mxg)**2)
                v=numerator/denominator
            else:
                mx=w@x; v=(w@(x*y)-mx*my)/(w@(x*x)-mx*mx)
        elif statistic=='difference':
            masks=[d[args['factor']].astype(str).to_numpy()==level for level in args['levels']]
            means=[(w[mask]@y[mask])/np.sum(w[mask]) for mask in masks]; v=means[1]-means[0]
        elif args.get('method','pearson')=='pearson':
            mx=w@x; v=(w@(x*y)-mx*my)/np.sqrt((w@(x*x)-mx*mx)*(w@(y*y)-my*my))
        else:
            from scipy.stats import rankdata
            xx=rankdata(x[ids]); yy=rankdata(y[ids]); v=np.dot(xx-xx.mean(),yy-yy.mean())/np.sqrt(np.sum((xx-xx.mean())**2)*np.sum((yy-yy.mean())**2))
        values.append(v)
    return np.quantile(values,[.025,.975])
