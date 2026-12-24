"""Private independent paired-loss and balanced-recall computations.

No model fitting and no engine metric helpers. Count-weighted bootstrap moments
provide a different numerical implementation from the public resampled metrics.
"""
import math
import numpy as np
from .engine import Predictions,Table
from .protocol import require


def score(predictions,baseline,outcomes,metric,seed,block=None,replicates=299,clusters=None):
    prediction={r['_row_id']:r['prediction'] for r in predictions}
    base={r['_row_id']:r['prediction'] for r in baseline} if baseline is not None else None
    ids=[rid for rid in prediction if rid in outcomes and outcomes[rid] is not None]
    require(len(ids)>5,'Insufficient observed evaluation outcomes','unsupported_evidence')
    if base is not None: require(set(prediction)==set(base),'Paired predictions must use identical rows')
    y=np.array([outcomes[rid] for rid in ids]); p=np.array([prediction[rid] for rid in ids]); n=len(ids)
    b=np.array([base[rid] for rid in ids]) if base is not None else None
    classification=metric.startswith('balanced_accuracy')
    labels=sorted(set(y)) if classification else []
    if classification:
        def statistic(w):
            values=[]
            for label in labels:
                mask=y==label; denom=np.sum(w[mask]); require(denom>0)
                correct=(p[mask]==label).astype(float)
                if b is not None: correct-=(b[mask]==label)
                values.append(float(w[mask]@correct/denom))
            return float(sum(values)/len(values))
    else:
        model_loss=np.abs(y.astype(float)-p.astype(float))
        loss=(np.abs(y.astype(float)-b.astype(float))-model_loss) if b is not None else model_loss
        def statistic(w): return float(w@loss/np.sum(w))
    rng=np.random.default_rng(seed); draws=[]
    groups=[np.flatnonzero(np.array([clusters[rid] for rid in ids])==g) for g in dict.fromkeys(clusters[rid] for rid in ids)] if clusters else None
    for _ in range(replicates):
        if block:
            starts=rng.integers(0,n,size=math.ceil(n/block)); samples=np.concatenate([(start+np.arange(block))%n for start in starts])[:n]
        elif groups: samples=np.concatenate([groups[i] for i in rng.integers(0,len(groups),size=len(groups))])
        elif classification: samples=np.concatenate([rng.choice(np.flatnonzero(y==label),size=np.sum(y==label),replace=True) for label in labels])
        else: samples=rng.integers(0,n,size=n)
        draws.append(statistic(np.bincount(samples,minlength=n)))
    interval=np.quantile(draws,[.025,.975]).tolist(); value=statistic(np.ones(n))
    result={'estimate':value,'interval':interval,'n':n,'metric':metric,'row_ids':ids,
            'category':'supported' if interval[0]>0 else 'opposed' if interval[1]<0 else 'inconclusive',
            'uncertainty':'moving_block_bootstrap' if block else 'cluster_bootstrap' if clusters else 'class_stratified_bootstrap' if classification else 'paired_row_bootstrap' if base is not None else 'row_bootstrap',
            'seed':seed,'replicates':replicates,'block':block}
    if classification:
        result['labels']=labels
        result['confusion']=[[int(np.sum((y==a)&(p==c))) for c in labels] for a in labels]
        result['balanced_accuracy']=float(sum(np.mean(p[y==c]==c) for c in labels)/len(labels))
    else:
        result['mae']=float(np.mean(np.abs(y.astype(float)-p.astype(float))))
        if b is not None: result['baseline_mae']=float(np.mean(np.abs(y.astype(float)-b.astype(float))))
    return result


def public_metric_audit(session,aliases,graph,evidence,close):
    checks=[]
    for node in graph['nodes']:
        if node['op']!='metrics': continue
        args=node['args']; p=session.objects[aliases[args['predictions']]]
        t=session.objects[aliases[args['table']]]
        b=session.objects[aliases[args['baseline']]] if 'baseline' in args else None
        actual={r['_row_id']:None if r[args['target']]!=r[args['target']] else r[args['target']] for r in t.df.to_dict('records')}
        clusters={r['_row_id']:r[args['cluster']] for r in t.df.to_dict('records')} if args.get('cluster') else None
        ev=evidence[node['id']]
        independent=score(p.df.to_dict('records'),b.df.to_dict('records') if b is not None else None,actual,
                          ev['metric'],session.view['seed'],args.get('block'),args.get('replicates',299),clusters)
        checks += [(node['id']+'_independent_metric',close(ev['estimate'],independent['estimate'])),
                   (node['id']+'_independent_metric_interval',close(ev['interval'],independent['interval']))]
    return checks


