"""G1 acceptance: real positive deductions, proof witnesses, snapshot sensitivity.

No fixture is an observed banking fact, true scientific claim, law, or real KG.
OWL HermiT, finite propositional consequence, SHACL and Guardian assessments
are different evidence types; each is tested only at its actual scope.
"""
from itertools import product
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

from scripts.scoped_conditional_reasoning import (
    derive_model_results, derive_model_results_with_trace, compare_model_snapshots,
)

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
C = Namespace('urn:effo:g1:cross:')
A = Namespace('urn:effo:g1:alternative:')
H = Namespace('urn:effo:g1:horn:')
MODULE = ROOT / 'ontology/extensions/reasoning/scoped-conditional-inference.ttl'
FIXTURES = ROOT / 'tests/fixtures/evaluation'
TRACE = {E.resultAppliedRule, E.resultPremise, E.resultDependency}


def fixture(stem):
    return Graph().parse(FIXTURES / (stem + '.ttl'), format='turtle')


def copy_graph(g):
    return g + Graph()


def conclusions(graph):
    return set(graph.objects(None, E.resultContent))


def evidence_for(graph, prop):
    return set(graph.subjects(E.resultContent, prop))


def qualified_keys(result):
    return {tuple(map(str, entry)) for entry in result}


def build_horn(seeds, rules):
    g = Graph()
    g.add((H.application, RDF.type, E.ModelApplication))
    g.add((H.application, E.usesSpecification, H.model))
    g.add((H.application, E.applicationContext, H.context))
    for seed in seeds:
        g.add((H.application, E.applicationPremise, H[seed]))
    for idx, (premises, conclusion) in enumerate(rules):
        rule = H['rule' + str(idx)]
        g.add((H.application, E.applicationRule, rule))
        g.add((rule, RDF.type, E.ScopedInferenceRule))
        g.add((rule, E.ruleSpecification, H.model))
        g.add((rule, E.ruleContext, H.context))
        g.add((rule, E.ruleConclusion, H[conclusion]))
        for p in premises:
            g.add((rule, E.rulePremise, H[p]))
    return g


def brute_force_consequences(seeds, rules, atoms):
    """Independent model-enumeration oracle for positive Horn implications."""
    models = []
    for values in product((False, True), repeat=len(atoms)):
        world = dict(zip(atoms, values))
        if not all(world[p] for p in seeds):
            continue
        if any(all(world[p] for p in premises) and not world[consequent]
               for premises, consequent in rules):
            continue
        models.append(world)
    assert models, 'Positive Horn theory must have a model'
    return {atom for atom in atoms if all(w[atom] for w in models)}


def test_g1_optional_vocabulary_has_only_three_new_object_properties():
    g = Graph().parse(MODULE, format='turtle')
    expected = {E.resultAppliedRule: E.ScopedInferenceRule,
                E.resultPremise: E.Proposition,
                E.resultDependency: E.ScientificResult}
    legacy = {'rulePremise','ruleConclusion','ruleSpecification','ruleContext',
              'applicationRule','applicationPremise','applicationContext',
              'resultApplication','modelProbabilitySpace'}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == (
        {E[name] for name in legacy} | set(expected))
    for p, range_ in expected.items():
        assert (p, RDF.type, OWL.ObjectProperty) in g
        assert (p, RDFS.domain, E.ScientificResult) in g
        assert (p, RDFS.range, range_) in g
        assert list(g.objects(p, RDFS.comment))
    assert not list(g.subjects(RDF.type, OWL.Restriction))
    forbidden = {OWL.equivalentClass, OWL.propertyChainAxiom, OWL.inverseOf,
                 OWL.someValuesFrom, OWL.allValuesFrom, OWL.hasValue,
                 OWL.minCardinality, OWL.maxCardinality}
    assert not any(p in forbidden for _, p, _ in g)
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))


def test_g1_vocabulary_is_in_existing_opt_in_module():
    g = Graph().parse(MODULE, format='turtle')
    ont = URIRef('https://w3id.org/effo/ontology/extensions/scoped-conditional-inference')
    assert set(g.objects(ont, OWL.imports)) == {URIRef('https://w3id.org/effo/ontology/context')}
    assert set(g.objects(ont, OWL.versionIRI)) == {URIRef(str(ont) + '/0.1.0-alpha.2')}
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.ScopedInferenceRule}


