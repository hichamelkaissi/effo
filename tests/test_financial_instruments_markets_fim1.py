"""FIM1 acceptance: reusing existing OWL vocabulary for markets and instruments.

Finite RDFS domain/range/subclass inference is logical, but not complete OWL 2 DL;
SPARQL joins are documented relationships, NOT entailments, scientific truth,
legal ownership, execution, payment, settlement, efficient markets, or profit.
All fixture data are synthetic and do not describe a real securities market.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fim1:finance:')
U = Namespace('urn:effo:fim1:unseen:')
X = Namespace('urn:effo:fim1:local:')
SPEC = Path('docs/specifications/domains/financial-instruments-markets-fim1-competencies.json')
FIXTURES = (
    Path('tests/fixtures/domains/financial-instruments-markets/fim1_instruments_and_markets.ttl'),
    Path('tests/fixtures/domains/financial-instruments-markets/fim1_unseen_markets.ttl'),
)


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def clone(g: Graph) -> Graph:
    result = Graph()
    result += g
    return result


def rows(g: Graph, query: str) -> set[tuple]:
    return set(map(tuple, g.query(query)))


@pytest.fixture(scope='module')
def finance() -> Graph:
    return load(FIXTURES[0])


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return load(FIXTURES[1])


@pytest.fixture(scope='module')
def schema() -> Graph:
    paths = json.loads((ROOT / SPEC).read_text(encoding='utf-8'))['ontology_modules_reused']
    combined = Graph()
    for path in paths:
        combined += load(Path(path))
    return combined


def rdfs_types(tbox: Graph, data: Graph) -> set[tuple]:
    """Bounded RDFS domain/range/subclass forward chaining; no OWL inference."""
    found = set(data.subject_objects(RDF.type))
    for subject, predicate, obj in data:
        found.update((subject, cls) for cls in tbox.objects(predicate, RDFS.domain))
        if isinstance(obj, (URIRef, BNode)):
            found.update((obj, cls) for cls in tbox.objects(predicate, RDFS.range))
    parents: dict = {}
    for sub, sup in tbox.subject_objects(RDFS.subClassOf):
        parents.setdefault(sub, set()).add(sup)
    pending = list(found)
    while pending:
        individual, category = pending.pop()
        for parent in parents.get(category, ()):
            item = (individual, parent)
            if item not in found:
                found.add(item)
                pending.append(item)
    return found


# The local x: terms are supplied by the synthetic KG, not canonical EFFO rules.
ISSUANCE_AND_RESALE = '''PREFIX e: <https://w3id.org/effo/>
PREFIX x: <urn:effo:fim1:local:>
SELECT DISTINCT ?instrument ?initial ?resale WHERE {
  ?initial a e:MarketTransaction ; x:tradedInstrument ?instrument ;
    x:marketPhase x:PrimaryIssuance ; e:transactionMarket ?initialMarket .
  ?resale a e:MarketTransaction ; x:tradedInstrument ?instrument ;
    x:marketPhase x:SecondaryExchange ; e:transactionMarket ?resaleMarket .
  FILTER(?initialMarket != ?resaleMarket)
}'''

POSITION_TRADE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX x: <urn:effo:fim1:local:>
SELECT DISTINCT ?trade ?position ?agent WHERE {
  ?trade a e:MarketTransaction ; x:tradedInstrument ?instrument ;
    e:activityParticipant ?agent ; e:activityContext ?context .
  ?position e:positionInstrument ?instrument ;
    e:positionBearer ?agent ; e:positionContext ?context .
}'''

ASSERTION_EVIDENCE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?record ?claim ?source WHERE {
  ?record a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance ?trail .
  ?trail e:sourceVersion ?source .
  ?assessment a e:EvidenceAssessment ; e:assessmentTarget ?claim ; e:hasEvidence ?evidence .
  ?evidence e:evidenceSource ?source .
}'''

QUOTE_TRADE_PROVENANCE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX x: <urn:effo:fim1:local:>
SELECT DISTINCT ?quote ?trade ?claim ?source WHERE {
  ?quote a e:InformationContent ; x:quoteInstrument ?instrument ;
    x:quoteContext ?context ; x:quoteMarket ?market ;
    x:quoteSource ?source ; x:quoteProposition ?claim .
  ?trade a e:MarketTransaction ; x:tradedInstrument ?instrument ;
    e:transactionMarket ?market ; e:activityContext ?context .
  ?record a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance ?trail .
  ?trail e:sourceVersion ?source .
}'''


def test_fim1_contract_is_additive_and_competency_led():
    contract = json.loads((ROOT / SPEC).read_text(encoding='utf-8'))
    assert contract['stage'] == 'FIM1'
    assert contract['workstream'] == 'financial-instruments-markets'
    assert contract['baseline_commit'].startswith('ea83d724')
    assert contract['canonical_ontology_changes'] is False
    assert contract['new_vocabulary'] == {'classes': [], 'properties': []}
    for principle in ('reuse-before-minting', 'open-world', 'theory-neutral',
                      'source-qualified', 'optional-domain-extensions'):
        assert principle in contract['policy']
    assert set(contract['instance_graphs']) == {str(p) for p in FIXTURES}
    assert contract['local_extension_namespace'] == str(X)
    assert len(contract['competencies']) == 14
    assert len({q['id'] for q in contract['competencies']}) == 14
    assert all(q['question'] and q['boundary'] for q in contract['competencies'])
    assert len(contract['candidate_gaps_for_future_review']) >= 4
    assert {'market_efficiency', 'trade_execution_from_order', 'complete_owl_reasoning',
            'empirical_truth'} <= set(contract['not_established'])
    for path in (*contract['ontology_modules_reused'], *contract['instance_graphs']):
        p = Path(path)
        assert not p.is_absolute() and '..' not in p.parts
        assert (ROOT / p).is_file(), path


@pytest.mark.parametrize('path', FIXTURES, ids=['financial-example', 'unseen-domain'])
def test_fixtures_are_kg_instances_not_an_owl_schema(path):
    g = load(path)
    assert len(g) >= 30
    for kind in (OWL.Ontology, OWL.Class, OWL.ObjectProperty,
                 OWL.DatatypeProperty, OWL.FunctionalProperty):
        assert not list(g.subjects(RDF.type, kind))
    for restriction in (OWL.sameAs, OWL.equivalentClass, OWL.disjointWith,
                        OWL.hasKey, OWL.propertyChainAxiom):
        assert not list(g.triples((None, restriction, None)))


def test_every_canonical_effo_term_in_fixtures_exists_in_reused_ontology(schema):
    # A useful regression against typo-based accidental new EFFO vocabulary.
    known = {node for triple in schema for node in triple
             if isinstance(node, URIRef) and str(node).startswith(str(E))}
    for path in FIXTURES:
        g = load(path)
        terms = {node for triple in g for node in triple
                 if isinstance(node, URIRef) and str(node).startswith(str(E))}
        assert not terms - known, (path, terms - known)


def test_core_declares_actual_market_and_position_entailment_semantics(schema):
    assert (E.MarketTransaction, RDFS.subClassOf, E.EconomicTransaction) in schema
    assert (E.EconomicTransaction, RDFS.subClassOf, E.EconomicActivity) in schema
    assert (E.FinancialAssetPosition, RDFS.subClassOf, E.FinancialPosition) in schema
    assert (E.BondInstrument, RDFS.subClassOf, E.DebtInstrument) in schema
    assert (E.DebtInstrument, RDFS.subClassOf, E.FinancialInstrument) in schema
    assert (E.transactionMarket, RDFS.domain, E.MarketTransaction) in schema
    assert (E.transactionMarket, RDFS.range, E.Market) in schema
    assert (E.positionInstrument, RDFS.domain, E.FinancialPosition) in schema
    assert (E.positionInstrument, RDFS.range, E.FinancialInstrument) in schema


def test_synthetic_primary_and_secondary_trades_reuse_one_bond(finance):
    assert rows(finance, ISSUANCE_AND_RESALE) == {
        (F.bond, F.primaryTransaction, F.secondaryTransaction)
    }
    assert F.issuer != F.subsequentInvestor
    assert F.primaryMarket != F.secondaryMarket
    assert (F.secondaryTransaction, E.activityParticipant, F.issuer) not in finance
    # No claimed automatic issuer proceeds from a secondary resale.
    assert not list(finance.triples((None, RDF.type, E.PaymentActivity)))


def test_contextual_positions_join_only_corresponding_trades(finance):
    assert rows(finance, POSITION_TRADE_JOIN) == {
        (F.primaryTransaction, F.issuerBondLiability, F.issuer),
        (F.primaryTransaction, F.subscriberBondAsset, F.subscriber),
        (F.secondaryTransaction, F.laterBondAsset, F.subsequentInvestor),
    }


def test_mutating_secondary_position_context_preserves_primary_position_joins(finance):
    changed = clone(finance)
    changed.remove((F.laterBondAsset, E.positionContext, F.secondaryContext))
    changed.add((F.laterBondAsset, E.positionContext, F.primaryContext))
    found = rows(changed, POSITION_TRADE_JOIN)
    assert (F.secondaryTransaction, F.laterBondAsset, F.subsequentInvestor) not in found
    assert (F.primaryTransaction, F.issuerBondLiability, F.issuer) in found
    assert (F.primaryTransaction, F.subscriberBondAsset, F.subscriber) in found
    assert (F.laterBondAsset, RDF.type, E.FinancialAssetPosition) in changed


def test_primary_secondary_phase_is_local_and_not_inferred_from_market_type(finance):
    changed = clone(finance)
    changed.remove((F.primaryTransaction, X.marketPhase, X.PrimaryIssuance))
    assert not rows(changed, ISSUANCE_AND_RESALE)
    assert (F.primaryTransaction, RDF.type, E.MarketTransaction) in changed
    assert (F.primaryTransaction, E.transactionMarket, F.primaryMarket) in changed


def test_rights_positions_and_instruments_are_not_conflated(finance):
    assert len({F.share, F.shareholderRight, F.sharePosition, F.issuer, F.bond}) == 5
    assert (F.share, RDF.type, E.EquityInstrument) in finance
    assert (F.shareholderRight, RDF.type, E.OwnershipRight) in finance
    assert (F.issuerDebt, RDF.type, E.FinancialDebtObligation) in finance
    assert (F.bondClaim, E.correspondingObligation, F.issuerDebt) in finance
    assert (F.bondClaim, E.rightHolder, F.subscriber) in finance
    assert (F.share, RDF.type, E.DebtInstrument) not in finance
    assert (F.bond, RDF.type, E.EquityInstrument) not in finance


@pytest.mark.parametrize('individual,parent', [
    (F.primaryTransaction, E.EconomicActivity),
    (F.implicitMarketTransaction, E.MarketTransaction),
    (F.implicitMarketTransaction, E.EconomicTransaction),
    (F.issuerBondLiability, E.FinancialPosition),
    (F.subscriberBondAsset, E.FinancialPosition),
    (F.bond, E.FinancialInstrument),
    (F.share, E.FinancialInstrument),
    (F.shareholderRight, E.EconomicRight),
    (F.quoteAssertion, E.InformationContent),
    (F.proposedOrder, E.InformationContent),
], ids=lambda item: str(item).split('/')[-1])
def test_bounded_rdfs_financial_inferences(schema, finance, individual, parent):
    assert (individual, parent) in rdfs_types(schema, finance)


@pytest.mark.parametrize('individual,parent', [
    (U.implicitExchange, E.MarketTransaction),
    (U.exchange, E.EconomicActivity),
    (U.communityCertificate, E.FinancialInstrument),
    (U.holding, E.FinancialPosition),
    (U.firstArgument, E.InformationContent),
    (U.ecologicalObservation, E.InformationContent),
], ids=lambda item: str(item).split('/')[-1])
def test_bounded_rdfs_unseen_inferences(schema, unseen, individual, parent):
    assert (individual, parent) in rdfs_types(schema, unseen)


def test_rdfs_has_no_unwarranted_payment_or_trade_inferences(schema, finance, unseen):
    classified = rdfs_types(schema, finance)
    for individual in (F.proposedOrder, F.dealerQuote, F.modelValueClaim):
        assert (individual, E.MarketTransaction) not in classified
        assert (individual, E.SettlementActivity) not in classified
    for individual in (F.primaryTransaction, F.secondaryTransaction,
                       F.implicitMarketTransaction):
        assert (individual, E.PaymentActivity) not in classified
        assert (individual, E.SettlementActivity) not in classified
    u_types = rdfs_types(schema, unseen)
    for unwanted in (E.DebtInstrument, E.EquityInstrument, E.DerivativeInstrument):
        assert (U.communityCertificate, unwanted) not in u_types
    for unwanted in (E.EconomicAgent, E.MarketTransaction, E.FinancialInstrument):
        assert (U.wetland, unwanted) not in u_types
    # Absence of an entailment is not proof of a negative fact under the open world assumption.


def test_assertion_evidence_provenance_joins_are_source_qualified(finance, unseen):
    assert rows(finance, ASSERTION_EVIDENCE_JOIN) == {
        (F.quoteAssertion, F.reportedQuoteClaim, F.dealerReport),
        (F.valuationAssertion, F.modelValueClaim, F.pricingStudy),
    }
    assert rows(unseen, ASSERTION_EVIDENCE_JOIN) == {
        (U.firstArgument, U.favourableClaim, U.reportOne)
    }
    assert (U.secondArgument, RDF.type, E.AssertionRecord) in unseen


def test_change_of_report_version_breaks_only_the_matching_evidence_link(finance):
    changed = clone(finance)
    changed.remove((F.dealerTrail, E.sourceVersion, F.dealerReport))
    changed.add((F.dealerTrail, E.sourceVersion, F.issuerReport))
    assert rows(changed, ASSERTION_EVIDENCE_JOIN) == {
        (F.valuationAssertion, F.modelValueClaim, F.pricingStudy)
    }
    assert (F.quoteAssertion, E.assertsContent, F.reportedQuoteClaim) in changed
    assert (F.dealerEvidence, E.evidenceSource, F.dealerReport) in changed


def test_changed_evidence_source_is_not_interpreted_as_false_claim(finance):
    changed = clone(finance)
    changed.remove((F.dealerEvidence, E.evidenceSource, F.dealerReport))
    changed.add((F.dealerEvidence, E.evidenceSource, F.issuerReport))
    assert (F.quoteAssertion, F.reportedQuoteClaim, F.dealerReport) not in rows(
        changed, ASSERTION_EVIDENCE_JOIN)
    assert (F.valuationAssertion, F.modelValueClaim, F.pricingStudy) in rows(
        changed, ASSERTION_EVIDENCE_JOIN)
    assert (F.reportedQuoteClaim, RDF.type, E.Proposition) in changed


def test_quote_market_context_and_source_are_all_required_for_composition(finance):
    expected = {(F.dealerQuote, F.secondaryTransaction, F.reportedQuoteClaim, F.dealerReport)}
    assert rows(finance, QUOTE_TRADE_PROVENANCE_JOIN) == expected
    for old, new in (
        ((F.dealerQuote, X.quoteSource, F.dealerReport),
         (F.dealerQuote, X.quoteSource, F.issuerReport)),
        ((F.dealerQuote, X.quoteContext, F.secondaryContext),
         (F.dealerQuote, X.quoteContext, F.primaryContext)),
        ((F.dealerQuote, X.quoteMarket, F.secondaryMarket),
         (F.dealerQuote, X.quoteMarket, F.primaryMarket)),
    ):
        changed = clone(finance)
        changed.remove(old)
        changed.add(new)
        assert not rows(changed, QUOTE_TRADE_PROVENANCE_JOIN)
        assert (F.dealerQuote, RDF.type, E.InformationContent) in changed


def test_unfamiliar_market_reuses_standard_position_trade_join(unseen):
    assert rows(unseen, POSITION_TRADE_JOIN) == {
        (U.exchange, U.holding, U.riverTrust)
    }
    assert (U.unreviewedFutureInstrument, RDF.type, E.FinancialInstrument) in unseen
    assert (U.secondArgument, E.assertsContent, U.competingClaim) in unseen
    assert (U.firstArgument, E.assertsContent, U.favourableClaim) in unseen


def test_renaming_unfamiliar_domain_identifiers_does_not_change_join_shape(unseen):
    renamed = Graph()
    old_prefix = 'urn:effo:fim1:unseen:'
    new_prefix = 'urn:effo:incoming-unfamiliar-study:'

    def rewrite(node):
        if isinstance(node, URIRef) and str(node).startswith(old_prefix):
            return URIRef(new_prefix + str(node)[len(old_prefix):])
        return node

    for triple in unseen:
        renamed.add(tuple(rewrite(node) for node in triple))
    expected = rows(unseen, POSITION_TRADE_JOIN)
    actual = rows(renamed, POSITION_TRADE_JOIN)
    assert len(actual) == len(expected) == 1
    assert {rewrite(node) for triple in expected for node in triple} == {
        node for triple in actual for node in triple
    }
    assert all(not str(node).startswith(old_prefix)
               for triple in renamed for node in triple if isinstance(node, URIRef))


def test_new_opaque_external_research_facts_do_not_change_supported_joins(unseen):
    changed = clone(unseen)
    changed.add((U.wetland, X.freshUnforeseenPredicate, U.unmodelledEnvironmentalObject))
    changed.add((U.communityCertificate, X.anotherUnforeseenPredicate, U.newResearchTheory))
    assert rows(changed, POSITION_TRADE_JOIN) == rows(unseen, POSITION_TRADE_JOIN)
    assert rows(changed, ASSERTION_EVIDENCE_JOIN) == rows(unseen, ASSERTION_EVIDENCE_JOIN)


def test_new_partial_records_need_not_conform_to_a_closed_shape(unseen):
    assert (U.unreviewedFutureInstrument, RDF.type, E.FinancialInstrument) in unseen
    assert (U.unreviewedFutureInstrument, E.instrumentTerms, None) not in unseen
    assert not list(unseen.objects(U.unreviewedFutureInstrument, E.instrumentTerms))
    # Deliberately no mandatory SHACL profile, complete-market axiom, cardinality,
    # required debt/equity subtype, or default truth claim in FIM1.
