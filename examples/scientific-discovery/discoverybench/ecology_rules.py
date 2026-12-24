"""Scientific prerequisites for the ecological observational investigations.

Rules inspect estimands, source populations, adjustment, transforms, uncertainty
and support. They do not compare node names, source text or workflow topology.
"""
import hashlib
import json
import numpy as np
import pandas as pd

from .engine import Fit,Table
from .public_cli import ROOT


def source(session):
    if session.view['source_group']=='penguins': raw=pd.read_csv(ROOT/'data/raw/penguins.csv')
    else: raw=pd.read_csv(ROOT/'data/raw/abalone.data',header=None,names=['sex','length','diameter','height','whole_weight','shucked_weight','viscera_weight','shell_weight','rings'])
    if session.view['task_id']=='E03':
        registry=json.loads((ROOT/'registry.json').read_text())
        mapping=json.loads((ROOT/registry['E03']/'tests/source_rows.json').read_text())
        identities={entry['zero_based_source_record']:rid for rid,entry in mapping.items()}
        raw['_row_id']=[identities[i] for i in range(len(raw))]
    else:
        raw['_row_id']=['r'+hashlib.sha256((session.view['task_id']+':'+str(i)).encode()).hexdigest()[:20] for i in range(len(raw))]
    return raw.set_index('_row_id',drop=False)


def same(a,b):
    a=np.asarray(a); b=np.asarray(b)
    if a.shape!=b.shape: return False
    if a.dtype.kind in 'biufc' and b.dtype.kind in 'biufc': return bool(np.allclose(a,b,rtol=1e-8,atol=1e-10,equal_nan=True))
    return bool(np.array_equal(a.astype(str),b.astype(str)))


def info(claim_id,graph,session,aliases):
    claim=next((c for c in graph['claims'] if c['id']==claim_id),None)
    if claim is None: return None
    node=next((n for n in graph['nodes'] if n['id']==claim['evidence']),None)
    if node is None: return None
    args=node['args']; op=node['op']
    fit=session.objects[aliases[args['model']]] if 'model' in args else None
    table=fit.table if isinstance(fit,Fit) else session.objects[aliases[args['table']]] if 'table' in args else None
    return {'claim':claim,'node':node,'args':args,'op':op,'fit':fit,'table':table,'session':session,'aliases':aliases}


def fit_matches(item,raw,y,x=None,cats=None,mask=None,weights=None,allow_shape=False,covariances=('HC3',),allow_weight=False):
    if item is None or not isinstance(item['fit'],Fit): return False
    fit=item['fit']; args=fit.args; cats=cats or []; x=x or {}
    # All documented raw-data regression branches include a freely fitted
    # intercept. Drop-first factor coding without it changes their estimands.
    if not args.get('intercept',True): return False
    expected=raw.copy(); ys=y(raw) if callable(y) else raw[y]
    mask=pd.Series(True,index=raw.index) if mask is None else mask.copy()
    mask &= pd.Series(np.isfinite(np.asarray(ys,float)),index=raw.index)
    expressions={k:(v(raw) if callable(v) else raw[v]) for k,v in x.items()}
    for values in expressions.values(): mask &= pd.Series(np.isfinite(np.asarray(values,float)),index=raw.index)
    for cat in cats: mask &= raw[cat].notna()
    if set(fit.table.df['_row_id'])!=set(raw.loc[mask,'_row_id']): return False
    df=fit.table.df.set_index('_row_id',drop=False); chosen=list(df.index)
    if set(args.get('categorical',[]))!=set(cats) or not same(df[args['outcome']],ys.loc[chosen]): return False
    if not allow_shape and (args.get('powers') or args.get('spline') or args.get('interactions')): return False
    numeric=args.get('numeric',[])
    axes=list(dict.fromkeys(numeric+[p['column'] for p in args.get('spline',[])]))
    if len(axes)!=len(x): return False
    mapping={}; used=set()
    for col in axes:
        matches=[name for name,values in expressions.items() if name not in used and same(df[col],values.loc[chosen])]
        if not matches: return False
        mapping[col]=matches[0]; used.add(matches[0])
    # Every nonlinear source must be one of the validated explanatory axes.
    # Merely setting allow_shape does not license arbitrary extra regressors.
    if not all(p['column'] in mapping for p in args.get('powers',[])+args.get('spline',[])): return False
    if not all(set(pair)<=set(numeric+cats) for pair in args.get('interactions',[])): return False
    from .design_audit import column_sources
    sources=column_sources(fit.table,item['session'])
    target_sources=sources.get(args['outcome'],set(raw.columns))
    if any(sources.get(col,set(raw.columns)) & target_sources for col in axes+cats): return False
    for cat in cats:
        if not same(df[cat],raw.loc[chosen,cat]): return False
    if args.get('covariance','HC3') not in covariances or args.get('method','ols') not in ('ols','huber') or ('weight' in args and not allow_weight): return False
    if weights is not None:
        actual={mapping.get(k,k):v for k,v in item['args'].get('weights',{}).items() if v!=0}
        if actual!=weights: return False
    return True