def test_g1_backward_compatibility_and_read_only_output():
    g = fixture('g1_cross_domain')
    original = set(g)
    plain = derive_model_results(g)
    traced = derive_model_results_with_trace(g)
    assert len(plain) > 0
    assert set(plain) <= set(traced)
    assert all(p not in TRACE for _, p, _ in plain)
    assert set(g) == original
    assert len(plain) == 8  # 2 rules x four base result triples.


def test_g1_three_domain_novel_consequence_is_not_input():
    g = fixture('g1_cross_domain')
    assert (C.joint, E.applicationPremise, C.conditional_joint_stress_response) not in g
    out = derive_model_results_with_trace(g)
    assert conclusions(out) == {C.conditional_liquidity_transmission,
                                 C.conditional_joint_stress_response}
    assert len(evidence_for(out, C.conditional_joint_stress_response)) == 1
    assert not list(out.subjects(RDF.type, E.PaymentActivity))
    assert not list(out.subjects(RDF.type, E.EvidenceAssessment))


def test_g1_chain_has_actual_dependency_and_direct_premises():
    out = derive_model_results_with_trace(fixture('g1_cross_domain'))
    first = next(iter(evidence_for(out, C.conditional_liquidity_transmission)))
    second = next(iter(evidence_for(out, C.conditional_joint_stress_response)))
    assert (first, E.resultAppliedRule, C.combine_network_and_funding) in out
    assert (second, E.resultAppliedRule, C.combine_with_ecology) in out
    assert set(out.objects(second, E.resultPremise)) == {
        C.conditional_liquidity_transmission, C.ecological_supply_scenario}
    assert set(out.objects(second, E.resultDependency)) == {first}
    assert set(out.objects(first, E.resultDependency)) == set()


def test_g1_cross_context_and_cross_model_do_not_leak():
    g = fixture('g1_cross_domain')
    out = derive_model_results_with_trace(g)
    assert not list(out.subjects(E.resultApplication, C.other))
    copied = copy_graph(g)
    copied.add((C.combine_with_ecology, E.ruleContext, C.alt_region))
    assert conclusions(derive_model_results(copied)) == {C.conditional_liquidity_transmission}
    copied = copy_graph(g)
    copied.add((C.joint, E.usesSpecification, C.alternate_model))
    assert conclusions(derive_model_results(copied)) == set()


def test_g1_report_and_assessment_are_not_adopted_premises():
    g = fixture('g1_cross_domain')
    g.add((C.attributed_record, E.assertsContent, C.unsupported_causal_claim))
    assert C.unsupported_causal_claim not in conclusions(derive_model_results(g))
    # Merely publishing a claim cannot satisfy a missing required premise.
    g.remove((C.joint, E.applicationPremise, C.network_exposure_assumption))
    assert not conclusions(derive_model_results(g))


def test_g1_distinct_source_versions_do_not_impose_identity():
    g = fixture('g1_cross_domain')
    g.add((C.attributed_record, E.sourceProfile, C.source_one))
    g.add((C.evidence_assessment, E.hasEvidence, C.evidence_two))
    g.add((C.evidence_two, E.evidenceSource, C.source_two))
    assert C.conditional_joint_stress_response in conclusions(derive_model_results(g))


def test_g1_independent_proof_paths_both_preserved():
    g = fixture('g1_alternative_derivations')
    out = derive_model_results_with_trace(g)
    assert len(evidence_for(out, A.intermediate)) == 2
    assert len(evidence_for(out, A.final)) == 1
    target = next(iter(evidence_for(out, A.final)))
    selected = set(out.objects(target, E.resultDependency))
    assert len(selected) == 1
    assert (next(iter(selected)), E.resultAppliedRule, A.r1) in out


def test_g1_retains_final_conclusion_under_alternate_support():
    before = fixture('g1_alternative_derivations')
    after = copy_graph(before)
    after.remove((A.app, E.applicationRule, A.r1))
    comp = compare_model_snapshots(before, after)
    retained = qualified_keys(comp['still_derivable'])
    assert (str(A.app), str(A.model), str(A.context), str(A.final)) in retained
    assert {k[-1] for k in comp['no_longer_derivable']} == set()
    assert {k[-1] for k in comp['changed_proofs']} >= {A.intermediate, A.final}


def test_g1_removing_both_paths_removes_downstream_consequences():
    before = fixture('g1_alternative_derivations')
    after = copy_graph(before)
    for r in (A.r1, A.r2):
        after.remove((A.app, E.applicationRule, r))
    comp = compare_model_snapshots(before, after)
    assert {k[-1] for k in comp['no_longer_derivable']} == {A.intermediate, A.final}
    assert comp['assessment_status'] == 'not_assessed'
    assert len(evidence_for(derive_model_results(before), A.final)) == 1
    assert len(evidence_for(derive_model_results(after), A.final)) == 0


