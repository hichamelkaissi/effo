"""G10: final *evaluation programme* gate for EFFO's G1-G9 mechanisms.

Engineering acceptance is executable; independent unseen-paper scientific
acceptance is NOT automatic. This tool never rewrites EFFO's ontology, imports
Gold into prediction, or turns conditional derivations into real-world facts.

Subcommands:
  engineering: read-only G3/G4/G5/G6/G7/G9 stress, provenance and RDF export.
  external: re-score a separately generated G8 prediction against independently
            prepared gold, compare to *pre-registered* criteria and emit a
            reproducible evidence packet for independent human audit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from rdflib import Dataset, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, OWL

from scripts.g6_unseen_evaluation import evaluate_suite
from scripts.g8_independent_research import check_manifest, digest, predict as predict_g8, score as score_g8
from scripts.g9_integrated_reasoning import E, G9, KINDS, compare_snapshots, evaluate_snapshot

G10 = Namespace('urn:effo:g10:')
F = Path('validation/examples/evaluation')
REQUIRED_SCRIPTS = (
    'scripts/scoped_conditional_reasoning.py',
    'scripts/g2_external_generalisation.py',
    'scripts/g3_epistemic_audit.py',
    'scripts/g4_contextual_transfer.py',
    'scripts/g5_structural_generalisation.py',
    'scripts/g6_unseen_evaluation.py',
    'scripts/g7_assumption_discovery.py',
    'scripts/g8_independent_research.py',
    'scripts/g9_integrated_reasoning.py',
    'scripts/g10_final_acceptance.py',
)
GATES = ('G1','G2','G3','G4','G5','G6','G7','G8','G9')
NAMED = ('manifest','attributions','review','conditional','candidates')
KINDS_G8 = ('candidate_conclusions','conditional_results','assumption_hypotheses')
SHA = re.compile(r'^[a-f0-9]{64}$')


def _canonical(x: Any) -> str:
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def _hash(x: Any) -> str:
    return hashlib.sha256(_canonical(x).encode('utf-8')).hexdigest()


def _load(path: Path) -> dict:
    value = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(value, dict):
        raise ValueError('Expected a JSON object: ' + str(path))
    return value


def _write(path: Path, result: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + '\n', encoding='utf-8')


def _ensure_distinct(paths: list[Path]):
    if len({p.resolve() for p in paths}) != len(paths):
        raise ValueError('Inputs and outputs must have distinct paths')


def _required_sources(root: Path, *, strict_repository: bool):
    present = {p: digest(root / p) for p in REQUIRED_SCRIPTS if (root / p).is_file()}
    # In a partial evaluation checkout, G2 need not be copied if the G2 code
    # itself is not part of the tested G9 integration. Full repo mode enforces all.
    missing = sorted(set(REQUIRED_SCRIPTS) - set(present))
    essential = [p for p in REQUIRED_SCRIPTS if p not in
                 ('scripts/g2_external_generalisation.py',)]
    if any(p not in present for p in essential):
        raise ValueError('G10 missing required reasoning engine: ' + ', '.join(p for p in essential if p not in present))
    ontology_files = sorted((root / 'ontology').rglob('*.ttl'))
    shape_files = sorted((root / 'constraints').rglob('*.ttl'))
    test_files = sorted((root / 'tests').rglob('test_*.py'))
    full_tree = bool(ontology_files and shape_files)
    if strict_repository and (not full_tree or missing):
        raise ValueError('G10 full-repository mode requires ontology/, constraints/ and G1-G9 scripts; '
                         'missing: ' + ', '.join(missing))
    return {
        'scope': 'full_tree_present' if full_tree else 'partial_local_checkout',
        'strict_repository':strict_repository,
        'ontology_turtle_files':len(ontology_files),
        'constraint_turtle_files':len(shape_files),
        'python_test_files':len(test_files),
        'missing_optional_in_partial_checkout':missing,
        'engine_sha256':present,
        'ontologies_hash': _hash([(p.relative_to(root).as_posix(),digest(p)) for p in ontology_files]),
        'constraints_hash': _hash([(p.relative_to(root).as_posix(),digest(p)) for p in shape_files]),
        'regression_execution':'separate_pinned_pytest_and_HermiT_CI_jobs_required',
    }


def _graph(root:Path, name:str) -> Graph:
    path=root / F / name
    if not path.is_file():
        raise ValueError('Missing G10 shared fixture: ' + str(path))
    return Graph().parse(path, format='turtle')


def _roundtrip(ds: Dataset, graph_ids: dict) -> dict:
    if set(graph_ids) != set(NAMED):
        raise AssertionError('G9 lost an epistemically qualified view')
    # Exact quads are checked on the unaltered in-memory graph first.
    in_quads = set(ds.quads((None,None,None,None)))
    restored = Dataset().parse(data=ds.serialize(format='trig'), format='trig')
    out_quads = set(restored.quads((None,None,None,None)))
    if in_quads != out_quads:
        raise AssertionError('TriG round-trip lost or changed qualified RDF statements')
    for s,p,o,g in in_quads:
        if p in (OWL.sameAs, OWL.equivalentProperty, OWL.equivalentClass):
            raise AssertionError('Forbidden global equivalence exported by G9')
    # Reification represents conditional claims; it is not an assertion of
    # the represented subject-predicate-object triple.
    statements = list(ds.quads((None, RDF.type, RDF.Statement, None)))
    for node,_,_,ng in statements:
        pieces = [list(ds.quads((node,field,None,ng))) for field in
                  (RDF.subject,RDF.predicate,RDF.object)]
        if all(len(part)==1 for part in pieces):
            asserted=tuple(part[0][2] for part in pieces)
            if list(ds.quads((*asserted,None))):
                raise AssertionError('Reified conditional statement promoted to an asserted fact')
    return {'qualifying_named_graphs':len(graph_ids),'rdf_statements_reified':len(statements),
            'roundtrip_quads':len(in_quads),'exact_quad_roundtrip':True,
            'promoted_factual_triples':0}


def engineering(root: Path, *, strict_repository: bool = False, seed: int = 20261213):
    root=root.resolve()
    inventory = _required_sources(root,strict_repository=strict_repository)
    checks={}
    baseline={}
    for fixture in ('g3_epistemic_cases.ttl','g4_transfer_cases.ttl','g7_target_question.ttl'):
        graph=_graph(root,fixture)
        before=set(graph)
        report, ds = evaluate_snapshot(graph)
        if report['status'] != 'qualified_view_evaluated' or set(graph) != before:
            raise AssertionError('G9 failed or mutated ' + fixture)
        if report['claims_promoted_to_world_facts'] or report['hypotheses_adopted']:
            raise AssertionError('G9 incorrectly promoted a hypothetical or a sourced claim')
        if report['new_production_ontology_terms']:
            raise AssertionError('Production vocabulary was modified')
        check=_roundtrip(ds,report['named_graphs'])
        checks[fixture]={'input_sha256':digest(root / F / fixture),
                         'input_triples':len(graph),'counts':report['counts'],
                         'snapshot':report['snapshot'], 'kg_contract':check}
        baseline[fixture]=(graph,report)
    g4=baseline['g4_transfer_cases.ttl'][0]
    if baseline['g4_transfer_cases.ttl'][1]['counts']['scoped'] < 2:
        raise AssertionError('G4 fixture did not establish cross-model deduction')
    before_triples=set(g4)
    changed=Graph() + g4
    # Withdraw one specifically adopted premise; never conclude its negation.
    from scripts.g4_contextual_transfer import E as E4
    premise_to_remove=None
    for app in sorted(set(changed.subjects(RDF.type, E4.ModelApplication)), key=str):
        for premise in sorted(set(changed.objects(app, E4.applicationPremise)),key=str):
            # Candidate withdrawal must actually affect an entailed consequence.
            trial=Graph() + changed
            trial.remove((app,E4.applicationPremise,premise))
            result=compare_snapshots(changed,trial)
            if result['deltas']['scoped']['no_longer_present']:
                premise_to_remove=(app,premise,result)
                break
        if premise_to_remove: break
    if premise_to_remove is None:
        raise AssertionError('No premise sensitivity demonstrated')
    app,prop,delta=premise_to_remove
    if set(g4) != before_triples or not delta['no_longer_derivable_is_not_false']:
        raise AssertionError('Premise revision mutated archival data or declared falsity')
    checks['revision']={'withdrawn_application':str(app),'withdrawn_premise':str(prop),
                        'no_longer_scoped':len(delta['deltas']['scoped']['no_longer_present']),
                        'archival_snapshot_preserved':True,'negation_not_inferred':True}
    # Non-inferential information must not silently activate a model premise.
    new_source=Graph()+g4
    new_source.add((G10.unadopted_document,E.specificationComponent,G10.unadopted_claim))
    extra,_=evaluate_snapshot(new_source)
    if extra['index']['scoped'] != baseline['g4_transfer_cases.ttl'][1]['index']['scoped']:
        raise AssertionError('Unadopted source metadata changed a scoped deduction')
    checks['noninterference']={'unadopted_source_did_not_activate_premise':True}
    # Previously published G6 stress routine is intentionally marked authored;
    # extending labels does not constitute genuine held-out science.
    stress=evaluate_suite(seed=seed)
    if not stress['all_cases_passed'] or stress['false_positive'] or stress['false_negative']:
        raise AssertionError('G6 authored adversarial stress test failed')
    return {'schema_version':1,'gate':'G10',
            'status':'engineering_passed_full_inventory_present' if inventory['scope']=='full_tree_present'
                     else 'engineering_subset_passed',
            'release_status':'alpha_not_scientifically_accepted',
            'scope':inventory['scope'],
            'repository_inventory':inventory,'contracts':checks,
            'authored_stress':{'case_count':stress['case_count'],
                               'passed_cases':stress['passed_cases'],
                               'false_positive':stress['false_positive'],
                               'false_negative':stress['false_negative'],
                               'independent_gold':'not_assessed'},
            'explicit_limits':['No actual held-out paper corpus scored',
                               'No automatic scientific-truth judgement',
                               'No guarantee of OWL closure across all profiles',
                               'G10 script does not execute the separate pytest/HermiT workflow'],
            'independent_unseen_paper_performance':'unassessed',
            'scientific_release_decision':'pending_independent_evidence_and_audit'}


def _when(text: str):
    if not isinstance(text,str) or not text:
        raise ValueError('Missing timezone-aware date')
    try:
        value=datetime.fromisoformat(text.replace('Z','+00:00'))
    except ValueError as e:
        raise ValueError('Invalid date: '+text) from e
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError('A timezone-aware date is required')
    return value


def _threshold(value):
    if value is None: return None
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not 0 <= value <= 1:
        raise ValueError('Threshold must be between 0 and 1 or null')
    return float(value)


def external(root: Path, manifest_path: Path, prediction_path: Path,
             gold_path: Path, protocol_path: Path, review_path: Path):
    paths=[manifest_path,prediction_path,gold_path,protocol_path,review_path]
    _ensure_distinct(paths)
    manifest=_load(manifest_path)
    resolved=check_manifest(manifest,root)
    if manifest.get('independence_status') != 'independently_adjudicated':
        raise ValueError('G10 external gate cannot treat authored or unadjudicated cases as independent')
    if any(item['case']['source_kind'] == 'unfamiliar_synthetic' for item in resolved):
        raise ValueError('Synthetic examples cannot establish independent research-paper competence')
    if len({item['case']['source_id'] for item in resolved}) < 2:
        raise ValueError('At least two independently sourced research works are required for external evidence')
    if len({d for item in resolved for d in item['case']['domain_labels']}) < 2:
        raise ValueError('External evaluation must cover at least two independently labelled domains')
    prediction=_load(prediction_path)
    if prediction.get('engine_sha256') != manifest.get('engine_sha256'):
        raise ValueError('Prediction not bound to frozen G5/G7 engine fingerprints')
    # Verify that the submitted prediction is precisely reproducible from the
    # frozen engine and inputs. This is a replay audit, not evidence that the
    # original run was genuinely blind to gold: that requires an audit trail.
    with TemporaryDirectory(prefix='effo-g10-replay-') as folder:
        replay=predict_g8(manifest_path,root,Path(folder)/'prediction.json')
    if prediction != replay:
        raise ValueError('Submitted blind prediction does not reproduce under the frozen engine')
    policy=_load(protocol_path)
    if policy.get('schema_version') != 1 or policy.get('gate') != 'G10':
        raise ValueError('Unsupported G10 preregistration format')
    if policy.get('protocol_id') != manifest.get('protocol_id') or policy.get('manifest_sha256') != digest(manifest_path):
        raise ValueError('G10 preregistration is not tied to this frozen G8 manifest')
    if _when(policy.get('registered_at_utc')) > _when(manifest.get('frozen_at_utc')):
        raise ValueError('Acceptance thresholds were not frozen before challenge freeze')
    thresholds=policy.get('thresholds')
    if not isinstance(thresholds,dict) or set(thresholds)!=set(KINDS_G8):
        raise ValueError('Pre-register a precision and recall policy for all three G8 output families')
    parsed={}
    for k, threshold in thresholds.items():
        if not isinstance(threshold,dict) or set(threshold)!= {'minimum_precision','minimum_recall'}:
            raise ValueError('Malformed thresholds for '+k)
        p,r=(_threshold(threshold['minimum_precision']),_threshold(threshold['minimum_recall']))
        if p is None and r is None:
            raise ValueError('A scoring family cannot be deliberately left unassessed: '+k)
        parsed[k]={'minimum_precision':p,'minimum_recall':r}
    abstention_limit=_threshold(policy.get('maximum_abstention_fraction'))
    maximum_forbidden=policy.get('maximum_forbidden_hits')
    if maximum_forbidden != 0:
        raise ValueError('G10 requires zero forbidden entailments as a core soundness gate')
    gold=_load(gold_path)
    for case in gold.get('cases', []):
        expected={_canonical(x) for kind in ('candidate_conclusions','conditional_results')
                  for x in case.get(kind, [])}
        forbidden={_canonical(x) for x in case.get('forbidden_conclusions', [])}
        if expected & forbidden:
            raise ValueError('Gold annotation contradicts itself: same conclusion expected and forbidden')
    review=_load(review_path)
    if review.get('schema_version')!=1 or review.get('gate')!='G10':
        raise ValueError('Unsupported G10 independent human-review evidence')
    if (review.get('manifest_sha256')!=digest(manifest_path) or
            review.get('gold_sha256')!=digest(gold_path) or
            review.get('prediction_sha256')!=digest(prediction_path) or
            review.get('protocol_sha256')!=digest(protocol_path)):
        raise ValueError('External human-review evidence is not bound to all frozen files')
    reviewer=review.get('external_reviewer_id')
    formaliser=review.get('external_formaliser_id')
    if not isinstance(reviewer,str) or not reviewer.strip() or not isinstance(formaliser,str) or not formaliser.strip() or reviewer==formaliser:
        raise ValueError('Distinct external formaliser and reviewer declarations are required')
    if gold.get('reviewer_id') != reviewer:
        raise ValueError('Gold annotation reviewer identity must match the external review declaration')
    if (review.get('semantic_fidelity_review') != 'completed' or
            review.get('reviewer_conflict_of_interest') not in ('none_declared','disclosed') or
            review.get('independence_evidence_location') in (None,'')):
        raise ValueError('Review claims and audit trail must be documented')
    ids={e['case']['id'] for e in resolved}
    notes=review.get('case_reviews')
    if not isinstance(notes,list) or len(notes)!=len(ids):
        raise ValueError('Full case-by-case semantic review required')
    if {r.get('id') for r in notes} != ids or len({r.get('id') for r in notes})!=len(notes):
        raise ValueError('Missing or duplicated case-specific semantic review')
    for row in notes:
        if (row.get('meaning_preserved') not in (True,False) or
                not isinstance(row.get('source_locator'),str) or not row['source_locator'].strip() or
                not isinstance(row.get('review_notes'),str) or not row['review_notes'].strip()):
            raise ValueError('Unreviewed case or missing source locator')
    scored=score_g8(prediction_path,manifest_path,gold_path,root)
    per_kind={}
    met=True
    for k in KINDS_G8:
        metrics=scored['aggregates'][k]
        required=parsed[k]
        obligations={}
        for name,metric in (('minimum_precision','precision'),('minimum_recall','recall')):
            limit=required[name]
            obligations[name]={'required':limit,'observed':metrics[metric],
                               'passed':True if limit is None else
                                (metrics[metric] is not None and metrics[metric] >= limit)}
            if not obligations[name]['passed']:met=False
        per_kind[k]={'metrics':metrics,'requirements':obligations}
    if scored['forbidden_hits'] > 0:met=False
    if abstention_limit is not None and scored['abstentions']/scored['case_count'] > abstention_limit:
        met=False
    semantic_failures=sorted(r['id'] for r in notes if not r['meaning_preserved'])
    if semantic_failures:met=False
    # Software checks hashes, declared reviewer roles and scores, NOT human
    # independence, annotation fidelity, review signatures or scientific truth.
    return {'schema_version':1,'gate':'G10','mode':'external_scientific_evidence_assessment',
            'status':'documentary_thresholds_met_manual_audit_required' if met else 'scientific_evidence_not_accepted',
            'all_predeclared_thresholds_met':met,
            'case_count':scored['case_count'],
            'coverage':{'abstentions':scored['abstentions'],
                        'abstention_fraction':scored['abstentions']/scored['case_count'],
                        'maximum_declared_abstention_fraction':abstention_limit},
            'forbidden_hits':scored['forbidden_hits'],
            'semantic_review_failures':semantic_failures,
            'scored_outputs':per_kind,
            'independence_status':'reviewer_asserted_not_independently_verified_by_software',
            'scientific_truth':'not_adjudicated_by_ontology_or_gate',
            'qualified_for_external_manual_audit':met,
            'scientific_certification_automatically_granted':False,
            'artifacts_sha256':{'manifest':digest(manifest_path),'prediction':digest(prediction_path),
                                'gold':digest(gold_path),'protocol':digest(protocol_path),
                                'review':digest(review_path)},
            'release_decision':'pending_independent_human_audit' if met else 'blocked_on_evidence'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('engineering')
    a.add_argument('--root',type=Path,default=Path('.'))
    a.add_argument('--output',type=Path,required=True)
    a.add_argument('--strict-repository',action='store_true')
    a.add_argument('--seed',type=int,default=20261213)
    b=sub.add_parser('external')
    b.add_argument('--root',type=Path,default=Path('.'))
    for name in ('manifest','prediction','gold','protocol','review','output'):
        b.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args()
    if args.mode=='engineering':
        _ensure_distinct([args.output,*[args.root / F / name for name in
                                       ('g3_epistemic_cases.ttl','g4_transfer_cases.ttl','g7_target_question.ttl')]])
        result=engineering(args.root,strict_repository=args.strict_repository,seed=args.seed)
    else:
        _ensure_distinct([args.output,args.manifest,args.prediction,args.gold,args.protocol,args.review])
        result=external(args.root,args.manifest,args.prediction,args.gold,args.protocol,args.review)
    _write(args.output,result)
    print(_canonical({'gate':'G10','status':result['status'],
                      'scientific_release_decision':result.get('release_decision',result.get('scientific_release_decision'))}))
    if args.mode == 'external' and not result['all_predeclared_thresholds_met']:
        raise SystemExit(1)


if __name__=='__main__':
    main()
