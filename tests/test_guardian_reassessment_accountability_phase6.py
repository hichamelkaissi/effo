"""Phase 6: opt-in Guardian reassessment accountability, not truth certification.

Direct tests execute the actual SHACL-SPARQL controls with RDFLib. Real
pySHACL is mandatory for acceptance in CI; no skip, fallback or mock.
"""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, SH, XSD

from scripts.ontology_consolidation_v1 import historical_bytes

ROOT = Path(__file__).resolve().parents[1]
A = Namespace('urn:effo:guardian-accountability:phase6:')
P = Namespace('urn:effo:guardian-review-policy:phase5:')
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:guardian-review-phase5-fixture:')
SHAPES = 'constraints/profiles/epistemology/guardian-reassessment-accountability-phase6.ttl'
FIXTURE = 'tests/fixtures/epistemology/guardian_reassessment_accountability_phase6.ttl'
POLICY = 'registry/governance/guardian-reassessment-accountability-phase6.json'
P5_SHAPES = 'constraints/profiles/epistemology/guardian-evidence-review-phase5.ttl'
P5_FIXTURE = 'tests/fixtures/epistemology/guardian_evidence_review_phase5.ttl'


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def fixture():
    graph = load(P5_FIXTURE)
    graph += load(FIXTURE)
    return graph


def shapes():
    graph = load(P5_SHAPES)
    graph += load(SHAPES)
    return graph


def query_controls(shape):
    graph = load(SHAPES)
    return [(str(graph.value(node, SH.message)), str(graph.value(node, SH.select)))
            for node in graph.objects(shape, SH.sparql)]


def hits(graph, node, shape=A.ReassessmentShape):
    return [message for message, query in query_controls(shape)
            if list(graph.query(query, initBindings={'this': node}))]


def bad_data(case):
    g = fixture()
    target = X.completedReassessment
    if case == 'same-review-node':
        g.set((target, A.resultingReview, X.holdReview))
    elif case == 'review-date-regression':
        g.set((X.readyReview, P.asOf, Literal('2026-12-09', datatype=XSD.date)))
    elif case == 'missing-revision':
        g.remove((target, A.revisionRecord, None))
    elif case == 'changed-revision-proposition':
        g.set((X.revisedDisposition, E.guardianDispositionProposition, X.ratingClaim))
    elif case == 'mismatched-revision-link':
        g.set((X.beliefRevision, E.guardianRevisionEarlier, X.revisedDisposition))
    elif case == 'changed-review-warrant':
        g.set((X.readyReview, P.reviewWarrant, X.anotherWarrant))
        g.add((X.anotherWarrant, RDF.type, E.GuardianInferenceWarrant))
    elif case == 'resulting-review-held':
        g.set((X.readyReview, P.reviewOutcome, Literal('hold', datatype=XSD.string)))
    elif case == 'open-objection':
        g.set((X.sourceObjection, A.objectionStatus, Literal('open', datatype=XSD.string)))
    elif case == 'unrelated-objection':
        g.set((X.sourceObjection, A.objectionProposition, X.ratingClaim))
    elif case == 'missing-dependency-investigation':
        g.remove((target, A.dependencyInvestigation, X.sharedInputsInvestigation))
    elif case == 'unresolved-dependency-investigation':
        g.set((X.sharedInputsInvestigation, A.investigationStatus,
               Literal('unresolved', datatype=XSD.string)))
    elif case == 'investigation-without-proof':
        g.remove((X.sharedInputsInvestigation, A.investigationEvidence, None))
    elif case == 'unattributed-investigation-proof':
        g.remove((X.reassessmentProof, E.evidenceSource, None))
    elif case == 'addressed-without-response-rationale':
        g.remove((X.sourceObjection, A.responseRationale, None))
    elif case == 'addressed-without-response-source':
        g.remove((X.sourceObjection, A.responseSource, None))
    elif case == 'addressed-without-response-evidence':
        g.remove((X.sourceObjection, A.responseEvidence, None))
    elif case == 'no-reviewer':
        g.remove((target, A.reviewer, None))
    elif case == 'untyped-reviewer':
        g.remove((X.reviewOfficer, RDF.type, E.EconomicAgent))
    elif case == 'no-appointment-source':
        g.remove((target, A.reviewerAppointmentSource, None))
    elif case == 'no-method':
        g.remove((target, A.reviewMethod, None))
    elif case == 'no-reassessment-rationale':
        g.remove((target, A.reassessmentRationale, None))
    elif case == 'bad-review-date':
        g.set((target, A.reviewedAt, Literal('today', datatype=XSD.string)))
    elif case == 'truth-like-status':
        g.set((target, A.accountabilityStatus,
               Literal('economically-true', datatype=XSD.string)))
    elif case == 'multiple-status':
        g.add((target, A.accountabilityStatus, Literal('incomplete', datatype=XSD.string)))
    elif case == 'untyped-objection-source':
        g.set((X.sourceObjection, A.objectionSource, Literal('public assertion')))
    elif case == 'missing-investigation-method':
        g.remove((X.sharedInputsInvestigation, A.investigationMethod, None))
    else:
        raise AssertionError(f'Unknown mutation: {case}')
    return g


