#!/usr/bin/env python3
"""Offline UID-keyed grounding scorer for DOM action-prediction fixtures.

Import score(public, labels, raw_jsonl), or invoke the CLI. Labels/equivalence
are evaluator-only. Caller owns snapshot integrity, DOM adjudication, capture,
participant process budgets and isolation. Standard library, Python >=3.11.
"""
import argparse
import json
import random
import sys
from pathlib import Path

VERSION = '1.0.0'
OPS = {'CLICK', 'TYPE', 'SELECT'}

class HarnessError(ValueError):
    pass

def _key(row):
    if not isinstance(row, dict): raise HarnessError('record must be an object')
    key = row.get('task_id'), row.get('action_uid')
    if any(not isinstance(x, str) or not x for x in key): raise HarnessError('nonempty task/action UID required')
    return key

def _index(public, labels):
    if not isinstance(public, dict) or not isinstance(labels, dict): raise HarnessError('object envelopes required')
    rows, gold = public.get('rows'), labels.get('rows')
    if not isinstance(rows, list) or not isinstance(gold, list) or not rows: raise HarnessError('nonempty annotated rows required')
    index = {}
    for g in gold:
        key = _key(g)
        if key in index: raise HarnessError('duplicate label UID')
        if not isinstance(g.get('element_id'), str) or not g['element_id']: raise HarnessError('label element_id required')
        if not isinstance(g.get('equivalent'), list) or any(not isinstance(v, str) or not v for v in g['equivalent']): raise HarnessError('explicit equivalent list required')
        if not isinstance(g.get('operation'), str) or g['operation'] not in OPS or not isinstance(g.get('value'), str): raise HarnessError('invalid label operation/value')
        index[key] = g
    seen = set()
    for row in rows:
        key = _key(row)
        if key in seen or key not in index: raise HarnessError('duplicate/unlabelled public UID')
        seen.add(key)
        if any(k in row for k in ['gold','equivalent','element_id']): raise HarnessError('current gold fields in public row')
        candidates = row.get('candidates')
        if not isinstance(candidates, list): raise HarnessError('candidate list required')
        ids = set()
        for c in candidates:
            if not isinstance(c, dict) or not isinstance(c.get('node_id'), str) or not c['node_id'] or c['node_id'] in ids: raise HarnessError('candidate ID defect')
            ids.add(c['node_id'])
            if any(k in c for k in ['gold','equivalent','target']): raise HarnessError('private candidate label')
            if type(c.get('visible')) is not bool or type(c.get('enabled')) is not bool: raise HarnessError('visibility/enabled booleans required')
            if not isinstance(c.get('allowed_ops'), list) or not c['allowed_ops'] or any(not isinstance(op, str) or op not in OPS for op in c['allowed_ops']): raise HarnessError('candidate allowed_ops required')
    if seen != set(index): raise HarnessError('public/private UID coverage differs')
    return rows, index

def score(public, labels, raw):
    """All-step binary reward. Missing/invalid predictions never shrink N.

    operation_accuracy = correct operation count / all annotated steps
    (step-level accuracy rather than token-level operation F1).
    candidate_set_recall uses the unranked shortlist, not recall@k.
    Trusted-input defects raise HarnessError; candidate defects score zero.
    """
    rows, index = _index(public, labels)
    if not isinstance(raw, str): raise HarnessError('raw prediction JSONL must be text')
    parsed = {}; problems = []
    for number, line in enumerate(raw.splitlines(), 1):
        if not line.strip(): continue
        try:
            p = json.loads(line)
            if not isinstance(p, dict) or set(p) != {'task_id','action_uid','element_id','operation','value'} or any(not isinstance(v, str) for v in p.values()): raise ValueError('prediction schema')
            key = p['task_id'], p['action_uid']
            if key in parsed or key not in index: raise ValueError('duplicate/unknown prediction UID')
            if p['operation'] not in OPS: raise ValueError('operation schema')
            parsed[key] = p
        except (ValueError, TypeError) as exc:
            problems.append(f'line {number}: {exc}')
    steps = []
    for row in rows:
        key = _key(row); g = index[key]; p = parsed.get(key)
        accepted = {g['element_id'], *g['equivalent']}
        candidates = {c['node_id']:c for c in row['candidates']}
        recall = bool(set(candidates) & accepted)
        legal = bool(p and p['element_id'] in candidates and candidates[p['element_id']]['visible'] and candidates[p['element_id']]['enabled'] and p['operation'] in candidates[p['element_id']]['allowed_ops'])
        if p and not legal: problems.append('non-candidate/unsupported action')
        element = bool(legal and p['element_id'] in accepted)
        operation = bool(p and p['operation'] == g['operation'])
        value = bool(p and p['value'] == g['value'])
        steps.append({'task_id':key[0],'action_uid':key[1],'element':element,
                      'operation':operation,'value':value,'joint':element and operation and value,
                      'candidate_recall':recall,'legal':legal,'prediction_present':bool(p)})
    n = len(steps)
    metrics = {out:sum(s[field] for s in steps)/n for out,field in
               [('element_accuracy','element'),('operation_accuracy','operation'),('value_accuracy','value'),('joint_step_accuracy','joint'),('candidate_set_recall','candidate_recall')]}
    reward = int(not problems and all(s['joint'] for s in steps))
    return {'grader_status':'healthy','reward':reward,'failure_class':None if reward else ('invalid_submission' if problems or not parsed else 'agent_failure'),
            'metrics':metrics,'denominator':n,'parsed_predictions':len(parsed),'parse_problems':problems,'steps':steps,'scorer_version':VERSION}

def harness_error(exc):
    return {'grader_status':'harness_error','reward':None,'failure_class':'harness_error','error':str(exc),'scorer_version':VERSION}

def prediction_text(predictions):
    return '\n'.join(json.dumps(p) for p in predictions) + ('\n' if predictions else '')

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public',type=Path);parser.add_argument('--labels',type=Path);parser.add_argument('--predictions',type=Path)
    parser.add_argument('--fixture',type=Path,help='combined evaluator-only authored example')
    parser.add_argument('--case',default='gold');parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--replay-shuffle',type=int,help='shuffle saved JSONL lines before UID regrading')
    parser.add_argument('--fault',choices=['crash','null'],help='verifier-owned fault injection')
    args = parser.parse_args(argv)
    try:
        if args.fixture:
            f=json.loads(args.fixture.read_text());public,labels=f['public'],f['labels'];raw=prediction_text(f['predictions'][args.case])
        else:
            if not all([args.public,args.labels,args.predictions]):raise HarnessError('require public, labels and predictions paths')
            public=json.loads(args.public.read_text());labels=json.loads(args.labels.read_text());raw=args.predictions.read_text()
        if args.replay_shuffle is not None:
            lines=raw.splitlines();random.Random(args.replay_shuffle).shuffle(lines);raw='\n'.join(lines)
        if args.fault=='crash':raise HarnessError('injected scorer exception')
        if args.fault=='null':raise HarnessError('injected null reward rejected')
        card=score(public,labels,raw);exit_code=0
    except (HarnessError,OSError,ValueError,KeyError,TypeError) as exc:
        card=harness_error(exc);exit_code=2
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(card,indent=2)+'\n');print(json.dumps(card))
    return exit_code

if __name__=='__main__':sys.exit(main())
