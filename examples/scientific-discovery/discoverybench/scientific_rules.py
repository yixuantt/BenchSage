"""Private scientific validity checks; checks concern estimands, never call order."""
import numpy as np
from .engine import Fit,Table
from .grading import close
from .independent import e02_raw
from .public_cli import ROOT


def scientific_checks(task,graph,session,aliases,evidence):
    if task.startswith('C'):
        from .chemistry_rules import chemistry_checks
        return chemistry_checks(task,graph,session,aliases,evidence)
    if task.startswith('A') and task!='A09':
        from .atmosphere_rules import atmosphere_checks
        return atmosphere_checks(task,graph,session,aliases,evidence)
    if task=='A09':
        from .predictive_rules import forecast_checks
        return forecast_checks(graph,session,aliases,evidence)
    if task in ('E03','E09'):
        from .predictive_rules import ecological_prediction_checks
        return ecological_prediction_checks(task,graph,session,aliases,evidence)
    if task in ('E01','E04','E05','E06','E07','E08','E10'):
        from .ecology_rules import ecology_checks
        return ecology_checks(task,graph,session,aliases,evidence)
    if task!='E02': raise RuntimeError('Task scientific policy not yet materialized')
    checks=[]; claims={c['id']:c for c in graph['claims']}; nodes={n['id']:n for n in graph['nodes']}
    raw=e02_raw(ROOT)
    checks.append(('missingness_accounting',any(n['op']=='inspect' and 'sex' in evidence[n['id']].get('missing',{}) and
                                              evidence[n['id']]['n']==len(session.raw) for n in graph['nodes'])))
    for key,cats in [('pooled',[]),('within',['species']),('sex_conditioned',['species','sex'])]:
        c=claims.get(key)
        if c is None: checks.append((key+'_scientific_evidence',False)); continue
        node=nodes.get(c['evidence'],{}); args=node.get('args',{}); ev=evidence[c['evidence']]
        valid=False
        if node.get('op')=='contrast':
            fit=session.objects[aliases[args['model']]]
            if isinstance(fit,Fit):
                fa=fit.args
                expected_ids=set(session.raw.dropna(subset=['body_mass_g','flipper_length_mm']+cats)['_row_id'])
                valid=(fa.get('outcome')=='body_mass_g' and fa.get('numeric')==['flipper_length_mm'] and
                       set(fa.get('categorical',[]))==set(cats) and fa.get('intercept',True) and not any(fa.get(k) for k in ['interactions','powers','spline','weight']) and
                       args.get('weights')=={'flipper_length_mm':1} and fa.get('covariance','HC3')=='HC3' and
                       len(fit.y)==raw[key]['n'] and set(fit.table.df['_row_id'])==expected_ids and close(ev['estimate'],raw[key]['estimate']) and
                       close(ev['interval'],raw[key]['interval']))
        if key=='within' and node.get('op')=='bootstrap':
            # FWL within-species centering is a substantively different estimator
            # construction and uses stratified bootstrap rather than HC3.
            t=session.objects[aliases[args['table']]]
            d=t.df.dropna(subset=[args.get('x',''),args.get('y','')]) if isinstance(t,Table) else None
            if d is not None:
                source=session.raw.dropna(subset=['flipper_length_mm','body_mass_g','species'])
                expected=source.copy()
                for name in ('flipper_length_mm','body_mass_g'):
                    expected[name]=source[name]-source.groupby('species')[name].transform('mean')
                joined=d.merge(expected[['_row_id','flipper_length_mm','body_mass_g']],on='_row_id',suffixes=('','_source'))
                valid=(len(joined)==raw[key]['n'] and args.get('statistic')=='slope' and args.get('strata')==['species'] and args.get('adjust_by')==['species'] and
                       close(joined[args['x']].tolist(),joined['flipper_length_mm_source'].tolist()) and
                       close(joined[args['y']].tolist(),joined['body_mass_g_source'].tolist()) and
                       close(ev['estimate'],raw[key]['estimate']) and ev['interval'][0]<ev['estimate']<ev['interval'][1])
        checks.append((key+'_scientific_evidence',valid))
    return checks
