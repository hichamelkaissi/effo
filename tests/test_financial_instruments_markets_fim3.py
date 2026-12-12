"""FIM3: market trading descriptions, actual transactions and epistemic boundaries.

Synthetic graphs only. RDFS fragment below proves limited type consequences,
NOT complete OWL 2 DL reasoning. SPARQL results are data joins, not deductive
proof of economic theories, trade execution, legal title, payment or settlement.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fim1:finance:')
U = Namespace('urn:effo:fim1:unseen:')
M = Namespace('urn:effo:fim2:finance:')
V = Namespace('urn:effo:fim2:unseen:')
T = Namespace('urn:effo:fim3:finance:')
W = Namespace('urn:effo:fim3:unseen:')
P = Namespace('urn:effo:fim3:review:')
X = Namespace('urn:effo:fim1:local:')

MODULE = Path('ontology/domains/financial-instruments-markets/market-trading.ttl')
REVIEW = Path('constraints/domains/financial-instruments-markets/market-trading-review.ttl')
CONTRACT = Path('docs/specifications/domains/financial-instruments-markets-fim3-competencies.json')
FIM1_CONTRACT = Path('docs/specifications/domains/financial-instruments-markets-fim1-competencies.json')
FIM1_FINANCE = Path('tests/fixtures/domains/financial-instruments-markets/fim1_instruments_and_markets.ttl')
FIM1_UNSEEN = Path('tests/fixtures/domains/financial-instruments-markets/fim1_unseen_markets.ttl')
FIM2_FINANCE = Path('tests/fixtures/domains/financial-instruments-markets/fim2_issuance_ownership.ttl')
FIM2_UNSEEN = Path('tests/fixtures/domains/financial-instruments-markets/fim2_unseen_issuance.ttl')
FIM3_FINANCE = Path('tests/fixtures/domains/financial-instruments-markets/fim3_trading_markets.ttl')
FIM3_UNSEEN = Path('tests/fixtures/domains/financial-instruments-markets/fim3_unseen_trading.ttl')

PROPERTY_RANGES = {
    E.tradingSubject: E.Entity,
    E.tradingMarket: E.Market,
    E.tradingParticipant: E.Entity,
    E.tradingPlan: E.ActivityPlan,
    E.tradingQuotation: E.InformationContent,
    E.tradingAgreement: E.EconomicAgreement,
    E.tradingTransaction: E.MarketTransaction,
    E.tradingContext: E.Context,
    E.tradingSource: E.SourceVersion,
    E.tradingProposition: E.Proposition,
    E.tradingModel: E.ModelSpecification,
}


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def merge(*paths: Path) -> Graph:
    graph = Graph()
    for path in paths:
        graph += load(path)
    return graph


def copy_graph(g: Graph) -> Graph:
    duplicate = Graph()
    duplicate += g
    return duplicate


def rows(g: Graph, sparql: str) -> set[tuple]:
    return {tuple(r) for r in g.query(sparql)}


@pytest.fixture(scope='module')
def finance() -> Graph:
    return merge(FIM1_FINANCE, FIM2_FINANCE, FIM3_FINANCE)


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return merge(FIM1_UNSEEN, FIM2_UNSEEN, FIM3_UNSEEN)


@pytest.fixture(scope='module')
def schema() -> Graph:
    paths = json.loads((ROOT / FIM1_CONTRACT).read_text(encoding='utf-8'))['ontology_modules_reused']
    return merge(*(Path(p) for p in paths),
                 Path('ontology/domains/financial-instruments-markets/instrument-issuance.ttl'), MODULE)


def bounded_rdfs_types(schema_graph: Graph, data: Graph) -> set[tuple]:
    """RDFS domain, range and subclass closure only (no OWL property-chain rules)."""
    found = set(data.subject_objects(RDF.type))
    for subject, prop, obj in data:
        for domain in schema_graph.objects(prop, RDFS.domain):
            found.add((subject, domain))
        if isinstance(obj, (BNode, URIRef)):
            for range_ in schema_graph.objects(prop, RDFS.range):
                found.add((obj, range_))
    parents = {}
    for child, parent in schema_graph.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(parent)
    pending = list(found)
    while pending:
        node, kind = pending.pop()
        for parent in parents.get(kind, ()):
            item = (node, parent)
            if item not in found:
                found.add(item)
                pending.append(item)
    return found


# These joins require asserted identity, source and context. They do NOT infer new trades.
ACTUAL_TRADE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?account ?trade WHERE {
  ?account e:tradingTransaction ?trade ; e:tradingMarket ?market ;
      e:tradingContext ?context .
  ?trade a e:MarketTransaction ; e:transactionMarket ?market ;
      e:activityContext ?context .
}'''

MARKET_SUBJECT_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?account ?subject ?market WHERE {
  ?account e:tradingSubject ?subject ; e:tradingMarket ?market .
}'''

ORDER_QUOTE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?account ?plan ?quote WHERE {
  ?account e:tradingPlan ?plan ; e:tradingQuotation ?quote .
  ?plan a e:ActivityPlan . ?quote a e:InformationContent .
}'''

ISSUANCE_RESALE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?issue ?account ?instrument ?initial ?resale WHERE {
  ?issue e:issuanceInstrument ?instrument ;
         e:issuanceRelatedActivity ?initial .
  ?account e:tradingSubject ?instrument ; e:tradingTransaction ?resale .
  FILTER (?initial != ?resale)
  ?initial e:transactionMarket ?primaryMarket ; e:activityContext ?primaryContext .
  ?resale e:transactionMarket ?secondaryMarket ; e:activityContext ?secondaryContext .
  FILTER (?primaryMarket != ?secondaryMarket && ?primaryContext != ?secondaryContext)
}'''

QUOTE_SOURCE_CONTEXT_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX x: <urn:effo:fim1:local:>
SELECT DISTINCT ?account ?quote WHERE {
  ?account e:tradingQuotation ?quote ; e:tradingSource ?source ;
           e:tradingContext ?context .
  ?quote x:quoteSource ?source ; x:quoteContext ?context .
}'''

EVIDENCE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?account ?claim ?source WHERE {
  ?account e:tradingProposition ?claim ; e:tradingSource ?source .
  ?record a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance ?provenance .
  ?provenance e:sourceVersion ?source .
  ?assessment a e:EvidenceAssessment ; e:assessmentTarget ?claim ;
              e:hasEvidence ?evidence .
  ?evidence e:evidenceSource ?source .
}'''


def test_contract_reuse_and_open_world_boundary():
    spec = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert spec['stage'] == 'FIM3'
    assert spec['baseline_commit'].startswith('109d25d1')
    assert spec['module'] == str(MODULE)
    assert spec['optional_review'] == str(REVIEW)
    assert spec['replaces_existing_files'] is False
    assert spec['new_vocabulary']['classes'] == ['MarketTradingSpecification']
    assert {E[n] for n in spec['new_vocabulary']['properties']} == set(PROPERTY_RANGES)
    assert {'open-world', 'theory-neutral', 'source-qualified'} <= set(spec['policy'].split('; '))
    assert len(spec['competencies']) >= 14
    assert len({x['id'] for x in spec['competencies']}) == len(spec['competencies'])
    assert all(x['question'] and x['boundary'] for x in spec['competencies'])
    assert {'execution_from_order', 'automatic_settlement', 'legal_title',
            'market_efficiency', 'complete_owl_reasoning'} <= set(spec['not_established'])
    for path in [spec['module'], spec['optional_review'], *spec['fixtures'], *spec['reused_fixtures'],
                 *spec['reused_ontology']]:
        rel = Path(path)
        assert not rel.is_absolute() and '..' not in rel.parts and (ROOT / rel).is_file(), path


def test_module_imports_only_existing_core_and_is_information_content(schema):
    g = load(MODULE)
    ontology = URIRef('https://w3id.org/effo/ontology/domains/financial-instruments-markets/market-trading')
    assert (ontology, RDF.type, OWL.Ontology) in g
    assert list(g.objects(ontology, OWL.imports)) == [URIRef('https://w3id.org/effo/ontology/core/activities')]
    assert (E.MarketTradingSpecification, RDFS.subClassOf, E.InformationContent) in g
    assert (E.MarketTradingSpecification, RDFS.subClassOf, E.MarketTransaction) not in g
    for term in (E.Market, E.MarketTransaction, E.ActivityPlan, E.SettlementActivity, E.FinancialInstrument):
        assert (term, RDF.type, OWL.Class) in schema


def test_only_one_new_class_eleven_properties_and_no_restrictive_axioms():
    g = load(MODULE)
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.MarketTradingSpecification}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPERTY_RANGES)
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(g.subjects(RDF.type, OWL.Restriction))
    for p in (OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
              OWL.hasKey, OWL.allValuesFrom, OWL.someValuesFrom, OWL.minCardinality,
              OWL.maxCardinality, OWL.cardinality, OWL.sameAs):
        assert not list(g.triples((None, p, None))), p
    for term in (E.Market, E.MarketTransaction, E.SettlementActivity, E.FinancialInstrument):
        assert not list(g.triples((term, RDFS.subClassOf, None)))


@pytest.mark.parametrize('prop,expected', list(PROPERTY_RANGES.items()),
                         ids=lambda x: str(x).rsplit('/', 1)[-1])
def test_reused_property_ranges_and_minimal_domain(prop, expected):
    g = load(MODULE)
    assert (prop, RDF.type, OWL.ObjectProperty) in g
    assert (prop, RDFS.domain, E.MarketTradingSpecification) in g
    assert (prop, RDFS.range, expected) in g


@pytest.mark.parametrize('path', (FIM3_FINANCE, FIM3_UNSEEN), ids=['finance', 'unseen'])
def test_instances_do_not_define_canonical_ontology_terms(path):
    g = load(path)
    assert len(g) > 25
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology):
        assert not list(g.subjects(RDF.type, kind))
    for p in (OWL.sameAs, OWL.equivalentClass, OWL.disjointWith):
        assert not list(g.triples((None, p, None)))
    assert all(not str(subject).startswith(str(E)) for subject, _, _ in g)


def test_actual_trading_join_finds_only_independently_associated_events(finance, unseen):
    assert rows(finance, ACTUAL_TRADE_JOIN) == {
        (T.secondaryBondTrading, F.secondaryTransaction),
        (T.primaryBondTrading, F.primaryTransaction),
    }
    assert rows(unseen, ACTUAL_TRADE_JOIN) == {(W.communityCertificateTrading, U.exchange)}


def test_proposed_and_competing_accounts_do_not_assert_executed_trades(finance, unseen):
    for name in (T.unmatchedOrder, T.competingMarketAccount):
        assert (name, RDF.type, E.MarketTradingSpecification) in finance
        assert not list(finance.objects(name, E.tradingTransaction))
    assert (W.fieldAccessTrading, E.tradingPlan, W.fieldPlan) in unseen
    assert not list(unseen.objects(W.fieldAccessTrading, E.tradingTransaction))
    assert (W.futureInstrumentTrading, E.tradingMarket, U.cooperativeMarket) in unseen
    assert not list(unseen.objects(W.futureInstrumentTrading, E.tradingTransaction))


def test_quote_and_order_are_information_not_executed_price_or_trade(finance, unseen):
    got = rows(finance, ORDER_QUOTE_JOIN)
    assert (T.secondaryBondTrading, F.proposedOrder, F.dealerQuote) in got
    assert (T.unmatchedOrder, T.unmatchedOrderPlan, T.indicativeQuotation) in got
    assert (W.communityCertificateTrading, W.cooperativeTradePlan, W.proposedExchangeTerms) in rows(unseen, ORDER_QUOTE_JOIN)
    for graph, thing in [(finance, T.unmatchedOrder), (unseen, W.fieldAccessTrading)]:
        assert not list(graph.objects(thing, E.tradingTransaction))
        assert not list(graph.objects(thing, E.tradingAgreement))


def test_quote_market_and_provenance_are_context_qualified(finance, unseen):
    assert rows(finance, QUOTE_SOURCE_CONTEXT_JOIN) == {(T.secondaryBondTrading, F.dealerQuote)}
    assert (T.secondaryBondTrading, F.reportedQuoteClaim, F.dealerReport) in rows(finance, EVIDENCE_JOIN)
    assert (T.competingMarketAccount, F.modelValueClaim, F.pricingStudy) in rows(finance, EVIDENCE_JOIN)
    assert (W.communityCertificateTrading, U.favourableClaim, U.reportOne) in rows(unseen, EVIDENCE_JOIN)
    # Ecological access is a proposal with a distinct, not-evaluated source/claim.
    assert (W.fieldAccessTrading, U.competingClaim, U.reportTwo) not in rows(unseen, EVIDENCE_JOIN)


def test_secondary_trade_is_not_an_issuance_or_same_event(finance):
    got = rows(finance, ISSUANCE_RESALE_JOIN)
    assert (M.issueBond, T.secondaryBondTrading, F.bond, F.primaryTransaction, F.secondaryTransaction) in got
    assert (M.issueBond, T.primaryBondTrading, F.bond, F.primaryTransaction, F.primaryTransaction) not in got
    assert F.secondaryTransaction != F.primaryTransaction
    assert (T.secondaryBondTrading, E.tradingSubject, F.bond) in finance
    assert (M.issueBond, E.issuanceInstrument, F.bond) in finance


def test_cross_domain_subject_does_not_force_financial_instrument(unseen, schema):
    inferred = bounded_rdfs_types(schema, unseen)
    assert (W.fieldAccess, E.Entity) in inferred
    assert (W.fieldAccess, E.FinancialInstrument) not in inferred
    assert (W.fieldAccessTrading, E.MarketTradingSpecification) in inferred
    assert (W.fieldExchangeMarket, E.Market) in inferred
    assert (W.fieldAccessTrading, E.MarketTransaction) not in inferred
    assert (W.fieldAccessTrading, E.SettlementActivity) not in inferred


def test_domain_range_and_subclass_are_genuine_symbolic_entailments(schema, finance, unseen):
    finance_types = bounded_rdfs_types(schema, finance)
    unseen_types = bounded_rdfs_types(schema, unseen)
    assert (T.implicitMarketDescription, E.MarketTradingSpecification) in finance_types
    assert (T.implicitMarketDescription, E.InformationContent) in finance_types
    assert (F.secondaryTransaction, E.EconomicTransaction) in finance_types
    assert (T.unmatchedOrderPlan, E.ActivityPlan) in finance_types
    assert (W.futureInstrumentTrading, E.MarketTradingSpecification) in unseen_types
    assert (W.futureInstrumentTrading, E.InformationContent) in unseen_types
    assert (W.proposedExchangeTerms, E.InformationContent) in unseen_types
    assert (W.communityCertificateTrading, E.MarketTransaction) not in unseen_types


def test_ranges_infer_types_for_explicitly_related_untyped_resources(schema):
    g = Graph()
    spec = URIRef('urn:effo:fim3:novel:unclassifiedDescription')
    market = URIRef('urn:effo:fim3:novel:unclassifiedMarket')
    plan = URIRef('urn:effo:fim3:novel:unclassifiedPlan')
    transaction = URIRef('urn:effo:fim3:novel:independentActualTransaction')
    subject = URIRef('urn:effo:fim3:novel:novelResource')
    g.add((spec, E.tradingMarket, market))
    g.add((spec, E.tradingSubject, subject))
    g.add((spec, E.tradingPlan, plan))
    closure = bounded_rdfs_types(schema, g)
    assert {(spec, E.InformationContent), (market, E.Market),
            (plan, E.ActivityPlan), (subject, E.Entity)} <= closure
    assert (spec, E.MarketTransaction) not in closure
    assert (plan, E.MarketTransaction) not in closure
    assert (transaction, E.MarketTransaction) not in closure
    # Only an EXPLICIT association with a separately identified actual event entails its type.
    g.add((spec, E.tradingTransaction, transaction))
    closure = bounded_rdfs_types(schema, g)
    assert (transaction, E.MarketTransaction) in closure
    assert (transaction, E.EconomicActivity) in closure
    assert (transaction, E.SettlementActivity) not in closure


@pytest.mark.parametrize('predicate,old,new', [
    (E.tradingMarket, F.secondaryMarket, F.primaryMarket),
    (E.tradingContext, F.secondaryContext, F.primaryContext),
    (E.tradingTransaction, F.secondaryTransaction, F.primaryTransaction),
], ids=['different-market','different-context','different-event'])
def test_mutating_market_context_or_transaction_breaks_relevant_join(finance, predicate, old, new):
    graph = copy_graph(finance)
    graph.remove((T.secondaryBondTrading, predicate, old))
    graph.add((T.secondaryBondTrading, predicate, new))
    assert (T.secondaryBondTrading, F.secondaryTransaction) not in rows(graph, ACTUAL_TRADE_JOIN)
    assert (T.primaryBondTrading, F.primaryTransaction) in rows(graph, ACTUAL_TRADE_JOIN)


@pytest.mark.parametrize('predicate,old,new', [
    (E.tradingSource, F.dealerReport, F.pricingStudy),
    (E.tradingProposition, F.reportedQuoteClaim, F.modelValueClaim),
], ids=['misattributed-source','different-proposition'])
def test_source_or_proposition_mutation_breaks_epistemic_join(finance, predicate, old, new):
    graph = copy_graph(finance)
    graph.remove((T.secondaryBondTrading, predicate, old))
    graph.add((T.secondaryBondTrading, predicate, new))
    assert (T.secondaryBondTrading, F.reportedQuoteClaim, F.dealerReport) not in rows(graph, EVIDENCE_JOIN)
    assert (T.competingMarketAccount, F.modelValueClaim, F.pricingStudy) in rows(graph, EVIDENCE_JOIN)


def test_quote_source_or_context_mutations_break_quote_join(finance):
    source_changed = copy_graph(finance)
    source_changed.remove((T.secondaryBondTrading, E.tradingSource, F.dealerReport))
    source_changed.add((T.secondaryBondTrading, E.tradingSource, F.pricingStudy))
    assert (T.secondaryBondTrading, F.dealerQuote) not in rows(source_changed, QUOTE_SOURCE_CONTEXT_JOIN)
    context_changed = copy_graph(finance)
    context_changed.remove((T.secondaryBondTrading, E.tradingContext, F.secondaryContext))
    context_changed.add((T.secondaryBondTrading, E.tradingContext, F.primaryContext))
    assert (T.secondaryBondTrading, F.dealerQuote) not in rows(context_changed, QUOTE_SOURCE_CONTEXT_JOIN)


def test_renaming_unknown_nonfinancial_subject_is_schema_independent(unseen, schema):
    renamed = copy_graph(unseen)
    new_subject = URIRef('urn:new-science:2028:access-entitlement')
    renamed.remove((W.fieldAccessTrading, E.tradingSubject, W.fieldAccess))
    renamed.add((W.fieldAccessTrading, E.tradingSubject, new_subject))
    assert (W.fieldAccessTrading, new_subject, W.fieldExchangeMarket) in rows(renamed, MARKET_SUBJECT_JOIN)
    closure = bounded_rdfs_types(schema, renamed)
    assert (new_subject, E.Entity) in closure
    assert (new_subject, E.FinancialInstrument) not in closure
    assert (W.communityCertificateTrading, U.exchange) in rows(renamed, ACTUAL_TRADE_JOIN)


def test_unrelated_external_domain_extension_is_conservative(finance, schema):
    baseline = rows(finance, ACTUAL_TRADE_JOIN)
    graph = copy_graph(finance)
    new_ns = Namespace('urn:unknown:2029:marine:')
    graph.add((new_ns.newPaper, RDF.type, new_ns.ExperimentalTheory))
    graph.add((new_ns.claim, new_ns.discusses, new_ns.seaTemperature))
    assert rows(graph, ACTUAL_TRADE_JOIN) == baseline
    assert (new_ns.newPaper, E.MarketTransaction) not in bounded_rdfs_types(schema, graph)


def test_optional_review_is_targeted_and_not_global():
    review = load(REVIEW)
    assert (P.TradingReviewShape, RDF.type, SH.NodeShape) in review
    assert (P.TradingReviewShape, SH.targetClass, P.ReadyForTradingReview) in review
    assert not list(review.triples((None, SH.targetClass, E.MarketTradingSpecification)))
    queries = [str(x) for x in review.objects(None, SH.select)]
    assert len(queries) == 3
    assert all('FILTER NOT EXISTS' in q and 'VALUES' not in q for q in queries)
    for q in queries:
        # Verify SHACL substitution token appears and no unsupported VALUES syntax is used.
        assert '$this' in q


def validate_review(data: Graph) -> bool:
    # CI pins pyshacl; avoid importorskip because strict regression prohibits skipped tests.
    from pyshacl import validate
    valid, _report, _text = validate(data_graph=data, shacl_graph=load(REVIEW),
                                      inference='none', advanced=True, abort_on_first=False)
    return bool(valid)


def test_shacl_review_accepts_synthetic_finance_and_unseen(finance, unseen):
    assert validate_review(finance)
    assert validate_review(unseen)


def test_shacl_review_flags_wrong_selected_source_but_not_unselected_records(finance):
    graph = copy_graph(finance)
    graph.remove((T.secondaryTradeReview, P.source, F.dealerReport))
    graph.add((T.secondaryTradeReview, P.source, F.pricingStudy))
    assert not validate_review(graph)
    graph.remove((T.secondaryTradeReview, RDF.type, P.ReadyForTradingReview))
    assert validate_review(graph)


def test_shacl_review_flags_wrong_market_or_subject(finance):
    for key, old, new in [(P.market, F.secondaryMarket, F.primaryMarket),
                          (P.subject, F.bond, F.share)]:
        graph = copy_graph(finance)
        graph.remove((T.secondaryTradeReview, key, old))
        graph.add((T.secondaryTradeReview, key, new))
        assert not validate_review(graph)


def test_shacl_review_flags_wrong_selected_transaction(finance):
    graph = copy_graph(finance)
    graph.remove((T.secondaryTradeReview, P.transaction, F.secondaryTransaction))
    graph.add((T.secondaryTradeReview, P.transaction, F.primaryTransaction))
    assert not validate_review(graph)


def test_incomplete_unreviewed_specification_remains_admissible(unseen):
    graph = copy_graph(unseen)
    graph.add((W.newModelOnly, E.tradingModel, W.fieldModel))
    assert not list(graph.objects(W.newModelOnly, E.tradingTransaction))
    assert validate_review(graph)


def test_review_sparql_directly_detects_documentary_mismatch(finance):
    """Exercise review SELECT clauses directly; this is not a SHACL engine test."""
    review = load(REVIEW)
    selectors = [str(q) for q in review.objects(None, SH.select)]
    assert len(selectors) == 3
    assert all(not rows(finance, q) for q in selectors)
    cases = [
        (P.source, F.dealerReport, F.pricingStudy),
        (P.context, F.secondaryContext, F.primaryContext),
        (P.market, F.secondaryMarket, F.primaryMarket),
        (P.subject, F.bond, F.share),
        (P.transaction, F.secondaryTransaction, F.primaryTransaction),
    ]
    for predicate, old, new in cases:
        mutated = copy_graph(finance)
        mutated.remove((T.secondaryTradeReview, predicate, old))
        mutated.add((T.secondaryTradeReview, predicate, new))
        violation_results = set().union(*(rows(mutated, q) for q in selectors))
        assert (T.secondaryTradeReview,) in violation_results, predicate
