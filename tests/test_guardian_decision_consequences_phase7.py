"""Phase 7: adversarial decision/consequence records do not establish causation.

Real RDFLib SHACL-SPARQL controls are exercised locally. Every pySHACL case is
mandatory in CI: no skip, conditional fallback, or reused test verdicts.
"""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, SH, XSD

from scripts.ontology_consolidation_v1 import historical_bytes

ROOT = Path(__file__).resolve().parents[1]
C = Namespace('urn:effo:guardian-consequences:phase7:')
A = Namespace('urn:effo:guardian-accountability:phase6:')
P = Namespace('urn:effo:guardian-review-policy:phase5:')
X = Namespace('urn:effo:guardian-review-phase5-fixture:')
E = Namespace('https://w3id.org/effo/')
SHAPES = 'constraints/profiles/epistemology/guardian-decision-consequences-phase7.ttl'
FIXTURE = 'tests/fixtures/epistemology/guardian_decision_consequences_phase7.ttl'
POLICY = 'registry/governance/guardian-decision-consequences-phase7.json'
PREREQUISITES = (
    'tests/fixtures/epistemology/guardian_evidence_review_phase5.ttl',
    'tests/fixtures/epistemology/guardian_reassessment_accountability_phase6.ttl',
)


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def fixture():
    result = Graph()
    for path in (*PREREQUISITES, FIXTURE):
        result.parse(ROOT / path, format='turtle')
    return result


def queries():
    shape_graph = load(SHAPES)
    controls = [(str(shape_graph.value(node, SH.message)),
                 str(shape_graph.value(node, SH.select)))
                for node in shape_graph.objects(C.DecisionConsequenceReviewShape, SH.sparql)]
    assert len(controls) == 11, 'One of eleven Phase 7 epistemic controls disappeared'
    return controls


def hits(graph, subject):
    return [message for message, query in queries()
            if list(graph.query(query, initBindings={'this': subject}))]


def bad_data(case):
    graph = fixture()
    target = X.causalCase
    if case == 'missing-rating-provenance':
        graph.remove((X.ratingAssertion, E.hasProvenance, None))
    elif case == 'rating-claims-wrong-proposition':
        graph.set((X.ratingAssertion, E.assertsContent, X.policyClaim))
    elif case == 'reliance-unattributed':
        graph.remove((X.ratingReliance, E.guardianReliedAssertion, None))
    elif case == 'decision-made-by-other-agent':
        graph.set((X.loanInvestmentSituation, E.decisionMaker, X.reviewOfficer))
    elif case == 'missing-decision-source':
        graph.remove((X.observedPurchase, E.choiceSource, None))
    elif case == 'missing-outcome-source':
        graph.remove((X.portfolioObservation, E.outcomeSource, None))
    elif case == 'missing-outcome-subject':
        graph.remove((X.portfolioObservation, E.outcomeSubject, None))
    elif case == 'decision-after-outcome':
        graph.set((target, C.decisionRecordedOn, Literal('2026-12-08', datatype=XSD.date)))
    elif case == 'outcome-after-review':
        graph.set((target, C.outcomeRecordedOn, Literal('2026-12-11', datatype=XSD.date)))
    elif case == 'review-before-reassessment':
        graph.set((target, C.asOf, Literal('2026-12-09', datatype=XSD.date)))
    elif case == 'reassessment-about-different-proposition':
        graph.set((target, C.reviewedProposition, X.ratingClaim))
    elif case == 'association-without-evidence':
        target = X.associationCase
        graph.remove((X.associationRecord, E.mechanismEvidence, None))
    elif case == 'association-without-attribution':
        target = X.associationCase
        graph.remove((X.associationRecord, E.mechanismAttribution, None))
    elif case == 'causal-without-documented-reassessment':
        graph.set((X.completedReassessment, A.accountabilityStatus,
                   Literal('incomplete', datatype=XSD.string)))
    elif case == 'causal-without-hypothesis':
        graph.remove((target, C.causalHypothesis, None))
    elif case == 'causal-without-source':
        graph.remove((X.proposedCausalMechanism, E.mechanismAttribution, None))
    elif case == 'causal-without-evidence':
        graph.remove((X.proposedCausalMechanism, E.mechanismEvidence, None))
    elif case == 'competing-without-source':
        graph.remove((X.competingCausalMechanism, E.mechanismAttribution, None))
    elif case == 'competing-without-evidence':
        graph.remove((X.competingCausalMechanism, E.mechanismEvidence, None))
    elif case == 'competing-identical-to-main':
        graph.set((target, C.competingHypothesis, X.proposedCausalMechanism))
    elif case == 'not-assessed-with-causal-hypothesis':
        target = X.unassessedCase
        graph.add((target, C.causalHypothesis, X.proposedCausalMechanism))
    elif case == 'not-assessed-with-association':
        target = X.unassessedCase
        graph.add((target, C.associationRecord, X.associationRecord))
    elif case == 'association-with-causal-hypothesis':
        target = X.associationCase
        graph.add((target, C.causalHypothesis, X.proposedCausalMechanism))
    elif case == 'association-with-competing-hypothesis':
        target = X.associationCase
        graph.add((target, C.competingHypothesis, X.competingCausalMechanism))
    elif case == 'missing-reliance-link':
        graph.remove((target, C.relianceRecord, None))
    elif case == 'literal-decision':
        graph.set((target, C.observedChoice, Literal('investment happened', datatype=XSD.string)))
    elif case == 'missing-outcome-link':
        graph.remove((target, C.observedOutcome, None))
    elif case == 'missing-reviewer-record':
        graph.remove((target, C.accountabilityRecord, None))
    elif case == 'false-truth-status':
        graph.set((target, C.assessmentStatus, Literal('causation-proven', datatype=XSD.string)))
    elif case == 'multiple-status':
        graph.add((target, C.assessmentStatus, Literal('not-assessed', datatype=XSD.string)))
    elif case == 'missing-rationale':
        graph.remove((target, C.reviewRationale, None))
    elif case == 'invalid-asof-date':
        graph.set((target, C.asOf, Literal('not-a-date', datatype=XSD.string)))
    elif case == 'literal-review-source':
        graph.set((target, C.reviewSource, Literal('reputable institution', datatype=XSD.string)))
    elif case == 'untyped-reviewed-proposition':
        graph.set((target, C.reviewedProposition, Literal('the portfolio is safe')))
    else:
        raise AssertionError(f'Unknown Phase 7 mutation: {case}')
    return graph, target


