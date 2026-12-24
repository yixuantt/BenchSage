"""Public transport. Only trusted paths selected by the operator enter this CLI."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import time

# Set these before importing any numerical library, in both controller and worker.
for _name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_name]='1'

from .protocol import Rejected, loads, tools, MAX_BYTES, require
from .state import check_state, new_state

ROOT=Path(__file__).resolve().parent.parent


def worker_command(module, *arguments):
    """Start only release-owned modules, ignoring Python startup injection.

    Isolated mode omits environment/user-site/current-directory import paths.
    The explicit release root also works in a relocated public export.
    """
    bootstrap = ('import runpy,sys; sys.path.insert(0,sys.argv.pop(1)); '
                 "runpy.run_module(sys.argv.pop(1),run_name='__main__')")
    return [sys.executable, '-I', '-B', '-W', 'ignore::UserWarning', '-c', bootstrap, str(ROOT), module, *map(str, arguments)]


def is_reset(request):
    return isinstance(request,dict) and set(request)=={'reset'} and request['reset'] is True


def dump(path,value):
    text=json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n'
    if len(text.encode())>32*1024*1024: raise Rejected('unsupported_evidence','Generated artifact limit exceeded')
    descriptor=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(descriptor,'w') as stream: stream.write(text)
    path.chmod(0o600)


def public_path(task):
    if (ROOT/'view.json').is_file():
        p=ROOT
    else:
        # Operator task IDs are resolved through a shipped registry, never a path.
        registry=json.loads((ROOT/'registry.json').read_text())
        if task not in registry:
            # Retired packages remain evaluator-only diagnostic fixtures. Their
            # IDs are absent from list, export, default validation and summary.
            archive=ROOT/'retired_registry.json'
            retired=json.loads(archive.read_text()) if archive.exists() else {}
            if task not in retired: raise ValueError('Unknown task')
            registry=retired
        p=ROOT/registry[task]/'environment/public'
    if json.loads((p/'view.json').read_text())['task_id']!=task: raise ValueError('Task mismatch')
    return p


def report(graph,evidence):
    text=['# Analysis report','', 'Task: '+graph.get('task_id','unknown'),'']
    for c in graph.get('claims',[]):
        text += [f"- {c['id']}: {c['estimate']:.6g} {c['units']}; 95% interval {c['interval']}; {c['category']}. "
                 f"Population: {c['population']}. Interpretation: {c['interpretation']}. Evidence: {c['evidence']} ({c['uncertainty']})."]
    if graph.get('note'): text += ['',graph['note']]
    return '\n'.join(text)+'\n'


def worker_run(task,analysis,output):
    from .engine import replay,clean
    os.umask(0o077)
    started=time.monotonic(); out=check_state(output, recursive=True)
    if not out.is_dir(): raise ValueError('Run output must be created by the operator controller')
    if Path(analysis).exists():
        with Path(analysis).open('rb') as stream: raw=stream.read(MAX_BYTES+1)
    else: raw=b''
    (out/'analysis.json').write_bytes(raw)
    manifest={'task_id':task,'status':'ok','error_owner':None,'analysis_sha256':hashlib.sha256(raw).hexdigest()}
    try:
        if not raw.strip():
            manifest['status']='empty'
        else:
            require(len(raw)<=MAX_BYTES,'Payload exceeds 10 MiB')
            graph=loads(raw.decode('utf-8'))
            session,aliases,evidence=replay(public_path(task),graph)
            dump(out/'evidence.json',evidence)
            dump(out/'trace.json',session.trace)
            (out/'report.md').write_text(report(graph,evidence))
            manifest['numerical_seconds']=session.compute_seconds
            manifest['evidence_sha256']=hashlib.sha256((out/'evidence.json').read_bytes()).hexdigest()
    except Rejected as e:
        manifest.update(status=e.code,message=str(e),error_owner='candidate')
    except (UnicodeError,RecursionError):
        manifest.update(status='invalid_submission',message='Malformed JSON',error_owner='candidate')
    except Exception:
        manifest.update(status='harness_error',message='Trusted runtime failed',error_owner='harness')
    manifest['elapsed_seconds']=time.monotonic()-started
    dump(out/'manifest.json',manifest)
    return 2 if manifest['status']=='harness_error' else 0


def run_command(task,analysis,output,deadline=120):
    out=new_state(output)
    start=time.monotonic()
    argv=worker_command('discoverybench.public_cli','--worker','run',task,'--analysis',Path(analysis).resolve(),'--output',out.resolve())
    try:
        p=subprocess.run(argv,cwd=ROOT,capture_output=True,text=True,timeout=deadline)
        if not (out/'manifest.json').is_file():
            out.mkdir(parents=True,exist_ok=True)
            dump(out/'manifest.json',{'task_id':task,'status':'harness_error','error_owner':'harness','message':'Worker did not produce a manifest','exit_code':p.returncode})
        return json.loads((out/'manifest.json').read_text())
    except subprocess.TimeoutExpired:
        out.mkdir(parents=True,exist_ok=True)
        dump(out/'manifest.json',{'task_id':task,'status':'timeout','error_owner':'candidate','elapsed_seconds':time.monotonic()-start})
        return json.loads((out/'manifest.json').read_text())


def worker_session(task):
    from .engine import Session,replay,digest
    session=Session(public_path(task))
    for line in bounded_lines(sys.stdin.buffer):
        try:
            require(len(line)<=MAX_BYTES,'Payload exceeds 10 MiB')
            request=loads(line.decode('utf-8'))
            if is_reset(request):
                session=Session(public_path(task)); result={'status':'reset'}
            elif isinstance(request,dict) and set(request)=={'finalize'}:
                session.requests+=1
                require(session.requests<=256,'Request budget exceeded','timeout')
                fresh,aliases,evidence=replay(public_path(task),request['finalize'])
                session.compute_seconds+=fresh.compute_seconds
                require(session.compute_seconds<=120,'Numerical work deadline exceeded','timeout')
                result={'status':'finalized','analysis_sha256':digest(request['finalize']),'evidence':evidence}
            else: result=session.request(request)
        except Rejected as e:
            result={'status':e.code,'message':str(e)}
        except (UnicodeError,RecursionError): result={'status':'invalid_submission','message':'Malformed JSON'}
        except Exception: result={'status':'harness_error','message':'Trusted runtime failed'}
        encoded=json.dumps(result,allow_nan=False)
        if len(encoded.encode())>32*1024*1024:
            encoded=json.dumps({'status':'unsupported_evidence','message':'Generated artifact limit exceeded'})
        print(encoded,flush=True)


def session_command(task,transcript=None):
    # The child runs only the trusted engine. Each numerical call has an outer
    # deadline; waiting for agent deliberation consumes no numerical budget.
    record=Path(transcript) if transcript else None
    if record: record.mkdir(parents=True,exist_ok=False)
    argv=worker_command('discoverybench.public_cli','--worker','session',task)
    p=subprocess.Popen(argv,cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    remaining=120.0
    turns=[]; actions=0
    def save(raw,line):
        if record:
            index=len(turns); request_path=record/f'{index:04d}-request.json'; response_path=record/f'{index:04d}-response.json'
            request_path.write_bytes(raw); response_path.write_bytes(line)
            turns.append({'request':request_path.name,'response':response_path.name,'request_sha256':hashlib.sha256(raw).hexdigest(),'response_sha256':hashlib.sha256(line).hexdigest()})
    try:
        for raw in bounded_lines(sys.stdin.buffer):
            actions+=1
            if actions>256:
                line=(json.dumps({'status':'timeout','message':'Request budget exceeded'})+'\n').encode()
                save(raw,line); sys.stdout.buffer.write(line); sys.stdout.buffer.flush(); break
            if len(raw)>MAX_BYTES:
                line=(json.dumps({'status':'invalid_submission','message':'Payload exceeds 10 MiB'})+'\n').encode()
                save(raw,line); sys.stdout.buffer.write(line); sys.stdout.buffer.flush(); continue
            start=time.monotonic()
            p.stdin.write(raw); p.stdin.flush()
            ready,_,_=select.select([p.stdout],[],[],max(0.01,remaining))
            if not ready:
                line=(json.dumps({'status':'timeout','message':'Numerical work deadline exceeded'})+'\n').encode()
                save(raw,line); sys.stdout.buffer.write(line); sys.stdout.buffer.flush(); break
            line=p.stdout.readline()
            if not line:
                line=(json.dumps({'status':'harness_error','message':'Trusted runtime failed'})+'\n').encode()
                save(raw,line); sys.stdout.buffer.write(line); sys.stdout.buffer.flush(); break
            remaining-=time.monotonic()-start
            save(raw,line)
            sys.stdout.buffer.write(line); sys.stdout.buffer.flush()
            try:
                if is_reset(loads(raw.decode())): remaining=120; actions=0
            except (Rejected,UnicodeError): pass
    finally:
        p.kill(); p.wait()
        p.stdin.close(); p.stdout.close()
        if record: dump(record/'index.json',{'task_id':task,'turns':turns,'oversized_requests':'Only bounded prefix retained after draining an oversized request','purpose':'Exploratory transcript, separate from selected analysis graph'})


def bounded_lines(stream):
    while True:
        line=stream.readline(MAX_BYTES+1)
        if not line: return
        if len(line)>MAX_BYTES and not line.endswith(b'\n'):
            # Drain an overlong request without allocating its tail.
            while True:
                tail=stream.readline(MAX_BYTES+1)
                if not tail or tail.endswith(b'\n'): break
        yield line


def parser():
    ap=argparse.ArgumentParser(description='Typed scientific analysis interface (version 1.0)')
    ap.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    sub=ap.add_subparsers(dest='command',required=True)
    sub.add_parser('tools')
    sub.add_parser('list')
    for name in ('run','session'):
        p=sub.add_parser(name); p.add_argument('task')
        if name=='run': p.add_argument('--analysis',required=True); p.add_argument('--output',required=True)
        else: p.add_argument('--transcript',help='Operator-selected fresh directory for exploratory requests/responses')
    return ap


def main(argv=None):
    args=parser().parse_args(argv)
    try:
        if args.command=='tools': print(json.dumps(tools(),indent=2))
        elif args.command=='list':
            values=[json.loads((ROOT/'view.json').read_text())['task_id']] if (ROOT/'view.json').exists() else list(json.loads((ROOT/'registry.json').read_text()))
            print(json.dumps(values))
        elif args.worker:
            if args.command=='run': return worker_run(args.task,args.analysis,args.output)
            worker_session(args.task)
        elif args.command=='run':
            result=run_command(args.task,args.analysis,args.output); print(json.dumps(result)); return 2 if result['status']=='harness_error' else 0
        else: session_command(args.task,args.transcript)
    except (ValueError,Rejected) as e:
        print(json.dumps({'status':'invalid_submission','message':str(e)})); return 1
    return 0


if __name__=='__main__': sys.exit(main())
