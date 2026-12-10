"""Phase 5 opt-in evidence-use policy: never confuse review readiness with truth.

Local checks execute the actual SHACL-SPARQL text using RDFLib. Real pySHACL
is required for full conformance tests in CI; it is never skipped or mocked.
"""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, SH, XSD

ROOT = Path(__file__).resolve().parents[1]
P = Namespace('urn:effo:guardian-review-policy:phase5:')
X = Namespace('urn:effo:guardian-review-phase5-fixture:')
E = Namespace('https://w3id.org/effo/')
SHAPE_FILE = 'constraints/profiles/epistemology/guardian-evidence-review-phase5.ttl'
FIXTURE_FILE = 'tests/fixtures/epistemology/guardian_evidence_review_phase5.ttl'
POLICY_FILE = 'registry/governance/guardian-evidence-review-policy-phase5.json'


def load(relative):
    return Graph().parse(ROOT / relative, format='turtle')


def shape_queries():
    graph = load(SHAPE_FILE)
    shape = P.EvidenceReviewShape
    controls = []
    for node in graph.objects(shape, SH.sparql):
        controls.append((str(graph.value(node, SH.message)), str(graph.value(node, SH.select))))
    assert len(controls) == 7, 'A Phase 5 policy control silently disappeared'
    return controls


def hits(graph, subject):
    """Run the real SPARQL queries directly, independently of pySHACL."""
    return [message for message, query in shape_queries()
            if list(graph.query(query, initBindings={'this': subject}))]


def bad_data(name):
    g = load(FIXTURE_FILE)
    if name == 'missing-validity':
        g.remove((X.auditedEvidence, P.validUntil, None))
    elif name == 'expired':
        g.set((X.auditedEvidence, P.validUntil, Literal('2026-12-09', datatype=XSD.date)))
    elif name == 'withdrawn':
        g.add((X.auditedEvidence, P.withdrawnAt, Literal('2026-12-10', datatype=XSD.date)))
    elif name == 'conflicted':
        g.add((X.auditedEvidence, P.conflictsWith, X.stressEvidence))
    elif name == 'correlated':
        g.add((X.extraDependency, RDF.type, E.EvidenceDependenceRecord))
        g.add((X.extraDependency, E.evidenceDependenceMember, X.auditedEvidence))
        g.add((X.extraDependency, E.evidenceDependenceMember, X.stressEvidence))
    elif name == 'source-missing':
        g.remove((X.auditedEvidence, E.evidenceSource, None))
    elif name == 'warrant-withdrawn':
        g.set((X.inference, E.guardianWarrantDisposition,
               Literal('withdrawn', datatype=XSD.string)))
    elif name == 'missing-rationale':
        g.remove((X.readyReview, P.reviewRationale, None))
    elif name == 'invalid-outcome':
        g.set((X.readyReview, P.reviewOutcome,
               Literal('true', datatype=XSD.string)))
    elif name == 'multiple-outcomes':
        g.add((X.readyReview, P.reviewOutcome,
               Literal('hold', datatype=XSD.string)))
    elif name == 'literal-evidence':
        g.add((X.readyReview, P.reviewEvidence,
               Literal('evidence exists', datatype=XSD.string)))
    elif name == 'missing-warrant':
        g.remove((X.readyReview, P.reviewWarrant, None))
    elif name == 'invalid-review-date':
        g.set((X.readyReview, P.asOf,
               Literal('not-a-date', datatype=XSD.string)))
    elif name == 'invalid-validity-date':
        g.set((X.auditedEvidence, P.validUntil,
               Literal('2026-12-01', datatype=XSD.string)))
    elif name == 'multiple-validity-dates':
        g.add((X.auditedEvidence, P.validUntil,
               Literal('2028-01-01', datatype=XSD.date)))
    elif name == 'invalid-withdrawal-date':
        g.add((X.auditedEvidence, P.withdrawnAt,
               Literal('2026-12-01', datatype=XSD.string)))
    elif name == 'literal-source':
        g.set((X.auditedEvidence, E.evidenceSource,
               Literal('claim of independent audit', datatype=XSD.string)))
    else:
        raise AssertionError(f'Unknown adversarial scenario: {name}')
    return g


SPARQL_FAILURES = {
    'missing-validity': 'explicit typed validity date',
    'expired': 'expired at the review date',
    'withdrawn': 'withdrawn on or before',
    'conflicted': 'Explicitly conflicting',
    'correlated': 'Correlated evidence',
    'source-missing': 'attributable evidence',
    'warrant-withdrawn': 'withdrawn inferential warrant',
}
STRUCTURAL_FAILURES = (
    'missing-rationale', 'invalid-outcome', 'multiple-outcomes',
    'literal-evidence', 'missing-warrant', 'invalid-review-date',
    'invalid-validity-date', 'multiple-validity-dates',
    'invalid-withdrawal-date', 'literal-source',
)


