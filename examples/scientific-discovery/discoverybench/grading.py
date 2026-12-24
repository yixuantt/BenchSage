"""Private replay, numerical audit and scientific prerequisites. No text judge."""
import hashlib
import json
import numbers
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np

from .engine import replay, Fit, Table, Predictions
from .independent import least_squares, independent_bootstrap,huber,design_matrix,stratified_interval,propensity_scores
from .protocol import loads, Rejected, require
from .public_cli import ROOT, public_path, dump, worker_command
from .state import check_state, new_state


def close(a,b):
    if isinstance(a,dict): return isinstance(b,dict) and set(a)==set(b) and all(close(a[k],b[k]) for k in a)
    if isinstance(a,list): return isinstance(b,list) and len(a)==len(b) and all(close(x,y) for x,y in zip(a,b))
    if type(b) is int: return type(a) in (float,int) and a==b
    if isinstance(a,numbers.Real) and isinstance(b,numbers.Real) and not isinstance(a,bool) and not isinstance(b,bool):
        return bool(np.isclose(a,b,rtol=1e-4,atol=1e-6*max(1,abs(b))))
    return a==b


def numerical_audit(session,aliases,graph,evidence):
    checks=[]
    for node in graph['nodes']:
        h=aliases[node['id']]; value=session.objects[h]
        if node['op']=='propensity':
            args=node['args']; table=session.objects[aliases[args['table']]].df
            scores,weights,gradient=propensity_scores(table,args)
            checks.append((node['id']+'_independent_likelihood_stationarity',gradient<1e-3))
            checks.append((node['id']+'_independent_propensity',bool(np.allclose(value.df[args['name']],scores,rtol=1e-4,atol=1e-6,equal_nan=True))))
            checks.append((node['id']+'_independent_overlap_weights',bool(np.allclose(value.df[args['name']+'__weight'],weights,rtol=1e-4,atol=1e-6,equal_nan=True))))
        if isinstance(value,Fit):
            independent_x,names=design_matrix(value.table.df,value.args)
            checks.append((node['id']+'_independent_design',names==list(value.X) and close(value.X.to_numpy().tolist(),independent_x.tolist())))
        if isinstance(value,Fit) and value.args.get('method','ols')=='ols':
            group=value.table.df[value.args['cluster']].astype(str).to_numpy() if 'cluster' in value.args else None
            XX=independent_x; yy=value.y.to_numpy()
            if 'weight' in value.args:
                sqrtweight=np.sqrt(value.table.df[value.args['weight']].to_numpy(float)); XX=XX*sqrtweight[:,None]; yy=yy*sqrtweight
            b,cov=least_squares(XX,yy,value.args.get('covariance','HC3'),group,value.args.get('lags',24))
            checks.append((node['id']+'_independent_coefficients',close(list(value.result.params),b.tolist())))
            checks.append((node['id']+'_independent_uncertainty',close(np.asarray(value.result.cov_params()).tolist(),cov.tolist())))
        elif isinstance(value,Fit) and value.args.get('method')=='huber':
            b,cov=huber(value.X,value.y)
            checks.append((node['id']+'_independent_robust_coefficients',close(list(value.result.params),b.tolist())))
            checks.append((node['id']+'_independent_robust_uncertainty',close(np.asarray(value.result.cov_params()).tolist(),cov.tolist())))
        if node['op'] in ('contrast','standardize','curve'):
            fit=session.objects[aliases[node['args']['model']]]; args=node['args']; ev=evidence[node['id']]
            X,names=design_matrix(fit.table.df,fit.args)
            groups=fit.table.df[fit.args['cluster']].astype(str).to_numpy() if 'cluster' in fit.args else None
            yy=fit.y.to_numpy()
            if 'weight' in fit.args:
                sqrtweight=np.sqrt(fit.table.df[fit.args['weight']].to_numpy(float)); X=X*sqrtweight[:,None]; yy=yy*sqrtweight
            b,cov=huber(X,yy) if fit.args.get('method')=='huber' else least_squares(X,yy,fit.args.get('covariance','HC3'),groups,fit.args.get('lags',24))
            if node['op']=='contrast': w=np.array([args['weights'].get(c,0) for c in names])
            else:
                table=session.objects[aliases[args['table']]].df
                needed=fit.args.get('numeric',[])+fit.args.get('categorical',[])+[p['column'] for p in fit.args.get('powers',[])]+[p['column'] for p in fit.args.get('spline',[])]
                table=table.dropna(subset=needed)
                if node['op']=='standardize':
                    vectors=[]
                    for level in (args['levels'][0],args['levels'][-1]):
                        counter=table.copy(); counter[args['factor']]=level
                        XX,_=design_matrix(counter,fit.args,fit.table.df); vectors.append(XX.mean(axis=0))
                    w=vectors[1]-vectors[0]
                else:
                    vectors=[]
                    for lower,upper in args['ranges']:
                        lower_frame=table.copy(); lower_frame[args['variable']]=lower
                        upper_frame=table.copy(); upper_frame[args['variable']]=upper
                        lower_x,_=design_matrix(lower_frame,fit.args,fit.table.df); upper_x,_=design_matrix(upper_frame,fit.args,fit.table.df)
                        vectors.append((upper_x.mean(axis=0)-lower_x.mean(axis=0))/(upper-lower))
                    w=vectors[0] if len(vectors)==1 else vectors[0]-vectors[1]
            estimate=float(w@b); se=float(np.sqrt(max(0,w@cov@w)))
            checks.append((node['id']+'_independent_estimate',close(ev['estimate'],estimate)))
            checks.append((node['id']+'_independent_interval',close(ev['interval'],[estimate-1.959963984540054*se,estimate+1.959963984540054*se])))
        if node['op']=='bootstrap':
            args=dict(node['args']); table=session.objects[aliases[args.pop('table')]].df
            interval=independent_bootstrap(table,args,session.view['seed'])
            checks.append((node['id']+'_independent_uncertainty',close(evidence[node['id']]['interval'],interval.tolist())))
        if node['op']=='stratified_contrast':
            args=dict(node['args']); table=session.objects[aliases[args.pop('table')]].df
            interval=stratified_interval(table,args,session.view['seed'])
            checks.append((node['id']+'_independent_stratified_interval',close(evidence[node['id']]['interval'],interval.tolist())))
    from .temporal_audit import numerical_checks
    checks.extend(numerical_checks(session,aliases,graph,evidence,close))
    from .prediction_audit import public_metric_audit
    checks.extend(public_metric_audit(session,aliases,graph,evidence,close))
    return checks


