"""G8: blinded, version-locked, multi-paper challenge runner for EFFO G5 and G7.

The prediction stage NEVER loads gold. Research papers must be formalised and
expert-adjudicated outside this software. No inferred proposition is a world fact.
This is an evaluation harness, not automatic paper understanding.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from rdflib import Graph
from scripts.g5_structural_generalisation import evaluate as g5_evaluate
from scripts.g7_assumption_discovery import discover as g7_discover

CODE_PATHS = ('scripts/g5_structural_generalisation.py', 'scripts/g7_assumption_discovery.py')
KINDS = ('candidate_conclusions', 'conditional_results', 'assumption_hypotheses')
SHA = re.compile(r'^[0-9a-f]{64}$')


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def _loaded(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def _safe_case_id(value):
    return isinstance(value, str) and re.fullmatch(r'[a-z][a-z0-9_-]{1,63}', value) is not None


def _relative_file(root: Path, value: str) -> Path:
    if not isinstance(value, str) or not value or Path(value).is_absolute():
        raise ValueError('Expected a safe relative file path')
    dest = (root / value).resolve()
    if not dest.is_relative_to(root.resolve()) or not dest.is_file():
        raise ValueError('Missing or escaping challenge file: ' + value)
    return dest


def check_manifest(manifest: dict, root: Path) -> list[dict]:
    if manifest.get('schema_version') != 1 or manifest.get('gate') != 'G8':
        raise ValueError('Invalid G8 challenge manifest version')
    if manifest.get('independence_status') not in ('author_development_example', 'externally_selected_unadjudicated', 'independently_adjudicated'):
        raise ValueError('Missing explicit independence classification')
    if not manifest.get('protocol_id') or not manifest.get('frozen_at_utc'):
        raise ValueError('Missing registered protocol/freeze date')
    hashes = manifest.get('engine_sha256')
    if not isinstance(hashes, dict) or set(hashes) != set(CODE_PATHS):
        raise ValueError('Both G5 and G7 engine fingerprints are mandatory')
    for rel in CODE_PATHS:
        if not SHA.fullmatch(str(hashes[rel])) or digest(_relative_file(root, rel)) != hashes[rel]:
            raise ValueError('Frozen engine changed: ' + rel)
    cases = manifest.get('cases')
    if not isinstance(cases, list) or not cases:
        raise ValueError('At least one predeclared case is required')
    ids = set()
    resolved = []
    for case in cases:
        ident = case.get('id')
        if not _safe_case_id(ident) or ident in ids:
            raise ValueError('Invalid or duplicate case ID')
        ids.add(ident)
        if case.get('source_kind') not in ('peer_reviewed_paper', 'working_paper', 'report', 'unfamiliar_synthetic'):
            raise ValueError('Unknown case source kind')
        if not case.get('source_id') or not case.get('source_url') or not str(case['source_url']).startswith('https://'):
            raise ValueError('Missing source attribution')
        if not isinstance(case.get('domain_labels'), list) or not case['domain_labels']:
            raise ValueError('At least one domain label required')
        if case.get('semantics_review') not in ('pending', 'completed'):
            raise ValueError('Explicit semantic review status required')
        if case.get('formalisation_author_role') not in ('developer', 'external_annotator'):
            raise ValueError('Specify who formalised this case')
        path = _relative_file(root, case.get('rdf_path'))
        if not SHA.fullmatch(str(case.get('rdf_sha256'))) or digest(path) != case['rdf_sha256']:
            raise ValueError('Frozen RDF input changed: ' + ident)
        resolved.append({'case':case, 'path':path})
    if manifest['independence_status'] == 'independently_adjudicated':
        if any(x['case']['semantics_review'] != 'completed' or x['case']['formalisation_author_role'] != 'external_annotator' for x in resolved):
            raise ValueError('Independent status requires external formalisation and completed review')
    return resolved


def _statement_rows(rows):
    found = []
    for row in rows:
        s, o = row['subject'], row['object']
        if set(s) != {'iri'} or set(o) != {'iri'}:
            raise ValueError('G8 v1 scores only IRI-valued conclusions')
        found.append({'application':row['application'], 'subject':s['iri'], 'predicate':row['predicate'], 'object':o['iri']})
    return sorted(found, key=canonical)


def _assumption_rows(rows):
    found=[]
    for item in rows:
        missing = item['missing_premises']
        if not missing:
            continue
        if any(set(t[0]) != {'iri'} or set(t[2]) != {'iri'} for t in missing):
            raise ValueError('G8 v1 scores only IRI-valued missing premise candidates')
        # All missing premises remain hypothetical, never asserted or adopted.
        found.append({'application': item['application'],
                      'hypothetical_conclusion': item['hypothetical_conclusion'],
                      'missing_premises':sorted(missing,key=canonical)})
    return sorted(found,key=canonical)


def predict(manifest_path: Path, root: Path, output_path: Path):
    """Run G5 and G7 without accessing a gold file or annotation directory."""
    if output_path.resolve() == manifest_path.resolve():
        raise ValueError('Cannot overwrite manifest')
    manifest = _loaded(manifest_path)
    cases = check_manifest(manifest, root)
    if any(output_path.resolve() == row['path'].resolve() for row in cases):
        raise ValueError('Cannot overwrite RDF input')
    results=[]
    for entry in cases:
        case, path = entry['case'], entry['path']
        graph = Graph().parse(path, format='turtle')
        before = set(graph)
        a = g5_evaluate(graph)
        b = g7_discover(graph)
        if set(graph) != before or b['premises_adopted'] != 0:
            raise AssertionError('Evaluator modified a challenge graph')
        results.append({'id':case['id'], 'source_id':case['source_id'],
                        'input_sha256':case['rdf_sha256'],
                        'candidate_conclusions': _statement_rows(a['candidate_conclusions']),
                        'conditional_results': _statement_rows(a['conditional_results']),
                        'assumption_hypotheses': _assumption_rows(b['hypotheses']),
                        'rejected_applications':a['rejected_applications'],
                        'rejected_gap_applications':b['rejected_rule_applications']})
    output = {'schema_version':1,'gate':'G8', 'mode':'blind_prediction',
              'manifest_sha256':digest(manifest_path),
              'protocol_id':manifest['protocol_id'],
              'independence_status':manifest['independence_status'],
              'engine_sha256':manifest['engine_sha256'],
              'epistemic_status':'conditional_and_hypothetical_only',
              'paper_interpretation':'not_assessed_by_software',
              'cases':results}
    output_path.parent.mkdir(parents=True,exist_ok=True)
    output_path.write_text(json.dumps(output,sort_keys=True,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return output


def _unique_rows(rows):
    if not isinstance(rows,list):
        raise ValueError('Gold and predictions must be lists')
    keys = [canonical(x) for x in rows]
    if len(keys) != len(set(keys)):
        raise ValueError('Duplicate annotations')
    return set(keys)


def _metrics(predicted, expected):
    tp = len(predicted & expected)
    fp = len(predicted - expected)
    fn = len(expected - predicted)
    return {'tp':tp,'fp':fp,'fn':fn,'precision':tp/(tp+fp) if tp+fp else None,
            'recall':tp/(tp+fn) if tp+fn else None}


def score(prediction_path: Path, manifest_path: Path, gold_path: Path, root: Path):
    """Scoring is an explicit second stage. Declarations of independence are not proof."""
    if len({p.resolve() for p in (prediction_path,manifest_path,gold_path)}) != 3:
        raise ValueError('Gold, prediction and manifest must be separate')
    manifest = _loaded(manifest_path)
    resolved=check_manifest(manifest,root)
    pred = _loaded(prediction_path)
    gold = _loaded(gold_path)
    if pred.get('mode') != 'blind_prediction' or pred.get('gate') != 'G8' or pred.get('manifest_sha256') != digest(manifest_path):
        raise ValueError('Prediction not tied to frozen G8 manifest')
    if gold.get('gate') != 'G8' or gold.get('mode') != 'independent_gold' or gold.get('manifest_sha256') != digest(manifest_path):
        raise ValueError('Gold not bound to frozen G8 manifest')
    if not gold.get('reviewer_id') or not gold.get('annotation_protocol') or gold.get('adjudication_status') != 'independently_adjudicated':
        raise ValueError('Required human adjudication declarations missing')
    if len(pred.get('cases',[])) != len(resolved) or len(gold.get('cases',[])) != len(resolved):
        raise ValueError('Incomplete or excess cases')
    p_by={x['id']:x for x in pred['cases']}; g_by={x['id']:x for x in gold['cases']}
    ids={entry['case']['id'] for entry in resolved}
    if len(p_by)!=len(resolved) or len(g_by)!=len(resolved) or set(p_by)!=ids or set(g_by)!=ids:
        raise ValueError('Case IDs do not match manifest')
    totals={k:{'tp':0,'fp':0,'fn':0} for k in KINDS}
    cases=[]
    for entry in resolved:
        c=entry['case']; p=p_by[c['id']]; g=g_by[c['id']]
        if p['input_sha256'] != c['rdf_sha256'] or p['source_id'] != c['source_id'] or g.get('input_sha256') != c['rdf_sha256']:
            raise ValueError('Source and case input binding mismatch')
        case_out={'id':c['id'],'source_id':c['source_id'],'semantics_review':c['semantics_review']}
        for kind in KINDS:
            expected=_unique_rows(g.get(kind,[])); observed=_unique_rows(p.get(kind,[]))
            m=_metrics(observed,expected)
            case_out[kind]=m
            for key in totals[kind]: totals[kind][key]+=m[key]
        forbidden=_unique_rows(g.get('forbidden_conclusions',[]))
        case_out['forbidden_hits']=len(forbidden & (_unique_rows(p['candidate_conclusions'])|_unique_rows(p['conditional_results'])))
        case_out['coverage'] = 'abstained' if not (p['candidate_conclusions'] or p['conditional_results'] or p['assumption_hypotheses']) else 'produced_candidates'
        cases.append(case_out)
    aggregates={k:{**v,**{'precision':v['tp']/(v['tp']+v['fp']) if v['tp']+v['fp'] else None,
                       'recall':v['tp']/(v['tp']+v['fn']) if v['tp']+v['fn'] else None}} for k,v in totals.items()}
    return {'gate':'G8','mode':'scored','manifest_sha256':digest(manifest_path),
            'gold_sha256':digest(gold_path), 'case_count':len(cases),
            'aggregates':aggregates,'cases':cases,
            'forbidden_hits':sum(x['forbidden_hits'] for x in cases),
            'abstentions':sum(x['coverage']=='abstained' for x in cases),
            'independence_status':'declared_not_independently_verified',
            'scientific_truth':'not_assessed'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    for cmd in ('predict','score'):
        p=sub.add_parser(cmd)
        p.add_argument('--root',type=Path,default=Path('.'))
        p.add_argument('--manifest',type=Path,required=True)
        p.add_argument('--output',type=Path,required=True)
        if cmd=='score':
            p.add_argument('--prediction',type=Path,required=True)
            p.add_argument('--gold',type=Path,required=True)
    args=parser.parse_args()
    if args.action=='predict':
        result=predict(args.manifest,args.root,args.output)
    else:
        result=score(args.prediction,args.manifest,args.gold,args.root)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'gate':result['gate'],'mode':result['mode'],'cases':len(result['cases'])},sort_keys=True))


if __name__=='__main__':
    main()
