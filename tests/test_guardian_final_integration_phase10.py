"""Phase 10 Guardian integration: documentary lineage, never economic truth.

The real pySHACL engine must run in strict EFFO CI. We also execute the exact
SELECT constraints directly with RDFLib, independently of any SHACL fallback.
"""
from hashlib import sha256
from pathlib import Path
import json

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, SH, XSD

from scripts.check_guardian_integration_phase10 import check, checked_file, MANIFEST, ROOT
from scripts.ontology_consolidation_v1 import historical_bytes

Z = Namespace('urn:effo:guardian-integration:phase10:')
X = Namespace('urn:effo:guardian-review-phase5-fixture:')
E = Namespace('https://w3id.org/effo/')
PHASES = ('5', '6', '7', '8', '9', '10')
FILENAME = 'constraints/profiles/epistemology/guardian-final-integration-phase10.ttl'
FIXTURE = 'tests/fixtures/epistemology/guardian_final_integration_phase10.ttl'


def manifest():
    return json.loads((ROOT / MANIFEST).read_text(encoding='utf-8'))


def load(relative):
    return Graph().parse(ROOT / relative, format='turtle')


def fixture():
    graph = Graph()
    specs = manifest()['phases']
    for phase in PHASES:
        graph.parse(ROOT / specs[phase]['fixture'], format='turtle')
    return graph


def all_shapes():
    graph = Graph()
    specs = manifest()['phases']
    for phase in PHASES:
        graph.parse(ROOT / specs[phase]['shapes'], format='turtle')
    return graph


def controls():
    graph = load(FILENAME)
    rules = [(str(graph.value(node, SH.message)), str(graph.value(node, SH.select)))
             for node in graph.objects(Z.GuardianIntegrationReviewShape, SH.sparql)]
    assert len(rules) == 9, 'One of nine integrated Guardian controls silently disappeared'
    return rules


def hits(graph, subject):
    return [message for message, query in controls()
            if list(graph.query(query, initBindings={'this': subject}))]


RULE_CASES = {
    'different-evidence-review': 'recorded result of the linked reassessment',
    'different-reassessment': 'exact same reassessment',
    'different-consequence': 'exact same consequence',
    'different-identification': 'network review must cite',
    'different-network': 'network review must cite',
    'different-reviewer': 'accountable reviewer, method and source',
    'different-method': 'accountable reviewer, method and source',
    'different-source': 'accountable reviewer, method and source',
    'different-proposition': 'same proposition',
    'integration-predates-evidence': 'must not precede',
    'premature-documentation-status': 'complete five-stage status chain',
    'direct-causal-assertion': 'cannot assert direct causation',
    'same-as-realisation': 'cannot assert direct causation',
    'inverse-same-as': 'cannot assert direct causation',
    'claims-actual-outcome': 'cannot assert direct causation',
}
PROPERTY_CASES = (
    'invalid-truth-status', 'extra-status', 'missing-status', 'missing-source',
    'literal-network', 'missing-evidence-review', 'missing-reviewer',
    'duplicate-reviewer', 'invalid-date', 'blank-limitations',
)


def bad_data(case):
    graph = fixture()
    subject = X.integratedDocumentaryChain
    if case == 'different-evidence-review':
        graph.set((subject, Z.evidenceReview, X.holdReview))
    elif case == 'different-reassessment':
        graph.set((subject, Z.reassessment, X.incompleteReassessment))
    elif case == 'different-consequence':
        graph.set((subject, Z.consequenceReview, X.unassessedCase))
    elif case == 'different-identification':
        graph.set((subject, Z.identificationReview, X.unidentifiedReview))
    elif case == 'different-network':
        graph.set((subject, Z.networkReview, X.networkOnly))
    elif case == 'different-reviewer':
        graph.set((subject, Z.reviewer, X.lendingBank))
    elif case == 'different-method':
        graph.set((subject, Z.reviewMethod, X.dependencyMethod))
    elif case == 'different-source':
        graph.set((subject, Z.reviewSource, X.counterpartyStatement))
    elif case == 'different-proposition':
        graph.set((X.inference, E.guardianWarrantConclusion, X.ratingClaim))
    elif case == 'integration-predates-evidence':
        graph.set((subject, Z.asOf, Literal('2026-12-09', datatype=XSD.date)))
    elif case == 'premature-documentation-status':
        subject = X.integratedOpenChain
        graph.set((subject, Z.integrationStatus, Literal('documented-for-human-review', datatype=XSD.string)))
    elif case == 'direct-causal-assertion':
        graph.add((subject, E.causes, X.portfolioObservation))
    elif case == 'same-as-realisation':
        graph.add((subject, OWL.sameAs, X.portfolioObservation))
    elif case == 'inverse-same-as':
        graph.add((X.portfolioObservation, OWL.sameAs, subject))
    elif case == 'claims-actual-outcome':
        graph.add((subject, RDF.type, E.RealisedOutcomeRecord))
    elif case == 'invalid-truth-status':
        graph.set((subject, Z.integrationStatus, Literal('causation-proven', datatype=XSD.string)))
    elif case == 'extra-status':
        graph.add((subject, Z.integrationStatus, Literal('incomplete', datatype=XSD.string)))
    elif case == 'missing-status':
        graph.remove((subject, Z.integrationStatus, None))
    elif case == 'missing-source':
        graph.remove((subject, Z.reviewSource, None))
    elif case == 'literal-network':
        graph.set((subject, Z.networkReview, Literal('the banks are interconnected')))
    elif case == 'missing-evidence-review':
        graph.remove((subject, Z.evidenceReview, None))
    elif case == 'missing-reviewer':
        graph.remove((subject, Z.reviewer, None))
    elif case == 'duplicate-reviewer':
        graph.add((subject, Z.reviewer, X.lendingBank))
    elif case == 'invalid-date':
        graph.set((subject, Z.asOf, Literal('not a date', datatype=XSD.string)))
    elif case == 'blank-limitations':
        graph.set((subject, Z.limitations, Literal('', datatype=XSD.string)))
    else:
        raise AssertionError('Unknown Phase 10 mutation: ' + case)
    return graph, subject