def test_g1_snapshot_does_not_mutate_historical_records():
    before = fixture('g1_alternative_derivations')
    prior = set(before)
    after = copy_graph(before)
    after.remove((A.app, E.applicationPremise, A.premise_B))
    after.remove((A.app, E.applicationPremise, A.premise_A))
    compare_model_snapshots(before, after)
    assert set(before) == prior
    assert before != after


def test_g1_newly_adopted_premise_derives_new_result():
    before = fixture('g1_alternative_derivations')
    before.remove((A.app, E.applicationPremise, A.premise_C))
    after = copy_graph(before)
    after.add((A.app, E.applicationPremise, A.premise_C))
    comp = compare_model_snapshots(before, after)
    assert {k[-1] for k in comp['newly_derivable']} == {A.final}


def test_g1_source_revision_without_premise_adoption_not_automatic():
    before = fixture('g1_alternative_derivations')
    after = copy_graph(before)
    after.add((A.premise_A, E.sourceVersion, A.updated_source))
    comp = compare_model_snapshots(before, after)
    assert not comp['newly_derivable'] and not comp['no_longer_derivable']
    assert not comp['changed_proofs']


def test_g1_premise_revision_propagates_change_through_chain():
    before = fixture('g1_alternative_derivations')
    after = copy_graph(before)
    after.remove((A.r1, E.rulePremise, A.premise_A))
    after.add((A.r1, E.rulePremise, A.premise_B))
    comp = compare_model_snapshots(before, after)
    assert {k[-1] for k in comp['changed_proofs']} >= {A.intermediate, A.final}


def test_g1_empty_and_invalid_inputs_fail_closed():
    assert len(derive_model_results_with_trace(Graph())) == 0
    with pytest.raises(ValueError, match='positive'):
        derive_model_results_with_trace(Graph(), max_results=0)
    g = fixture('g1_cross_domain')
    g.remove((C.combine_with_ecology, E.rulePremise, C.ecological_supply_scenario))
    g.add((C.combine_with_ecology, E.rulePremise, URIRef('urn:effo:g1:missing')))
    assert C.conditional_joint_stress_response not in conclusions(derive_model_results(g))


def test_g1_no_unseeded_cycles():
    g = build_horn(('p0',), [(('p1',), 'p2'), (('p2',), 'p1')])
    assert not conclusions(derive_model_results(g))


def test_g1_seeded_cycles_preserve_acyclic_witnesses():
    g = build_horn(('p0',), [(('p0',), 'p1'), (('p1',), 'p2'), (('p2',), 'p1')])
    out = derive_model_results_with_trace(g)
    assert {H.p1, H.p2} <= conclusions(out)
    cmp = compare_model_snapshots(g, copy_graph(g))
    assert not cmp['changed_proofs']


def test_g1_bounded_results_and_deterministic_hashes():
    g = fixture('g1_alternative_derivations')
    with pytest.raises(ValueError, match='bound exceeded'):
        derive_model_results_with_trace(g, max_results=1)
    before = derive_model_results_with_trace(g)
    reversed_input = Graph()
    for triple in reversed(sorted(g, key=lambda t: tuple(map(str,t)))):
        reversed_input.add(triple)
    assert set(before) == set(derive_model_results_with_trace(reversed_input))


def test_g1_conflicting_propositions_can_coexist_without_truth_promotion():
    g = build_horn(('p0',), [(('p0',), 'theory_supports'), (('p0',), 'theory_challenges')])
    out = derive_model_results_with_trace(g)
    assert {H.theory_supports, H.theory_challenges} <= conclusions(out)
    assert not list(out.subjects(RDF.type, E.GuardianEpistemicDisposition))
    assert not list(out.subjects(RDF.type, E.PaymentActivity))


@pytest.mark.parametrize('bits', range(32))
def test_g1_small_horn_consequences_match_independent_model_enumeration(bits):
    atoms = tuple('p' + str(i) for i in range(5))
    rules = [(('p0', 'p1'), 'p2'), (('p2',), 'p3'),
             (('p4',), 'p3'), (('p1', 'p3'), 'p4')]
    seeds = {atoms[i] for i in range(5) if bits & (1 << i)}
    data = build_horn(seeds, rules)
    expected = brute_force_consequences(seeds, rules, atoms)
    actual = seeds | {str(p).rsplit(':', 1)[-1] for p in conclusions(derive_model_results(data))}
    assert actual == expected


