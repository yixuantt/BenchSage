"""Private atmospheric scientific policy, independent raw-data reconstruction.

No required node names or canonical sequence. Contracts constrain populations,
scientific adjustment, sampling units and estimands; estimates need not have a
favored sign or pass a minimum association threshold.
"""
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.linalg import lstsq
from .engine import Fit,Table
from .ecology_rules import same,info,diagnostic
from .public_cli import ROOT


def source_view(task):
    raw=pd.read_csv(ROOT/'data/raw/PRSA_data_2010.1.1-2014.12.31.csv')
    dates=pd.to_datetime(raw[['year','month','day','hour']]); h=pd.DataFrame({'timestamp':dates.dt.strftime('%Y-%m-%dT%H:00:00'),'pm':raw['pm2.5'],'temperature':raw.TEMP,'dewpoint':raw.DEWP,'pressure':raw.PRES,'direction':raw.cbwd,'Ir':raw.Ir,'year':raw.year,'month':raw.month,'hour':raw.hour})
    h['date']=h.timestamp.str[:10];h['year_month']=h.timestamp.str[:7];h['week']=dates.astype('int64')//604800000000000
    h['season']=h.month.map(lambda m:'warm' if 4<=m<=9 else 'cold');h['warm']=(h.season=='warm').astype(int)
    med=h.groupby(['year','month']).temperature.transform('median');h['temperature_regime']=np.where(h.temperature>med,'high','low')
    if task == 'A11':
        # Independent per-day loops, rather than construction's pivot/aggregate.
        records = []
        for date, g in h.groupby('date', sort=True):
            names, counts = np.unique(g.direction.astype(str), return_counts=True)
            record = {'date': date, 'direction': names[np.argmax(counts)]}
            for period, mask in [('morning', g.hour < 6), ('evening', g.hour >= 18)]:
                values = g.loc[mask, 'pm'].dropna().to_numpy(float)
                record[period + '_hours'] = len(values)
                record[period] = float(np.mean(values)) if len(values) >= 4 else np.nan
            record['change'] = record['evening'] - record['morning']
            stamp = pd.Timestamp(date)
            record.update(year=stamp.year, month=stamp.month, year_month=date[:7],
                          week=stamp.value // 604800000000000)
            records.append(record)
        cells = {}
        for r in records:
            if r['direction'] in ('NW', 'SE') and np.isfinite(r['change']):
                cells.setdefault((r['year_month'], r['direction']), []).append(r['week'])
        supported = {month for month, _ in cells if all(
            len(cells.get((month, sector), [])) >= 4 and len(set(cells.get((month, sector), []))) >= 2
            for sector in ('NW', 'SE'))}
        for r in records:
            r['eligible'] = int(r['year_month'] in supported and r['direction'] in ('NW', 'SE') and np.isfinite(r['change']))
            r['cell_weight'] = 1 / len(cells[(r['year_month'], r['direction'])]) if r['eligible'] else np.nan
        for r in records:
            if r['eligible']:
                means = [np.mean([v['change'] for v in records if v['eligible'] and v['year_month'] == r['year_month'] and v['direction'] == sector]) for sector in ('NW', 'SE')]
                r['change_centered'] = r['change'] - np.mean(means)
                r['sector_centered'] = 0.5 if r['direction'] == 'SE' else -0.5
            else:
                r['change_centered'] = r['sector_centered'] = np.nan
        result = pd.DataFrame(records)
    elif task in ('A04','A07','A08','A10'):
        names={'A04':['timestamp','pm','Ir','year','month','hour','year_month','week'],'A07':['timestamp','pm','year','month','hour','week'],'A08':['timestamp','pm','year','month'],'A10':['timestamp','pm','temperature','temperature_regime','year','month','season','week']}[task]
        result=h[names].copy()
    elif task=='A02':
        records=[]
        for date,g in h.groupby('date',sort=True):
            phases=[]
            for phase in range(4):
                group=g[(g.hour>=phase*6)&(g.hour<(phase+1)*6)];count=group.pm.count();phases.append(group.pm.mean() if count>=4 else np.nan)
                records.append({'date':date,'phase':phase,'pm':phases[-1],'coverage':count,'year':int(group.year.iloc[0]),'month':int(group.month.iloc[0]),'week':int(group.week.iloc[0]),'warm':int(group.warm.iloc[0]),'season':group.season.iloc[0]})
            for record in records[-4:]:
                for k in (1,2,3):record['d'+str(k)]=phases[k]-phases[0]
        result=pd.DataFrame(records)
    else:
        # Independent per-period loop rather than the construction aggregate.
        records=[]
        for date,g in h.groupby('date',sort=True):
            count=int(g.pm.count());record={'date':date,'pm':float(g.pm.mean()) if count>=18 else np.nan,'coverage':count}
            for name in ('temperature','dewpoint','pressure'):record[name]=float(g[name].mean())
            values,counts=np.unique(g.direction.astype(str),return_counts=True);record['direction']=values[np.argmax(counts)]
            for name in ('year','month','week','year_month','season'):record[name]=g[name].iloc[0]
            record['depression']=record['temperature']-record['dewpoint'];records.append(record)
        result=pd.DataFrame(records);med=result.groupby(['year','month']).temperature.transform('median');result['temperature_regime']=np.where(result.temperature>med,'high','low')
    result['_row_id']=['r'+hashlib.sha256((task+':'+str(i)).encode()).hexdigest()[:20] for i in range(len(result))]
    return result.set_index('_row_id',drop=False)


def population(item,expected,columns=None):
    if item is None or not isinstance(item.get('table'),Table):return False
    d=item['table'].df.set_index('_row_id',drop=False)
    if set(d.index)!=set(expected.index):return False
    use=columns or [c for c in expected if c in d]
    return all(c in d and same(d[c],expected.loc[d.index,c]) for c in use)


def fitted(item,expected,cats,numeric=(),shape=False):
    if item is None or not isinstance(item['fit'],Fit):return False
    f=item['fit'];a=f.args
    names=[a['outcome']]+a.get('numeric',[])+a.get('categorical',[])+[p['column'] for p in a.get('spline',[])]+[p['column'] for p in a.get('powers',[])]
    if not set(names)<=set(expected):return False
    if a['outcome']!='pm' or set(a.get('categorical',[]))!=set(cats):return False
    if set(numeric)!=set(a.get('numeric',[])+[p['column'] for p in a.get('spline',[])]) or 'weight' in a or not a.get('intercept',True):return False
    if not {p['column'] for p in a.get('powers',[])}<=set(numeric):return False
    if not shape and (a.get('powers') or a.get('spline') or a.get('interactions')):return False
    return (a.get('covariance')=='cluster' and a.get('cluster') in ('week','year_month') and a.get('method','ols')=='ols' and
            population(item,expected.dropna(subset=names),names))


def cluster(item,expected,outcome,factor,levels,strata):
    if item is None or item['op']!='cluster_contrast':return False
    a=item['args']
    return (a['outcome']==outcome and a['factor']==factor and a['levels']==levels and set(a['strata'])==set(strata) and a['cluster'] in ('week','year_month') and a.get('statistic','mean')=='mean' and population(item,expected,[outcome,factor]+strata+[a['cluster']]))


def weights(item,w):return item is not None and item['op']=='contrast' and {k:v for k,v in item['args']['weights'].items() if v!=0}==w


def atmosphere_checks(task,graph,session,aliases,evidence):
    raw=source_view(task);checks=[('independent_raw_view',set(session.raw)==set(raw) and len(session.raw)==len(raw) and all(same(session.raw[c],raw[c]) for c in raw))]
    checks.append(('full_coverage_audit',diagnostic(graph,evidence,raw,by=['year','month']) if task!='A03' else diagnostic(graph,evidence,raw,by=['direction'])))
    get=lambda key:info(key,graph,session,aliases)
    nodes={n['id']:n for n in graph['nodes']}
    if task=='A01':
        for month in range(2,13):
            i=get('m'+str(month));ok=(fitted(i,raw,['year','month']) and weights(i,{'month__'+str(month):1})) or cluster(i,raw,'pm','month',['1',str(month)],['year'])
            checks.append(('m'+str(month)+'_year_standardized_dependent_contrast',ok))
    elif task=='A02':
        for phase in (1,2,3):
            term='phase__'+str(phase);interaction=term+'__X__warm'
            for season in ('cold','warm'):
                i=get(season+str(phase));w={term:1}
                if season=='warm':w[interaction]=1
                fit_ok=fitted(i,raw,['phase','year'],['warm'],True) and i['fit'].args.get('interactions')==[['phase','warm']] and weights(i,w)
                cell_ok=cluster(i,raw[raw.season==season],'pm','phase',['0',str(phase)],['year'])
                checks.append((season+str(phase)+'_within_season_cycle',fit_ok or cell_ok))
            i=get('interaction'+str(phase));ok=(fitted(i,raw,['phase','year'],['warm'],True) and weights(i,{interaction:1})) or cluster(i,raw[raw.phase==0],'d'+str(phase),'season',['cold','warm'],['year'])
            checks.append(('phase'+str(phase)+'_joint_interaction',ok))
            items=[get('warm'+str(phase)),get('cold'+str(phase)),get('interaction'+str(phase))]
            if any(i is not None and isinstance(i['fit'],Fit) for i in items):
                from .design_audit import joint_difference
                checks.append(('phase'+str(phase)+'_coherent_joint_model',joint_difference(*items,evidence)))
    elif task=='A03':
        overlap=[]
        for n in graph['nodes']:
            if n['op']!='overlap':continue
            a=n['args'];table=session.objects[aliases[a['table']]]
            if a['group']!='direction' or not {'temperature','dewpoint','pressure'}<=set(a['variables']) or set(table.df['_row_id'])!=set(raw.index):continue
            mask=pd.Series(True,index=raw.index)
            for col in a['variables']:
                qq=[g[col].quantile([a.get('trim',.05),1-a.get('trim',.05)]).to_numpy() for _,g in raw.groupby('direction')]
                lo=max(q[0] for q in qq);hi=min(q[1] for q in qq);mask &=raw[col].between(lo,hi)
            overlap.append(raw[mask])
        checks.append(('common_weather_support',bool(overlap)))
        for direction in ('NE','SE','cv'):
            i=get(direction);ok=False
            if i and i['op']=='standardize' and i['args']['factor']=='direction' and i['args']['levels']==['NW',direction]:
                ok=any(fitted(i,s,['direction','year','month'],['temperature','dewpoint','pressure'],True) for s in overlap)
                # Standardization population must be precisely supported too.
                target=session.objects[aliases[i['args']['table']]].df
                ok=ok and any(set(target['_row_id'])==set(s.index) for s in overlap)
            checks.append((direction+'_supported_conditional_direction',ok))
    elif task=='A04':
        i=get('onset_change');ok=False
        for n in graph['nodes']:
            if n['op']!='event_windows':continue
            a=n['args'];t=session.objects[aliases[a['table']]].df
            ts=pd.to_datetime(t[a['timestamp']]);prev=t.Ir.shift();expected=((t.Ir>0)&(prev==0)).astype(float).where(ts.diff()==pd.Timedelta(hours=1))
            valid=(a['timestamp']=='timestamp' and a['value']=='pm' and a['wet']=='Ir' and a.get('window',6)==6 and set(t['_row_id'])==set(raw.index) and same(t[a['event']],expected))
            windows=session.objects[aliases[n['id']]]
            if i and i['op']=='cluster_summary':
                ok |= (valid and i['args']['outcome']=='change_difference' and i['args']['cluster']=='year_month' and set(i['table'].df['_row_id'])==set(windows.df['_row_id']) and len(windows.df)>=20 and same(i['table'].df.set_index('_row_id').loc[windows.df['_row_id'],'change_difference'],windows.df.change_difference))
        checks.append(('decoded_onsets_matched_dry_paired_effect',ok))
        checks.append(('event_control_coverage',any(n['op']=='inspect' and 'change_difference' in evidence[n['id']].get('schema',{}) for n in graph['nodes'])))
    elif task=='A05':
        for key,ranges in [('low_slope',[[2,8]]),('high_slope',[[12,18]]),('shape',[[2,8],[12,18]]),('weather_sensitivity',[[2,8]])]:
            i=get(key);cats=['year','month']+(['direction'] if key=='weather_sensitivity' else []);nums=['temperature','depression']+(['pressure'] if key=='weather_sensitivity' else [])
            ok=fitted(i,raw,cats,nums,True) and i['op']=='curve' and i['args']['variable']=='depression' and i['args']['ranges']==ranges
            checks.append((key+'_conditional_moisture_shape',ok))
        from .design_audit import curve_population,joint_difference
        checks.append(('coherent_joint_moisture_curve',joint_difference(get('low_slope'),get('high_slope'),get('shape'),evidence)))
        checks.append(('moisture_reference_populations',all(i is not None and isinstance(i['fit'],Fit) and curve_population(i) for i in [get(k) for k in ['low_slope','high_slope','shape','weather_sensitivity']])))
    elif task=='A06':
        i=get('year_difference');checks.append(('season_standardized_year_difference',(fitted(i,raw,['year','month']) and weights(i,{'year__2014':1})) or cluster(i,raw,'pm','year',['2010','2014'],['month'])))
        for key,expected in [('trend',raw),('coverage_sensitivity',raw[raw.coverage>=22])]:
            i=get(key);ok=fitted(i,expected,['month'],['year']) and weights(i,{'year':1})
            if i and i['op']=='bootstrap':
                a=i['args'];ok=(a.get('statistic')=='slope' and a.get('x')=='year' and a.get('y')=='pm' and a.get('adjust_by')==['month'] and a.get('cluster')=='week' and population(i,expected,['pm','year','month','week']))
            checks.append((key+'_season_adjustment_and_coverage',ok))
    elif task=='A07':
        # Reconstruct acceptable residuals from raw observations, independently of
        # the public residuals/centering operation and submitted column name.
        candidates=[]
        observed=raw.dropna(subset=['pm']);X=pd.get_dummies(observed[['year','month','hour']].astype(str),drop_first=True,dtype=float);X.insert(0,'constant',1.)
        beta=lstsq(X.to_numpy(),observed.pm.to_numpy(),lapack_driver='gelsy')[0]
        residual=pd.Series(np.nan,index=raw.index);residual.loc[observed.index]=observed.pm.to_numpy()-X.to_numpy()@beta;candidates.append(residual)
        candidates.append(raw.pm-raw.groupby(['year','month','hour']).pm.transform('mean'))
        for kind in ('raw','adjusted'):
            for lag in (1,24,168):
                i=get(f'{kind}_{lag}');ok=False
                if i and i['op']=='lag_correlation':
                    a=i['args'];table=i['table'].df.set_index('_row_id');vals=table[a['value']]
                    valid=population(i,raw,['timestamp']) and a['timestamp']=='timestamp' and a['lag']==lag and a.get('block',168)>=lag
                    expected=[raw.pm] if kind=='raw' else candidates
                    ok=valid and any(same(vals,v.loc[table.index]) for v in expected)
                checks.append((f'{kind}_{lag}_exact_calendar_anomaly_dependence',ok))
    elif task=='A08':
        for key,threshold in [('primary',150),('sensitivity',200)]:
            i=get(key);ok=False
            if i and i['op']=='run_test':
                a=i['args'];ok=(population(i,raw,['timestamp','pm','year','month']) and a['timestamp']=='timestamp' and a['value']=='pm' and a['threshold']==threshold and set(a['strata'])=={'year','month'} and a.get('statistic','mean_run')=='mean_run')
            checks.append((key+'_predeclared_runs_and_seasonal_null',ok))
    elif task=='A10':
        expected=raw.copy();expected['unobserved']=raw.pm.isna().astype(int);i=get('weather_missing');ok=cluster(i,expected,'unobserved','temperature_regime',['low','high'],['year','month'])
        if i and isinstance(i['fit'],Fit):
            f=i['fit'];a=f.args
            ok=(a['outcome']=='unobserved' and set(a.get('categorical',[]))=={'temperature_regime','year','month'} and a.get('intercept',True) and not any(a.get(k) for k in ['numeric','powers','spline','interactions','weight']) and a.get('covariance')=='cluster' and a.get('cluster')=='week' and population(i,expected,['unobserved','temperature_regime','year','month']) and i['op']=='standardize' and i['args']['factor']=='temperature_regime' and i['args']['levels']==['low','high'])
        checks.append(('calendar_conditional_weather_missingness',ok));checks.append(('observed_seasonal_comparison',cluster(get('seasonal_observed'),raw,'pm','season',['cold','warm'],['year'])))
        i=get('bounded_seasonal');ok=False
        if i and i['op']=='bounded_contrast':
            a=i['args'];ok=(population(i,raw,['pm','season','year']) and a['value']=='pm' and a['factor']=='season' and a['levels']==['cold','warm'] and a['strata']==['year'] and a['lower']==0 and a['upper']==1000)
        checks.append(('explicit_missing_value_identification_scenario',ok))
    elif task == 'A11':
        checks.append(('sector_coverage_audit', diagnostic(graph, evidence, raw, by=['direction'])))
        selected = raw[raw.eligible == 1]
        item = get('sector_change')
        valid = cluster(item, selected, 'change', 'direction', ['NW', 'SE'], ['year', 'month'])
        if item and isinstance(item['fit'], Fit):
            a = item['fit'].args
            valid = (a['outcome'] == 'change_centered' and not a.get('categorical') and a.get('numeric') == ['sector_centered']
                     and a.get('weight') == 'cell_weight' and a.get('intercept', True)
                     and not any(a.get(k) for k in ('powers', 'spline', 'interactions'))
                     and a.get('method', 'ols') == 'ols' and a.get('covariance') == 'cluster'
                     and a.get('cluster') in ('week', 'year_month')
                     and population(item, selected, list(selected.columns))
                     and weights(item, {'sector_centered': 1}))
        if item and isinstance(item.get('table'), Table):
            ids = item['table'].df['_row_id']
            valid = valid and len(ids) == len(selected) and ids.is_unique
        checks.append(('paired_change_equal_calendar_sector_direction_and_dependence', valid))
        private = json.loads((ROOT / 'tasks/atmospheric-science/A11/tests/reference.json').read_text())
        lo, hi = private['acceptance_interval']
        checks.append(('multi_estimator_acceptance_envelope', item is not None and
                       lo <= evidence[item['node']['id']].get('estimate', float('nan')) <= hi))
    else:raise RuntimeError('Unknown atmospheric task')
    return checks
