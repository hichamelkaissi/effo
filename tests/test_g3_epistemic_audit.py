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


# A3.4: revision identity, scoped inquiry and historical record integrity.
def _a34_revision(g, record, earlier, later):
    g.add((record, RDF.type, E.GuardianBeliefRevision))
    g.add((record, E.guardianRevisionEarlier, earlier))
    g.add((record, E.guardianRevisionLater, later))
    g.add((record, E.guardianRevisionExplanation, Literal("Reconsidered evidence.")))


def _a34_disposition(g, record, status, context=X.ctx_one):
    g.add((record, RDF.type, E.GuardianEpistemicDisposition))
    g.add((record, E.guardianDispositionProposition, X.claim_a))
    g.add((record, E.guardianDispositionContext, context))
    g.add((record, E.guardianDispositionStatus, Literal(status)))


@pytest.mark.parametrize("fault,expected", [
    ("different_context", "revision changes inquiry context"),
    ("unchanged_status", "revision does not change recorded disposition status"),
    ("two_record_cycle", "cyclic historical disposition revision"),
    ("three_record_cycle", "cyclic historical disposition revision"),
])
def test_a34_revision_audit_rejects_invalid_history(fault, expected):
    g = scenario()
    if fault == "different_context":
        g.set((X.disposition_late, E.guardianDispositionContext, X.ctx_two))
    elif fault == "unchanged_status":
        g.set((X.disposition_late, E.guardianDispositionStatus, Literal("supported")))
    elif fault == "two_record_cycle":
        _a34_revision(g, X.reverse_revision, X.disposition_late, X.disposition_early)
    else:
        _a34_disposition(g, X.third, "withdrawn")
        _a34_revision(g, X.second_revision, X.disposition_late, X.third)
        _a34_revision(g, X.third_revision, X.third, X.disposition_early)
    before = set(g)
    report = audit(g)
    assert report["audit_status"] == "issues_found"
    assert any(expected in problem for problem in report["problems"])
    assert report["epistemic_truth"] == "not_assessed"
    assert set(g) == before


def test_a34_reinstatement_with_new_record_is_valid():
    g = scenario()
    _a34_disposition(g, X.reconsidered, "supported")
    _a34_revision(g, X.reinstatement, X.disposition_late, X.reconsidered)
    original = set(g)
    report = audit(g)
    assert report["audit_status"] == "passed", report["problems"]
    assert report["counts"]["revisions"] == 2
    assert (X.disposition_early, E.guardianDispositionStatus, Literal("supported")) in g
    assert (X.disposition_late, E.guardianDispositionStatus, Literal("challenged")) in g
    assert report["epistemic_truth"] == "not_assessed"
    assert set(g) == original


def test_a34_competing_revision_branches_are_not_forced_into_one_verdict():
    g = scenario()
    _a34_disposition(g, X.alternative_revision, "unresolved")
    _a34_revision(g, X.branch_revision, X.disposition_early, X.alternative_revision)
    report = audit(g)
    assert report["audit_status"] == "passed", report["problems"]
    assert report["counts"]["revisions"] == 2
    assert {row["recorded_status"] for row in report["dispositions"]} == {
        "supported", "challenged", "unresolved"
    }
    assert report["scientific_validity"] == "not_assessed"


def test_a34_evidential_revision_is_not_automatic_logical_retraction():
    from scripts.g2_external_generalisation import case_graph, actual_conclusions
    case = {
        "id": "a34_unclassified", "source_ids": [],
        "adopted_premises": ["assumption", "auxiliary"],
        "rules": [{"id": "rule", "premises": ["assumption", "auxiliary"], "conclusion": "result"}],
        "expected_new_conclusions": ["result"], "expected_not_entailed": ["world_fact"],
        "critical_premise": "auxiliary"
    }
    from scripts.g2_external_generalisation import case_namespace
    history = scenario()
    model, app = case_graph(case)
    d = case_namespace(case["id"])
    baseline = model + history
    before = set(baseline)
    assert actual_conclusions(case, baseline)[0] == {"result"}
    _a34_disposition(history, X.reconsidered, "withdrawn")
    _a34_revision(history, X.withdrawal, X.disposition_late, X.reconsidered)
    revised = model + history
    assert audit(history)["audit_status"] == "passed"
    assert actual_conclusions(case, revised)[0] == {"result"}
    revised.remove((app, E.applicationPremise, d.auxiliary))
    assert actual_conclusions(case, revised)[0] == set()
    revised.add((app, E.applicationPremise, d.auxiliary))
    assert actual_conclusions(case, revised)[0] == {"result"}
    assert set(baseline) == before