SPARQL_CASES = {
    'same-review-node': 'distinct earlier and resulting review',
    'review-date-regression': 'before the explicitly recorded earlier',
    'missing-revision': 'explicit Guardian revision',
    'changed-revision-proposition': 'explicit Guardian revision',
    'mismatched-revision-link': 'explicit Guardian revision',
    'changed-review-warrant': 'same explicitly identified inference warrant',
    'resulting-review-held': 'only point to a Phase 5 result',
    'open-objection': 'Unresolved objections',
    'unrelated-objection': 'specific proposition',
    'missing-dependency-investigation': 'Every declared dependence',
    'unresolved-dependency-investigation': 'Every declared dependence',
    'investigation-without-proof': 'Every declared dependence',
    'unattributed-investigation-proof': 'Every declared dependence',
    'addressed-without-response-rationale': 'an attributable response rationale',
    'addressed-without-response-source': 'an attributable response rationale',
    'addressed-without-response-evidence': 'an attributable response rationale',
}
STRUCTURAL_CASES = (
    'no-reviewer', 'untyped-reviewer', 'no-appointment-source', 'no-method',
    'no-reassessment-rationale', 'bad-review-date', 'truth-like-status',
    'multiple-status', 'untyped-objection-source', 'missing-investigation-method',
)


def test_phase6_opt_in_and_non_generating():
    graph = load(SHAPES)
    assert set(graph.objects(A.ReassessmentShape, SH.targetClass)) == {A.ReassessmentRecord}
    assert set(graph.objects(A.ObjectionShape, SH.targetClass)) == {A.ObjectionRecord}
    assert set(graph.objects(A.DependencyInvestigationShape, SH.targetClass)) == {A.DependencyInvestigation}
    for pred in (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty):
        assert not list(graph.triples((None, pred, None)))
    assert len(query_controls(A.ReassessmentShape)) == 8
    assert len(query_controls(A.ObjectionShape)) == 1
    assert len(query_controls(A.DependencyInvestigationShape)) == 1
    assert not list(graph.triples((None, RDF.type, OWL.Class)))