def private_forecast(prediction, private, session):
    """Evaluate the submitted fitted predictor on evaluator-only origin features.

    Never replay a participant graph against hidden data: arbitrary exploration
    must not turn into an oracle. Only the validated model/comparator is applied
    here, and only to the original held-out row identities.
    """
    import pandas as pd
    model=prediction.model
    rows=prediction.table.df
    expected=set(private['public_test_ids'])
    require(set(rows['_row_id'])==expected,'Private forecasts require the entire blind period')
    public=session.raw.set_index('_row_id').loc[rows['_row_id']].reset_index()
    require(set(rows.columns)==set(public.columns) and
            rows.set_index('_row_id').sort_index().equals(public.set_index('_row_id').sort_index()),
            'Private forecast inputs must be unchanged blind rows')
    table=rows.copy()
    for column in next(iter(private['forecast_features'].values())):
        table[column]=[private['forecast_features'][rid][column] for rid in rows['_row_id']]
    args=model.args
    if args['method']!='baseline':
        values=model.model.predict(table[args['features']])
    else:
        training=model.table.df; target=args['target']; y=training[target].dropna()
        if args['kind']=='column':
            values=table[args['features'][0]].fillna(y.mean()).to_numpy()
        elif args['kind']=='group_mean':
            by=args['features']
            means=training.groupby(by,dropna=False)[target].mean().reset_index(name='_mean')
            values=table.merge(means,on=by,how='left',sort=False)['_mean'].fillna(y.mean()).to_numpy()
        else:
            require(False,'Undeclared forecast comparator')
    frame=pd.DataFrame({'_row_id':rows['_row_id'].to_numpy(),'prediction':values})
    return Predictions(frame,model,Table(table,prediction.table.lineage))


def heldout_audits(session,aliases,graph,private,close):
    contract=session.view.get('audit_contract',{})
    audit_list=graph.get('audits',[]); audits={a['id']:a for a in audit_list}
    checks=[('heldout_audit_ids',len(audits)==len(audit_list) and set(audits)==set(contract))]
    results={}
    for key,c in contract.items():
        if key not in audits: checks.append((key+'_heldout_predictions',False)); continue
        a=audits[key]
        require(a['predictions'] in aliases and ('baseline' not in a or a['baseline'] in aliases),'Unknown heldout prediction link')
        p=session.objects[aliases[a['predictions']]]
        b=session.objects[aliases[a['baseline']]] if a.get('baseline') else None
        require(isinstance(p,Predictions) and (b is None or isinstance(b,Predictions)),'Heldout evidence requires prediction handles')
        actual=private['outcomes']; expected=set(private.get('audit_test_ids',{}).get(key,private['public_test_ids']))
        checks.append((key+'_heldout_rows',set(p.df['_row_id'])==expected))
        checks.append((key+'_heldout_train_disjoint',not set(p.model.table.df['_row_id'])&expected))
        if b is not None: checks.append((key+'_baseline_train_disjoint',not set(b.model.table.df['_row_id'])&expected))
        if session.view.get('private_test_features'):
            p=private_forecast(p,private,session)
            if b is not None: b=private_forecast(b,private,session)
        metric=c['metric']
        if metric=='dispersion_mae_gain':
            require(a.get('center') in aliases,'Dispersion audit requires mean predictions')
            center=session.objects[aliases[a['center']]]
            require(isinstance(center,Predictions),'Dispersion center must be predictions')
            checks.append((key+'_center_rows',set(center.df['_row_id'])==expected))
            checks.append((key+'_center_train_disjoint',not set(center.model.table.df['_row_id'])&expected))
            cp=dict(zip(center.df['_row_id'],center.df.prediction))
            actual={rid:None if y is None else abs(y-cp[rid]) for rid,y in actual.items() if rid in expected}
        clusters=private.get('clusters') if c.get('cluster') else None
        results[key]=score(p.df.to_dict('records'),b.df.to_dict('records') if b is not None else None,
                           actual,metric,session.view['seed'],c.get('block'),c.get('replicates',299),clusters)
        if metric=='dispersion_mae_gain':
            rows=p.df.loc[p.df['_row_id'].isin(actual)].copy(); rows['actual_error']=rows['_row_id'].map(actual)
            rows['dispersion_band']=__import__('pandas').qcut(rows.prediction.rank(method='first'),4,labels=False)
            results[key]['prediction_functional']='conditional_quantile' if p.model.args['method']=='quantile' else 'conditional_mean'
            results[key]['target_quantile']=p.model.args.get('quantile') if p.model.args['method']=='quantile' else None
            results[key]['calibration']=[{'quartile':int(q),'n':len(g),'predicted_error':float(g.prediction.mean()),'observed_error':float(g.actual_error.mean()),'observed_median_error':float(g.actual_error.median()),'fraction_below_prediction':float(np.mean(g.actual_error<=g.prediction))} for q,g in rows.groupby('dispersion_band')]
    return checks,results