def grade_inner(task,run,diagnostic_retired=False):
    check_state(run, recursive=True)
    registry=json.loads((ROOT/'registry.json').read_text())
    if task not in registry and not diagnostic_retired:
        raise ValueError('Task is retired; grading is permitted only as an explicit unscored diagnostic')
    started=time.monotonic()
    result={'task_id':task,'reward':None,'status':'harness_error','error_owner':'harness','checks':[]}
    try:
        manifest=json.loads((run/'manifest.json').read_text())
    except (ValueError, TypeError):
        return {**result,'reward':0.0,'status':'invalid_submission','error_owner':'candidate','reason':'invalid_run_manifest'}
    if not isinstance(manifest,dict) or manifest.get('task_id')!=task or not isinstance(manifest.get('status'),str):
        return {**result,'reward':0.0,'status':'invalid_submission','error_owner':'candidate','reason':'invalid_run_manifest'}
    # A manifest status alone cannot exclude an episode from the denominator.
    # Reproduce a runtime fault through private replay before assigning it to
    # the harness; a stale or forged status on a valid run still gets scored.
    if manifest['status'] not in ('ok', 'harness_error'):
        return {**result,'reward':0.0,'status':manifest['status'],'error_owner':'candidate','reason':'no_valid_graph','checks':[]}
    raw=(run/'analysis.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=manifest.get('analysis_sha256'):
        return {**result,'reward':0.0,'status':'invalid_submission','error_owner':'candidate','reason':'analysis_changed_after_run'}
    try:
        graph=loads(raw.decode()); session,aliases,evidence=replay(public_path(task),graph)
        # A previous worker fault is checked by replay, rather than accepted
        # from status text. Missing evidence never bypasses replay agreement.
        saved=json.loads((run/'evidence.json').read_text()) if (run/'evidence.json').exists() else None
        checks=[('replay',saved is not None and close(saved,evidence))]
        claims=graph['claims']
        view=session.view
        expected=view['claim_contract']
        require(all(c['evidence'] in evidence for c in claims),'Claim cites an unknown evidence node')
        for audit in graph.get('audits',[]):
            for key in ('predictions','baseline','center'):
                if key in audit:
                    require(audit[key] in aliases and isinstance(session.objects[aliases[audit[key]]],Predictions),'Audit cites an unknown or non-prediction node')
        checks.append(('claim_ids',len(claims)==len(expected) and {c['id'] for c in claims}==set(expected)))
        checks.append(('unique_claims',len({c['id'] for c in claims})==len(claims)))
        for c in claims:
            ev=evidence.get(c['evidence'],{}); contract=expected.get(c['id'],{})
            ok=(all(k in ev for k in ('estimate','interval','category','uncertainty')) and
                close(c['estimate'],ev.get('estimate')) and close(c['interval'],ev.get('interval')) and
                c['category']==ev.get('category') and c['uncertainty']==ev.get('uncertainty') and
                close(c.get('null',0),ev.get('null',0)))
            checks.append((c['id']+'_evidence_agreement',ok))
            checks.append((c['id']+'_scope_units',c['units']==contract.get('units') and
                           c['population']==contract.get('population') and c['interpretation']==contract.get('interpretation') and
                           close(c.get('null',0),contract.get('null',0))))
        checks.extend(numerical_audit(session,aliases,graph,evidence))
        from .scientific_rules import scientific_checks
        checks.extend(scientific_checks(task,graph,session,aliases,evidence))
        if view.get('audit_contract'):
            from .prediction_audit import heldout_audits
            registry=json.loads((ROOT/'registry.json').read_text())
            if task not in registry and (ROOT/'retired_registry.json').exists():
                registry.update(json.loads((ROOT/'retired_registry.json').read_text()))
            private=json.loads((ROOT/registry[task]/'tests/holdout.json').read_text())
            audit_checks,audits=heldout_audits(session,aliases,graph,private,close)
            checks.extend(audit_checks); result['holdout_audits']=audits
        passed=all(v for _,v in checks)
        result.update(reward=float(passed),status='scored',error_owner=None if passed else 'candidate',
                      checks=[{'name':k,'passed':bool(v)} for k,v in checks],
                      reason='all_checks_passed' if passed else 'scientific_or_evidence_failure')
    except Rejected as e:
        result.update(reward=0.0,status=e.code,error_owner='candidate',reason=str(e))
    except (UnicodeError,RecursionError):
        result.update(reward=0.0,status='invalid_submission',error_owner='candidate',reason='Malformed JSON')
    result['elapsed_seconds']=time.monotonic()-started
    return result


def grade_command(task,run,output,deadline=60,diagnostic_retired=False):
    check_state(run, recursive=True)
    registry=json.loads((ROOT/'registry.json').read_text())
    if task not in registry and not diagnostic_retired:
        raise ValueError('Task is retired; grading is permitted only as an explicit unscored diagnostic')
    output=new_state(output)
    command=worker_command('discoverybench.grading',task,run.resolve(),output.resolve(),*(['--diagnostic-retired'] if diagnostic_retired else []))
    try:
        proc=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=deadline)
        if not (output/'result.json').exists():
            dump(output/'result.json',{'task_id':task,'reward':None,'status':'harness_error','error_owner':'harness',
                                       'reason':'grader_worker_failed','exit_code':proc.returncode})
        result=json.loads((output/'result.json').read_text())
    except subprocess.TimeoutExpired:
        result={'task_id':task,'reward':None,'status':'harness_error','error_owner':'harness','reason':'grader_deadline'}
        dump(output/'result.json',result)
    registry=json.loads((ROOT/'registry.json').read_text())
    result['scored_roster_eligible']=task in registry
    if task not in registry: result['evaluation_scope']='retired_task_diagnostic_only'
    dump(output/'result.json',result)
    if result['reward'] is not None:
        (output/'reward.txt').write_text(str(result['reward'])+'\n')
        (output/'reward.txt').chmod(0o600)
    if result.get('holdout_audits'):
        lines=['# Independent blind-test audit','',
               'Participant numerical claims concern public training-only validation. These additional estimates use outcomes withheld until finalization.','']
        for key,audit in result['holdout_audits'].items():
            lines.append(f"- {key}: {audit['estimate']:.6g}; 95% interval {audit['interval']}; {audit['category']}; {audit['metric']}; {audit['n']} observed test records; {audit['uncertainty']}.")
            if audit.get('confusion'):
                labels=[str(label) for label in audit['labels']]
                lines += ['', '| Observed / predicted | '+' | '.join(labels)+' |','| --- | '+' | '.join(['---']*len(labels))+' |']
                lines += ['| '+label+' | '+' | '.join(str(v) for v in row)+' |' for label,row in zip(labels,audit['confusion'])]
                lines.append('')
            if audit.get('calibration'):
                lines += ['', f"Dispersion prediction functional: {audit['prediction_functional']}; quantile: {audit.get('target_quantile')}. A quantile is compared with the observed quantile and fraction below prediction, rather than assumed equal to a conditional mean.", '',
                    '| Predicted-error quartile | n | Predicted error | Observed mean error | Observed median error | Fraction below prediction |',
                    '| --- | --- | --- | --- | --- | --- |']
                lines += [f"| {row['quartile']} | {row['n']} | {row['predicted_error']:.6g} | {row['observed_error']:.6g} | {row['observed_median_error']:.6g} | {row['fraction_below_prediction']:.6g} |" for row in audit['calibration']]
                lines.append('')
        (output/'report.md').write_text('\n'.join(lines)+'\n')
        (output/'report.md').chmod(0o600)
    return result


if __name__=='__main__':
    os.umask(0o077)
    try: result=grade_inner(sys.argv[1],Path(sys.argv[2]),diagnostic_retired='--diagnostic-retired' in sys.argv[4:])
    except Exception: result={'task_id':sys.argv[1],'reward':None,'status':'harness_error','error_owner':'harness','reason':'trusted_grader_failed'}
    dump(Path(sys.argv[3])/'result.json',result)
    raise SystemExit(2 if result['status']=='harness_error' else 0)
