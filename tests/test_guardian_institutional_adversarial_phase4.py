"""Phase 4: authentic financial disclosures do not establish economic truth.

All examples are synthetic. This tests SHACL *constraints* and bounded OWL-RL
non-entailments, not the real-world correctness of a government or a rating.
No historical ontology, source lock, or acceptance requirement is altered.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, XSD

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:guardian-adversarial-phase4:')
C = Namespace('urn:effo:guardian-contested-phase4:')
INSTITUTIONS = 'tests/fixtures/epistemology/guardian_institutional_reliance_phase4.ttl'
CONTESTED = 'tests/fixtures/epistemology/guardian_contested_rating_phase4.ttl'
SHAPES = 'constraints/extensions/epistemology/epistemic-guardian.ttl'
ONTOLOGY = (
    'ontology/foundations/entity.ttl',
    'ontology/foundations/relation.ttl',
    'ontology/foundations/epistemology.ttl',
    'ontology/foundations/context.ttl',
    'ontology/core/agents.ttl',
    'ontology/extensions/epistemology/epistemic-evaluation.ttl',
    'ontology/extensions/epistemology/epistemic-guardian.ttl',
)


def read(relative):
    return Graph().parse(ROOT / relative, format='turtle')


def institutions():
    return read(INSTITUTIONS)


def contested():
    return read(CONTESTED)


def ontology():
    graph = Graph()
    for path in ONTOLOGY:
        graph += read(path)
    return graph


def real_shacl(data):
    # This dependency is mandatory under requirements-ci.txt. A missing engine
    # is a test FAILURE, not a skip or an alternative validator silently used.
    from pyshacl import validate
    conforms, _, report = validate(
        data_graph=data,
        shacl_graph=read(SHAPES),
        ont_graph=ontology(),
        inference='rdfs',
        advanced=True,
        allow_infos=False,
        allow_warnings=False,
        abort_on_first=False,
    )
    return bool(conforms), str(report)


def test_three_authenticated_institutions_and_unresolved_systemic_claim():
    g = institutions()
    claims = {X.loanPolicyClaim, X.loanBookClaim, X.ratingClaim}
    auths = {X.policyAuthentication, X.bankAuthentication, X.ratingAuthentication}
    assert set(g.subjects(RDF.type, E.GuardianRecordAuthentication)) == auths
    assert all(g.value(a, E.guardianAuthStatus) == Literal('verified', datatype=XSD.string)
               for a in auths)
    assert {g.value(a, E.assertsContent) for a in (
        X.policyAssertion, X.bankAssertion, X.ratingAssertion
    )} == claims
    assert g.value(X.resilienceInference, E.guardianWarrantConclusion) == X.systemResilienceClaim
    assert g.value(X.resilienceInference, E.guardianWarrantDisposition) == Literal(
        'unresolved', datatype=XSD.string)
    assert g.value(X.currentDisposition, E.guardianDispositionStatus) == Literal(
        'unresolved', datatype=XSD.string)
    assert (X.bankReliance, E.guardianReliedAssertion, X.ratingAssertion) in g
    assert (X.bankReliance, E.guardianReliedProposition, X.ratingClaim) in g
    assert set(g.objects(X.sharedAssumptions, E.evidenceDependenceMember)) == {
        X.bankBookEvidence, X.ratingsModelEvidence}
    assert X.ratingPublication != X.bankOriginationPublication


@pytest.mark.parametrize('fixture', [INSTITUTIONS, CONTESTED], ids=['policy-bank-rating', 'two-contested-sources'])
def test_genuine_disclosures_conform_to_real_guardian_shacl(fixture):
    conforms, report = real_shacl(read(fixture))
    assert conforms, report


def test_attributed_disagreement_is_not_automatically_resolved():
    g = contested()
    assert (C.optimisticAssertion, E.assertsContent, C.optimisticClaim) in g
    assert (C.pessimisticAssertion, E.assertsContent, C.pessimisticClaim) in g
    assert C.optimisticClaim != C.pessimisticClaim
    assert (C.optimisticAuthentication, E.guardianAuthStatus,
            Literal('verified', datatype=XSD.string)) in g
    assert (C.pessimisticAuthentication, E.guardianAuthStatus,
            Literal('verified', datatype=XSD.string)) in g
    assert not list(g.triples((C.optimisticClaim, OWL.sameAs, C.pessimisticClaim)))
    # Two competing English labels do not create formal logical negation.
    assert not list(g.triples((None, OWL.differentFrom, None)))


def test_owl_rl_non_promotion_with_positive_entailment_control():
    """Exercise an actual inference engine, not only absence in input triples.

    OWL-RL is a bounded smoke test; the existing HermiT job checks OWL 2 DL.
    """
    from owlrl import DeductiveClosure, OWLRL_Semantics
    g = ontology()
    g += institutions()
    DeductiveClosure(OWLRL_Semantics).expand(g)
    # Positive control: the engine used the Guardian's class axiom.
    assert (X.policyAuthentication, RDF.type, E.InformationContent) in g
    assert (X.ratingAuthentication, RDF.type, E.GuardianRecordAuthentication) in g
    # Verified authority is proposition-scoped; it cannot jump to systemic safety.
    assert (X.policyAuthority, E.guardianScopeProposition, X.systemResilienceClaim) not in g
    assert (X.ratingAuthority, E.guardianScopeProposition, X.systemResilienceClaim) not in g
    assert (X.ratingAssertion, E.assertsContent, X.systemResilienceClaim) not in g
    assert (X.bankAssertion, E.assertsContent, X.systemResilienceClaim) not in g
    assert (X.ratingClaim, OWL.sameAs, X.systemResilienceClaim) not in g
    assert (X.loanPolicyClaim, OWL.sameAs, X.systemResilienceClaim) not in g
    # This is a *record* of a historical judgement, not an inferred current one.
    assert (X.currentDisposition, E.guardianDispositionStatus,
            Literal('supported', datatype=XSD.string)) not in g


def distort(graph, case):
    """Mutate an otherwise conforming data graph; no ontology changes."""
    if case == 'policy-source-swapped':
        graph.set((X.policyAuthentication, E.guardianAuthSource, X.ratingPublication))
    elif case == 'bank-scope-reassigned':
        graph.set((X.bankAuthentication, E.guardianAuthScope, X.ratingAuthority))
    elif case == 'rating-scope-proposition-broadened':
        graph.set((X.ratingAuthority, E.guardianScopeProposition, X.systemResilienceClaim))
    elif case == 'false-truth-authentication-status':
        graph.set((X.ratingAuthentication, E.guardianAuthStatus,
                   Literal('true', datatype=XSD.string)))
    elif case == 'duplicate-rating-authentication-sources':
        graph.add((X.ratingAuthentication, E.guardianAuthSource, X.policyPublication))
    elif case == 'no-record-provenance':
        graph.remove((X.ratingAssertion, E.hasProvenance, None))
    elif case == 'no-authentication-method':
        graph.remove((X.policyAuthentication, E.guardianAuthMethod, None))
    elif case == 'reliance-on-literal-agent':
        graph.set((X.bankReliance, E.guardianReliantAgent,
                   Literal('a bank', datatype=XSD.string)))
    elif case == 'supported-warrant-without-evidence':
        graph.set((X.resilienceInference, E.guardianWarrantDisposition,
                   Literal('supported', datatype=XSD.string)))
        graph.remove((X.resilienceInference, E.guardianWarrantEvidence, None))
    elif case == 'supported-warrant-with-evidence-placeholder':
        graph.set((X.resilienceInference, E.guardianWarrantDisposition,
                   Literal('supported', datatype=XSD.string)))
        graph.remove((X.resilienceInference, E.guardianWarrantEvidence, None))
        graph.add((X.resilienceInference, E.guardianWarrantEvidence,
                   Literal('evidence exists', datatype=XSD.string)))
    elif case == 'supported-warrant-with-unsourced-evidence':
        graph.set((X.resilienceInference, E.guardianWarrantDisposition,
                   Literal('supported', datatype=XSD.string)))
        graph.remove((X.bankBookEvidence, E.evidenceSource, None))
        graph.remove((X.ratingsModelEvidence, E.evidenceSource, None))
    elif case == 'current-support-without-supporting-warrant':
        # Preserve the revision's changed-status requirement so this failure
        # isolates the independently enforced current-warrant requirement.
        graph.set((X.earlierDisposition, E.guardianDispositionStatus,
                   Literal('challenged', datatype=XSD.string)))
        graph.set((X.currentDisposition, E.guardianDispositionStatus,
                   Literal('supported', datatype=XSD.string)))
    elif case == 'revision-unchanged-belief-status':
        # Supply a valid supported warrant; the only remaining defect should
        # be that earlier and later dispositions are not actually different.
        graph.set((X.resilienceInference, E.guardianWarrantDisposition,
                   Literal('supported', datatype=XSD.string)))
        graph.set((X.currentDisposition, E.guardianDispositionStatus,
                   Literal('supported', datatype=XSD.string)))
    elif case == 'revision-switches-proposition':
        graph.set((X.currentDisposition, E.guardianDispositionProposition, X.ratingClaim))
    elif case == 'revision-no-new-evidence':
        graph.remove((X.beliefRevision, E.guardianRevisionEvidence, None))
    elif case == 'unsupported-reliance-no-agent':
        graph.remove((X.bankReliance, E.guardianReliantAgent, None))
    elif case == 'authentication-missing-assertion':
        graph.remove((X.policyAuthentication, E.guardianAuthAssertion, None))
    else:
        raise AssertionError('Unknown adversarial case: ' + case)
    return graph


INVALID_CASES = (
    'policy-source-swapped',
    'bank-scope-reassigned',
    'rating-scope-proposition-broadened',
    'false-truth-authentication-status',
    'duplicate-rating-authentication-sources',
    'no-record-provenance',
    'no-authentication-method',
    'reliance-on-literal-agent',
    'supported-warrant-without-evidence',
    'supported-warrant-with-evidence-placeholder',
    'supported-warrant-with-unsourced-evidence',
    'current-support-without-supporting-warrant',
    'revision-unchanged-belief-status',
    'revision-switches-proposition',
    'revision-no-new-evidence',
    'unsupported-reliance-no-agent',
    'authentication-missing-assertion',
)


@pytest.mark.parametrize('case', INVALID_CASES)
def test_every_adversarial_mutation_changes_the_actual_fixture(case):
    original = institutions()
    mutated = distort(institutions(), case)
    assert set(original) != set(mutated), case



@pytest.mark.parametrize('case', INVALID_CASES)
def test_guardian_shacl_rejects_adversarial_data(case):
    conforms, report = real_shacl(distort(institutions(), case))
    assert not conforms, f'SHACL failed to reject {case}: {report}'


def test_authenticity_does_not_imply_independent_evidence_or_safety():
    """Non-vacuous dependency markers expose a *remaining* epistemic gap.

    SHACL validates evidence identifiers and provenance; it does not prove
    statistical independence, model accuracy or the safety of a loan book.
    """
    g = institutions()
    assert (X.sharedAssumptions, E.evidenceDependenceMember, X.bankBookEvidence) in g
    assert (X.sharedAssumptions, E.evidenceDependenceMember, X.ratingsModelEvidence) in g
    assert (X.methodChallenge, E.guardianChallengeWarrant, X.resilienceInference) in g
    assert g.value(X.currentDisposition, E.guardianDispositionStatus) == Literal(
        'unresolved', datatype=XSD.string)
    assert not list(g.triples((None, OWL.sameAs, None)))
    assert not list(g.triples((None, OWL.equivalentClass, None)))