RULE_CASES = {
    'missing-rating-provenance': 'typed agent, proposition and attributed assertion',
    'rating-claims-wrong-proposition': 'typed agent, proposition and attributed assertion',
    'reliance-unattributed': 'typed agent, proposition and attributed assertion',
    'decision-made-by-other-agent': 'same economic agent',
    'missing-decision-source': 'same economic agent',
    'missing-outcome-source': 'independently identifiable observation provenance',
    'missing-outcome-subject': 'independently identifiable observation provenance',
    'decision-after-outcome': 'chronologically ordered',
    'outcome-after-review': 'chronologically ordered',
    'review-before-reassessment': 'must not predate',
    'reassessment-about-different-proposition': 'same proposition',
    'association-without-evidence': 'reported association requires',
    'association-without-attribution': 'reported association requires',
    'causal-without-documented-reassessment': 'completed documented reassessment',
    'causal-without-hypothesis': 'completed documented reassessment',
    'causal-without-source': 'completed documented reassessment',
    'causal-without-evidence': 'completed documented reassessment',
    'competing-without-source': 'competing causal hypothesis',
    'competing-without-evidence': 'competing causal hypothesis',
    'competing-identical-to-main': 'competing causal hypothesis',
    'not-assessed-with-causal-hypothesis': 'not-assessed status',
    'not-assessed-with-association': 'not-assessed status',
    'association-with-causal-hypothesis': 'reported-association status',
    'association-with-competing-hypothesis': 'reported-association status',
}
PROPERTY_CASES = (
    'missing-reliance-link', 'literal-decision', 'missing-outcome-link',
    'missing-reviewer-record', 'false-truth-status', 'multiple-status',
    'missing-rationale', 'invalid-asof-date', 'literal-review-source',
    'untyped-reviewed-proposition',
)


def test_phase7_is_opt_in_and_never_generates_world_facts():
    graph = load(SHAPES)
    assert set(graph.objects(C.DecisionConsequenceReviewShape, SH.targetClass)) == {
        C.DecisionConsequenceReview}
    assert len(queries()) == 11
    assert not list(graph.triples((None, RDF.type, OWL.Class)))
    for predicate in (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass,
                      OWL.equivalentProperty, OWL.propertyChainAxiom):
        assert not list(graph.triples((None, predicate, None)))
    assert not any(str(s).startswith('https://w3id.org/effo/')
                   for s in graph.subjects())


