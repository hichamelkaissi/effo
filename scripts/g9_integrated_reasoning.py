"""G9: read-only integration of scoped EFFO reasoning, epistemic records and KG views.

A qualified view of *application* knowledge, never an update to the EFFO ontology.
Source assertions, conditional model inferences, contested assessments and
hypotheses are kept in distinct named graphs. Reified RDF statements DO NOT
assert their represented subject-predicate-object triples as world facts.

This module is deliberately mechanism-neutral and domain-neutral. It does not
read new papers, infer empirical truth, certify reviewers or adjudicate science.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

from rdflib import Dataset, Graph, Literal, Namespace, URIRef
from rdflib.compare import to_isomorphic
from rdflib.namespace import RDF

from scripts.g3_epistemic_audit import audit as audit_guardian
from scripts.g4_contextual_transfer import evaluate as evaluate_bridges
from scripts.g5_structural_generalisation import evaluate as evaluate_structure, E, G5
from scripts.g7_assumption_discovery import discover as discover_assumptions
from scripts.scoped_conditional_reasoning import derive_model_results_with_trace

G9 = Namespace('urn:effo:g9:')
KINDS = ('scoped', 'structural_conditional', 'structural_candidate', 'abductive_hypothesis',
         'attributed', 'epistemic_review', 'guardian_record')


def _json(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def _hash(x):
    return hashlib.sha256(_json(x).encode('utf-8')).hexdigest()


def _one_uri(graph: Graph, subject, predicate):
    values = set(graph.objects(subject, predicate))
    if len(values) != 1:
        return None
    value = next(iter(values))
    return value if isinstance(value, URIRef) else None


def _fingerprint(graph: Graph) -> str:
    # RDF graph isomorphism handles blank-node renaming, unlike a plain NTriples
    # file hash. This fingerprint denotes a graph snapshot, NOT source authenticity.
    return hashlib.sha256(str(to_isomorphic(graph).internal_hash()).encode()).hexdigest()


def _statement(row):
    """Decode G5/G7 canonical statement (IRI or RDF literal) without evaluation."""
    if len(row) != 3 or not isinstance(row[1], str):
        raise ValueError('Invalid qualified statement')

    def term(value):
        if not isinstance(value, dict):
            raise ValueError('Invalid statement term')
        if set(value) == {'iri'}:
            return URIRef(value['iri'])
        if set(value) == {'literal', 'language', 'datatype'}:
            if value['language'] and value['datatype']:
                raise ValueError('Literal may not have datatype and language together')
            return Literal(value['literal'], lang=value['language'],
                           datatype=URIRef(value['datatype']) if value['datatype'] else None)
        raise ValueError('Invalid statement term structure')

    s, p, o = term(row[0]), URIRef(row[1]), term(row[2])
    if not isinstance(s, URIRef):
        raise ValueError('RDF statement subject must be an IRI')
    return s, p, o


def _record_uri(snapshot: str, family: str, identity) -> URIRef:
    return URIRef('urn:effo:g9:record:' + _hash((snapshot, family, identity)))


def _assert_statement(graph: Graph, node: URIRef, triple) -> None:
    graph.add((node, RDF.type, RDF.Statement))
    for predicate, value in zip((RDF.subject, RDF.predicate, RDF.object), triple):
        graph.add((node, predicate, value))
    # NB: (triple[0], triple[1], triple[2]) is NEVER asserted by this function.


def _compatible_guardian_audit(data: Graph):
    """Audit full Guardian records without misclassifying G5-only review tokens.

    G5's reviewedRule / reviewedPredicate tokens are typed as Guardian warrants
    but are not full claim-level GuardianInferenceWarrant records. Temporarily
    exclude those *from the G3 audit only* and report the limited coverage.
    Nothing in input is altered; the G5 evaluator checks these tokens itself.
    Full claim-level warrants and dispositions are never exempted.
    """
    audit_graph = Graph()
    audit_graph += data
    limited = []
    exempted_challenges = []
    for w in sorted(set(data.subjects(RDF.type, E.GuardianInferenceWarrant)), key=str):
        structural = (bool(set(data.objects(w, G5.reviewedRule))) or
                      bool(set(data.objects(w, G5.reviewedSourcePredicate))))
        bound = _one_uri(data, w, G5.reviewedApplication) is not None
        used_by_claim_review = any(data.subjects(E.guardianDispositionWarrant, w))
        if structural and bound and not used_by_claim_review and not set(data.objects(w, E.guardianWarrantConclusion)):
            audit_graph.remove((w, RDF.type, E.GuardianInferenceWarrant))
            limited.append(str(w))
            for c in data.subjects(E.guardianChallengeWarrant, w):
                if (c, RDF.type, E.GuardianInferenceChallenge) in data:
                    audit_graph.remove((c, RDF.type, E.GuardianInferenceChallenge))
                    exempted_challenges.append(str(c))
    result = audit_guardian(audit_graph)
    if limited:
        result['warnings'].append('G5 rule/predicate warrants audited by G5 only; '
                                  'not complete claim-level Guardian warrants')
    if exempted_challenges:
        result['warnings'].append('G5-specific challenges retain G5 blocking behaviour; '
                                  'their claim-level evidence basis is not certified')
    return result, {'limited_g5_warrants': limited,
                    'limited_g5_challenges': sorted(set(exempted_challenges))}


def _source_view(graph: Graph, sources: Graph, snap: URIRef, register) -> None:
    for claim in sorted(set(graph.subjects(RDF.type, E.AssertionRecord)), key=str):
        proposition = _one_uri(graph, claim, E.assertsContent)
        if proposition is None:
            raise ValueError('G3-approved assertion without a unique proposition')
        versions, provenance_records = set(), set()
        sources.add((claim, RDF.type, E.AssertionRecord))
        sources.add((claim, E.assertsContent, proposition))
        sources.add((claim, G9.asOfSnapshot, snap))
        sources.add((claim, G9.epistemicKind, Literal('attributed_not_endorsed')))
        for prov in graph.objects(claim, E.hasProvenance):
            provenance_records.add(str(prov))
            sources.add((claim, E.hasProvenance, prov))
            for version in graph.objects(prov, E.sourceVersion):
                sources.add((prov, RDF.type, E.ProvenanceRecord))
                sources.add((prov, E.sourceVersion, version))
                sources.add((version, RDF.type, E.SourceVersion))
                versions.add(str(version))
                for field in (E.sourceIdentifier, E.sourceWork):
                    for value in graph.objects(version, field):
                        sources.add((version, field, value))
        register('attributed', [str(claim), str(proposition)],
                 {'provenance_records': sorted(provenance_records), 'source_versions': sorted(versions)})


def _review_view(graph: Graph, reviews: Graph, snap: URIRef, register) -> None:
    for d in sorted(set(graph.subjects(RDF.type, E.GuardianEpistemicDisposition)), key=str):
        prop = _one_uri(graph, d, E.guardianDispositionProposition)
        ctx = _one_uri(graph, d, E.guardianDispositionContext)
        statuses = set(graph.objects(d, E.guardianDispositionStatus))
        if prop is None or ctx is None or len(statuses) != 1:
            raise ValueError('G3-approved review with ambiguous identity or status')
        status = next(iter(statuses))
        reviews.add((d, RDF.type, E.GuardianEpistemicDisposition))
        for p, o in ((E.guardianDispositionProposition, prop),
                     (E.guardianDispositionContext, ctx),
                     (E.guardianDispositionStatus, status),
                     (G9.asOfSnapshot, snap)):
            reviews.add((d, p, o))
        warrants = sorted(set(graph.objects(d, E.guardianDispositionWarrant)), key=str)
        for w in warrants:
            reviews.add((d, E.guardianDispositionWarrant, w))
        register('epistemic_review', [str(d), str(prop), str(ctx)],
                 {'status': str(status), 'warrants': list(map(str, warrants))})
    # Preserve review dependencies, negative evidence, authentication and
    # shared-source dependence. These are *attributed records*, not a vote
    # producing a single epistemic verdict.
    kind_fields = (
        (E.GuardianBeliefRevision, (E.guardianRevisionEarlier, E.guardianRevisionLater,
                                    E.guardianRevisionEvidence, E.guardianRevisionExplanation)),
        (E.GuardianInferenceWarrant, (E.guardianWarrantConclusion, E.guardianWarrantPremise,
                                     E.guardianWarrantContext, E.guardianWarrantDisposition,
                                     E.guardianWarrantEvidence, E.guardianWarrantLimitation,
                                     G5.reviewedRule, G5.reviewedApplication,
                                     G5.reviewedTargetContext, G5.reviewedSourcePredicate,
                                     G5.reviewedTargetPredicate)),
        (E.GuardianInferenceChallenge, (E.guardianChallengeWarrant,
                                       E.guardianChallengeEvidence, E.guardianChallengeDefeater)),
        (E.GuardianRecordAuthentication, (E.guardianAuthAssertion, E.guardianAuthSource,
                                          E.guardianAuthScope, E.guardianAuthMethod,
                                          E.guardianAuthStatus)),
        (E.GuardianAuthorityScope, (E.guardianScopeSource,
                                   E.guardianScopeProposition, E.guardianScopeDescription)),
        (E.EvidenceDependenceRecord, (E.evidenceDependenceMember,
                                      E.dependenceBasis, E.dependenceComment)),
    )
    for kind, fields in kind_fields:
        for record in sorted(set(graph.subjects(RDF.type, kind)), key=str):
            reviews.add((record, RDF.type, kind))
            reviews.add((record, G9.asOfSnapshot, snap))
            reviews.add((record, G9.epistemicKind, Literal('recorded_review_not_truth')))
            facts = {}
            for pred in fields:
                values = sorted(set(graph.objects(record, pred)), key=str)
                if values:
                    facts[str(pred)] = sorted(str(value) for value in values)
                for value in values:
                    reviews.add((record, pred, value))
            register('guardian_record', [str(kind), str(record)], facts)


def _bind_reviews(graph: Graph, reviews: Graph, g1: Graph, snap: URIRef):
    """Only explicit app/evaluation-context bindings may link model results to reviews.

    A Guardian evaluation context is not automatically the same as a model's
    application context; even an identical string/IRI cannot license equivalence.
    """
    found = defaultdict(set)
    for binding in sorted(set(graph.subjects(RDF.type, G9.EvaluationBinding)), key=str):
        app = _one_uri(graph, binding, G9.modelApplication)
        ctx = _one_uri(graph, binding, G9.epistemicContext)
        status = set(graph.objects(binding, G9.status))
        if app is None or ctx is None or status != {Literal('adopted')}:
            continue
        if _one_uri(graph, app, E.usesSpecification) is None or _one_uri(graph, app, E.applicationContext) is None:
            continue
        found[app].add(ctx)
        reviews.add((binding, RDF.type, G9.EvaluationBinding))
        reviews.add((binding, G9.modelApplication, app))
        reviews.add((binding, G9.epistemicContext, ctx))
        reviews.add((binding, G9.asOfSnapshot, snap))
    for result in g1.subjects(RDF.type, E.ScientificResult):
        app = _one_uri(g1, result, E.resultApplication)
        proposition = _one_uri(g1, result, E.resultContent)
        if app is None or proposition is None:
            continue
        for ctx in found.get(app, ()):
            for disposition in graph.subjects(E.guardianDispositionProposition, proposition):
                if ((disposition, RDF.type, E.GuardianEpistemicDisposition) in graph and
                        (disposition, E.guardianDispositionContext, ctx) in graph):
                    reviews.add((result, G9.hasRecordedAssessment, disposition))
    return sum(len(x) for x in found.values())


def _register_statement(out: Graph, snap: URIRef, snapshot_hash: str, kind: str,
                        key: list, triple, app: URIRef, model: URIRef, context: URIRef) -> URIRef:
    node = _record_uri(snapshot_hash, kind, key)
    _assert_statement(out, node, triple)
    out.add((node, G9.asOfSnapshot, snap))
    out.add((node, G9.epistemicKind, Literal(kind)))
    out.add((node, G9.modelApplication, app))
    out.add((node, G9.modelSpecification, model))
    out.add((node, G9.modelContext, context))
    return node


def _structural_view(graph: Graph, predictions: dict, outputs: dict, snap: URIRef,
                     snapshot_hash: str, register) -> None:
    for label, kind in (('conditional_results', 'structural_conditional'),
                        ('candidate_conclusions', 'structural_candidate')):
        for row in predictions[label]:
            output = outputs['conditional'] if kind == 'structural_conditional' else outputs['candidates']
            app = URIRef(row['application'])
            model = _one_uri(graph, app, E.usesSpecification)
            ctx = _one_uri(graph, app, E.applicationContext)
            if model is None or ctx is None:
                raise ValueError('G5 output lacks a unique model/application context')
            triple = _statement([row['subject'], row['predicate'], row['object']])
            key = [str(app), row['rule_application'], row['subject'], row['predicate'], row['object']]
            node = _register_statement(output, snap, snapshot_hash, kind, key,
                                       triple, app, model, ctx)
            use = URIRef(row['rule_application'])
            output.add((node, G9.structuralRuleApplication, use))
            warrant = _one_uri(graph, use, G5.warrant)
            if warrant is not None:
                output.add((node, G9.inferentialWarrant, warrant))
            for witness in row['witnesses']:
                observed = _statement(witness)
                witness_id = _record_uri(snapshot_hash, 'witness', [str(app), witness])
                _assert_statement(output, witness_id, observed)
                output.add((witness_id, G9.modelApplication, app))
                output.add((node, G9.hasMatchedWitness, witness_id))
                # Preserve the original application-fact locator when available.
                # A reified witness remains an application record, not a world fact.
                for fact in graph.subjects(G5.factApplication, app):
                    if ((fact, RDF.type, G5.ApplicationFact) in graph and
                            _one_uri(graph, fact, G5.subject) == observed[0] and
                            _one_uri(graph, fact, G5.predicate) == observed[1] and
                            set(graph.objects(fact, G5.object)) == {observed[2]}):
                        output.add((witness_id, G9.inputFactRecord, fact))
                        for provenance in graph.objects(fact, E.hasProvenance):
                            output.add((witness_id, G9.attributedProvenance, provenance))
            register(kind, key, {'witnesses': row['witnesses'],
                                 'warrant': str(warrant) if warrant else None})


def _abductive_view(graph: Graph, diagnostics: dict, output: Graph, snap: URIRef,
                    snapshot_hash: str, register) -> None:
    for row in diagnostics['hypotheses']:
        app = URIRef(row['application'])
        model, ctx = URIRef(row['model']), URIRef(row['context'])
        key = [row['question'], row['rule_application'], row['hypothetical_conclusion'],
               row['missing_premises']]
        node = _register_statement(output, snap, snapshot_hash, 'abductive_hypothesis',
                                   key, _statement(row['hypothetical_conclusion']), app, model, ctx)
        output.add((node, G9.assumptionStatus, Literal('proposed_not_adopted')))
        output.add((node, G9.structuralRuleApplication, URIRef(row['rule_application'])))
        if row['question'] is not None:
            output.add((node, G9.targetQuestion, URIRef(row['question'])))
        for missing in row['missing_premises']:
            missing_node = _record_uri(snapshot_hash, 'missing', [str(app), missing])
            _assert_statement(output, missing_node, _statement(missing))
            output.add((missing_node, G9.assumptionStatus, Literal('unverified_missing_premise')))
            output.add((node, G9.requiresInvestigationOf, missing_node))
        for witness in row['observed_premises']:
            witness_node = _record_uri(snapshot_hash, 'witness', [str(app), witness])
            _assert_statement(output, witness_node, _statement(witness))
            output.add((witness_node, G9.modelApplication, app))
            output.add((node, G9.hasMatchedWitness, witness_node))
        register('abductive_hypothesis', key, {'observed': row['observed_premises'],
                                               'missing': row['missing_premises']})


def _scoped_view(graph: Graph, proof: Graph, bridges: dict, out: Graph, snap: URIRef,
                 register) -> None:
    for triple in proof:
        out.add(triple)
    activation_rows = bridges['activated_bridges']
    activated = defaultdict(list)
    for row in activation_rows:
        key = (row['target_application'], row['adopted_local_premise'])
        activated[key].append(row)
        b = URIRef(row['bridge'])
        activation = _record_uri(str(snap), 'bridge_activation', [row['bridge'], *key])
        out.add((activation, RDF.type, G9.ReviewedBridgeActivation))
        out.add((activation, G9.asOfSnapshot, snap))
        out.add((activation, G9.bridgeDefinition, b))
        out.add((activation, G9.targetApplication, URIRef(key[0])))
        out.add((activation, G9.targetPremise, URIRef(key[1])))
        for source in row['source_witnesses']:
            out.add((activation, G9.sourceResultWitness, URIRef(source)))
    groups = defaultdict(list)
    for res in proof.subjects(RDF.type, E.ScientificResult):
        app = _one_uri(proof, res, E.resultApplication)
        model = _one_uri(proof, res, E.resultSpecification)
        proposition = _one_uri(proof, res, E.resultContent)
        if app is None or model is None or proposition is None:
            raise ValueError('G1 output lacks a qualified result')
        context = _one_uri(graph, app, E.applicationContext)
        if context is None:
            raise ValueError('G1 output lacks unique application context')
        out.add((res, G9.asOfSnapshot, snap))
        out.add((res, G9.epistemicKind, Literal('conditional_model_result')))
        out.add((res, G9.modelContext, context))
        dependencies = []
        for premise in proof.objects(res, E.resultPremise):
            for row in activated.get((str(app), str(premise)), []):
                bridge_record = _record_uri(str(snap), 'bridge_activation',
                                            [row['bridge'], row['target_application'], row['adopted_local_premise']])
                out.add((res, G9.usesReviewedTransfer, bridge_record))
                dependencies.append({'bridge': row['bridge'], 'source_witnesses': row['source_witnesses']})
        signature = {'result': str(res),
                     'rules': sorted(map(str, proof.objects(res, E.resultAppliedRule))),
                     'premises': sorted(map(str, proof.objects(res, E.resultPremise))),
                     'result_dependencies': sorted(map(str, proof.objects(res, E.resultDependency))),
                     'bridge_dependencies': sorted(dependencies, key=_json)}
        groups[(str(app), str(model), str(context), str(proposition))].append(signature)
    for identity, sigs in groups.items():
        register('scoped', list(identity), sorted(sigs, key=_json))


def evaluate_snapshot(data: Graph, *, strict_audit: bool = True,
                      max_rounds: int = 16, max_matches: int = 1000,
                      max_missing: int = 1):
    """Return JSON evidence and an application-level RDF Dataset of qualified records.

    Input unchanged. No asserted triple for G5/G7 statement, no promotion of
    attributed source claims, no universal truth or global equivalence claim.
    """
    if max_rounds < 1 or max_matches < 1 or max_missing < 1:
        raise ValueError('Resource bounds must be positive')
    before = set(data)
    guardian, compatibility = _compatible_guardian_audit(data)
    if guardian['problems'] and strict_audit:
        raise ValueError('G9 blocked by G3 provenance/epistemic audit: ' + '; '.join(guardian['problems'][:3]))
    # Fail closed on a bad audit when creating a KG-ready export; reporting mode
    # should not silently publish invalid attributed claims.
    if guardian['problems']:
        return {'gate': 'G9', 'status': 'blocked_epistemic_audit',
                'g3_problems': guardian['problems'], 'scientific_truth': 'not_assessed'}, Dataset()
    bridges = evaluate_bridges(data, max_rounds=max_rounds)
    structural = evaluate_structure(data, max_rounds=max_rounds, max_matches=max_matches)
    hypotheses = discover_assumptions(data, max_missing=max_missing,
                                      max_hypotheses=max_matches)
    working = Graph()
    working += data
    for activation in bridges['activated_bridges']:
        working.add((URIRef(activation['target_application']), E.applicationPremise,
                     URIRef(activation['adopted_local_premise'])))
    proof = derive_model_results_with_trace(working)
    actual = {(str(a), str(p)) for r in proof.subjects(RDF.type, E.ScientificResult)
              for a in proof.objects(r, E.resultApplication)
              for p in proof.objects(r, E.resultContent)}
    expected = {(r['application'], r['proposition']) for r in bridges['all_conditional_consequences']}
    if actual != expected:
        raise ValueError('G4/G1 final consequence contract inconsistent')

    snap_hash = _fingerprint(data)
    snap = URIRef('urn:effo:g9:snapshot:' + snap_hash)
    ds = Dataset()
    prefix = 'urn:effo:g9:graph:' + snap_hash + ':'
    named = {key: ds.graph(URIRef(prefix + key)) for key in
             ('manifest', 'attributions', 'review', 'conditional', 'candidates')}
    manifest = named['manifest']
    manifest.add((snap, RDF.type, G9.SnapshotEvaluation))
    manifest.add((snap, G9.graphFingerprint, Literal(snap_hash)))
    manifest.add((snap, G9.epistemicStatus, Literal('not_truth_adjudication')))
    for graph in named.values():
        manifest.add((snap, G9.hasNamedGraph, graph.identifier))
    ledger = {kind: {} for kind in KINDS}

    def register(family, identity, support):
        ident = _json(identity)
        digest = _hash(support)
        if ident in ledger[family] and ledger[family][ident] != digest:
            raise ValueError('Ambiguous result identity in ' + family)
        ledger[family][ident] = digest

    _source_view(data, named['attributions'], snap, register)
    _review_view(data, named['review'], snap, register)
    _scoped_view(data, proof, bridges, named['conditional'], snap, register)
    linked = _bind_reviews(data, named['review'], proof, snap)
    _structural_view(data, structural, named, snap, snap_hash, register)
    _abductive_view(data, hypotheses, named['candidates'], snap, snap_hash, register)

    if set(data) != before:
        raise AssertionError('G9 modified the input RDF graph')
    counts = {kind: len(rows) for kind, rows in ledger.items()}
    report = {'gate': 'G9', 'status': 'qualified_view_evaluated',
              'snapshot': str(snap), 'snapshot_fingerprint': snap_hash,
              'input_unchanged': True, 'new_production_ontology_terms': 0,
              'named_graphs': {key: str(graph.identifier) for key, graph in named.items()},
              'counts': counts, 'index': ledger,
              'audits': {'g3_status': guardian['audit_status'],
                         'g3_warnings': guardian['warnings'],
                         'compatibility': compatibility,
                         'g4_accepted_bridges': bridges['accepted_bridges'],
                         'g4_activated_bridges': len(bridges['activated_bridges']),
                         'g4_rejected_bridges': bridges['rejected_bridges'],
                         'g5_rejected_applications': structural['rejected_applications'],
                         'g7_rejected_applications': hypotheses['rejected_rule_applications'],
                         'explicit_review_bindings': linked},
              'claims_promoted_to_world_facts': 0,
              'hypotheses_adopted': 0,
              'scientific_truth': 'not_assessed',
              'independent_unseen_paper_validation': 'unassessed'}
    return report, ds


def compare_snapshots(before: Graph, after: Graph, **kwargs):
    """Recompute two snapshots and report qualified differences, not truth flips."""
    b, _ = evaluate_snapshot(before, **kwargs)
    a, _ = evaluate_snapshot(after, **kwargs)
    if b.get('status') != 'qualified_view_evaluated' or a.get('status') != 'qualified_view_evaluated':
        raise ValueError('Both snapshots must pass G9 qualification before comparison')
    deltas = {}
    for family in KINDS:
        old, new = b['index'][family], a['index'][family]
        o, n = set(old), set(new)
        deltas[family] = {'new': sorted(n - o), 'no_longer_present': sorted(o - n),
                          'retained': sorted(o & n),
                          'changed_support': sorted(k for k in o & n if old[k] != new[k])}
    return {'gate': 'G9', 'status': 'qualified_snapshot_comparison',
            'before_snapshot': b['snapshot'], 'after_snapshot': a['snapshot'],
            'deltas': deltas,
            'no_longer_derivable_is_not_false': True,
            'historic_assessments_preserved_by_separate_snapshots': True,
            'scientific_truth': 'not_assessed',
            'independent_unseen_paper_validation': 'unassessed'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    for name in ('snapshot', 'compare'):
        parser = sub.add_parser(name)
        parser.add_argument('--input', type=Path, required=True)
        parser.add_argument('--output-json', type=Path, required=True)
        if name == 'snapshot':
            parser.add_argument('--output-trig', type=Path, required=True)
        else:
            parser.add_argument('--after', type=Path, required=True)
        parser.add_argument('--max-rounds', type=int, default=16)
        parser.add_argument('--max-matches', type=int, default=1000)
    args = p.parse_args()
    input_files = [args.input]
    if args.command == 'compare':
        input_files.append(args.after)
    outputs = [args.output_json]
    if args.command == 'snapshot':
        outputs.append(args.output_trig)
    if len({x.resolve() for x in (*input_files, *outputs)}) != len(input_files) + len(outputs):
        p.error('Inputs and outputs must be distinct paths')
    data = Graph().parse(args.input, format='turtle')
    if args.command == 'snapshot':
        result, dataset = evaluate_snapshot(data, max_rounds=args.max_rounds,
                                            max_matches=args.max_matches)
        args.output_trig.parent.mkdir(parents=True, exist_ok=True)
        dataset.serialize(destination=str(args.output_trig), format='trig')
    else:
        after = Graph().parse(args.after, format='turtle')
        result = compare_snapshots(data, after, max_rounds=args.max_rounds,
                                   max_matches=args.max_matches)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2, sort_keys=True,
                                           ensure_ascii=False) + '\n', encoding='utf-8')
    print(_json({'gate': 'G9', 'status': result['status']}))


if __name__ == '__main__':
    main()
