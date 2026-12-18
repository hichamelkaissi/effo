"""Phase 9: network-path review without promotion to real contagion.

RDFLib executes every embedded SPARQL constraint; real pySHACL conformance is
mandatory in strict CI, never skipped, faked, or replaced by a permissive check.
All institutions, policies, dates and network links in the fixtures are synthetic.
"""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, SH, XSD

from scripts.ontology_consolidation_v1 import historical_bytes

ROOT = Path(__file__).resolve().parents[1]
T = Namespace('urn:effo:guardian-transmission:phase9:')
I = Namespace('urn:effo:guardian-identification:phase8:')
C = Namespace('urn:effo:guardian-consequences:phase7:')
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:guardian-review-phase5-fixture:')
SHAPES = 'constraints/profiles/epistemology/guardian-network-transmission-phase9.ttl'
FIXTURE = 'tests/fixtures/epistemology/guardian_network_transmission_phase9.ttl'
POLICY = 'registry/governance/guardian-network-transmission-phase9.json'
PREDECESSORS = (
    'tests/fixtures/epistemology/guardian_evidence_review_phase5.ttl',
    'tests/fixtures/epistemology/guardian_reassessment_accountability_phase6.ttl',
    'tests/fixtures/epistemology/guardian_decision_consequences_phase7.ttl',
    'tests/fixtures/epistemology/guardian_causal_identification_phase8.ttl',
)


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def fixture():
    graph = Graph()
    for relative in (*PREDECESSORS, FIXTURE):
        graph.parse(ROOT / relative, format='turtle')
    return graph


def controls():
    shapes = load(SHAPES)
    rules = [(str(shapes.value(node, SH.message)), str(shapes.value(node, SH.select)))
             for node in shapes.objects(T.NetworkTransmissionReviewShape, SH.sparql)]
    assert len(rules) == 11, 'A Phase 9 network-transmission control disappeared'
    return rules


def hits(data, subject):
    return [message for message, query in controls()
            if list(data.query(query, initBindings={'this': subject}))]