def test_g1_deep_proof_graph_does_not_hit_python_recursion_limit():
    n = 1050
    rules = [((f'p{i}',), f'p{i+1}') for i in range(n)]
    g = build_horn(('p0',), rules)
    comp = compare_model_snapshots(g, copy_graph(g), max_results=1100)
    assert len(comp['still_derivable']) == n
    assert not comp['changed_proofs']


def test_g1_competency_registry_covers_actual_tests():
    import json
    payload = json.loads((ROOT / 'docs/specifications/evaluation/g1-competencies.json').read_text('utf-8'))
    assert payload['gate'] == 'G1' and payload['schema_version'] == 1
    rows = payload['competencies']
    assert len(rows) == 18
    assert len({item['id'] for item in rows}) == len(rows)
    for item in rows:
        assert item['question'] and item['kind'] and item['test'] in globals()
    assert 'not-independent-held-out-validation' in payload['status']


def test_g1_compatibility_preserves_stable_original_result_ids():
    import hashlib
    g = fixture('g1_cross_domain')
    output = derive_model_results(g)
    name = '\x1f'.join(map(str, (C.joint, C.joint_model, C.stress_2026,
                                   C.combine_network_and_funding,
                                   C.conditional_liquidity_transmission)))
    original_result = URIRef('urn:effo:scoped-result:' + hashlib.sha256(name.encode('utf-8')).hexdigest())
    assert (original_result, E.resultContent, C.conditional_liquidity_transmission) in output
    assert set(output.predicates()) == {RDF.type, E.resultContent, E.resultSpecification,
                                        E.resultApplication}


def test_g1_guardian_approval_not_an_adopted_model_premise():
    from rdflib import Literal
    g = fixture('g1_cross_domain')
    g.add((C.guardian_warrant, RDF.type, E.GuardianInferenceWarrant))
    g.add((C.guardian_warrant, E.guardianWarrantConclusion, C.unsupported_causal_claim))
    g.add((C.guardian_warrant, E.guardianWarrantDisposition, Literal('supported')))
    assert C.unsupported_causal_claim not in conclusions(derive_model_results(g))


def test_g1_planner_accepts_local_closure_and_rejects_missing_import(tmp_path):
    """Small offline unit test, not a substitute for actual full-repository HermiT."""
    from scripts.plan_g1_competencies import prepare, manifest
    import shutil
    ontology = tmp_path / 'ontology'
    module = ontology / 'extensions/reasoning/scoped-conditional-inference.ttl'
    module.parent.mkdir(parents=True)
    shutil.copyfile(MODULE, module)
    base = ontology / 'context.ttl'
    base.write_text('''@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
<https://w3id.org/effo/ontology/context> a owl:Ontology .
e:InformationContent a owl:Class .
e:Occurrence a owl:Class .
e:AssertionAct a owl:Class .
e:Proposition a owl:Class .
e:ScientificResult a owl:Class ; rdfs:subClassOf e:InformationContent .
e:ModelApplication a owl:Class .
''', encoding='utf-8')
    closure = prepare(tmp_path)
    assert len(closure) == 2
    text = manifest(closure)
    assert text.count('\nlink\t') == 4
    assert 'g1-optional-proof-owl' in text
    base.unlink()
    with pytest.raises(ValueError, match='Unresolved ontology IRI'):
        prepare(tmp_path)


def test_g1_nonfinancial_vocabulary_uses_identical_inference_mechanism():
    """Unseen synthetic vocabulary is only a regression, not a held-out study."""
    g = build_horn(('p0', 'p1'), [(('p0', 'p1'), 'p2'), (('p2',), 'p3')])
    source = str(H)
    replacement = 'urn:unfamiliar-planetary-resource-systems:g1:'
    novel = Graph()
    for s, p, o in g:
        def adapt(node):
            if isinstance(node, URIRef) and str(node).startswith(source):
                return URIRef(replacement + str(node)[len(source):])
            return node
        novel.add((adapt(s), adapt(p), adapt(o)))
    actual = {str(x) for x in conclusions(derive_model_results(novel))}
    assert actual == {replacement + 'p2', replacement + 'p3'}
    assert not list(derive_model_results(novel).subjects(RDF.type, E.Occurrence))
