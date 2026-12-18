"""FIM4: source-qualified clearing/settlement relationships, symbolic typing, and KG joins.

All instance graphs are synthetic. RDFS domain/range/subclass consequences are
formal entailments of a restricted fragment, not full OWL 2 DL reasoning.
SPARQL joins and optional documentary SHACL validation do NOT establish actual
payments, title, finality, legal enforceability, empirical truth, or scientific knowledge.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fim1:finance:')
U = Namespace('urn:effo:fim1:unseen:')
T = Namespace('urn:effo:fim3:finance:')
W = Namespace('urn:effo:fim3:unseen:')
S = Namespace('urn:effo:fim4:finance:')
Z = Namespace('urn:effo:fim4:unseen:')
R = Namespace('urn:effo:fim4:review:')

MODULE = Path('ontology/domains/financial-instruments-markets/clearing-settlement.ttl')
REVIEW = Path('constraints/domains/financial-instruments-markets/clearing-settlement-review.ttl')
CONTRACT = Path('docs/specifications/domains/financial-instruments-markets-fim4-competencies.json')

PROPERTY_RANGES = {
    E.clearingSubject: E.Entity,
    E.clearingInfrastructure: E.Entity,
    E.clearingParticipant: E.Entity,
    E.clearingTradingAccount: E.MarketTradingSpecification,
    E.clearingInstruction: E.InformationContent,
    E.clearingNettingRecord: E.InformationContent,
    E.clearingTransaction: E.MarketTransaction,
    E.clearingPayment: E.PaymentActivity,
    E.clearingSettlementActivity: E.SettlementActivity,
    E.clearingObligation: E.EconomicObligation,
    E.clearingContext: E.Context,
    E.clearingSource: E.SourceVersion,
    E.clearingProposition: E.Proposition,
    E.clearingModel: E.ModelSpecification,
}


def contract() -> dict:
    return json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))


def load(path: Path | str) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def merge(*paths: Path | str) -> Graph:
    graph = Graph()
    for path in paths:
        graph += load(path)
    return graph


def clone(graph: Graph) -> Graph:
    result = Graph()
    result += graph
    return result


def rows(graph: Graph, sparql: str) -> set[tuple]:
    return {tuple(row) for row in graph.query(sparql)}


@pytest.fixture(scope='module')
def finance() -> Graph:
    fixture_names = [
        'fim1_instruments_and_markets', 'fim2_issuance_ownership',
        'fim3_trading_markets', 'fim4_clearing_settlement',
    ]
    return merge(*(f'tests/fixtures/domains/financial-instruments-markets/{name}.ttl'
                   for name in fixture_names))


@pytest.fixture(scope='module')
def unseen() -> Graph:
    fixture_names = [
        'fim1_unseen_markets', 'fim2_unseen_issuance',
        'fim3_unseen_trading', 'fim4_unseen_settlement',
    ]
    return merge(*(f'tests/fixtures/domains/financial-instruments-markets/{name}.ttl'
                   for name in fixture_names))


@pytest.fixture(scope='module')
def schema() -> Graph:
    return merge(*contract()['reused_ontology'], MODULE)


def bounded_rdfs_types(schema_graph: Graph, graph: Graph) -> set[tuple]:
    """Type entailments from RDFS domain, range and subclass axioms (no OWL)."""
    found = set(graph.subject_objects(RDF.type))
    for subject, predicate, obj in graph:
        for domain in schema_graph.objects(predicate, RDFS.domain):
            found.add((subject, domain))
        if isinstance(obj, (BNode, URIRef)):
            for value in schema_graph.objects(predicate, RDFS.range):
                found.add((obj, value))
    superclass = {}
    for sub, sup in schema_graph.subject_objects(RDFS.subClassOf):
        if isinstance(sup, URIRef):
            superclass.setdefault(sub, set()).add(sup)
    pending = list(found)
    while pending:
        item, kind = pending.pop()
        for parent in superclass.get(kind, ()):
            inference = (item, parent)
            if inference not in found:
                found.add(inference)
                pending.append(inference)
    return found


ACTUAL_ACCOUNT_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?spec ?trade ?settlement WHERE {
  ?spec e:clearingTradingAccount ?account ; e:clearingTransaction ?trade ;
        e:clearingSettlementActivity ?settlement ; e:clearingSubject ?subject ;
        e:clearingContext ?context ; e:clearingSource ?source .
  ?account e:tradingTransaction ?trade ; e:tradingSubject ?subject ;
           e:tradingContext ?context ; e:tradingSource ?source .
  ?trade a e:MarketTransaction ; e:activityContext ?context .
  ?settlement a e:SettlementActivity ; e:activityContext ?context .
}'''

TRADING_ACCOUNT_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?spec ?account WHERE {
  ?spec e:clearingTradingAccount ?account ; e:clearingSubject ?subject ;
        e:clearingSource ?source ; e:clearingContext ?context .
  ?account e:tradingSubject ?subject ; e:tradingSource ?source ;
           e:tradingContext ?context .
}'''

PAYMENT_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?spec ?payment ?settlement WHERE {
  ?spec e:clearingPayment ?payment ; e:clearingSettlementActivity ?settlement ;
        e:clearingContext ?context .
  ?payment a e:PaymentActivity ; e:activityContext ?context .
  ?settlement a e:SettlementActivity ; e:activityContext ?context ;
              e:settlementPayment ?payment .
}'''

NETWORK_SOURCE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?spec ?instruction ?netting WHERE {
  ?spec e:clearingInstruction ?instruction ; e:clearingNettingRecord ?netting ;
        e:clearingSource ?source .
  ?instruction e:financialNetworkPaymentInstructionSource ?source .
  ?netting e:financialNetworkNettingSetNetSetSource ?source .
}'''

EVIDENCE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?spec ?claim ?source WHERE {
  ?spec e:clearingProposition ?claim ; e:clearingSource ?source .
  ?assertion a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance ?provenance .
  ?provenance e:sourceVersion ?source .
  ?assessment a e:EvidenceAssessment ; e:assessmentTarget ?claim ; e:hasEvidence ?evidence .
  ?evidence e:evidenceSource ?source .
}'''


def test_contract_and_bounded_scope():
    spec = contract()
    assert spec['stage'] == 'FIM4'
    assert spec['baseline_commit'].startswith('e5f0e314')
    assert spec['module'] == str(MODULE)
    assert spec['optional_review'] == str(REVIEW)
    assert spec['replaces_existing_files'] is False
    assert spec['new_vocabulary']['classes'] == ['ClearingSettlementSpecification']
    assert {E[name] for name in spec['new_vocabulary']['properties']} == set(PROPERTY_RANGES)
    assert len(spec['competencies']) >= 15
    assert len({x['id'] for x in spec['competencies']}) == len(spec['competencies'])
    assert 'ontology/domains/financial-networks/financial-network-topology.ttl' in spec['reused_ontology']
    assert all((ROOT / p).is_file() for p in [*spec['fixtures'], *spec['reused_fixtures'],
                                               *spec['reused_ontology'], spec['module'],
                                               spec['optional_review']])


def test_only_minimal_owl_vocabulary_and_no_restrictive_axioms():
    g = load(MODULE)
    ontology = URIRef('https://w3id.org/effo/ontology/domains/financial-instruments-markets/clearing-settlement')
    assert (ontology, RDF.type, OWL.Ontology) in g
    assert (ontology, OWL.imports,
            URIRef('https://w3id.org/effo/ontology/domains/financial-instruments-markets/market-trading')) in g
    assert list(g.subjects(RDF.type, OWL.Class)) == [E.ClearingSettlementSpecification]
    assert (E.ClearingSettlementSpecification, RDFS.subClassOf, E.InformationContent) in g
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPERTY_RANGES)
    for predicate in (OWL.equivalentClass, OWL.disjointWith, OWL.complementOf,
                      OWL.someValuesFrom, OWL.allValuesFrom, OWL.hasValue,
                      OWL.cardinality, OWL.minCardinality, OWL.maxCardinality,
                      OWL.sameAs, OWL.propertyChainAxiom):
        assert not list(g.triples((None, predicate, None))), predicate
    for term in (E.MarketTransaction, E.PaymentActivity, E.SettlementActivity, E.FinancialInstrument):
        assert not list(g.triples((term, RDFS.subClassOf, None)))


@pytest.mark.parametrize('predicate,expected', list(PROPERTY_RANGES.items()),
                         ids=[str(p).rsplit('/', 1)[-1] for p in PROPERTY_RANGES])
def test_property_domain_and_range(predicate, expected):
    g = load(MODULE)
    assert (predicate, RDF.type, OWL.ObjectProperty) in g
    assert (predicate, RDFS.domain, E.ClearingSettlementSpecification) in g
    assert (predicate, RDFS.range, expected) in g
    assert list(g.objects(predicate, RDFS.comment))


@pytest.mark.parametrize('path', [
    'tests/fixtures/domains/financial-instruments-markets/fim4_clearing_settlement.ttl',
    'tests/fixtures/domains/financial-instruments-markets/fim4_unseen_settlement.ttl',
], ids=['finance', 'unseen'])
def test_instance_graphs_do_not_modify_the_ontology(path):
    g = load(path)
    assert len(g) >= 25
    assert all(not str(subject).startswith(str(E)) for subject, _, _ in g)
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology):
        assert not list(g.subjects(RDF.type, kind))
    for predicate in (OWL.sameAs, OWL.equivalentClass, OWL.disjointWith):
        assert not list(g.triples((None, predicate, None)))


def test_execution_settlement_and_trading_are_separate_entities(finance, unseen):
    assert rows(finance, ACTUAL_ACCOUNT_JOIN) == {
        (S.secondarySettlementSpecification, F.secondaryTransaction,
         S.independentlyRecordedSettlement)
    }
    assert rows(unseen, ACTUAL_ACCOUNT_JOIN) == {
        (Z.cooperativeSettlement, U.exchange, Z.communityDeliverySettlement)
    }
    assert S.secondarySettlementSpecification != F.secondaryTransaction
    assert S.secondarySettlementSpecification != S.independentlyRecordedPayment
    assert S.independentlyRecordedPayment != S.independentlyRecordedSettlement
    assert S.paymentInstruction != S.independentlyRecordedPayment


def test_market_account_without_any_executed_trade_is_joinable(finance, unseen):
    assert (S.proposedClearing, T.unmatchedOrder) in rows(finance, TRADING_ACCOUNT_JOIN)
    assert (Z.proposedWetlandAllocation, W.fieldAccessTrading) in rows(unseen, TRADING_ACCOUNT_JOIN)
    for graph, record in ((finance, S.proposedClearing), (unseen, Z.proposedWetlandAllocation)):
        assert not list(graph.objects(record, E.clearingTransaction))
        assert not list(graph.objects(record, E.clearingPayment))
        assert not list(graph.objects(record, E.clearingSettlementActivity))
        assert (record, RDF.type, E.ClearingSettlementSpecification) in graph


def test_payment_settlement_record_join_is_explicit_and_contextual(finance, unseen):
    assert rows(finance, PAYMENT_JOIN) == {
        (S.secondarySettlementSpecification, S.independentlyRecordedPayment,
         S.independentlyRecordedSettlement)
    }
    assert rows(unseen, PAYMENT_JOIN) == set()
    assert (Z.cooperativeSettlement, E.clearingSettlementActivity, Z.communityDeliverySettlement) in unseen
    assert not list(unseen.objects(Z.cooperativeSettlement, E.clearingPayment))
    assert (S.secondarySettlementSpecification, E.clearingObligation, S.transferObligation) in finance
    # An obligation remains explicitly represented; no discharge predicate is asserted.
    assert not list(finance.objects(S.transferObligation, E.dischargeStatus))


def test_network_instruction_and_modelled_netting_are_not_payments(finance, schema):
    assert rows(finance, NETWORK_SOURCE_JOIN) == {
        (S.secondarySettlementSpecification, S.paymentInstruction, S.possibleNettingSet)
    }
    closure = bounded_rdfs_types(schema, finance)
    assert (S.paymentInstruction, E.InformationContent) in closure
    assert (S.possibleNettingSet, E.InformationContent) in closure
    assert (S.paymentInstruction, E.PaymentActivity) not in closure
    assert (S.possibleNettingSet, E.SettlementActivity) not in closure
    assert (S.proposalInstruction, E.PaymentActivity) not in closure
    assert (S.modelledNetting, E.SettlementActivity) not in closure


def test_source_qualified_claims_without_truth_inference(finance, unseen):
    assert (S.secondarySettlementSpecification, S.reportedSettlementClaim, F.dealerReport) in rows(finance, EVIDENCE_JOIN)
    assert (S.contestedSettlement, F.modelValueClaim, F.pricingStudy) in rows(finance, EVIDENCE_JOIN)
    assert (Z.cooperativeSettlement, U.favourableClaim, U.reportOne) in rows(unseen, EVIDENCE_JOIN)
    assert (Z.proposedWetlandAllocation, U.competingClaim, U.reportTwo) not in rows(unseen, EVIDENCE_JOIN)
    assert (S.secondarySettlementSpecification, E.clearingModel, S.conditionalMechanism) in finance
    # Neither the model nor the evidence assessment is asserted to be a payment occurrence.
    assert not list(finance.triples((S.conditionalMechanism, RDF.type, E.PaymentActivity)))


def test_bounded_rdfs_domain_range_and_subclass_inferences(schema, finance, unseen):
    ftypes = bounded_rdfs_types(schema, finance)
    utypes = bounded_rdfs_types(schema, unseen)
    assert (S.implicitClearing, E.ClearingSettlementSpecification) in ftypes
    assert (S.implicitClearing, E.InformationContent) in ftypes
    assert (Z.futureMechanism, E.ClearingSettlementSpecification) in utypes
    assert (Z.futureMechanism, E.InformationContent) in utypes
    assert (Z.novelFieldResource, E.Entity) in utypes
    assert (Z.novelFieldResource, E.FinancialInstrument) not in utypes
    assert (Z.proposedWetlandAllocation, E.SettlementActivity) not in utypes
    assert (S.proposedClearing, E.PaymentActivity) not in ftypes
    assert (S.independentlyRecordedPayment, E.EconomicActivity) in ftypes
    assert (S.independentlyRecordedSettlement, E.EconomicActivity) in ftypes
    assert (F.secondaryTransaction, E.EconomicTransaction) in ftypes


def test_typing_from_range_requires_explicit_actual_event_link(schema):
    graph = Graph()
    spec = URIRef('urn:effo:fim4:novel:specification')
    subject = URIRef('urn:effo:fim4:novel:unclassifiedResource')
    payment = URIRef('urn:effo:fim4:novel:independentlyReportedActualPayment')
    settlement = URIRef('urn:effo:fim4:novel:independentlyReportedActualSettlement')
    modelled = URIRef('urn:effo:fim4:novel:calculatedVector')
    graph.add((spec, E.clearingSubject, subject))
    graph.add((spec, E.clearingNettingRecord, modelled))
    inferred = bounded_rdfs_types(schema, graph)
    assert (spec, E.InformationContent) in inferred
    assert (subject, E.Entity) in inferred
    assert (modelled, E.InformationContent) in inferred
    assert (payment, E.PaymentActivity) not in inferred
    assert (settlement, E.SettlementActivity) not in inferred
    graph.add((spec, E.clearingPayment, payment))
    graph.add((spec, E.clearingSettlementActivity, settlement))
    inferred = bounded_rdfs_types(schema, graph)
    assert (payment, E.PaymentActivity) in inferred
    assert (settlement, E.SettlementActivity) in inferred
    assert (modelled, E.PaymentActivity) not in inferred
    assert (spec, E.PaymentActivity) not in inferred


@pytest.mark.parametrize('predicate,old,new', [
    (E.clearingSubject, F.bond, F.share),
    (E.clearingContext, F.secondaryContext, F.primaryContext),
    (E.clearingSource, F.dealerReport, F.pricingStudy),
    (E.clearingTransaction, F.secondaryTransaction, F.primaryTransaction),
    (E.clearingTradingAccount, T.secondaryBondTrading, T.unmatchedOrder),
    (E.clearingSettlementActivity, S.independentlyRecordedSettlement, S.differentSettlement),
], ids=['different-subject','different-context','different-source','different-trade',
         'different-account','different-settlement'])
def test_mutations_break_only_relevant_documentary_join(finance, predicate, old, new):
    graph = clone(finance)
    graph.remove((S.secondarySettlementSpecification, predicate, old))
    graph.add((S.secondarySettlementSpecification, predicate, new))
    assert (S.secondarySettlementSpecification, F.secondaryTransaction,
            S.independentlyRecordedSettlement) not in rows(graph, ACTUAL_ACCOUNT_JOIN)
    # No consistency or falsity determination is made about the remaining graph.
    assert (S.proposedClearing, T.unmatchedOrder) in rows(graph, TRADING_ACCOUNT_JOIN)


def test_broken_network_provenance_or_payment_context_breaks_correspondence(finance):
    graph = clone(finance)
    graph.remove((S.paymentInstruction, E.financialNetworkPaymentInstructionSource, F.dealerReport))
    graph.add((S.paymentInstruction, E.financialNetworkPaymentInstructionSource, F.pricingStudy))
    assert rows(graph, NETWORK_SOURCE_JOIN) == set()
    graph = clone(finance)
    graph.remove((S.independentlyRecordedPayment, E.activityContext, F.secondaryContext))
    graph.add((S.independentlyRecordedPayment, E.activityContext, F.primaryContext))
    assert rows(graph, PAYMENT_JOIN) == set()
    assert (S.secondarySettlementSpecification, F.secondaryTransaction,
            S.independentlyRecordedSettlement) in rows(graph, ACTUAL_ACCOUNT_JOIN)


def test_clearing_source_or_proposition_change_breaks_evidence_join(finance):
    for predicate, old, new in [
        (E.clearingSource, F.dealerReport, F.pricingStudy),
        (E.clearingProposition, S.reportedSettlementClaim, F.modelValueClaim),
    ]:
        graph = clone(finance)
        graph.remove((S.secondarySettlementSpecification, predicate, old))
        graph.add((S.secondarySettlementSpecification, predicate, new))
        assert (S.secondarySettlementSpecification, S.reportedSettlementClaim,
                F.dealerReport) not in rows(graph, EVIDENCE_JOIN)
        assert (S.contestedSettlement, F.modelValueClaim, F.pricingStudy) in rows(graph, EVIDENCE_JOIN)


def test_external_labels_ids_and_unrelated_papers_do_not_require_new_schema(unseen, schema):
    g = clone(unseen)
    new_field = URIRef('urn:external:2030:novel-habitat-access')
    g.remove((Z.proposedWetlandAllocation, E.clearingSubject, W.fieldAccess))
    g.add((Z.proposedWetlandAllocation, E.clearingSubject, new_field))
    inferred = bounded_rdfs_types(schema, g)
    assert (new_field, E.Entity) in inferred
    assert (new_field, E.FinancialInstrument) not in inferred
    assert (Z.proposedWetlandAllocation, E.SettlementActivity) not in inferred
    other = Namespace('urn:unrelated:2031:astro:')
    baseline = rows(unseen, ACTUAL_ACCOUNT_JOIN)
    g.add((other.paper, RDF.type, other.Theory))
    g.add((other.claim, other.interprets, other.Nebula))
    assert rows(g, ACTUAL_ACCOUNT_JOIN) == baseline
    assert (other.paper, E.ClearingSettlementSpecification) not in bounded_rdfs_types(schema, g)


def test_optional_review_is_not_a_global_ontology_constraint():
    review = load(REVIEW)
    assert (R.ClearingReviewShape, RDF.type, SH.NodeShape) in review
    assert (R.ClearingReviewShape, SH.targetClass, R.ReadyForClearingReview) in review
    assert not list(review.triples((None, SH.targetClass, E.ClearingSettlementSpecification)))
    selects = [str(x) for x in review.objects(None, SH.select)]
    assert len(selects) == 4
    assert all('$this' in q and 'FILTER NOT EXISTS' in q and 'VALUES' not in q for q in selects)


def selected_violations(graph: Graph) -> set[tuple]:
    review = load(REVIEW)
    return set().union(*(rows(graph, str(query)) for query in review.objects(None, SH.select)))


def test_optional_review_queries_accept_matching_selected_records(finance, unseen):
    assert selected_violations(finance) == set()
    assert selected_violations(unseen) == set()


@pytest.mark.parametrize('predicate,old,new', [
    (R.source, F.dealerReport, F.pricingStudy),
    (R.context, F.secondaryContext, F.primaryContext),
    (R.subject, F.bond, F.share),
    (R.trading, T.secondaryBondTrading, T.primaryBondTrading),
    (R.transaction, F.secondaryTransaction, F.primaryTransaction),
    (R.instruction, S.paymentInstruction, S.proposalInstruction),
    (R.payment, S.independentlyRecordedPayment, S.nonexistentPayment),
    (R.settlement, S.independentlyRecordedSettlement, S.nonexistentSettlement),
], ids=['source','context','subject','trading','transaction','instruction','payment','settlement'])
def test_optional_review_queries_flag_selected_mismatches(finance, predicate, old, new):
    g = clone(finance)
    g.remove((S.secondarySettlementReview, predicate, old))
    g.add((S.secondarySettlementReview, predicate, new))
    assert (S.secondarySettlementReview,) in selected_violations(g)
    # The raw SPARQL selector still identifies a mismatch after the target flag
    # is removed; only the SHACL engine applies the voluntary targetClass filter.
    g.remove((S.secondarySettlementReview, RDF.type, R.ReadyForClearingReview))
    assert (S.secondarySettlementReview,) in selected_violations(g)
    assert not list(g.subjects(RDF.type, R.ReadyForClearingReview))


def validate_optional_review(graph: Graph) -> bool:
    # In GitHub CI pyshacl is pinned. Do not importorskip; strict CI disallows skipped tests.
    from pyshacl import validate
    valid, _report, _text = validate(data_graph=graph, shacl_graph=load(REVIEW),
                                      inference='none', advanced=True, abort_on_first=False)
    return bool(valid)


def test_shacl_optional_review_accepts_finance_and_unseen(finance, unseen):
    assert validate_optional_review(finance)
    assert validate_optional_review(unseen)


def test_shacl_optional_review_rejects_incorrect_source(finance):
    g = clone(finance)
    g.remove((S.secondarySettlementReview, R.source, F.dealerReport))
    g.add((S.secondarySettlementReview, R.source, F.pricingStudy))
    assert not validate_optional_review(g)
    g.remove((S.secondarySettlementReview, RDF.type, R.ReadyForClearingReview))
    assert validate_optional_review(g)


def test_shacl_optional_review_rejects_selected_event_mismatch(finance):
    for prop, old, new in [
        (R.transaction, F.secondaryTransaction, F.primaryTransaction),
        (R.payment, S.independentlyRecordedPayment, S.nonexistentPayment),
        (R.settlement, S.independentlyRecordedSettlement, S.nonexistentSettlement),
    ]:
        g = clone(finance)
        g.remove((S.secondarySettlementReview, prop, old))
        g.add((S.secondarySettlementReview, prop, new))
        assert not validate_optional_review(g)


def test_shacl_does_not_demand_payments_from_unfamiliar_nonfinancial_proposal(unseen):
    g = clone(unseen)
    g.add((Z.additionalIncompleteClaim, E.clearingSubject, Z.unknownSubject))
    assert validate_optional_review(g)
    assert not list(g.objects(Z.additionalIncompleteClaim, E.clearingPayment))
