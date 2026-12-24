"""Private split/availability/paired-population rules for predictive questions."""
import csv
import datetime
import json
from pathlib import Path
import numpy as np

from .engine import Predictions,Predictor
from .public_cli import ROOT


def prediction_for_claim(claim,graph,session,aliases):
    node=next((n for n in graph['nodes'] if n['id']==claim['evidence']),None)
    if not node or node['op']!='metrics': return None,None,None
    args=node['args']; p=session.objects[aliases[args['predictions']]]
    b=session.objects[aliases[args['baseline']]] if args.get('baseline') else None
    t=session.objects[aliases[args['table']]]
    return p,b,(args,t)


def baseline_population(prediction,target,eligible,observed,population):
    """Check comparator target, prediction rows and effective training rows.

    Baselines retain missing training outcomes in their table, while learned
    models drop them. Permit either representation within the declared split.
    """
    if not isinstance(prediction,Predictions) or prediction.model.args.get('target')!=target:
        return False
    training=prediction.model.table.df
    return (target in training and set(prediction.df['_row_id'])==population and
            set(training['_row_id'])<=eligible and
            set(training.loc[training[target].notna(),'_row_id'])==observed)


def forecast_raw_checks(session):
    # Separate from construction's pandas groupby/shift/rolling pathway.
    groups={}
    with (ROOT/'data/raw/PRSA_data_2010.1.1-2014.12.31.csv').open() as f:
        for r in csv.DictReader(f):
            date=datetime.date(int(r['year']),int(r['month']),int(r['day']))
            groups.setdefault(date,[]).append(r)
    pm={}; daily={}
    for day,rows in groups.items():
        observed=[float(r['pm2.5']) for r in rows if r['pm2.5'] not in ('','NA')]
        pm[day]=sum(observed)/len(observed) if len(observed)>=18 else None
        daily[day]={'pm':pm[day],'coverage':len(observed),
                    'temperature':sum(float(r['TEMP']) for r in rows)/len(rows),
                    'dewpoint':sum(float(r['DEWP']) for r in rows)/len(rows),
                    'pressure':sum(float(r['PRES']) for r in rows)/len(rows),
                    'wind':sum(float(r['Iws']) for r in rows)/len(rows),
                    'wet_hours':sum(float(r['Ir'])>0 for r in rows)}
    registry=json.loads((ROOT/'registry.json').read_text())
    if (ROOT/'retired_registry.json').exists():
        registry.update(json.loads((ROOT/'retired_registry.json').read_text()))
    private=json.loads((ROOT/registry['A09']/'tests/holdout.json').read_text())
    target_ok=True; features_ok=True; splits_ok=True
    def equal(a,b):
        missing_a=a is None or (isinstance(a,float) and np.isnan(a))
        missing_b=b is None or (isinstance(b,float) and np.isnan(b))
        return missing_a and missing_b or not missing_a and not missing_b and bool(np.isclose(a,b,rtol=1e-10,atol=1e-9))
    for r in session.raw.to_dict('records'):
        day=datetime.date.fromisoformat(r['target_date']); prev=day-datetime.timedelta(days=1)
        if r['partition']=='test':
            target_ok &= r['pm_next_day']!=r['pm_next_day'] and equal(private['outcomes'][r['_row_id']],pm[day])
        else: target_ok &= equal(r['pm_next_day'],pm[day])
        if r['partition']=='test':
            hidden=private['forecast_features'][r['_row_id']]
            features_ok &= all(r[c]!=r[c] for c in hidden)
            r={**r,**hidden}
        for name in ('pm','coverage','temperature','dewpoint','pressure','wind','wet_hours'):
            features_ok &= equal(r[name+'_lag1'],daily.get(prev,{}).get(name))
        features_ok &= equal(r['pm_lag2'],pm.get(day-datetime.timedelta(days=2)))
        past=[pm.get(day-datetime.timedelta(days=k)) for k in range(1,8)]
        past=[x for x in past if x is not None]
        features_ok &= equal(r['pm_past7'],sum(past)/len(past) if len(past)>=3 else None)
        splits_ok &= r['partition']==('test' if day.year==2014 else 'validation' if day.year==2013 else 'train')
        features_ok &= equal(r['month'],day.month) and equal(r['month_sin'],np.sin(2*np.pi*day.month/12)) and equal(r['month_cos'],np.cos(2*np.pi*day.month/12))
    return [('raw_daily_targets_and_private_labels',target_ok),('raw_forecast_origin_features',features_ok),('raw_chronological_partitions',splits_ok)]