def test_phase5_policy_is_opt_in_and_non_generative():
    shapes = load(SHAPE_FILE)
    assert set(shapes.objects(P.EvidenceReviewShape, SH.targetClass)) == {P.EvidenceReview}
    assert not list(shapes.triples((None, SH.rule, None)))
    assert not list(shapes.triples((None, SH.construct, None)))
    assert not list(shapes.triples((None, OWL.sameAs, None)))
    assert not list(shapes.triples((None, OWL.equivalentClass, None)))
    assert all('ready-for-human-review' in query for _, query in shape_queries())
    assert not list(shapes.triples((None, RDF.type, OWL.Class)))


def test_policy_registry_fingerprints_and_release_boundary():
    row = json.loads((ROOT / POLICY_FILE).read_text(encoding='utf-8'))
    assert row['shapes'] == SHAPE_FILE and row['fixture'] == FIXTURE_FILE
    assert row['status_values'] == ['hold', 'ready-for-human-review']
    assert len(row['flags']) == 7
    for key in ('assertions_accepted_as_true', 'automatic_truth_promotion',
                'shacl_rules_enabled', 'historical_ontology_changed', 'release_ready'):
        assert row[key] is False
    assert row['operational_scope_only'] is True
    assert row['sha256']['shapes'] == sha256((ROOT / SHAPE_FILE).read_bytes()).hexdigest()
    assert row['sha256']['fixture'] == sha256((ROOT / FIXTURE_FILE).read_bytes()).hexdigest()


def test_held_and_ready_records_both_satisfy_all_review_sparql_constraints():
    graph = load(FIXTURE_FILE)
    assert hits(graph, X.holdReview) == []
    assert hits(graph, X.readyReview) == []
    assert graph.value(X.holdReview, P.reviewOutcome) == Literal('hold', datatype=XSD.string)
    assert graph.value(X.readyReview, P.reviewOutcome) == Literal(
        'ready-for-human-review', datatype=XSD.string)
    assert graph.value(X.inference, E.guardianWarrantDisposition) == Literal(
        'unresolved', datatype=XSD.string)
    assert (X.systemResilienceClaim, RDF.type, P.VerifiedEconomicFact) not in graph
    assert (X.policyClaim, OWL.sameAs, X.systemResilienceClaim) not in graph


@pytest.mark.parametrize('case,phrase', list(SPARQL_FAILURES.items()))
def test_every_separate_epistemic_hazard_triggers_its_intended_sparql_control(case, phrase):
    before = load(FIXTURE_FILE)
    after = bad_data(case)
    assert set(before) != set(after), case
    warnings = hits(after, X.readyReview)
    assert len(warnings) == 1, (case, warnings)
    assert phrase.lower() in warnings[0].lower(), (case, warnings)
    assert hits(after, X.holdReview) == []


def test_future_withdrawal_does_not_prematurely_invalidate_asof_review():
    graph = load(FIXTURE_FILE)
    graph.add((X.auditedEvidence, P.withdrawnAt,
               Literal('2026-12-11', datatype=XSD.date)))
    assert hits(graph, X.readyReview) == []


def test_expiry_is_review_date_relative_not_wall_clock_relative():
    graph = load(FIXTURE_FILE)
    graph.set((X.readyReview, P.asOf, Literal('2027-06-02', datatype=XSD.date)))
    warnings = hits(graph, X.readyReview)
    assert any('expired at the review date' in x for x in warnings)
    graph.set((X.readyReview, P.asOf, Literal('2026-12-10', datatype=XSD.date)))
    assert hits(graph, X.readyReview) == []



def test_missing_validity_can_be_archived_in_hold_without_asserting_readiness():
    graph = load(FIXTURE_FILE)
    graph.remove((X.bankEvidence, P.validUntil, None))
    assert hits(graph, X.holdReview) == []
    assert hits(graph, X.readyReview) == []


def test_expiring_on_review_day_remains_in_scope_through_that_day():
    graph = load(FIXTURE_FILE)
    graph.set((X.auditedEvidence, P.validUntil,
               Literal('2026-12-10', datatype=XSD.date)))
    assert hits(graph, X.readyReview) == []


def real_shacl(graph):
    """Mandatory pySHACL in GitHub CI: no importorskip, mock or permissive fallback."""
    from pyshacl import validate
    conforms, _, report = validate(
        data_graph=graph,
        shacl_graph=load(SHAPE_FILE),
        inference='none',
        advanced=True,
        allow_infos=False,
        allow_warnings=False,
        abort_on_first=False,
    )
    return bool(conforms), str(report)


def test_real_pyshacl_accepts_held_and_review_ready_records():
    passed, report = real_shacl(load(FIXTURE_FILE))
    assert passed, report


@pytest.mark.parametrize('case', [*SPARQL_FAILURES, *STRUCTURAL_FAILURES])
def test_real_pyshacl_rejects_each_unsafe_or_malformed_review(case):
    passed, report = real_shacl(bad_data(case))
    assert not passed, (case, report)