def test_phase6_registry_fingerprints_and_boundary():
    row = json.loads((ROOT / POLICY).read_text(encoding='utf-8'))
    assert row['shapes'] == SHAPES
    assert row['fixture'] == FIXTURE
    assert row['phase5_shapes'] == P5_SHAPES
    assert row['phase5_fixture'] == P5_FIXTURE
    assert row['status_values'] == ['incomplete', 'documented-for-human-review']
    assert row['objection_status_values'] == ['open', 'addressed', 'withdrawn']
    assert row['investigation_status_values'] == ['unresolved', 'examined']
    for key in ('automatic_truth_promotion', 'source_authentication_is_truth',
                'review_is_truth_certification', 'historical_ontology_changed',
                'shacl_triple_generation', 'release_ready'):
        assert row[key] is False
    assert row['opt_in'] is True
    assert row['sha256']['shapes'] == sha256((ROOT / SHAPES).read_bytes()).hexdigest()
    assert row['sha256']['fixture'] == sha256(historical_bytes(ROOT, FIXTURE)).hexdigest()


def test_positive_and_incomplete_reviews_pass_every_real_sparql_control():
    g = fixture()
    for node in (X.completedReassessment, X.incompleteReassessment):
        assert hits(g, node) == [], (node, hits(g, node))
    for node in (X.sourceObjection, X.openObjection):
        assert hits(g, node, A.ObjectionShape) == []
    for node in (X.sharedInputsInvestigation, X.unresolvedInvestigation):
        assert hits(g, node, A.DependencyInvestigationShape) == []
    assert g.value(X.completedReassessment, A.accountabilityStatus) == Literal(
        'documented-for-human-review', datatype=XSD.string)
    assert g.value(X.incompleteReassessment, A.accountabilityStatus) == Literal(
        'incomplete', datatype=XSD.string)
    assert g.value(X.inference, E.guardianWarrantDisposition) == Literal(
        'unresolved', datatype=XSD.string)
    assert not list(g.triples((None, OWL.sameAs, None)))


@pytest.mark.parametrize('case,expected', list(SPARQL_CASES.items()))
def test_each_adversarial_mutation_activates_intended_policy_control(case, expected):
    before = fixture()
    after = bad_data(case)
    assert set(before) != set(after), case
    if case.startswith('addressed-without-'):
        messages = hits(after, X.sourceObjection, A.ObjectionShape)
    else:
        messages = hits(after, X.completedReassessment)
    assert any(expected.lower() in message.lower() for message in messages), (case, messages)


def test_incomplete_record_may_preserve_open_objections_without_false_resolution():
    g = fixture()
    assert not list(g.objects(X.incompleteReassessment, A.revisionRecord))
    assert g.value(X.openObjection, A.objectionStatus) == Literal('open', datatype=XSD.string)
    assert g.value(X.unresolvedInvestigation, A.investigationStatus) == Literal(
        'unresolved', datatype=XSD.string)
    assert hits(g, X.incompleteReassessment) == []
    assert hits(g, X.openObjection, A.ObjectionShape) == []
    assert hits(g, X.unresolvedInvestigation, A.DependencyInvestigationShape) == []


def test_undisclosed_source_dependencies_are_not_misrepresented_as_independence():
    g = fixture()
    g.remove((X.sharedRatingInputs, RDF.type, E.EvidenceDependenceRecord))
    # SHACL cannot detect a missing dependence assertion from raw source prose.
    # The status is an attributed workflow record, never independent proof.
    assert not hits(g, X.completedReassessment)
    assert g.value(X.completedReassessment, A.accountabilityStatus) == Literal(
        'documented-for-human-review', datatype=XSD.string)


def real_shacl(g):
    """Full pySHACL execution is mandatory in strict GitHub CI."""
    from pyshacl import validate
    passed, _, report = validate(
        data_graph=g, shacl_graph=shapes(), inference='none', advanced=True,
        allow_infos=False, allow_warnings=False, abort_on_first=False)
    return bool(passed), str(report)


def test_real_pyshacl_accepts_documented_and_incomplete_reassessments():
    passed, report = real_shacl(fixture())
    assert passed, report


@pytest.mark.parametrize('case', [*SPARQL_CASES, *STRUCTURAL_CASES])
def test_real_pyshacl_rejects_unsafe_or_malformed_reassessment(case):
    passed, report = real_shacl(bad_data(case))
    assert not passed, (case, report)
