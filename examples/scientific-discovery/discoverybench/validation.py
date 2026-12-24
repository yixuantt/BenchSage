"""Builder control runner. Expected rewards are assertions, not admission verdicts."""
import datetime
import json
from pathlib import Path
import subprocess
import sys
import time

from .public_cli import ROOT,dump
from .state import check_state, new_state


def command(argv,cwd,receipt):
    started=datetime.datetime.now(datetime.timezone.utc).isoformat(); start=time.monotonic()
    p=subprocess.run(argv,cwd=cwd,capture_output=True,text=True,timeout=240)
    value={'argv':argv,'cwd':str(cwd),'at':started,'elapsed_seconds':time.monotonic()-start,
           'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
    dump(receipt,value)
    return p


def validate_all(output,tasks=None):
    output=new_state(output)
    registry=json.loads((ROOT/'registry.json').read_text())
    tasks=list(registry) if tasks is None else tasks
    retired=json.loads((ROOT/'retired_registry.json').read_text()) if (ROOT/'retired_registry.json').exists() else {}
    packages={**retired,**registry}
    rows=[]
    for task in tasks:
        p=ROOT/packages[task]; oracle=json.loads((p/'oracle.json').read_text())
        cases=[('reference',p/'solution/reference.json',1.0),('alternative',p/'solution/alternative.json',1.0)]
        empty=output/(task+'-empty.json'); empty.write_text(''); empty.chmod(0o600)
        cases += [('nop',empty,0.0)]
        cases += [(b['name'],p/(b['run'].replace('.sh','.json')),b['expected_reward']) for b in oracle['gates']['boundary']]
        cases += [('reference_repeat',p/'solution/reference.json',1.0)]
        first_digest=None
        for case,analysis,expected in cases:
            case_dir=new_state(output/task/case)
            run=case_dir/'run'; grade=case_dir/'grade'
            run_args=[sys.executable,'-m','discoverybench','run',task,'--analysis',str(analysis.resolve()),'--output',str(run.resolve())]
            rp=command(run_args,ROOT,case_dir/'run-command.json')
            grade_args=[sys.executable,'-m','discoverybench','grade',task,'--run',str(run.resolve()),'--output',str(grade.resolve())]
            if task in retired: grade_args.append('--diagnostic-retired')
            gp=command(grade_args,ROOT,case_dir/'grade-command.json')
            manifest=json.loads((run/'manifest.json').read_text())
            result=json.loads((grade/'result.json').read_text())
            mechanics=rp.returncode==0 and gp.returncode==0 and result['status']!='harness_error'
            semantic_execution=manifest['status']=='ok' if case!='nop' else manifest['status']=='empty'
            agreement=result['reward']==expected
            reset_agreement=True
            if case=='reference': first_digest=manifest.get('evidence_sha256')
            if case=='reference_repeat': reset_agreement=manifest.get('evidence_sha256')==first_digest
            row={'task_id':task,'scored_roster_eligible':task in registry,'case':case,'expected_reward':expected,'observed_reward':result['reward'],
                 'run_status':manifest['status'],'grader_status':result['status'],'error_owner':result['error_owner'],
                 'mechanics_ok':mechanics,'semantic_case_executed':semantic_execution,'expected_reward_observed':agreement,
                 'reset_agreement':reset_agreement,'elapsed_run_seconds':manifest.get('elapsed_seconds'),
                 'elapsed_grade_seconds':result.get('elapsed_seconds'),'failed_checks':[c['name'] for c in result.get('checks',[]) if not c['passed']],
                 'case_dir':str(case_dir.relative_to(output))}
            rows.append(row)
            print(json.dumps(row),flush=True)
            dump(output/'checks.json',rows)
    ok=all(r['mechanics_ok'] and r['semantic_case_executed'] and r['expected_reward_observed'] and r['reset_agreement'] for r in rows)
    dump(output/'summary.json',{'tasks_validated':len(tasks),'task_ids':tasks,'cases_executed':len(rows),
                               'builder_checks_match_expectations':ok,'scored_roster_task_count':len(registry),'scored_tasks_validated':sum(task in registry for task in tasks),
                               'retired_diagnostic_tasks':[task for task in tasks if task in retired],
                               'note':'Construction observations; retired tasks, if explicitly requested, are diagnostics only and never scored roster entries'})
    return 0 if ok else 1


def summarize(results):
    results=check_state(results, recursive=True)
    registry=json.loads((ROOT/'registry.json').read_text())
    observations=[]
    for path in sorted(results.rglob('result.json')):
        row=json.loads(path.read_text()); task=row.get('task_id')
        if task in registry: observations.append(row)
    if len({r['task_id'] for r in observations})!=len(observations):
        raise ValueError('Summarize one candidate episode per task; control-suite outputs contain repeated task IDs')
    rows={r['task_id']:r for r in observations}
    groups={'discipline':{},'source_group':{}}
    for task,rel in registry.items():
        view=json.loads((ROOT/rel/'environment/public/view.json').read_text()); row=rows.get(task)
        for key,group in [('discipline',rel.split('/')[1]),('source_group',view['source_group'])]:
            groups[key].setdefault(group,[]).append(row)
    summaries={}
    for category,values in groups.items():
        summaries[category]={}
        for group,data in values.items():
            healthy=[0.0 if r is None else r['reward'] for r in data if r is None or r.get('reward') is not None]
            summaries[category][group]={'success_mean':sum(healthy)/len(healthy) if healthy else None,'denominator':len(healthy),'scored':sum(r is not None and r.get('reward') is not None for r in data),
                                       'unattempted':sum(r is None for r in data),'harness_errors':sum(r is not None and r.get('reward') is None for r in data)}
    return {'episodes':[{**rows.get(task,{'task_id':task,'status':'not_run','reward':0.0})} for task in registry],
            'group_summaries':summaries,'unsupported_count':sum(r['status']=='unsupported_evidence' for r in observations),
            'harness_error_count':sum(r['status']=='harness_error' for r in observations),
            'discipline_macro_mean':None if any(v['success_mean'] is None for v in summaries['discipline'].values()) else
                sum(v['success_mean'] for v in summaries['discipline'].values())/len(summaries['discipline'])}