def test_phase7_registry_fingerprints_and_release_boundary():
    contract = json.loads((ROOT / POLICY).read_text(encoding='utf-8'))
    assert contract['shapes'] == SHAPES and contract['fixture'] == FIXTURE
    assert contract['predecessor_fixture_paths'] == list(PREREQUISITES)
    assert contract['assessment_status_values'] == [
        'not-assessed', 'reported-association', 'causal-hypothesis-under-review']
    assert contract['sparql_control_count'] == 11
    assert contract['opt_in'] is True
    for key in ('historical_ontology_changed', 'shacl_triple_generation',
                'automatic_truth_promotion', 'causation_certified',
                'source_authentication_is_truth', 'release_ready'):
        assert contract[key] is False
    for field, path in (('shapes', SHAPES), ('fixture', FIXTURE)):
        assert contract['sha256'][field] == sha256((ROOT / path).read_bytes()).hexdigest()
    for path, digest in contract['predecessor_sha256'].items():
        assert sha256(historical_bytes(ROOT, path)).hexdigest() == digest


def test_all_three_positive_records_pass_actual_sparql_controls():
    graph = fixture()
    for subject in (X.causalCase, X.associationCase, X.unassessedCase):
        assert hits(graph, subject) == [], (subject, hits(graph, subject))
    assert graph.value(X.causalCase, C.assessmentStatus) == Literal(
        'causal-hypothesis-under-review', datatype=XSD.string)
    assert graph.value(X.associationCase, C.assessmentStatus) == Literal(
        'reported-association', datatype=XSD.string)
    assert graph.value(X.unassessedCase, C.assessmentStatus) == Literal(
        'not-assessed', datatype=XSD.string)


@pytest.mark.parametrize('case,expected', list(RULE_CASES.items()))
def test_each_unsafe_attribution_fails_its_own_sparql_control(case, expected):
    before = fixture()
    after, subject = bad_data(case)
    assert set(before) != set(after), case
    warnings = hits(after, subject)
    assert any(expected.lower() in message.lower() for message in warnings), (case, warnings)


def test_open_reassessment_can_coexist_with_unassessed_or_association_status():
    graph = fixture()
    assert graph.value(X.incompleteReassessment, A.accountabilityStatus) == Literal(
        'incomplete', datatype=XSD.string)
    assert hits(graph, X.associationCase) == []
    assert hits(graph, X.unassessedCase) == []
    # The same incomplete reassessment may not be silently relabelled as a
    # completed causal review.
    graph.set((X.unassessedCase, C.assessmentStatus,
               Literal('causal-hypothesis-under-review', datatype=XSD.string)))
    assert any('completed documented reassessment' in m for m in hits(graph, X.unassessedCase))


def test_ratings_reliance_and_later_observations_are_not_a_causal_entailment():
    graph = fixture()
    assert (X.ratingReliance, E.guardianReliedProposition, X.ratingClaim) in graph
    assert (X.portfolioObservation, RDF.type, E.RealisedOutcomeRecord) in graph
    assert (X.proposedCausalMechanism, RDF.type, E.CausalMechanismHypothesis) in graph
    assert (X.competingCausalMechanism, RDF.type, E.CausalMechanismHypothesis) in graph
    assert not list(graph.triples((None, E.causes, None)))
    assert not list(graph.triples((None, OWL.sameAs, None)))
    assert (X.systemResilienceClaim, RDF.type, C.EstablishedEconomicFact) not in graph
    # The data graph does not gain triples by running a SELECT-only policy.
    before = set(graph)
    assert hits(graph, X.causalCase) == []
    assert set(graph) == before


def real_shacl(graph):
    """Mandatory real pySHACL; absence is an error, not a skipped test."""
    from pyshacl import validate
    conforms, _, report = validate(
        data_graph=graph,
        shacl_graph=load(SHAPES),
        inference='none', advanced=True,
        allow_infos=False, allow_warnings=False, abort_on_first=False,
    )
    return bool(conforms), str(report)


def test_real_pyshacl_accepts_positive_review_records():
    passed, report = real_shacl(fixture())
    assert passed, report


@pytest.mark.parametrize('case', [*RULE_CASES, *PROPERTY_CASES])
def test_real_pyshacl_rejects_each_unsafe_or_malformed_record(case):
    after, _ = bad_data(case)
    passed, report = real_shacl(after)
    assert not passed, (case, report)
