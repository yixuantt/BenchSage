"""Private wine estimand, source, support and prediction-design audit.

These rules inspect measured values and populations, not canonical node IDs.
"""
import csv
import hashlib
import json
import numpy as np
import pandas as pd

from .engine import Table,Fit,Predictions
from .ecology_rules import same,info,fit_matches,diagnostic
from .predictive_rules import prediction_for_claim
from .public_cli import ROOT

CHEM=['fixed_acidity','volatile_acidity','citric_acid','residual_sugar','chlorides','free_sulfur_dioxide','total_sulfur_dioxide','density','pH','sulphates','alcohol']
SUPPORT=['alcohol','volatile_acidity','residual_sugar','density','pH','sulphates']

def raw_source(task):
    rows=[]
    for kind in ['red','white']:
        with (ROOT/f'data/raw/winequality-{kind}.csv').open() as f:
            for record in csv.DictReader(f,delimiter=';'):
                rows.append({**{k.replace(' ','_'):float(v) for k,v in record.items()},'type':kind})
    raw=pd.DataFrame(rows)
    if task in ('C06','C07','C09'):
        registry=json.loads((ROOT/'registry.json').read_text()); p=ROOT/registry[task]
        mapping=json.loads((p/'tests/source_rows.json').read_text())
        identity={entry['zero_based_source_record']+(1599 if entry['file']=='winequality-white.csv' else 0):rid for rid,entry in mapping.items()}
        raw['_row_id']=[identity[i] for i in range(len(raw))]
    else: raw['_row_id']=['r'+hashlib.sha256((task+':'+str(i)).encode()).hexdigest()[:20] for i in range(len(raw))]
    if task=='C10':
        g=pd.util.hash_pandas_object(raw.drop(columns='_row_id').assign(quality=lambda d:d.quality.astype(int)),index=False).astype(str)
        raw['record_group']=g.map(lambda v:'g'+hashlib.sha256(v.encode()).hexdigest()[:20])
    return raw.set_index('_row_id',drop=False)

def support_item(graph,session,aliases,raw,wanted_ids=None):
    for n in graph['nodes']:
        if n['op']!='overlap' or n['args']['group']!='type' or set(n['args']['variables'])!=set(SUPPORT): continue
        t=session.objects[aliases[n['id']]]; trim=n['args'].get('trim',.05)
        selected=pd.Series(True,index=raw.index)
        for c in SUPPORT:
            bytype=[[float(v) for v in raw.loc[raw.type==kind,c]] for kind in ['red','white']]
            lo=max(np.quantile(v,trim) for v in bytype); hi=min(np.quantile(v,1-trim) for v in bytype)
            selected &= raw[c].between(lo,hi)
        if set(t.df['_row_id'])==set(raw.loc[selected,'_row_id']) and (wanted_ids is None or set(t.df['_row_id'])==wanted_ids) and all(np.sum(t.df.type==kind)>=25 for kind in ['red','white']):
            return t,selected
    return None,None

