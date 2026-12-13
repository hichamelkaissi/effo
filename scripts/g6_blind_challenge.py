"""G6 external-paper challenge harness, read-only, no claim of automatic paper parsing.

Prediction never loads gold. A distinct scoring invocation requires a frozen gold
file and compares *structured* scoped conclusions; source-text semantic fidelity
and annotation independence must be independently documented.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rdflib import Graph
from scripts.g5_structural_generalisation import evaluate


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(items: list) -> set[tuple[str,str,str,str]]:
    """Strict comparison of fully qualified outcomes, not world facts."""
    out = set()
    for x in items:
        if not isinstance(x,dict) or set(x) != {'application','predicate','subject','object'}:
            raise ValueError('Expected application/predicate/subject/object only')
        if not all(isinstance(x[k],str) and x[k] for k in ('application','predicate','subject','object')):
            raise ValueError('Gold or prediction has invalid values')
        key=(x['application'],x['predicate'],x['subject'],x['object'])
        if key in out:
            raise ValueError('Duplicate gold/prediction conclusion')
        out.add(key)
    return out


def formatted(rows):
    return [dict(zip(('application','predicate','subject','object'),r)) for r in sorted(rows)]


def predict(input_path: Path, output_path: Path, *, source_id: str, preregistration_sha256: str):
    if not source_id.strip() or not preregistration_sha256 or len(preregistration_sha256) != 64:
        raise ValueError('Source identifier and preregistration SHA256 are required')
    if input_path.resolve() == output_path.resolve():
        raise ValueError('Output must not overwrite the input')
    g = Graph().parse(input_path, format='turtle')
    old = set(g)
    result = evaluate(g)
    if set(g) != old:
        raise AssertionError('G5 changed external input')
    records = {}
    for typ in ('candidate_conclusions','conditional_results'):
        rows=set()
        for c in result[typ]:
            s,o=c['subject'],c['object']
            if set(s) != {'iri'} or set(o) != {'iri'}:
                # This challenge protocol scores IRI-valued conclusions only.
                # Literal conclusions require a separately declared encoding.
                raise ValueError('Paper challenge requires IRI-valued conclusions')
            rows.add((c['application'],c['predicate'],s['iri'],o['iri']))
        records[typ]=formatted(rows)
    document={
        'schema_version':1, 'gate':'G6', 'mode':'prediction',
        'source_id':source_id,'input_sha256':sha256(input_path),
        'preregistration_sha256':preregistration_sha256,
        'epistemic_status':'conditional_or_candidate_only',
        'semantic_fidelity':'requires_independent_human_review',
        'input_triples':len(g), 'rejected_applications':result['rejected_applications'],
        **records,
    }
    output_path.parent.mkdir(parents=True,exist_ok=True)
    output_path.write_text(json.dumps(document,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return document


def score(prediction_path: Path, gold_path: Path, *, expected_input_hash: str,
          expected_preregistration_hash: str):
    if prediction_path.resolve()==gold_path.resolve():
        raise ValueError('Prediction and gold must be separate')
    prediction=json.loads(prediction_path.read_text(encoding='utf-8'))
    gold=json.loads(gold_path.read_text(encoding='utf-8'))
    if (prediction.get('schema_version') != 1 or prediction.get('mode') != 'prediction'
            or gold.get('schema_version') != 1 or gold.get('mode') != 'independent_gold'):
        raise ValueError('Invalid prediction/gold schema')
    if (not gold.get('reviewer_id') or not gold.get('annotation_protocol')
            or gold.get('adjudication_status') != 'independently_adjudicated'):
        raise ValueError('Gold must declare independent adjudication and protocol')
    if (prediction.get('source_id') != gold.get('source_id') or
            prediction.get('input_sha256') != gold.get('input_sha256') or
            prediction.get('preregistration_sha256') != gold.get('preregistration_sha256') or
            prediction['input_sha256'] != expected_input_hash or
            prediction['preregistration_sha256'] != expected_preregistration_hash):
        raise ValueError('Source/input/preregistration binding mismatch')
    result={}
    for typ in ('candidate_conclusions','conditional_results'):
        pred = normalize(prediction[typ]); expected=normalize(gold[typ])
        tp=len(pred & expected); fp=len(pred-expected); fn=len(expected-pred)
        result[typ]={'true_positive':tp,'false_positive':fp,'false_negative':fn,
                     'precision':tp/(tp+fp) if tp+fp else None,
                     'recall':tp/(tp+fn) if tp+fn else None}
    forbidden=normalize(gold.get('forbidden_conclusions',[]))
    predicted=normalize(prediction['candidate_conclusions']) | normalize(prediction['conditional_results'])
    result['forbidden_hits']=len(predicted & forbidden)
    result['source_id']=gold['source_id']
    result['gold_file_sha256']=sha256(gold_path)
    result['human_semantic_fidelity']=gold.get('human_semantic_fidelity','not_assessed')
    result['independence_claim']='declared_by_gold_metadata_not_cryptographically_verified'
    result['epistemic_truth']='not_assessed'
    return result


def main():
    p=argparse.ArgumentParser(description='G6 staged external challenge (no self-certified independence)')
    commands=p.add_subparsers(dest='command',required=True)
    a=commands.add_parser('predict')
    for name in ('input','output'):
        a.add_argument('--'+name,type=Path,required=True)
    a.add_argument('--source-id',required=True)
    a.add_argument('--preregistration-sha256',required=True)
    b=commands.add_parser('score')
    b.add_argument('--prediction',type=Path,required=True)
    b.add_argument('--gold',type=Path,required=True)
    b.add_argument('--input-sha256',required=True)
    b.add_argument('--preregistration-sha256',required=True)
    b.add_argument('--output',type=Path)
    args=p.parse_args()
    if args.command=='predict':
        predict(args.input,args.output,source_id=args.source_id,
                preregistration_sha256=args.preregistration_sha256)
    else:
        report=score(args.prediction,args.gold,expected_input_hash=args.input_sha256,
                     expected_preregistration_hash=args.preregistration_sha256)
        rendered=json.dumps(report,indent=2,sort_keys=True)+'\n'
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(rendered,encoding='utf-8')
        else:
            print(rendered,end='')

if __name__=='__main__':
    main()