def stratified_matches(item,raw,outcome,factor,levels,strata,mask=None):
    if item is None or item['op']!='stratified_contrast': return False
    args=item['args']; t=item['table']; expected=raw if mask is None else raw.loc[mask]
    if args.get('factor')!=factor or args.get('levels')!=levels or set(args.get('strata',[]))!=set(strata): return False
    df=t.df.set_index('_row_id',drop=False)
    if set(df.index)!=set(expected.index): return False
    if args['outcome']!=outcome: return False
    for col in [outcome,factor]+strata:
        if not same(df[col],expected.loc[df.index,col]): return False
    return True


def diagnostic(graph,evidence,raw,by=None):
    for n in graph['nodes']:
        if n['op']!='inspect': continue
        e=evidence[n['id']]
        if e.get('n')==len(raw) and set(e.get('row_ids',[]))==set(raw.index) and (not by or set(by)<=set(n['args'].get('by',[]))): return True
    return False


def ecology_checks(task,graph,session,aliases,evidence):
    raw=source(session); checks=[]
    get=lambda key:info(key,graph,session,aliases)
    if task=='E01':
        checks.append(('species_sex_missingness',diagnostic(graph,evidence,raw,['species','sex'])))
        for species in ['Adelie','Chinstrap','Gentoo']:
            item=get(species.lower()); mask=raw.species==species
            valid=fit_matches(item,raw,'body_mass_g',cats=['sex'],mask=mask,weights={'sex__male':1}) or stratified_matches(item,raw,'body_mass_g','sex',['female','male'],[],mask)
            checks.append((species+'_species_specific_dimorphism',valid))
    elif task=='E04':
        checks.append(('species_island_support',diagnostic(graph,evidence,raw,['species','island'])))
        mask=raw.species=='Adelie'
        for key,level in [('dream','Dream'),('torgersen','Torgersen')]:
            item=get(key); valid=False
            if item and item['op']=='standardize':
                valid=fit_matches(item,raw,'body_mass_g',cats=['island','sex','year'],mask=mask) and item['args']['factor']=='island' and item['args']['levels']==['Biscoe',level]
            valid |= stratified_matches(item,raw,'body_mass_g','island',['Biscoe',level],['sex','year'],mask)
            checks.append((key+'_supported_adelie_contrast',valid))
    elif task=='E05':
        checks.append(('year_composition_coverage',diagnostic(graph,evidence,raw,['year','species','sex'])))
        u=get('unadjusted'); adjusted=get('standardized')
        valid=fit_matches(u,raw,'body_mass_g',cats=['year'],weights={'year__2009':1}) or stratified_matches(u,raw,'body_mass_g','year',['2007','2009'],[])
        checks.append(('unadjusted_year_contrast',valid))
        valid=False
        if adjusted and adjusted['op']=='standardize':
            valid=fit_matches(adjusted,raw,'body_mass_g',cats=['year','species','sex']) and adjusted['args']['factor']=='year' and adjusted['args']['levels']==['2007','2009']
        valid |= stratified_matches(adjusted,raw,'body_mass_g','year',['2007','2009'],['species','sex'])
        checks.append(('composition_standardized_year_contrast',valid))
    elif task=='E06':
        item=get('exponent')
        valid=fit_matches(item,raw,lambda r:np.log(r.whole_weight),{'log_length':lambda r:np.log(r.length)},weights={'log_length':1})
        valid &= item is not None and item['args'].get('null',0)==3
        checks.append(('dimensionless_allometric_exponent',valid))
        checks.append(('leverage_or_robustness',item is not None and isinstance(item['fit'],Fit) and evidence[item['node']['args']['model']].get('max_leverage',0)>0))
    elif task=='E07':
        ranges={}
        for key in ['young_slope','older_slope','slope_difference']:
            item=get(key); valid=False
            if item and item['op']=='curve':
                fit=item['fit']; args=fit.args; variable=item['args']['variable']
                numeric={variable:'rings'}
                valid=fit_matches(item,raw,'length',numeric,allow_shape=True)
                from .design_audit import curve_population
                valid &= curve_population(item)
                valid &= same(fit.table.df[variable],raw.loc[fit.table.df['_row_id'],'rings'])
                valid &= (any(p['column']==variable and p['degree']>=2 for p in args.get('powers',[])) or any(p['column']==variable for p in args.get('spline',[])))
                ranges[key]=item['args']['ranges']
            checks.append((key+'_nonlinear_curve_evidence',valid))
        coherent=('young_slope' in ranges and 'older_slope' in ranges and 'slope_difference' in ranges and
                  len(ranges['young_slope'])==1 and len(ranges['older_slope'])==1 and
                  ranges['young_slope'][0][1]<=ranges['older_slope'][0][0] and
                  ranges['slope_difference']==ranges['young_slope']+ranges['older_slope'])
        checks.append(('separated_supported_age_ranges',coherent))
        from .design_audit import joint_difference
        checks.append(('coherent_joint_age_curve',joint_difference(get('young_slope'),get('older_slope'),get('slope_difference'),evidence)))
    elif task=='E08':
        soft=lambda r:r.shucked_weight+r.viscera_weight
        ratio=lambda r:np.log(r.shell_weight/soft(r))
        shell=lambda r:np.log(r.shell_weight)
        length=lambda r:np.log(r.length)
        logsoft=lambda r:np.log(soft(r))
        overlap_nodes=[n for n in graph['nodes'] if n['op']=='overlap' and n['args']['group']=='sex' and n['args']['variables']==['length']]
        checks.append(('maturity_size_overlap_diagnostic',bool(overlap_nodes)))
        for key,weights in [('female_allocation',{'sex__I':-1}),('male_allocation',{'sex__M':1,'sex__I':-1}),('overlap_sensitivity',{'sex__I':-1})]:
            mask=None
            if key=='overlap_sensitivity' and overlap_nodes:
                ids=set(session.objects[aliases[overlap_nodes[0]['id']]].df['_row_id']); mask=raw.index.isin(ids)
                mask=pd.Series(mask,index=raw.index)
            item=get(key)
            valid=fit_matches(item,raw,ratio,{'log_length':length},['sex'],mask,weights)
            valid |= fit_matches(item,raw,shell,{'log_length':length,'log_soft':logsoft},['sex'],mask,weights)
            checks.append((key+'_allocation_beyond_size',valid))
    elif task=='E10':
        volume=lambda r:r.length*r.diameter*r.height
        intact=get('intact_slope'); sensitivity=get('sensitivity_slope')
        checks.append(('intact_geometry_analysis',fit_matches(intact,raw,'whole_weight',{'volume':volume},weights={'volume':1})))
        valid=False
        if sensitivity and isinstance(sensitivity['fit'],Fit):
            ids=set(sensitivity['fit'].table.df['_row_id']); mask=pd.Series(raw.index.isin(ids),index=raw.index)
            valid=fit_matches(sensitivity,raw,'whole_weight',{'volume':volume},mask=mask,weights={'volume':1})
            valid &= .95*len(raw)<=len(ids)<len(raw) and not set(raw.loc[raw.height>.5,'_row_id'])&ids
        checks.append(('documented_height_sensitivity',valid))
        extremes=set(raw.loc[raw.height>.5,'_row_id'])
        evidence_rows=set()
        for n in graph['nodes']:
            if n['op']=='inspect':
                evidence_rows.update(r.get('_row_id') for r in evidence[n['id']].get('rows',[]) if r.get('height',0)>.5)
        checks.append(('row_level_height_anomalies',extremes<=evidence_rows and bool(extremes)))
    else: raise RuntimeError('Missing ecological policy')
    return [(k,bool(v)) for k,v in checks]