def observational(task,graph,session,aliases,evidence,raw):
    get=lambda key:info(key,graph,session,aliases)
    checks=[('source_coverage',diagnostic(graph,evidence,raw,['type']))]
    if task=='C01':
        checks += [('marginal_alcohol_association',fit_matches(get('marginal'),raw,'quality',{'alcohol':'alcohol'},weights={'alcohol':1})),('conditional_chemistry_and_type',fit_matches(get('conditional'),raw,'quality',{c:c for c in CHEM},['type'],weights={'alcohol':1}))]
    elif task=='C02':
        for key,weights in [('red',{'volatile_acidity':1}),('white',{'volatile_acidity':1,'volatile_acidity__X__type__white':1}),('interaction',{'volatile_acidity__X__type__white':1})]:
            item=get(key)
            valid=fit_matches(item,raw,'quality',{'volatile_acidity':'volatile_acidity','alcohol':'alcohol'},['type'],weights=weights,allow_shape=True)
            valid &= item is not None and isinstance(item['fit'],Fit) and {tuple(p) for p in item['fit'].args.get('interactions',[])}=={('volatile_acidity','type')} and not item['fit'].args.get('powers') and not item['fit'].args.get('spline')
            checks.append((key+'_joint_type_interaction',valid))
        from .design_audit import joint_difference
        checks.append(('coherent_joint_type_interaction',joint_difference(get('white'),get('red'),get('interaction'),evidence)))
    elif task=='C03':
        for kind in ['red','white']:
            item=get(kind); valid=False
            if item and item['op']=='curve':
                args=item['fit'].args; var=item['args']['variable']; num={var:'fixed_acidity'}
                valid=fit_matches(item,raw,'pH',num,mask=raw.type==kind,allow_shape=True)
                from .design_audit import curve_population
                valid &= curve_population(item)
                valid &= same(item['fit'].table.df[var],raw.loc[item['fit'].table.df['_row_id'],'fixed_acidity']) and len(item['args']['ranges'])==1
                valid &= bool(args.get('numeric') or args.get('spline')) and not args.get('interactions')
            checks.append((kind+'_supported_acid_ph_curve',valid))
        checks.append(('non_equivalence_diagnostic',any(n['op']=='association' and n['args'].get('x')=='fixed_acidity' and n['args'].get('y')=='pH' and n['args'].get('by')==['type'] and set(evidence[n['id']]['row_ids'])==set(raw.index) for n in graph['nodes'])))
    elif task=='C04':
        for key,col in [('sugar','residual_sugar'),('alcohol','alcohol')]: checks.append((key+'_joint_density_contribution',fit_matches(get(key),raw,'density',{'residual_sugar':'residual_sugar','alcohol':'alcohol'},['type'],weights={col:1})))
        checks.append(('joint_fit_diagnostic',any(n['op']=='fit' and evidence[n['id']].get('condition_number',0)>0 and evidence[n['id']].get('residual_rmse',0)>0 for n in graph['nodes'])))
    elif task=='C05':
        y=lambda r:r.free_sulfur_dioxide/r.total_sulfur_dioxide
        bounded=(raw.total_sulfur_dioxide>0)&y(raw).between(0,1)
        for key,weights in [('ph_share',{'pH':1}),('type_share',{'type__white':1})]: checks.append((key+'_physical_fraction',fit_matches(get(key),raw,y,{'pH':'pH','alcohol':'alcohol'},['type'],mask=bounded,weights=weights)))
        audited=False
        for n in graph['nodes']:
            if n['op']!='inspect': continue
            table=session.objects[aliases[n['args']['table']]]
            if set(table.df['_row_id'])!=set(raw.index): continue
            d=table.df.set_index('_row_id'); ratio=y(raw).loc[d.index]
            audited |= any(same(d[c],ratio) and c in evidence[n['id']].get('summary',{}) for c in d if pd.api.types.is_numeric_dtype(d[c]))
        checks.append(('physical_ratio_bounds_audit',audited))
    elif task=='C08':
        item=get('comparable_type'); wanted=set(item['table'].df['_row_id']) if item and isinstance(item['table'],Table) else None
        support,mask=support_item(graph,session,aliases,raw,wanted); valid=False
        checks.append(('independent_common_support_selection',support is not None))
        if support is not None and item:
            if item['op']=='standardize':
                valid=fit_matches(item,raw,'quality',{c:c for c in SUPPORT},['type'],mask=mask,allow_weight=True) and item['args']['factor']=='type' and item['args']['levels']==['red','white']
                if 'weight' in item['fit'].args:
                    weighting=item['fit'].table.lineage.get('operation',{}).get('propensity',{})
                    valid &= weighting.get('group')=='type' and set(weighting.get('features',[]))==set(SUPPORT) and item['fit'].args['weight']==weighting.get('name','')+'__weight'
                standard=session.objects[aliases[item['args']['table']]]
                valid &= set(standard.df['_row_id'])==set(support.df['_row_id'])
            elif item['op']=='stratified_contrast':
                args=item['args']; table=item['table']; d=table.df.set_index('_row_id')
                valid=args['outcome']=='quality' and args['factor']=='type' and args['levels']==['red','white'] and len(args['strata'])==6 and set(d.index)==set(support.df['_row_id'])
                valid &= same(d.quality,raw.loc[d.index,'quality']) and same(d.type,raw.loc[d.index,'type'])
                used=set()
                for s in args['strata']:
                    matches=[]
                    if set(d[s].unique())=={0,1}:
                        for c in SUPPORT:
                            if c in used: continue
                            values=raw.loc[d.index,c]
                            if values.loc[d[s]==0].max()<values.loc[d[s]==1].min(): matches.append(c)
                    if not matches: valid=False
                    else: used.add(matches[0])
                valid &= evidence[item['node']['id']]['n']>=100
        checks.append(('support_adjusted_observational_type_contrast',valid))
    elif task=='C10':
        full=get('full'); dep=get('dependence'); x={'alcohol':'alcohol','volatile_acidity':'volatile_acidity'}
        checks.append(('row_independent_comparison',fit_matches(full,raw,'quality',x,['type'],weights={'alcohol':1})))
        unique=~raw.drop(columns=['_row_id','record_group']).duplicated()
        valid=fit_matches(dep,raw,'quality',x,['type'],mask=unique,weights={'alcohol':1})
        clustered=fit_matches(dep,raw,'quality',x,['type'],weights={'alcohol':1},covariances=('cluster',))
        if clustered:
            fit=dep['fit']; cluster=fit.args.get('cluster'); d=fit.table.df.set_index('_row_id')
            # Equality of the partition, independent of arbitrary group labels.
            group_sizes=d.groupby(cluster).size().to_numpy(); original_groups=raw.drop(columns=['_row_id','record_group']).groupby(CHEM+['quality','type'],dropna=False).size().to_numpy()
            clustered=sorted(group_sizes)==sorted(original_groups) and all(g[CHEM+['quality','type']].drop_duplicates().shape[0]==1 for _,g in d.groupby(cluster))
        checks.append(('record_dependence_precision_sensitivity',valid or clustered))
        checks.append(('exact_record_census',any(n['op']=='inspect' and evidence[n['id']].get('n')==int(unique.sum()) and set(evidence[n['id']].get('row_ids',[]))==set(raw.loc[unique,'_row_id']) for n in graph['nodes'])))
    return checks