def changed_data(case):
    data = fixture()
    review = X.networkSimulation
    if case == 'predecessor-mismatch':
        data.set((review, T.consequenceReview, X.unassessedCase))
    elif case == 'review-before-identification':
        data.set((review, T.asOf, Literal('2026-12-09', datatype=XSD.date)))
    elif case == 'same-seed-and-target':
        data.set((review, T.affectedInstitution, X.lendingBank))
    elif case == 'link-no-evidence':
        data.remove((X.bankToIntermediary, T.linkEvidence, None))
    elif case == 'link-evidence-wrong-source':
        data.set((X.interbankContractExcerpt, E.evidenceSource, X.bankDisclosure))
    elif case == 'link-self-loop':
        data.set((X.bankToIntermediary, T.toInstitution, X.lendingBank))
    elif case == 'path-interrupted':
        data.add((X.unconnectedBank, RDF.type, E.EconomicAgent))
        data.set((X.intermediaryToFunding, T.fromInstitution, X.unconnectedBank))
    elif case == 'path-reversed':
        data.set((X.bankToIntermediary, T.fromInstitution, X.intermediaryBank))
        data.set((X.bankToIntermediary, T.toInstitution, X.lendingBank))
    elif case == 'description-with-mechanism':
        review = X.networkOnly
        data.add((review, T.mechanism, X.networkMechanism))
    elif case == 'description-with-scenario':
        review = X.networkOnly
        data.add((review, T.shockScenario, X.conditionalNetworkShock))
    elif case == 'hypothesis-no-mechanism':
        review = X.networkHypothesis
        data.remove((review, T.mechanism, None))
    elif case == 'hypothesis-mechanism-no-attribution':
        review = X.networkHypothesis
        data.remove((X.networkMechanism, E.mechanismAttribution, None))
    elif case == 'simulation-no-scenario':
        data.remove((review, T.shockScenario, None))
    elif case == 'hypothesis-with-scenario':
        review = X.networkHypothesis
        data.add((review, T.shockScenario, X.conditionalNetworkShock))
    elif case == 'scenario-wrong-seed':
        data.set((X.conditionalNetworkShock, T.scenarioSeed, X.intermediaryBank))
    elif case == 'scenario-missing-evidence':
        data.remove((X.conditionalNetworkShock, T.scenarioEvidence, None))
    elif case == 'scenario-invalid-status':
        data.set((X.conditionalNetworkShock, T.scenarioStatus, Literal('realised-loss', datatype=XSD.string)))
    elif case == 'disputed-link-not-treated':
        data.remove((review, T.disputedLinkTreatment, None))
    elif case == 'scenario-equated-to-observation':
        data.add((X.conditionalNetworkShock, OWL.sameAs, X.portfolioObservation))
    elif case == 'observation-equated-to-scenario':
        data.add((X.portfolioObservation, OWL.sameAs, X.conditionalNetworkShock))
    elif case == 'scenario-typed-realised':
        data.add((X.conditionalNetworkShock, RDF.type, E.RealisedOutcomeRecord))
    elif case == 'scenario-asserts-causation':
        data.add((X.conditionalNetworkShock, E.causes, X.portfolioObservation))
    elif case == 'missing-review-limitations':
        data.remove((review, T.limitations, None))
    elif case == 'false-transmission-status':
        data.set((review, T.assessmentStatus, Literal('contagion-proven', datatype=XSD.string)))
    elif case == 'literal-link':
        data.set((review, T.link, Literal('a banking network', datatype=XSD.string)))
    elif case == 'duplicate-link-channel':
        data.add((X.bankToIntermediary, T.linkChannel, Literal('funding', datatype=XSD.string)))
    elif case == 'missing-exposure-record':
        data.remove((X.bankToIntermediary, T.exposureRecord, None))
    elif case == 'untyped-shock-model':
        data.remove((X.networkShockModel, RDF.type, E.ModelSpecification))
    elif case == 'missing-review-source':
        data.remove((review, T.reviewSource, None))
    elif case == 'multiple-assessment-statuses':
        data.add((review, T.assessmentStatus, Literal('network-description-only', datatype=XSD.string)))
    elif case == 'literal-evidence-source':
        data.set((X.interbankContractExcerpt, E.evidenceSource,
                  Literal('a reputable credit rating', datatype=XSD.string)))
    elif case == 'no-review-method':
        data.remove((review, T.reviewMethod, None))
    elif case == 'missing-network-link':
        review = X.networkHypothesis
        data.remove((review, T.link, X.bankToIntermediary))
    else:
        raise AssertionError('Unknown Phase 9 mutation: ' + case)
    return data, review


RULE_CASES = {
    'predecessor-mismatch': 'identical predecessor',
    'review-before-identification': 'cannot predate',
    'same-seed-and-target': 'must be distinct',
    'link-no-evidence': 'every included exposure link',
    'link-evidence-wrong-source': 'every included exposure link',
    'link-self-loop': 'every included exposure link',
    'path-interrupted': 'proposed transmission path must connect',
    'path-reversed': 'proposed transmission path must connect',
    'description-with-mechanism': 'description-only review',
    'description-with-scenario': 'description-only review',
    'hypothesis-no-mechanism': 'requires an attributed model-local mechanism',
    'hypothesis-mechanism-no-attribution': 'requires an attributed model-local mechanism',
    'simulation-no-scenario': 'only simulation-conditional status',
    'hypothesis-with-scenario': 'only simulation-conditional status',
    'scenario-wrong-seed': 'conditional shock scenario must identify',
    'scenario-missing-evidence': 'conditional shock scenario must identify',
    'scenario-invalid-status': 'conditional shock scenario must identify',
    'disputed-link-not-treated': 'disputed link',
    'scenario-equated-to-observation': 'cannot be equated with an observed',
    'observation-equated-to-scenario': 'cannot be equated with an observed',
    'scenario-typed-realised': 'cannot be equated with an observed',
    'scenario-asserts-causation': 'cannot be equated with an observed',
    'missing-network-link': 'proposed transmission path must connect',
}
PROPERTY_CASES = (
    'missing-review-limitations', 'false-transmission-status', 'literal-link',
    'duplicate-link-channel', 'missing-exposure-record', 'untyped-shock-model',
    'missing-review-source', 'multiple-assessment-statuses',
    'literal-evidence-source', 'no-review-method',
)


