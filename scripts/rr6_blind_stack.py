"""RR6 blind RR2/RR3/RR4/RR5 challenge track (optional, external data only).

The prediction method MUST NOT read gold. Inputs and independent case authoring
belong outside the ontology repository. Outputs are *reviewable descriptions*,
not verified world facts. Scoring is a separate, post-unsealing operation.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from rdflib import Dataset

from scripts.rr6_final_acceptance import (ROOT, file_hash, read_json, write_json,
                                          verify_freeze)
from scripts.rr4_mechanism_composition import assess as rr4_assess
from scripts.rr5_kg_readiness import audit_dataset as rr5_audit_dataset

VERSION = 'rr6-stack-alpha.1'
ALLOWED_FIELDS = {'data', 'reviews', 'compositions', 'rr5_dataset', 'rr5_contract'}
OPTIONAL_FIELDS = {'pattern'}
STATUSES = frozenset({'guarded_composition_candidate',
                      'structural_composition_candidate','review_required'})
RR5_STATUSES = frozenset({'passed','review_required','blocked'})


def _candidate_file(root: Path, rel: str, expected_hash: str) -> Path:
    if not isinstance(rel, str) or not rel.startswith('independent_challenges/cases/'):
        raise ValueError('Every blind case input must be stored under independent_challenges/cases/')
    raw = root / rel
    if raw.is_symlink():
        raise ValueError('Symlinked challenge inputs are not allowed')
    target = raw.resolve()
    allowed = (root / 'independent_challenges' / 'cases').resolve()
    if not target.is_relative_to(allowed) or not target.is_file():
        raise ValueError('Missing or escaping challenge input')
    if file_hash(target) != expected_hash:
        raise ValueError('Input content fingerprint mismatch: ' + rel)
    return target


def check_manifest(manifest: dict, freeze_path: Path, root: Path,
                   *, require_committed=True, challenge_root: Path | None = None):
    freeze=read_json(freeze_path)
    challenge_root = Path(challenge_root) if challenge_root else Path(root)
    state=verify_freeze(root,freeze,require_committed=require_committed)
    if state['status'] != 'passed':
        raise ValueError('Frozen ontology/reasoner baseline changed')
    if manifest.get('schema_version') != 1 or manifest.get('gate') != 'RR6' or manifest.get('mode') != 'cross_stack_blind_input':
        raise ValueError('Unsupported RR6 blind input manifest')
    if manifest.get('freeze_sha256') != file_hash(freeze_path):
        raise ValueError('Cross-stack manifest uses a different freeze')
    if not isinstance(manifest.get('protocol_id'),str) or not manifest['protocol_id']:
        raise ValueError('Protocol identifier absent')
    rows=manifest.get('cases')
    if not isinstance(rows,list) or not rows:
        raise ValueError('At least one independent challenge input is required')
    ids=set(); outputs=[]
    for row in rows:
        ident=row.get('id')
        if not isinstance(ident,str) or not re.fullmatch(r'[a-z][a-z0-9_-]{1,63}',ident) or ident in ids:
            raise ValueError('Duplicate or invalid blind case identity')
        ids.add(ident)
        if not isinstance(row.get('source_id'),str) or not row['source_id']:
            raise ValueError('Source identifier required')
        inputs=row.get('inputs'); fingerprints=row.get('sha256')
        if not isinstance(inputs,dict) or not isinstance(fingerprints,dict):
            raise ValueError('Input paths and hashes are required')
        if (set(inputs) != set(fingerprints) or
                not ALLOWED_FIELDS <= set(inputs) or
                set(inputs) - ALLOWED_FIELDS - OPTIONAL_FIELDS):
            raise ValueError('Invalid or incomplete RR2-RR5 input signature')
        resolved={key:_candidate_file(challenge_root,inputs[key],fingerprints[key]) for key in inputs}
        if any(resolved[k].suffix != ext for k,ext in {
            'data':'.trig','reviews':'.ttl','compositions':'.ttl',
            'rr5_dataset':'.trig','rr5_contract':'.json'}.items()):
            raise ValueError('Unexpected challenge input serialisation')
        if 'pattern' in resolved and resolved['pattern'].suffix!='.ttl':
            raise ValueError('Expected optional G5 pattern Turtle')
        outputs.append((row,resolved))
    return outputs


def blind_predict(root: Path, freeze_path: Path, manifest_path: Path,
                  *, require_committed=True, challenge_root: Path | None = None) -> dict:
    """No gold path or gold load is accepted by this function."""
    manifest=read_json(manifest_path)
    cases=check_manifest(manifest,freeze_path,root,require_committed=require_committed,challenge_root=challenge_root)
    output=[]
    for case,paths in cases:
        old={k:file_hash(v) for k,v in paths.items()}
        rr4=rr4_assess(root,data=paths['data'],reviews=paths['reviews'],
                       compositions=paths['compositions'],pattern_input=paths.get('pattern'))
        ds=Dataset(default_union=False).parse(paths['rr5_dataset'],format='trig')
        rr5=rr5_audit_dataset(ds,read_json(paths['rr5_contract']))
        new={k:file_hash(v) for k,v in paths.items()}
        if new!=old or not rr4.get('source_unchanged') or not rr5.get('source_graphs_unchanged'):
            raise AssertionError('RR6 inference modified source evidence')
        if rr4.get('world_assertions_generated')!=0 or rr4.get('adopted_premises')!=0:
            raise AssertionError('RR4 candidate promoted to a world fact')
        compositions=[]
        for row in rr4['compositions']:
            compositions.append({'composition':row['composition'],'status':row['status'],
                                 'goal':row['goal'],'proof_id':row['proof_id'],
                                 'context':row['context'],'source':row['source']})
        if len({x['composition'] for x in compositions})!=len(compositions):
            raise ValueError('Ambiguous composition identities')
        output.append({'id':case['id'],'source_id':case['source_id'],
                       'input_fingerprints':old,
                       'rr4_status':rr4['status'],
                       'rr4_compositions':sorted(compositions,key=lambda x:x['composition']),
                       'rr5_status':rr5['status'],
                       'rr5_issue_codes':sorted({x['code'] for x in rr5['issues']}),
                       'world_assertions_generated':0,'adopted_premises':0})
    return {'schema_version':1,'gate':'RR6','mode':'cross_stack_blind_prediction',
            'protocol_id':manifest['protocol_id'],
            'freeze_sha256':file_hash(freeze_path),
            'manifest_sha256':file_hash(manifest_path),
            'cases':output,'scientific_truth':'not_assessed',
            'independent_semantic_review':'not_assessed_by_software',
            'real_world_graph_created':False}


def score(prediction_path:Path,gold_path:Path,manifest_path:Path,
          freeze_path:Path,root:Path,*,require_committed=True,challenge_root:Path | None = None) -> dict:
    """Exact symbolic case scoring after gold unsealing, not semantic truth audit."""
    if len({p.resolve() for p in (prediction_path,gold_path,manifest_path,freeze_path)})!=4:
        raise ValueError('Prediction, gold, manifest and freeze must be separate files')
    manifest=read_json(manifest_path)
    checked=check_manifest(manifest,freeze_path,root,require_committed=require_committed,challenge_root=challenge_root)
    pred=read_json(prediction_path)
    gold=read_json(gold_path)
    if (pred.get('mode')!='cross_stack_blind_prediction' or pred.get('gate')!='RR6' or
        pred.get('manifest_sha256')!=file_hash(manifest_path) or
        pred.get('freeze_sha256')!=file_hash(freeze_path)):
        raise ValueError('Prediction is not bound to frozen challenge input')
    if (gold.get('gate')!='RR6' or gold.get('schema_version')!=1 or gold.get('mode')!='independent_cross_stack_gold' or
        gold.get('manifest_sha256')!=file_hash(manifest_path) or
        gold.get('freeze_sha256')!=file_hash(freeze_path) or
        gold.get('adjudication_status')!='independently_adjudicated'):
        raise ValueError('Gold is not independent, complete and bound to freeze')
    if not gold.get('reviewer_id') or not gold.get('annotation_protocol'):
        raise ValueError('Adjudication and protocol identity missing')
    ids={x['id'] for x,_ in checked}
    preds=pred.get('cases'); golds=gold.get('cases')
    if not isinstance(preds,list) or not isinstance(golds,list) or len(preds)!=len(ids) or len(golds)!=len(ids):
        raise ValueError('Incomplete or excess test cases')
    pmap={x['id']:x for x in preds};gmap={x['id']:x for x in golds}
    if len(pmap)!=len(preds) or len(gmap)!=len(golds) or set(pmap)!=ids or set(gmap)!=ids:
        raise ValueError('Case identifiers missing or duplicated')
    total={'matched':0,'wrong':0,'missing':0,'unreviewed_world_promotion':0,
           'rr5_partition_errors':0,'adjudicated_cases':len(ids)}
    cases=[]
    for ident in sorted(ids):
        a=pmap[ident];b=gmap[ident]
        if a['source_id']!=b.get('source_id') or any(a['input_fingerprints'].get(k)!=file_hash(v) for k,v in dict(next(p for r,p in checked if r['id']==ident)).items()):
            raise ValueError('Blind result lost exact source bindings')
        expected=b.get('expected_compositions')
        if not isinstance(expected,dict) or not expected or any(x not in STATUSES for x in expected.values()):
            raise ValueError('Expert judgement must adjudicate composition outcomes')
        observed={x['composition']:x['status'] for x in a['rr4_compositions']}
        if len(observed)!=len(a['rr4_compositions']):
            raise ValueError('Duplicate predicted composition identities')
        matched=sum(expected.get(k)==v for k,v in observed.items())
        wrong=sum(k not in expected or expected[k]!=v for k,v in observed.items())
        missing=sum(k not in observed for k in expected)
        total['matched']+=matched;total['wrong']+=wrong;total['missing']+=missing
        total['unreviewed_world_promotion']+=int(a.get('world_assertions_generated')!=0 or a.get('adopted_premises')!=0)
        if b.get('expected_rr5_status') not in RR5_STATUSES:
            raise ValueError('Independent RR5 partition status missing')
        rr5_error=a['rr5_status']!=b['expected_rr5_status']
        total['rr5_partition_errors']+=int(rr5_error)
        if b.get('semantic_fidelity') not in ('verified_by_external_review','contested','not_evaluable'):
            raise ValueError('Explicit independent semantic-fidelity annotation required')
        cases.append({'id':ident,'source_id':a['source_id'],
                      'matched':matched,'wrong':wrong,'missing':missing,
                      'rr5_partition_error':rr5_error,
                      'semantic_fidelity':b['semantic_fidelity']})
    denominator=total['matched']+total['wrong']
    total['exact_precision']=total['matched']/denominator if denominator else None
    denom_r=total['matched']+total['missing']+total['wrong']
    total['exact_coverage']=total['matched']/denom_r if denom_r else None
    return {'gate':'RR6','schema_version':1,'mode':'cross_stack_scored',
            'manifest_sha256':file_hash(manifest_path),'freeze_sha256':file_hash(freeze_path),
            'metrics':total,'cases':cases,
            'source_independence':'reviewer_declared_not_verified_by_software',
            'scientific_certification':False,
            'semantic_truth_and_paper_extraction':'not_adjudicated_by_this_exact_matcher',
            'release_decision':'manual_scientific_audit_required'}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest='mode',required=True)
    for command in ('predict','score'):
        sp=sub.add_parser(command)
        sp.add_argument('--root',type=Path,default=ROOT)
        sp.add_argument('--challenge-root',type=Path)
        sp.add_argument('--freeze',type=Path,required=True)
        sp.add_argument('--manifest',type=Path,required=True)
        sp.add_argument('--output',type=Path,required=True)
        if command=='score':
            sp.add_argument('--prediction',type=Path,required=True)
            sp.add_argument('--gold',type=Path,required=True)
    args=ap.parse_args()
    if args.mode=='predict':
        result=blind_predict(args.root,args.freeze,args.manifest,challenge_root=args.challenge_root)
    else:
        result=score(args.prediction,args.gold,args.manifest,args.freeze,args.root,challenge_root=args.challenge_root)
    write_json(args.output,result)
    print(json.dumps({'gate':'RR6','mode':result['mode'],'cases':len(result['cases']),
                      'scientific_certification':False},sort_keys=True))


if __name__=='__main__':
    main()