def prediction_sources(task,session,raw):
    public=session.raw.set_index('_row_id',drop=False); target='type' if task=='C06' else 'quality'
    registry=json.loads((ROOT/'registry.json').read_text()); private=json.loads((ROOT/registry[task]/'tests/holdout.json').read_text())
    test=set(public.loc[public.partition=='test','_row_id']); dev=set(public.index)-test
    values=all(same(public.loc[raw.index,c],raw[c]) for c in CHEM)
    values &= same(public.loc[list(dev),target],raw.loc[list(dev),target]) and all(pd.isna(public.loc[rid,target]) and private['outcomes'][rid]==raw.loc[rid,target] for rid in test)
    groups=raw.groupby(CHEM+['quality','type'],dropna=False)['_row_id'].agg(list)
    grouping=all(len(set(public.loc[ids,'partition']))==1 and len(set(public.loc[ids,'record_group']))==1 for ids in groups)
    grouping &= public.record_group.nunique()==len(groups)
    fraction=all(abs(sum(public.loc[ids[0],'partition']=='test' for ids in groups if raw.loc[ids[0],'type']==kind)/sum(raw.loc[ids[0],'type']==kind for ids in groups)-.25)<.002 for kind in ['red','white'])
    return public,private,[('raw_predictors_and_blind_outcomes',values),('exact_record_group_split',grouping),('type_stratified_test_fraction',fraction)]

