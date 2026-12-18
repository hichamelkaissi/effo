"""RR4: bounded conjunction and composition of RR3 *candidate* mechanisms.

Reviewable, read-only engineering tool; no OWL facts or scientific results are
materialised. A conditional composition candidate is NOT an adopted premise,
causal discovery, empirical observation or proof of an unfamiliar scientific
paper. Works with arbitrary RR3-compatible G5 predicates and source domains.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rdflib import Dataset, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

from scripts.rr2_scoped_referents import ROOT, E, load_input as load_rr2
from scripts.rr3_guarded_generalisation import evaluate as rr3_evaluate, schema_check as rr3_schema
from scripts.g3_epistemic_audit import audit as g3_audit

R = Namespace('urn:effo:rr4:example:')
MODULE = Path('ontology/extensions/epistemology/scoped-mechanism-composition.ttl')
PROFILE = Path('ontology/profiles/effo-scoped-mechanism-composition-integration.ttl')
SHAPES = Path('constraints/foundations/scoped-mechanism-composition-review.ttl')
REVIEWS = Path('tests/fixtures/representation-referent/rr4_guarded_mechanisms.ttl')
COMPOSITIONS = Path('tests/fixtures/representation-referent/rr4_composition_cases.ttl')


def _unique_uri(graph, subject, pred):
    vals = set(graph.objects(subject, pred))
    return next(iter(vals)) if len(vals) == 1 and all(isinstance(x, URIRef) for x in vals) else None


def _uris(graph, subject, pred):
    vals = set(graph.objects(subject, pred))
    return vals if all(isinstance(x, URIRef) for x in vals) else None


def _hash(*values):
    return hashlib.sha256(json.dumps(values, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:24]


def schema_check(root=ROOT):
    root = Path(root)
    g = Graph().parse(root / MODULE, format='turtle')
    p = Graph().parse(root / PROFILE, format='turtle')
    shapes = Graph().parse(root / SHAPES, format='turtle')
    errors = []
    iri = E['ontology/extensions/epistemology/scoped-mechanism-composition']
    profile = E['ontology/profiles/effo-scoped-mechanism-composition-integration']
    rr3 = E['ontology/extensions/epistemology/guarded-cross-domain-generalisation']
    if set(g.subjects(RDF.type, OWL.Ontology)) != {iri}:
        errors.append('unexpected ontology IRI')
    if set(g.objects(iri, OWL.imports)) != {rr3}:
        errors.append('unexpected or missing RR3 import')
    if set(p.objects(profile, OWL.imports)) != {
        iri, E['ontology/profiles/effo-guarded-generalisation-integration']}:
        errors.append('incomplete optional RR1-RR4 profile')
    if set(g.subjects(RDF.type, OWL.Class)) != {
        E.ScopedMechanismComposition, E.ConditionalCompositionStep}:
        errors.append('unexpected RR4 classes')
    if len(set(g.subjects(RDF.type, OWL.ObjectProperty))) != 15:
        errors.append('unexpected RR4 object-property count')
    if set(g.subjects(RDF.type, OWL.DatatypeProperty)) != {E.scopedMechanismCompositionDiagnosticStatus}:
        errors.append('unexpected RR4 datatype-property count')
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        for t in g.subjects(RDF.type, kind):
            if g.value(t, RDFS.label) is None or g.value(t, RDFS.comment) is None:
                errors.append('undocumented term: ' + str(t))
    for forbidden in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
                      OWL.propertyChainAxiom, OWL.inverseOf, OWL.hasKey):
        if list(g.triples((None, forbidden, None))):
            errors.append('unsafe global axiom: ' + str(forbidden))
    if list(g.subjects(RDF.type, OWL.NamedIndividual)):
        errors.append('RR4 TBox has application individuals')
    for prop in (E.conditionalCompositionStepConclusion, E.conditionalCompositionStepPremise, E.scopedMechanismCompositionGoal):
        if (prop, RDFS.subPropertyOf, E.representationProposition) not in g:
            errors.append('missing safe proposition interface: ' + str(prop))
    for prop in (E.representationDenotes, E.relationParticipantFrom,
                 E.relationParticipantTo, E.applicationPremise):
        if list(g.subjects(RDFS.subPropertyOf, prop)):
            errors.append('unsafe promotion into world or application graph')
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        if shapes.value(shape, SH.severity) != SH.Warning:
            errors.append('RR4 shape not advisory')
        for item in shapes.objects(shape, SH.property):
            if shapes.value(item, SH.severity) != SH.Warning:
                errors.append('RR4 property shape defaults to Violation')
    if len(set(shapes.subjects(RDF.type, SH.NodeShape))) != 2:
        errors.append('unexpected review shape count')
    return errors


def compose(rr3_report: dict, reviews: Graph, compositions: Graph,
            *, max_compositions=64, max_steps=512) -> dict:
    """Compose explicitly linked RR3 guarded candidates, never adopting them.

    Each dependency must be named and supply exactly one stated antecedent.
    Assumptions may be seeded only as explicit *hypothetical* propositions.
    RR3 statuses and G5 witnesses are computed afresh by callers; report must
    be a trusted engine result, not an untrusted external JSON assertion.
    """
    if max_compositions < 1 or max_steps < 1:
        raise ValueError('composition bounds must be positive')
    before = set(reviews), set(compositions)
    warrant_graph = reviews + compositions
    rr3_index = {}
    for item in rr3_report['assessments']:
        rr3_index.setdefault(item['assessment'], []).append(item)
    ids = sorted(set(compositions.subjects(RDF.type, E.ScopedMechanismComposition)), key=str)
    if len(ids) > max_compositions:
        raise ValueError('RR4 composition bound exceeded')
    outputs = []
    for identity in ids:
        reasons = []
        ctx = _unique_uri(compositions, identity, E.scopedMechanismCompositionContext)
        src = _unique_uri(compositions, identity, E.scopedMechanismCompositionSource)
        goal = _unique_uri(compositions, identity, E.scopedMechanismCompositionGoal)
        seeds = _uris(compositions, identity, E.scopedMechanismCompositionSeedPremise)
        alternatives = _uris(compositions, identity, E.scopedMechanismCompositionAlternativeExplanation)
        composition_models = set(compositions.objects(identity, E.scopedMechanismCompositionModel))
        if composition_models and (len(composition_models) != 1 or not all(isinstance(x, URIRef) for x in composition_models)):
            reasons.append('ambiguous composition model')
        steps = _uris(compositions, identity, E.scopedMechanismCompositionStep)
        if not isinstance(identity, URIRef):
            reasons.append('composition requires a stable IRI')
        if ctx is None or src is None or goal is None:
            reasons.append('missing or ambiguous composition context/source/goal')
        if seeds is None or alternatives is None or not steps:
            reasons.append('invalid or empty composition steps/seeds/alternatives')
        if steps is not None and len(steps) > max_steps:
            raise ValueError('RR4 step bound exceeded')
        records = {}
        for step in sorted(steps or [], key=str):
            errors = []
            if (step, RDF.type, E.ConditionalCompositionStep) not in compositions:
                errors.append('untyped conditional composition step')
            review_iri = _unique_uri(compositions, step, E.conditionalCompositionStepGeneralisationAssessment)
            direct_warrant = _unique_uri(compositions, step, E.conditionalCompositionStepWarrant)
            direct_warrant_values = set(compositions.objects(step, E.conditionalCompositionStepWarrant))
            rr3_link_values = set(compositions.objects(step, E.conditionalCompositionStepGeneralisationAssessment))
            if (bool(direct_warrant_values) == bool(rr3_link_values) or
                    (direct_warrant_values and direct_warrant is None)):
                errors.append('select exactly one unique RR3 assessment or direct Guardian warrant')
            step_ctx = _unique_uri(compositions, step, E.conditionalCompositionStepContext)
            step_src = _unique_uri(compositions, step, E.conditionalCompositionStepSource)
            step_conclusion = _unique_uri(compositions, step, E.conditionalCompositionStepConclusion)
            premises = _uris(compositions, step, E.conditionalCompositionStepPremise)
            parents = _uris(compositions, step, E.conditionalCompositionStepDependsOn)
            model = _unique_uri(compositions, step, E.conditionalCompositionStepModel)
            model_values = set(compositions.objects(step, E.conditionalCompositionStepModel))
            if model_values and model is None:
                errors.append('ambiguous or invalid step model')
            if (any(v is None for v in (step_ctx, step_src, step_conclusion))
                    or premises is None or parents is None):
                errors.append('missing, ambiguous or non-IRI step identifiers/premises')
            if ctx is not None and step_ctx != ctx:
                errors.append('step review context differs from composition context')
            if parents is not None and not parents <= (steps or set()):
                errors.append('dependency outside named composition')
            matching = rr3_index.get(str(review_iri), []) if review_iri else []
            qualified = matching[0] if len(matching) == 1 else None
            if rr3_link_values and qualified is None:
                errors.append('RR3 source assessment is not uniquely identified')
            elif qualified is not None and qualified['status'] != 'guarded_candidate':
                errors.append('RR3 assessment is not a guarded candidate')
            if qualified is not None:
                if not qualified.get('source_g5_witness') or not qualified.get('target_g5_witness'):
                    errors.append('RR3 structural witness missing')
                if qualified['fields'].get('review_context') != str(step_ctx):
                    errors.append('RR3 evaluation context differs')
                if qualified['fields'].get('candidate_conclusion') != str(step_conclusion):
                    errors.append('step conclusion differs from RR3 proposal')
                rr3_source = _unique_uri(reviews, review_iri, E.scopedGeneralisationAssessmentReviewSource)
                if rr3_source != step_src:
                    errors.append('step source differs from RR3 review attribution')
                rr3_premises = _uris(reviews, review_iri, E.scopedGeneralisationAssessmentProposedPremise)
                if rr3_premises is None or rr3_premises != premises:
                    errors.append('step antecedents differ from RR3 reviewed premises')
                rr3_model = _unique_uri(reviews, review_iri, E.scopedGeneralisationAssessmentReviewModel)
                if model is not None and rr3_model != model:
                    errors.append('step model differs from RR3 review model')
            warrant = URIRef(qualified['warrant']) if qualified is not None and qualified.get('warrant') else direct_warrant
            if direct_warrant is not None and not rr3_link_values:
                if (direct_warrant, RDF.type, E.GuardianInferenceWarrant) not in warrant_graph:
                    errors.append('direct warrant lacks GuardianInferenceWarrant type')
                if set(warrant_graph.objects(direct_warrant, E.guardianWarrantDisposition)) != {Literal('supported')}:
                    errors.append('direct warrant is not explicitly supported')
                if _unique_uri(warrant_graph, direct_warrant, E.guardianWarrantContext) != step_ctx:
                    errors.append('direct warrant review context differs')
                if _unique_uri(warrant_graph, direct_warrant, E.guardianWarrantConclusion) != step_conclusion:
                    errors.append('direct warrant conclusion differs')
                w_premises = _uris(warrant_graph, direct_warrant, E.guardianWarrantPremise)
                if w_premises is None or not w_premises or w_premises != premises:
                    errors.append('direct warrant premises differ from the explicitly declared rule')
                evidence_values = _uris(warrant_graph, direct_warrant, E.guardianWarrantEvidence)
                if not evidence_values:
                    errors.append('direct warrant lacks identified evidence')
                if any((challenge, RDF.type, E.GuardianInferenceChallenge) in warrant_graph
                       for challenge in warrant_graph.subjects(E.guardianChallengeWarrant, direct_warrant)):
                    errors.append('direct warrant has an open challenge')
            evidence_raw = set(warrant_graph.objects(warrant, E.guardianWarrantEvidence)) if warrant else set()
            premises_raw = set(warrant_graph.objects(warrant, E.guardianWarrantPremise)) if warrant else set()
            if not all(isinstance(x, URIRef) for x in evidence_raw | premises_raw):
                errors.append('warrant evidence and premises must use resource IRIs')
            evidence = sorted(str(x) for x in evidence_raw if isinstance(x, URIRef))
            warrant_premises = sorted(str(x) for x in premises_raw if isinstance(x, URIRef))
            disposition_values = set(warrant_graph.objects(warrant, E.guardianWarrantDisposition)) if warrant else set()
            recorded_disposition = next(iter(disposition_values)) if len(disposition_values) == 1 and all(isinstance(x, Literal) for x in disposition_values) else None
            recorded_conclusion = _unique_uri(warrant_graph, warrant, E.guardianWarrantConclusion) if warrant else None
            recorded_context = _unique_uri(warrant_graph, warrant, E.guardianWarrantContext) if warrant else None
            recorded_rr3_conclusion = _unique_uri(reviews, review_iri, E.scopedGeneralisationAssessmentCandidateConclusion) if review_iri else None
            records[step] = {
                'step': str(step), 'rr3_review': str(review_iri) if review_iri else None,
                'declared_type': (step, RDF.type, E.ConditionalCompositionStep) in compositions,
                'recorded_rr3_conclusion': str(recorded_rr3_conclusion) if recorded_rr3_conclusion else None,
                'recorded_warrant_conclusion': str(recorded_conclusion) if recorded_conclusion else None,
                'recorded_warrant_context': str(recorded_context) if recorded_context else None,
                'recorded_warrant_disposition': str(recorded_disposition) if recorded_disposition is not None else None,
                'review_route': 'rr3_guarded' if rr3_link_values else 'direct_guardian',
                'context': str(step_ctx) if step_ctx else None,
                'model': str(model) if model else None,
                'source': str(step_src) if step_src else None,
                'conclusion': str(step_conclusion) if step_conclusion else None,
                'premises': sorted(map(str, premises or set())),
                'depends_on': sorted(map(str, parents or set())),
                'warrant': str(warrant) if warrant else None,
                'warrant_evidence': evidence,
                'warrant_premises': warrant_premises,
                'source_g5_rule_application': qualified['source_g5_witness']['rule_application'] if qualified and qualified.get('source_g5_witness') else None,
                'target_g5_rule_application': qualified['target_g5_witness']['rule_application'] if qualified and qualified.get('target_g5_witness') else None,
                'source_rr2_graph': qualified['source_rr2_graph'] if qualified else None,
                'target_rr2_graph': qualified['target_rr2_graph'] if qualified else None,
                'g5_source_witness': qualified['source_g5_witness'] if qualified else None,
                'g5_target_witness': qualified['target_g5_witness'] if qualified else None,
                'review_reasons': errors, 'status': 'pending',
            }
        # Strictly preserve multiple branches and provenance. No auto-comparison
        # of differently named propositions and no implicit cross-context bridge.
        producers = {r['conclusion']: id_ for id_, r in records.items()
                     if r['conclusion'] is not None}
        if len(producers) != sum(r['conclusion'] is not None for r in records.values()):
            reasons.append('multiple steps propose the same conclusion; provenance ambiguous')
        pending = set(records)
        ready = set()
        for _ in range(len(pending) + 1):
            changed = False
            for step in sorted(list(pending), key=str):
                row = records[step]
                declared = {URIRef(x) for x in row['premises']}
                dependencies = {URIRef(x) for x in row['depends_on']}
                # Check that each parent contribution is a nominated premise;
                # every premise must be backed by a named parent or a seed.
                if dependencies - set(records):
                    if 'unknown parent' not in row['review_reasons']:
                        row['review_reasons'].append('unknown parent')
                    continue
                parent_outputs = {URIRef(records[p]['conclusion']) for p in dependencies
                                  if records[p]['conclusion']}
                if (not parent_outputs <= declared
                        or declared != parent_outputs | (declared & (seeds or set()))):
                    if 'unsupported or unlinked antecedent' not in row['review_reasons']:
                        row['review_reasons'].append('unsupported or unlinked antecedent')
                    continue
                if not dependencies <= ready:
                    continue
                pending.remove(step)
                if row['review_reasons']:
                    row['status'] = 'review_required'
                else:
                    row['status'] = 'guarded_step_candidate'
                    ready.add(step)
                changed = True
            if not changed:
                break
        for step in sorted(pending, key=str):
            row = records[step]
            if not row['review_reasons']:
                row['review_reasons'].append('unresolved dependencies or cyclic conditional steps')
            row['status'] = 'review_required'
        all_done = (len(ready) == len(records) and bool(records)
                    and str(goal) in {records[s]['conclusion'] for s in ready})
        if not all_done:
            reasons.append('requested conclusion not supported by a complete guarded composition')
        if reasons or not all_done:
            status = 'review_required'
        elif alternatives:
            status = 'structural_composition_candidate'
            reasons.append('competing explanations remain open')
        else:
            status = 'guarded_composition_candidate'
        outputs.append({
            'composition': str(identity), 'status': status,
            'context': str(ctx) if ctx else None,
            'model': str(next(iter(composition_models))) if len(composition_models) == 1 and all(isinstance(x, URIRef) for x in composition_models) else None,
            'source': str(src) if src else None,
            'goal': str(goal) if goal else None,
            'hypothetical_seeds': sorted(map(str, seeds or set())),
            'alternatives': sorted(map(str, alternatives or set())),
            'step_count': len(records),
            'steps': [records[s] for s in sorted(records, key=str)],
            'review_reasons': sorted(set(reasons)),
            'proof_id': _hash(str(identity), str(ctx), str(goal), str(src),
                              [records[s] for s in sorted(records, key=str)]),
            'epistemic_meaning': 'conditional_candidate_not_an_adopted_rule_or_world_fact'
        })
    unchanged = before == (set(reviews), set(compositions))
    report = {
        'stage': 'RR4', 'status': 'passed' if ids and unchanged and rr3_report['status'] == 'passed' else 'failed',
        'composition_count': len(outputs), 'compositions': outputs,
        'states': {s: sum(x['status'] == s for x in outputs)
                   for s in ('guarded_composition_candidate', 'structural_composition_candidate', 'review_required')},
        'rr3_engineering_status': rr3_report['status'],
        'rr3_g3_audit_status': rr3_report['g3_audit_status'],
        'rr3_g5_structural_candidate_count': rr3_report['g5_structural_candidate_count'],
        'source_unchanged': unchanged,
        'adopted_premises': 0, 'world_assertions_generated': 0,
        'scientific_truth': 'not_assessed', 'independent_unseen_papers': 'not_assessed',
        'owl_2_dl_consistency': 'not_assessed',
    }
    rr4_g3 = g3_audit(warrant_graph)
    report['rr4_g3_audit_status'] = rr4_g3['audit_status']
    report['rr4_g3_problems'] = rr4_g3['problems']
    if rr3_report['g3_problems'] or rr3_report['g5_adopted_conclusion_count'] or rr4_g3['problems']:
        report['status'] = 'failed'
    return report


def qualified_view(report: dict) -> Dataset:
    """Produce an application KG of *assessment records*, never world claims."""
    output = Dataset(default_union=False)
    graph = output.graph(URIRef('urn:effo:rr4:graph:qualified-compositions:' +
                                _hash(report['compositions'])))
    for row in report['compositions']:
        s = URIRef(row['composition'])
        graph.add((s, RDF.type, E.ScopedMechanismComposition))
        for k, predicate in [('context', E.scopedMechanismCompositionContext),
                             ('source', E.scopedMechanismCompositionSource),
                             ('goal', E.scopedMechanismCompositionGoal),
                             ('model', E.scopedMechanismCompositionModel)]:
            if row[k]:
                graph.add((s, predicate, URIRef(row[k])))
        graph.add((s, E.scopedMechanismCompositionDiagnosticStatus, Literal(row['status'])))
        for seed in row['hypothetical_seeds']:
            graph.add((s, E.scopedMechanismCompositionSeedPremise, URIRef(seed)))
        for alternative in row['alternatives']:
            graph.add((s, E.scopedMechanismCompositionAlternativeExplanation, URIRef(alternative)))
        for parent in row['steps']:
            p = URIRef(parent['step'])
            graph.add((s, E.scopedMechanismCompositionStep, p))
            if parent['declared_type']:
                graph.add((p, RDF.type, E.ConditionalCompositionStep))
            for field, pred in [('rr3_review', E.conditionalCompositionStepGeneralisationAssessment),
                                ('context', E.conditionalCompositionStepContext),
                                ('source', E.conditionalCompositionStepSource),
                                ('conclusion', E.conditionalCompositionStepConclusion),
                                ('model', E.conditionalCompositionStepModel)]:
                if parent[field]:
                    graph.add((p, pred, URIRef(parent[field])))
            if parent['warrant']:
                warrant_node = URIRef(parent['warrant'])
                if parent['rr3_review']:
                    review_node = URIRef(parent['rr3_review'])
                    graph.add((review_node, E.scopedGeneralisationAssessmentReviewWarrant, warrant_node))
                    if parent['recorded_rr3_conclusion']:
                        graph.add((review_node, E.scopedGeneralisationAssessmentCandidateConclusion, URIRef(parent['recorded_rr3_conclusion'])))
                else:
                    graph.add((p, E.conditionalCompositionStepWarrant, warrant_node))
                graph.add((warrant_node, RDF.type, E.GuardianInferenceWarrant))
                if parent['recorded_warrant_conclusion']:
                    graph.add((warrant_node, E.guardianWarrantConclusion, URIRef(parent['recorded_warrant_conclusion'])))
                if parent['recorded_warrant_context']:
                    graph.add((warrant_node, E.guardianWarrantContext, URIRef(parent['recorded_warrant_context'])))
                if parent['recorded_warrant_disposition'] is not None:
                    graph.add((warrant_node, E.guardianWarrantDisposition, Literal(parent['recorded_warrant_disposition'])))
                for premise in parent['warrant_premises']:
                    graph.add((warrant_node, E.guardianWarrantPremise, URIRef(premise)))
                for evidence in parent['warrant_evidence']:
                    graph.add((warrant_node, E.guardianWarrantEvidence, URIRef(evidence)))
                for key, predicate in [('source_g5_rule_application', E.scopedGeneralisationAssessmentSourceStructuralApplication),
                                        ('target_g5_rule_application', E.scopedGeneralisationAssessmentTargetStructuralApplication)]:
                    if parent[key] and parent['rr3_review']:
                        graph.add((URIRef(parent['rr3_review']), predicate, URIRef(parent[key])))
            for name, pred in [('premises', E.conditionalCompositionStepPremise),
                               ('depends_on', E.conditionalCompositionStepDependsOn)]:
                for o in parent[name]:
                    graph.add((p, pred, URIRef(o)))
    return output


def assess(root=ROOT, *, data=None, reviews=None, compositions=None, pattern_input=None):
    root = Path(root)
    errors = schema_check(root) + rr3_schema(root)
    data_path = Path(data) if data else None
    dataset = load_rr2(root, filename=data_path)
    review_path = Path(reviews) if reviews else root / REVIEWS
    compositions_path = Path(compositions) if compositions else root / COMPOSITIONS
    review = Graph().parse(review_path, format='turtle')
    composition = Graph().parse(compositions_path, format='turtle')
    pattern = Graph().parse(pattern_input, format='turtle') if pattern_input else None
    original = {str(g.identifier): set(g) for g in dataset.graphs()}
    original_review, original_comp = set(review), set(composition)
    rr3_report = rr3_evaluate(dataset, review, pattern_graph=pattern)
    report = compose(rr3_report, review, composition)
    report['schema_errors'] = errors
    if errors or original != {str(g.identifier): set(g) for g in dataset.graphs()} or original_review != set(review) or original_comp != set(composition):
        report['status'] = 'failed'
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--data', type=Path)
    ap.add_argument('--reviews', type=Path)
    ap.add_argument('--compositions', type=Path)
    ap.add_argument('--pattern-input', type=Path)
    ap.add_argument('--output', type=Path)
    ap.add_argument('--kg-output', type=Path)
    ap.add_argument('--strict', action='store_true')
    a = ap.parse_args()
    result = assess(a.root, data=a.data, reviews=a.reviews,
                    compositions=a.compositions, pattern_input=a.pattern_input)
    if a.kg_output:
        a.kg_output.parent.mkdir(parents=True, exist_ok=True)
        qualified_view(result).serialize(destination=str(a.kg_output), format='trig')
    payload = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + '\n'
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(payload, encoding='utf-8')
    else:
        print(payload, end='')
    if a.strict and result['status'] != 'passed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