def test_phase10_governance_and_pinned_historical_guardian_are_intact():
    result = check(ROOT)
    assert result['phase_control_counts'] == {
        '5': 7, '6': 10, '7': 11, '8': 11, '9': 11, '10': 9}
    assert result['total_select_controls'] == 59
    assert result['historical_guardian_preserved'] is True
    assert result['release_certified'] is False
    assert result['institutional_claims_accepted_as_true'] is False


def test_all_six_profiles_are_strictly_opt_in_and_non_generative():
    graphs = all_shapes()
    assert len(list(graphs.objects(None, SH.select))) == 59
    for predicate in (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass,
                      OWL.equivalentProperty, OWL.propertyChainAxiom):
        assert not list(graphs.triples((None, predicate, None)))
    assert not list(graphs.triples((None, RDF.type, OWL.Class)))
    assert all(str(subject).startswith('urn:effo:guardian-')
               for subject in graphs.objects(None, SH.targetClass))


def test_positive_documented_and_open_chains_pass_all_real_sparql_controls():
    graph = fixture()
    for node in (X.integratedDocumentaryChain, X.integratedOpenChain):
        assert hits(graph, node) == []
    assert graph.value(X.integratedOpenChain, Z.integrationStatus) == Literal('incomplete', datatype=XSD.string)
    assert graph.value(X.integratedDocumentaryChain, Z.integrationStatus) == Literal('documented-for-human-review', datatype=XSD.string)
    assert not any(graph.triples((None, OWL.sameAs, None)))
    assert not any(graph.triples((None, E.causes, None)))
    snapshot = set(graph)
    hits(graph, X.integratedDocumentaryChain)
    assert set(graph) == snapshot, 'SHACL SELECT validation may not materialise new facts'


@pytest.mark.parametrize('case,phrase', list(RULE_CASES.items()))
def test_adversarial_cross_phase_mutation_hits_its_specific_integrity_rule(case, phrase):
    baseline = fixture()
    mutated, node = bad_data(case)
    assert set(baseline) != set(mutated), case
    warnings = hits(mutated, node)
    assert any(phrase.casefold() in w.casefold() for w in warnings), (case, warnings)


def test_documentary_completion_does_not_certify_causation_or_contagion():
    graph = fixture()
    assert graph.value(X.integratedDocumentaryChain, Z.integrationStatus) == Literal('documented-for-human-review', datatype=XSD.string)
    assert (X.portfolioObservation, RDF.type, E.RealisedOutcomeRecord) in graph
    # The legitimate observation still does not become proof that rating
    # reliance CAUSED it; the network shock remains model-only.
    assert (X.conditionalNetworkShock, RDF.type, E.RealisedOutcomeRecord) not in graph
    assert (X.conditionalNetworkShock, RDF.type, E.FinancialLossEvent) not in graph
    assert not any(graph.triples((None, E.causes, None)))
    assert hits(graph, X.integratedDocumentaryChain) == []


def test_fingerprint_guard_rejects_changed_bytes(tmp_path):
    source = ROOT / FILENAME
    expected = sha256(source.read_bytes()).hexdigest()
    file = tmp_path / 'profile.ttl'
    file.write_bytes(source.read_bytes())
    assert checked_file(tmp_path, 'profile.ttl', expected) == source.read_bytes()
    file.write_bytes(file.read_bytes() + b'\n# changed bytes\n')
    with pytest.raises(ValueError, match='fingerprint mismatch'):
        checked_file(tmp_path, 'profile.ttl', expected)


def test_manifest_includes_all_frozen_phase_inputs():
    config = manifest()
    assert tuple(sorted(config['phases'], key=int)) == PHASES
    assert len(config['sha256']) == 12
    for record in config['phases'].values():
        for key in ('shapes', 'fixture'):
            path = record[key]
            assert config['sha256'][path] == sha256(historical_bytes(ROOT, path)).hexdigest()
    assert config['release_ready'] is False
    assert config['source_authority_grants_truth'] is False
    assert config['causal_effect_certified'] is False
    assert config['contagion_certified'] is False


def real_shacl(graph, *, combined=False):
    """Mandatory real pySHACL in GitHub CI; no importorskip or permissive fallback."""
    from pyshacl import validate
    shapes = all_shapes() if combined else load(FILENAME)
    conforms, _, report = validate(
        data_graph=graph, shacl_graph=shapes, inference='none', advanced=True,
        abort_on_first=False, allow_infos=False, allow_warnings=False)
    return bool(conforms), str(report)


def test_real_pyshacl_accepts_the_entire_six_profile_integration():
    conforms, report = real_shacl(fixture(), combined=True)
    assert conforms, report


@pytest.mark.parametrize('case', [*RULE_CASES, *PROPERTY_CASES])
def test_real_pyshacl_rejects_malformed_or_promoted_integration(case):
    graph, _ = bad_data(case)
    conforms, report = real_shacl(graph)
    assert not conforms, (case, report)


@pytest.mark.parametrize('case', [
    'different-evidence-review', 'different-identification',
    'premature-documentation-status', 'direct-causal-assertion',
])
def test_full_shacl_stack_rejects_cross_phase_attribution_failures(case):
    graph, _ = bad_data(case)
    conforms, report = real_shacl(graph, combined=True)
    assert not conforms, (case, report)
