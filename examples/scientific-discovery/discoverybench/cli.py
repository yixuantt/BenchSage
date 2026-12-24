"""Evaluator-only commands; this module is physically excluded from exports."""
import argparse
import json
from pathlib import Path
import shutil
import sys

from . import public_cli as public
from .state import normalize_macos_root

ROOT=Path(__file__).resolve().parent.parent


def regular_source(path):
    """Do not dereference links, including links in a source's parent path."""
    if Path(path).is_symlink():
        raise ValueError('Export sources must be regular files without symbolic links')
    resolved = normalize_macos_root(path)
    if any(p.is_symlink() for p in (resolved, *resolved.parents)) or not resolved.is_file():
        raise ValueError('Export sources must be regular files without symbolic links')
    return resolved


def export(task,output):
    retired=ROOT/'retired_registry.json'
    if retired.exists() and task in json.loads(retired.read_text()):
        raise ValueError('Task is retired; no participant export is permitted')
    src=public.public_path(task); out=Path(output)
    if out.exists(): raise ValueError('Export destination must be new')
    required={'instruction.md','observations.csv','view.json','dictionary.json','SOURCE.md','LICENSE-DATA.txt'}
    allowed=required|{'SOURCE-DICTIONARY.txt'}
    names={p.name for p in src.iterdir()}
    if not required<=names or not names<=allowed:
        raise ValueError('Unexpected public export inventory')
    sources=[(src/name,Path(name)) for name in sorted(names)]
    for name in ('__init__.py','protocol.py','engine.py','temporal.py','public_cli.py','client.py','state.py'):
        sources.append((ROOT/'discoverybench'/name,Path('discoverybench')/name))
    sources.append((ROOT/'SPEC.md',Path('SPEC.md')))
    for name in ('setup.sh','requirements.txt','requirements.lock'):
        sources.append((ROOT/'environment'/name,Path('environment')/name))
    # Preflight everything before creating an export. Only enumerated public
    # assets are copied; incidental files cannot become participant material.
    for source,_ in sources: regular_source(source)
    out.mkdir(parents=True)
    for source,relative in sources:
        destination=out/relative; destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,destination)
    (out/'discoverybench/__main__.py').write_text('from .public_cli import main\nraise SystemExit(main())\n')
    public.dump(out/'EXPORT.json',{'task_id':task,'version':'1.0','files':sorted(str(p.relative_to(out)) for p in out.rglob('*') if p.is_file())})
    return out


def _main(argv=None):
    values=sys.argv[1:] if argv is None else argv
    if values and values[0] in ('tools','session','run','list'): return public.main(values)
    ap=argparse.ArgumentParser(description='Scientific discovery benchmark evaluator')
    sub=ap.add_subparsers(dest='command',required=True)
    p=sub.add_parser('export'); p.add_argument('task'); p.add_argument('--output',required=True)
    p=sub.add_parser('grade'); p.add_argument('task'); p.add_argument('--run',required=True); p.add_argument('--output',required=True); p.add_argument('--diagnostic-retired',action='store_true')
    p=sub.add_parser('validate-all'); p.add_argument('--output',required=True); p.add_argument('--tasks',nargs='*')
    p=sub.add_parser('summarize'); p.add_argument('results')
    args=ap.parse_args(values)
    if args.command=='export': print(export(args.task,args.output))
    elif args.command=='grade':
        from .grading import grade_command
        result=grade_command(args.task,Path(args.run),Path(args.output),diagnostic_retired=args.diagnostic_retired); print(json.dumps(result)); return 2 if result['status']=='harness_error' else 0
    elif args.command=='validate-all':
        from .validation import validate_all
        return validate_all(Path(args.output),args.tasks)
    elif args.command=='summarize':
        from .validation import summarize
        print(json.dumps(summarize(Path(args.results)),indent=2))
    return 0


def main(argv=None):
    from .state import UnsafeState
    try:
        return _main(argv)
    except UnsafeState as error:
        print(json.dumps({'status':'unsafe_evaluator_state','message':str(error)}),file=sys.stderr)
        return 2
    except ValueError as error:
        print(json.dumps({'status':'invalid_operator_request','message':str(error)}),file=sys.stderr)
        return 2