def wine_predictions(task,graph,session,aliases,evidence,raw):
    public,private,checks=prediction_sources(task,session,raw); target='type' if task=='C06' else 'quality'; audits={a['id']:a for a in graph.get('audits',[])}
    sets={part:set(public.loc[public.partition==part,'_row_id']) for part in ['train','validation','test']}; sets['development']=sets['train']|sets['validation']
    def prediction_valid(p,training,population,features=None,target_name=None):
        return (isinstance(p,Predictions) and set(p.df['_row_id'])==population and set(p.model.table.df['_row_id'])==training and (features is None or set(p.model.args['features'])==set(features)) and (target_name is None or p.model.args['target']==target_name))
    for c in graph['claims']:
        key=c['id']; p,b,details=prediction_for_claim(c,graph,session,aliases); a=audits.get(key); valid=False
        if details and isinstance(p,Predictions) and isinstance(b,Predictions) and a and a['predictions'] in aliases and a.get('baseline') in aliases:
            args,table=details; final=session.objects[aliases[a['predictions']]]; fb=session.objects[aliases[a['baseline']]]
            valid=args.get('cluster')=='record_group' and set(evidence[c['evidence']]['row_ids'])==set(table.df['_row_id'])
            valid &= evidence[c['evidence']]['metric']==('balanced_accuracy_gain' if task=='C06' else 'mae_gain')
            if task=='C06':
                valid &= args['target']==target
                feature_sets={'physical_gain':set(CHEM)-{'residual_sugar','density','alcohol'},'acid_gain':set(CHEM)-{'fixed_acidity','volatile_acidity','citric_acid','pH'}}
                valid &= prediction_valid(p,sets['train'],sets['validation'],CHEM,'type') and prediction_valid(final,sets['development'],sets['test'],CHEM,'type') and p.model.args==final.model.args and b.model.args==fb.model.args
                if key=='chemistry_gain': valid &= b.model.args.get('kind')=='majority' and prediction_valid(b,sets['train'],sets['validation'],target_name='type') and prediction_valid(fb,sets['development'],sets['test'],target_name='type')
                elif key in feature_sets: valid &= prediction_valid(b,sets['train'],sets['validation'],feature_sets[key],'type') and prediction_valid(fb,sets['development'],sets['test'],feature_sets[key],'type') and b.model.args['method']==p.model.args['method']
                else: valid=False
                valid &= bool(evidence[c['evidence']].get('confusion'))
            elif task=='C07':
                valid &= args['target']==target
                if key not in ['red','white']: valid=False
                else:
                    source='white' if key=='red' else 'red'
                    ids=lambda part,kind:set(public.loc[(public.index.isin(sets[part]))&(public.type==kind),'_row_id'])
                    valid &= prediction_valid(p,ids('train',source),ids('validation',key),CHEM,'quality') and prediction_valid(b,ids('train',key),ids('validation',key),CHEM,'quality') and prediction_valid(final,ids('development',source),ids('test',key),CHEM,'quality') and prediction_valid(fb,ids('development',key),ids('test',key),CHEM,'quality')
                    valid &= p.model.args==final.model.args and b.model.args==fb.model.args and p.model.args['method']==b.model.args['method']
            else:
                valid &= set(table.df['_row_id'])==sets['validation'] and prediction_valid(p,sets['train'],sets['validation'],CHEM+['type']) and prediction_valid(final,sets['development'],sets['test'],CHEM+['type']) and p.model.args==final.model.args and b.model.args==fb.model.args
                center_link=a.get('center'); center=session.objects[aliases[center_link]] if center_link in aliases else None
                if not isinstance(center,Predictions):
                    checks.append((key+'_grouped_prediction_design',False)); continue
                valid &= prediction_valid(center,sets['development'],sets['test'],CHEM+['type'],'quality')
                mean_methods=[]; mean_options=[]
                for error_model,baseline,training in [(p.model,b,sets['train']),(final.model,fb,sets['development'])]:
                    d=error_model.table.df; lineage=error_model.table.lineage.get('operation',{}).get('crossfit',{})
                    cf_name=lineage.get('name',''); valid &= lineage.get('target')=='quality' and lineage.get('group')=='record_group' and set(lineage.get('features',[]))==set(CHEM+['type']) and error_model.args['target']==cf_name+'__abs_error'
                    mean_methods.append(lineage.get('method'))
                    mean_options.append({k:lineage.get(k,default) for k,default in [('alpha',1),('trees',40),('depth',4),('quantile',.5)]})
                    valid &= baseline.model.args.get('kind')=='mean' and baseline.model.args['target']==error_model.args['target'] and set(baseline.model.table.df['_row_id'])==training
                    if cf_name in d and cf_name+'__abs_error' in d:
                        valid &= same(d[cf_name+'__abs_error'],np.abs(d.quality-d[cf_name])) and d.groupby('record_group')[cf_name+'__fold'].nunique().max()==1
                    else: valid=False
                attach=next((n for n in graph['nodes'] if n['op']=='attach_predictions' and aliases[n['id']]==aliases[args['table']]),None)
                if attach:
                    center_val=session.objects[aliases[attach['args']['predictions']]]; name=attach['args']['name']
                    valid &= prediction_valid(center_val,sets['train'],sets['validation'],CHEM+['type'],'quality') and center_val.model.args==center.model.args and args['target']==name+'__abs_error'
                    valid &= mean_methods==[center_val.model.args['method'],center.model.args['method']]
                    valid &= all(all(options[k]==model.args[k] for k in options) for options,model in zip(mean_options,[center_val.model,center.model]))
                    val=table.df.set_index('_row_id'); cp=center_val.df.set_index('_row_id').prediction
                    valid &= same(val[args['target']],np.abs(raw.loc[val.index,'quality']-cp.loc[val.index]))
                else: valid=False
        checks.append((key+'_grouped_prediction_design',valid))
    if task=='C06': checks.append(('origin_and_quality_proxies_excluded','quality' not in public and set(session.view['predictor_allowlist'])==set(CHEM)))
    if task=='C07': checks.append(('transfer_support_diagnostic',any(n['op']=='overlap' and n['args']['group']=='type' and {'alcohol','volatile_acidity','density'}<=set(n['args']['variables']) and all(evidence[n['id']]['group_counts'].get(kind,0)>=50 for kind in ['red','white']) for n in graph['nodes'])))
    return checks

def chemistry_checks(task,graph,session,aliases,evidence):
    raw=raw_source(task)
    checks=wine_predictions(task,graph,session,aliases,evidence,raw) if task in ('C06','C07','C09') else observational(task,graph,session,aliases,evidence,raw)
    return [(key,bool(value)) for key,value in checks]
