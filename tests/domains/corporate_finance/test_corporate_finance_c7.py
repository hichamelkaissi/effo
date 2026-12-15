"""C7 acceptance: reusable semantics, contextual transfer and non-entailment.

This bounded suite tests existing C2-C6 fixtures and semantic contracts.
It does not certify economic propositions, legal facts or unseen-paper ability.
No new ontology terms or graph-population rules are introduced.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, RDFS, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
C = Namespace('urn:effo:cf6:corporate:')
U = Namespace('urn:effo:cf6:unseen:')
APP = Namespace('urn:effo:contextual-applicability-review:')
CONTRACT = ROOT / 'docs/specifications/domains/corporate-finance-c7-acceptance.json'
C6_TEST = ROOT / 'tests/domains/corporate_finance/test_corporate_finance_c6.py'


def existing_c6():
    spec = importlib.util.spec_from_file_location('effo_c6_acceptance_dependency', C6_TEST)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def graph(path: str | Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def copy_graph(source: Graph) -> Graph:
    result = Graph()
    result += source
    return result


def test_acceptance_contract_is_machine_readable_and_targets_existing_files():
    contract = json.loads(CONTRACT.read_text(encoding='utf-8'))
    assert contract['stage'] == 'C7'
    assert contract['scope'] == 'bounded-acceptance-not-release-certification'
    assert contract['ontology_mutations'] == []
    assert contract['new_vocabulary'] == []
    assert set(contract['competencies']) == {
        'independent-domain-use', 'context-sensitive-composition',
        'defeasible-support', 'non-entailment', 'open-ended-extension',
    }
    for path in contract['inputs']:
        assert not Path(path).is_absolute()
        assert '..' not in Path(path).parts
        assert (ROOT / path).is_file(), path


def test_corporate_components_preserve_independence_and_no_paper_specific_hard_coding():
    c6 = existing_c6()
    for path in c6.SCHEMAS:
        ontology = graph(path)
        # Reusable descriptions must not be forced to be one economic theory.
        assert not list(ontology.triples((None, OWL.equivalentClass, None)))
        assert not list(ontology.triples((None, OWL.hasKey, None)))
        assert not list(ontology.subjects(RDF.type, OWL.FunctionalProperty))
        assert not list(ontology.subjects(RDF.type, OWL.InverseFunctionalProperty))
        assert not list(ontology.triples((None, OWL.oneOf, None)))
        assert not list(ontology.triples((None, OWL.propertyChainAxiom, None)))
    # Governing a decision is not automatically an import of game theory.
    governance = graph('ontology/domains/corporate-finance/corporate-finance-governance.ttl')
    assert set(governance.objects(
        E['ontology/domains/corporate-finance-governance'], OWL.imports
    )) == {E['ontology/core/decisions']}


def test_cross_domain_join_is_context_and_relationship_sensitive():
    c6 = existing_c6()
    original = graph(c6.COMPANY)
    assert c6._company_join(original)
    altered = copy_graph(original)
    altered.set((C.arrangement, E.governanceContext, C.otherSetting))
    assert not c6._company_join(altered)
    # The original claim is still represented; breaking one application
    # does not declare the proposition false or erase its provenance.
    assert list(altered.objects(C.arrangement, E.governanceContent))
    assert list(altered.objects(C.arrangement, E.governanceSource))


def test_unknown_domain_can_reuse_core_vocabulary_without_firm_assumptions():
    c6 = existing_c6()
    g = graph(c6.UNSEEN)
    assert list(g.query(c6.UNSEEN_JOIN))
    assert (U.UnfamiliarControlModel, RDFS.subClassOf, E.ModelSpecification) in g
    for inferred_only_if_asserted in (E.Firm, E.DebtInstrument, E.EquityInstrument):
        assert not list(g.subjects(RDF.type, inferred_only_if_asserted))
    # Add entirely new, externally defined knowledge-graph terminology.
    # It must not break existing EFFO queries or require new TBox classes.
    unfamiliar = Namespace('urn:external:future-study:')
    extended = copy_graph(g)
    extended.add((unfamiliar.NewTechnique, RDFS.subClassOf, E.ModelSpecification))
    extended.add((unfamiliar.prototype, RDF.type, unfamiliar.NewTechnique))
    extended.add((unfamiliar.prototype, unfamiliar.proposedFor, U.coastalBarrier))
    assert set(map(tuple, extended.query(c6.UNSEEN_JOIN))) == set(map(tuple, g.query(c6.UNSEEN_JOIN)))


def test_independent_support_does_not_rehabilitate_challenged_transfer():
    c6 = existing_c6()
    g = graph(c6.COMPANY)
    assert (C.obsoleteTransferWarrant, E.guardianWarrantDisposition,
            Literal('challenged', datatype=XSD.string)) in g
    assert (C.targetWarrant, E.guardianWarrantDisposition,
            Literal('supported', datatype=XSD.string)) in g
    # These two assessments coexist: neither overwrites the other.
    assert not c6._violations(g, c6.PROFILES[-1][0], APP.ContextApplicationReview)
    changed = copy_graph(g)
    changed.remove((C.targetWarrant, E.guardianWarrantEvidence, None))
    assert c6._violations(changed, c6.PROFILES[-1][0], APP.ContextApplicationReview)
    assert (C.obsoleteTransferWarrant, E.guardianWarrantDisposition,
            Literal('challenged', datatype=XSD.string)) in changed


def test_relevant_contextual_bridge_may_support_transfer_without_identity():
    c6 = existing_c6()
    g = graph(c6.UNSEEN)
    assert U.sourceInquiry != U.targetInquiry
    assert not c6._violations(g, c6.PROFILES[-1][0], APP.ContextApplicationReview)
    weakened = copy_graph(g)
    weakened.remove((U.bridgeWarrant, E.guardianWarrantEvidence, None))
    assert c6._violations(weakened, c6.PROFILES[-1][0], APP.ContextApplicationReview)
    # The original theorem-like result is retained even when transfer is held.
    assert (U.originalResult, RDF.type, E.Proposition) in weakened


def test_unreviewed_future_information_is_permitted_by_opt_in_review():
    c6 = existing_c6()
    g = graph(c6.COMPANY)
    new = Namespace('urn:future:unreviewed:')
    g.add((new.arrangement, RDF.type, E.GovernanceArrangementSpecification))
    g.add((new.arrangement, E.governanceContent, new.unverifiedClaim))
    g.add((new.unverifiedClaim, RDF.type, E.Proposition))
    assert c6._all_profiles_valid(g)
    # A described situation is not an actual economic occurrence.
    assert (new.arrangement, RDF.type, E.RealisedOutcomeRecord) not in g


def test_c7_is_an_acceptance_gate_not_an_automatic_truth_or_release_claim():
    contract = json.loads(CONTRACT.read_text(encoding='utf-8'))
    excluded = set(contract['not_established'])
    assert {'empirical_truth', 'general_unseen_paper_performance',
            'production_release', 'complete_owl_entailment'} <= excluded
    assert contract['validation_engines']['owl_reasoner'] == 'existing-modular-and-foundation-ci'
    assert contract['validation_engines']['shacl'] == 'existing-pyshacl-c6-regressions'
