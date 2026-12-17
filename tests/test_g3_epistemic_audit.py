"""G3 audit tests: synthetic authored fixtures, not blinded expert adjudication."""
from pathlib import Path
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF
from scripts.g3_epistemic_audit import audit, E

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/evaluation/g3_epistemic_cases.ttl'
X = Namespace('urn:effo:g3:case:')


def scenario():
    return Graph().parse(FIXTURE, format='turtle')


def test_g3_positive_audit_preserves_competing_evaluations():
    g = scenario()
    original = set(g)
    r = audit(g)
    assert r['audit_status'] == 'passed', r['problems']
    assert len(r['dispositions']) == 3
    assert {x['recorded_status'] for x in r['dispositions']} == {'supported','challenged','unresolved'}
    assert r['independent_gold'] == 'not_assessed'
    assert r['epistemic_truth'] == 'not_assessed'
    assert set(g) == original
    assert any('recorded challenge' in x for x in r['warnings'])


def test_authentication_is_not_truth_or_adoption():
    g = scenario()
    assert (X.auth_one, E.guardianAuthStatus, Literal('verified')) in g
    assert not list(g.objects(X.statement_a, E.applicationPremise))
    assert not list(g.subjects(RDF.type, E.ScientificResult))
    assert audit(g)['audit_status'] == 'passed'


def test_reject_unattributed_assertion():
    g = scenario()
    g.remove((X.statement_b, E.hasProvenance, X.prov_two))
    assert audit(g)['audit_status'] == 'issues_found'


def test_reject_context_mismatch_without_global_promotion():
    g = scenario()
    g.remove((X.disposition_early, E.guardianDispositionContext, X.ctx_one))
    g.add((X.disposition_early, E.guardianDispositionContext, X.ctx_two))
    assert any('differ in proposition/context' in v for v in audit(g)['problems'])


def test_reject_unidentified_challenge():
    g = scenario()
    g.remove((X.challenge_a, E.guardianChallengeWarrant, X.warrant_a))
    assert any('challenge has no identified warrant' in v for v in audit(g)['problems'])


def test_revision_does_not_erase_historical_review():
    g = scenario()
    assert audit(g)['counts']['revisions'] == 1
    assert (X.disposition_early, E.guardianDispositionStatus, Literal('supported')) in g
    assert (X.disposition_late, E.guardianDispositionStatus, Literal('challenged')) in g


def test_reject_duplicate_disposition_status():
    g = scenario()
    g.add((X.disposition_late, E.guardianDispositionStatus, Literal('supported')))
    assert any('explicitly recognised review status' in v for v in audit(g)['problems'])


def test_reject_unexplained_evidence_dependence():
    g = scenario()
    g.remove((X.shared_dependence, E.dependenceBasis, X.source_one))
    assert any('dependence basis not recorded' in v for v in audit(g)['problems'])


def test_do_not_infer_independence_from_two_items():
    g = scenario()
    assert audit(g)['counts']['dependence_records'] == 1
    assert len(set(g.objects(X.shared_dependence, E.evidenceDependenceMember))) == 2
    assert audit(g)['scientific_validity'] == 'not_assessed'


# A3.2: attribution integrity, not an automatic truth or knowledge verdict.
import pytest


@pytest.mark.parametrize("subject,predicate,replacement", [
    (X.auth_one, E.guardianAuthSource, X.source_two),
    (X.scope_one, E.guardianScopeSource, X.source_two),
    (X.scope_one, E.guardianScopeProposition, X.claim_b),
    (X.prov_one, E.sourceVersion, X.source_two),
    (X.scope_one, E.guardianScopeProposition, None),
    (X.prov_one, E.sourceVersion, None),
])
def test_a32_authentication_cannot_escape_attributed_scope(subject, predicate, replacement):
    g = scenario()
    g.remove((subject, predicate, None))
    if replacement is not None:
        g.add((subject, predicate, replacement))
    before = set(g)
    result = audit(g)
    assert result["audit_status"] == "issues_found"
    assert any("authentication source/proposition" in x for x in result["problems"])
    assert result["epistemic_truth"] == "not_assessed"
    assert set(g) == before


def test_a32_authentication_rejects_ambiguous_provenance():
    g = scenario()
    g.add((X.statement_a, E.hasProvenance, X.prov_two))
    assert any("authentication source/proposition" in x for x in audit(g)["problems"])


def test_a32_evidence_provenance_warning_is_not_truth_rejection():
    g = scenario()
    before = set(g)
    result = audit(g)
    assert any("without identified source-version provenance" in x for x in result["warnings"])
    assert result["audit_status"] == "passed"
    assert set(g) == before
    g.add((X.evidence_a, E.evidenceSource, X.source_one))
    revised = audit(g)
    assert not any("without identified source-version provenance" in x for x in revised["warnings"])
    assert any("recorded challenge" in x for x in revised["warnings"])
    assert revised["epistemic_truth"] == "not_assessed"
    assert revised["dispositions"] == result["dispositions"]