def forecast_checks(graph,session,aliases,evidence):
    checks=forecast_raw_checks(session); claims={c['id']:c for c in graph['claims']}
    raw=session.raw; target='pm_next_day'
    train=set(raw.loc[(raw.partition=='train')&raw[target].notna(),'_row_id'])
    valid=set(raw.loc[(raw.partition=='validation')&raw[target].notna(),'_row_id'])
    development=set(raw.loc[(raw.partition!='test')&raw[target].notna(),'_row_id'])
    train_all=set(raw.loc[raw.partition=='train','_row_id'])
    valid_all=set(raw.loc[raw.partition=='validation','_row_id'])
    development_all=set(raw.loc[raw.partition!='test','_row_id'])
    test=set(raw.loc[raw.partition=='test','_row_id'])
    audits={a['id']:a for a in graph.get('audits',[])}
    for key,baseline in [('gain_persistence','column'),('gain_seasonal','group_mean')]:
        c=claims.get(key); ok=False
        if c:
            p,b,details=prediction_for_claim(c,graph,session,aliases)
            if isinstance(p,Predictions) and isinstance(b,Predictions):
                args,table=details; ev=evidence[c['evidence']]
                ok=(set(p.model.table.df['_row_id'])==train and set(table.df.loc[table.df[target].notna(),'_row_id'])==valid and
                    set(ev['row_ids'])==valid and args['target']==target and p.model.args['target']==target and args.get('block',0)>=7 and
                    set(p.df['_row_id'])==valid_all and baseline_population(b,target,train_all,train,valid_all) and
                    ev['metric']=='mae_gain' and
                    b.model.args.get('kind')==baseline and len(p.model.args['features'])>=2 and
                    set(p.model.args['features'])<=set(session.view['predictor_allowlist']))
                if baseline=='column': ok &= b.model.args['features']==['pm_lag1']
                else: ok &= b.model.args['features']==['month']
                a=audits.get(key)
                if not a: ok=False
                elif a['predictions'] in aliases and a.get('baseline') in aliases:
                    final=session.objects[aliases[a['predictions']]]; fb=session.objects[aliases[a['baseline']]]
                    ok &= (isinstance(final,Predictions) and isinstance(fb,Predictions) and set(final.df['_row_id'])==test and
                        set(final.model.table.df['_row_id'])==development and final.model.args==p.model.args and
                        fb.model.args==b.model.args and baseline_population(fb,target,development_all,development,test))
                else: ok=False
        checks.append((key+'_forecast_design',ok))
    checks.append(('coverage_diagnostic',any(n['op']=='inspect' and evidence[n['id']].get('n')==len(raw) and
                                             'partition' in evidence[n['id']].get('schema',{}) for n in graph['nodes'])))
    return checks


def ecological_prediction_checks(task,graph,session,aliases,evidence):
    import pandas as pd
    from .ecology_rules import source,same
    raw=source(session); public=session.raw.set_index('_row_id',drop=False)
    target='species' if task=='E03' else 'rings'
    claims={c['id']:c for c in graph['claims']}; key='bill_information' if task=='E03' else 'tissue_gain'
    train=set(public.loc[(public.partition=='train')&public[target].notna(),'_row_id'])
    valid=set(public.loc[(public.partition=='validation')&public[target].notna(),'_row_id'])
    dev=set(public.loc[(public.partition!='test')&public[target].notna(),'_row_id'])
    test=set(public.loc[public.partition=='test','_row_id'])
    registry=json.loads((ROOT/'registry.json').read_text()); private=json.loads((ROOT/registry[task]/'tests/holdout.json').read_text())
    labels_ok=all(public.loc[rid,target]!=public.loc[rid,target] and private['outcomes'][rid]==raw.loc[rid,target] for rid in test)
    labels_ok &= same(public.loc[list(train|valid),target],raw.loc[list(train|valid),target])
    checks=[('raw_public_and_private_outcomes',labels_ok)]
    if task=='E03':
        checks.append(('sampling_year_split',all(r['partition']=={2007:'train',2008:'validation',2009:'test'}[r['year']] for r in public.to_dict('records'))))
        checks.append(('label_proxy_excluded','island' not in public and session.view['predictor_allowlist']==['bill_length_mm','bill_depth_mm']))
        expected_full={'bill_length_mm','bill_depth_mm'}; expected_base=None
    else:
        original=raw.drop(columns=['_row_id']); groups=pd.util.hash_pandas_object(original,index=False).astype(str)
        membership={}
        for rid,g in zip(raw.index,groups): membership.setdefault(g,set()).add(public.loc[rid,'partition'])
        checks.append(('exact_record_group_split',all(len(parts)==1 for parts in membership.values())))
        checks.append(('test_group_fraction',abs(sum(next(iter(parts))=='test' for parts in membership.values())/len(membership)-.25)<.002))
        expected_base={'sex','length','diameter','height','whole_weight'}
        expected_full=expected_base|{'shucked_weight','viscera_weight','shell_weight'}
    source_feature_ok=all(same(public.loc[raw.index,c],raw[c]) for c in expected_full)
    checks.append(('raw_predictor_values',source_feature_ok))
    c=claims.get(key); ok=False; audits={a['id']:a for a in graph.get('audits',[])}
    if c:
        p,b,details=prediction_for_claim(c,graph,session,aliases)
        if isinstance(p,Predictions) and isinstance(b,Predictions):
            args,t=details
            ok=(set(p.model.table.df['_row_id'])==train and set(p.model.args['features'])==expected_full and
                set(evidence[c['evidence']]['row_ids'])==valid and set(t.df.loc[t.df[target].notna(),'_row_id'])==valid and
                args['target']==target and p.model.args['target']==target and
                set(p.df['_row_id'])==valid and baseline_population(b,target,train,train,valid) and
                evidence[c['evidence']]['metric']==('balanced_accuracy_gain' if task=='E03' else 'mae_gain'))
            if task=='E03':
                ok &= b.model.args.get('kind')=='majority' and bool(evidence[c['evidence']].get('confusion'))
            else:
                ok &= set(b.model.table.df['_row_id'])==train and set(b.model.args['features'])==expected_base and p.model.args['method']==b.model.args['method']
            a=audits.get(key)
            if a and a['predictions'] in aliases and a.get('baseline') in aliases:
                final=session.objects[aliases[a['predictions']]]; fb=session.objects[aliases[a['baseline']]]
                ok &= (isinstance(final,Predictions) and isinstance(fb,Predictions) and set(final.df['_row_id'])==test and
                       set(final.model.table.df['_row_id'])==dev and final.model.args==p.model.args and fb.model.args==b.model.args and
                       baseline_population(fb,target,dev,dev,test))
                if task=='E09': ok &= set(fb.model.table.df['_row_id'])==dev
            else: ok=False
    checks.append((key+'_paired_heldout_design',ok))
    return [(name,bool(value)) for name,value in checks]
