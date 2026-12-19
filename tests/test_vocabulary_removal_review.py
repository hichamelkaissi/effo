"""Regression tests for the three approved vocabulary removal plans."""

from collections import Counter
import json

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, URIRef, XSD
from rdflib.namespace import DCTERMS, SH

from scripts.ontology_consolidation_v1 import REGISTRY, ROOT, canonical_iri, migrate_vocabulary_removal_graph


E = Namespace('https://w3id.org/effo/')
CASE = Namespace('urn:effo:removal-review:')
GAME_FIXTURE = Namespace('https://w3id.org/effo/fixture/domains/game-theory/')


def test_reviewed_retirements_leave_one_live_declaration_per_replacement():
    review = json.loads((ROOT / REGISTRY).read_text())['vocabulary_removal_review']
    decisions = review['classes'] + review['predicates']
    assert Counter(row['kind'] for row in decisions) == {
        'Class': 61, 'ObjectProperty': 124, 'DatatypeProperty': 20,
    }
    old_iris = {URIRef(row['iri']) for row in decisions}
    assert len(old_iris) == len(decisions)
    declarations = Counter()
    vocabulary = Graph()
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        graph = Graph().parse(path)
        for triple in graph:
            assert old_iris.isdisjoint(triple), (path, triple)
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual):
            declarations.update((node, kind) for node in graph.subjects(RDF.type, kind)
                                if isinstance(node, URIRef) and str(node).startswith(str(E)))
        vocabulary += graph

    for row in decisions:
        replacement = canonical_iri(ROOT, row['replacement'])
        assert declarations[replacement, OWL[row['kind']]] == 1
        if 'named_reference' in row:
            reference = URIRef(row['named_reference'])
            assert declarations[reference, OWL.NamedIndividual] == 1
            assert (reference, RDF.type, replacement) in vocabulary
    assert len(review['deferred']) == 26
    for iri in review['deferred']:
        current = canonical_iri(ROOT, iri)
        assert sum(declarations[current, kind] for kind in (OWL.ObjectProperty, OWL.DatatypeProperty)) == 1


def test_legacy_graph_preserves_named_types_roles_and_literal_values():
    original = Graph()
    status = Literal('unresolved', datatype=XSD.string)
    original.add((CASE.finance, RDF.type, E.FinancialOptimisationProblemAccount))
    original.add((CASE.finance, E.optimisationModel, CASE.model))
    original.add((CASE.game, E.gameConditionalApplicationRule, CASE.rule))
    original.add((CASE.afiCase, RDF.type, E.PricingRegulatoryApplicabilityAssessment))
    original.add((CASE.edition, RDF.type, E.SNA2025Framework))
    original.add((CASE.steadyState, E.ramseyCandidateStatus, status))
    expected_input = set(original)

    migrated = migrate_vocabulary_removal_graph(original)
    assert set(original) == expected_input
    assert set(migrated.objects(CASE.finance, RDF.type)) == {
        E.OptimisationProblem, E.FinancialMathematicalModelAccount,
    }
    assert (CASE.finance, E.optimisationModel, CASE.model) in migrated
    assert (CASE.finance, DCTERMS.requires, E.FM8ProblemAssumptionsPrompt) in migrated
    assert (CASE.game, RDF.type, E.ConditionalRuleApplicationAssessment) in migrated
    assert (CASE.game, E.ruleApplicationAssessmentRule, CASE.rule) in migrated
    assert (CASE.game, E.applicationRule, CASE.rule) not in migrated
    assert (CASE.rule, RDF.type, E.GameConditionalRule) in migrated
    assert (CASE.game, DCTERMS.requires, E.GTAlignment23Shape) in migrated
    assert set(migrated.objects(CASE.afiCase, RDF.type)) == {
        E.RegulatoryApplicabilityAssessment, E.EvidenceAssessment,
    }
    assert (CASE.edition, RDF.type, E.NationalAccountingFramework) in migrated
    assert (CASE.edition, DCTERMS.subject, E.SNA2025Edition) in migrated
    assert (CASE.steadyState, E.macroEquilibriumCandidateStatus, status) in migrated
    assert (CASE.steadyState, RDF.type, E.RamseyBalancedGrowthCandidate) in migrated


def test_existing_game_profile_detects_missing_rule_on_selected_record_only():
    shapes = Graph().parse(ROOT / 'constraints/domains/game-theory/game-theory.ttl')
    data = Graph().parse(ROOT / 'tests/fixtures/domains/game_theory_positive.ttl')
    data.add((CASE.habitatStudy, RDF.type, E.ConditionalRuleApplicationAssessment))
    assert validate(data, shacl_graph=shapes, advanced=True)[0]

    data.remove((GAME_FIXTURE.application, E.ruleApplicationAssessmentRule, None))
    conforms, results, _ = validate(data, shacl_graph=shapes, advanced=True)
    assert not conforms
    assert set(results.objects(None, SH.focusNode)) == {GAME_FIXTURE.application}
    assert (None, SH.resultPath, E.ruleApplicationAssessmentRule) in results


def test_shared_network_mechanism_field_retains_each_models_allowed_value():
    fixtures = ROOT / 'tests/fixtures/financial-networks'
    data = Graph()
    for file in (
        'financial_network_cross_domain_phase1.ttl',
        'financial_network_foundations_phase2.ttl',
        'financial_network_clearing_phase4.ttl',
        'financial_network_strategic_repayment_phase5.ttl',
    ):
        data.parse(fixtures / file)
    profiles = ROOT / 'constraints/domains/financial-networks'
    shapes = Graph().parse(profiles / 'financial-network-clearing.ttl')
    shapes.parse(profiles / 'financial-network-strategic-repayment.ttl')

    clearing_review = URIRef('urn:effo:financial-network-clearing-phase4-fixture:review')
    strategic_review = URIRef('urn:effo:strategic-repayment:phase5:review')
    for predicate in (DCTERMS.requires, E.financialNetworkStrategicComputationReviewCandidate,
                      E.financialNetworkStrategicComputationReviewStatus):
        data.add((clearing_review, predicate, data.value(strategic_review, predicate, any=False)))
    assert validate(data, shacl_graph=shapes, advanced=True)[0]

    clearing = URIRef('urn:effo:financial-network-clearing-phase4-fixture:enFullModel')
    strategic = URIRef('urn:effo:strategic-repayment:phase5:model')
    mechanism = E.financialNetworkModelMechanism
    clearing_code = data.value(clearing, mechanism, any=False)
    strategic_code = data.value(strategic, mechanism, any=False)
    data.set((clearing, mechanism, strategic_code))
    data.set((strategic, mechanism, clearing_code))

    conforms, results, _ = validate(data, shacl_graph=shapes, advanced=True)
    assert not conforms
    assert {results.value(result, SH.focusNode)
            for result in results.subjects(SH.resultPath, mechanism)} == {clearing, strategic}