def test_phase9_profile_is_opt_in_and_never_generates_facts():
    shape_graph = load(SHAPES)
    assert set(shape_graph.objects(T.NetworkTransmissionReviewShape, SH.targetClass)) == {
        T.NetworkTransmissionReview}
    assert len(controls()) == 11
    assert len(list(shape_graph.subjects(RDF.type, SH.NodeShape))) == 3
    for predicate in (SH.rule, SH.construct, OWL.sameAs,
                      OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom):
        assert not list(shape_graph.triples((None, predicate, None)))
    assert not list(shape_graph.triples((None, RDF.type, OWL.Class)))
    assert not any(str(s).startswith('https://w3id.org/effo/') for s in shape_graph.subjects())


def test_phase9_registry_lock_and_nonendorsement_contract():
    row = json.loads((ROOT / POLICY).read_text(encoding='utf-8'))
    assert row['shapes'] == SHAPES and row['fixture'] == FIXTURE
    assert row['predecessor_fixtures'] == list(PREDECESSORS)
    assert row['control_count'] == len(controls()) == 11
    assert row['assessment_statuses'] == [
        'network-description-only', 'hypothesised-path-under-review', 'simulation-conditional']
    assert row['opt_in'] is True
    assert row['max_reviewed_path_edges'] == 2
    for field in ('releases_certified', 'historical_ontology_modified',
                  'automatic_truth_promotion', 'contagion_certified',
                  'causal_effect_certified', 'shacl_triple_generation'):
        assert row[field] is False
    for path, digest in row['sha256'].items():
        assert sha256(historical_bytes(ROOT, path)).hexdigest() == digest, path


def test_all_three_statuses_are_structurally_reviewable_without_truth():
    graph = fixture()
    for subject in (X.networkOnly, X.networkHypothesis, X.networkSimulation):
        assert hits(graph, subject) == [], (subject, hits(graph, subject))
    assert graph.value(X.networkOnly, T.assessmentStatus) == Literal(
        'network-description-only', datatype=XSD.string)
    assert graph.value(X.networkHypothesis, T.assessmentStatus) == Literal(
        'hypothesised-path-under-review', datatype=XSD.string)
    assert graph.value(X.networkSimulation, T.assessmentStatus) == Literal(
        'simulation-conditional', datatype=XSD.string)
    assert not list(graph.triples((None, E.causes, None)))
    assert not list(graph.triples((None, OWL.sameAs, None)))
    assert (X.conditionalNetworkShock, RDF.type, E.RealisedOutcomeRecord) not in graph
    assert (X.conditionalNetworkShock, RDF.type, E.FinancialLossEvent) not in graph
    before = set(graph)
    hits(graph, X.networkSimulation)
    assert before == set(graph), 'A SELECT-only validation must not mutate the data'


@pytest.mark.parametrize('case,phrase', list(RULE_CASES.items()))
def test_mutation_triggers_its_intended_real_sparql_control(case, phrase):
    before = fixture()
    after, review = changed_data(case)
    assert set(after) != set(before), case
    messages = hits(after, review)
    assert any(phrase.lower() in msg.lower() for msg in messages), (case, messages)


def test_unknown_institution_not_claimed_to_be_affected():
    data = fixture()
    data.add((X.unconnectedBank, RDF.type, E.EconomicAgent))
    data.set((X.networkHypothesis, T.affectedInstitution, X.unconnectedBank))
    assert any('proposed transmission path' in m for m in hits(data, X.networkHypothesis))


def test_unreviewed_disputed_links_can_be_recorded_without_asserting_transmission():
    data = fixture()
    data.remove((X.networkOnly, T.disputedLinkTreatment, None))
    assert hits(data, X.networkOnly) == []
    assert data.value(X.intermediaryToFunding, T.linkStatus) == Literal(
        'disputed', datatype=XSD.string)


def real_shacl(data):
    from pyshacl import validate  # mandatory in strict CI, no skip or fallback
    conforms, _, report = validate(
        data_graph=data, shacl_graph=load(SHAPES), inference='none',
        advanced=True, allow_infos=False, allow_warnings=False, abort_on_first=False)
    return bool(conforms), str(report)


def test_real_pyshacl_positive_three_status_records():
    conforms, report = real_shacl(fixture())
    assert conforms, report


@pytest.mark.parametrize('case', [*RULE_CASES, *PROPERTY_CASES])
def test_real_pyshacl_rejects_each_adversarial_network_case(case):
    after, _ = changed_data(case)
    conforms, report = real_shacl(after)
    assert not conforms, (case, report)
