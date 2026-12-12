"""FIM5: reuse existing pricing mechanisms to connect information and trading.

The synthetic KGs are NOT real market evidence. Bounded RDFS checks below
prove only domain/range/subclass type entailments. SPARQL queries are explicit
joins, not deductions about market efficiency, empirical prices or knowledge.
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
T = Namespace('urn:effo:fim3:finance:')
W = Namespace('urn:effo:fim3:unseen:')
P = Namespace('urn:effo:fim5:finance:')
X = Namespace('urn:effo:fim5:unseen:')
R = Namespace('urn:effo:fim5:review:')

MODULE = Path('ontology/domains/financial-instruments-markets/market-information-price-formation.ttl')
REVIEW = Path('constraints/domains/financial-instruments-markets/market-information-price-formation-review.ttl')
CONTRACT = Path('docs/specifications/domains/financial-instruments-markets-fim5-competencies.json')
FIXTURE_DIR = Path('tests/fixtures/domains/financial-instruments-markets')

PROPERTIES = {
    E.pricingSubject: E.Entity,
    E.pricingTradingAccount: E.MarketTradingSpecification,
    E.pricingInformation: E.InformationContent,
    E.pricingMeasurement: E.EconomicMeasurementRecord,
    E.pricingTransaction: E.MarketTransaction,
    E.pricingSource: E.SourceVersion,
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
    out = Graph()
    out += graph
    return out


def rows(graph: Graph, query: str) -> set[tuple]:
    return {tuple(row) for row in graph.query(query)}


@pytest.fixture(scope='module')
def finance() -> Graph:
    return merge(*(FIXTURE_DIR / f'fim{i}_{name}.ttl' for i, name in (
        (1, 'instruments_and_markets'), (2, 'issuance_ownership'),
        (3, 'trading_markets'), (4, 'clearing_settlement'), (5, 'price_formation'),
    )))


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return merge(*(FIXTURE_DIR / f'fim{i}_{name}.ttl' for i, name in (
        (1, 'unseen_markets'), (2, 'unseen_issuance'),
        (3, 'unseen_trading'), (4, 'unseen_settlement'),
        (5, 'unseen_price_formation'),
    )))


@pytest.fixture(scope='module')
def schema() -> Graph:
    return merge(*contract()['reused_ontology'], MODULE)


def bounded_rdfs_types(schema_graph: Graph, data: Graph) -> set[tuple]:
    """Forward-chain simple RDFS types, not full RDFS or OWL 2 DL."""
    found = set(data.subject_objects(RDF.type))
    for subject, predicate, obj in data:
        for domain in schema_graph.objects(predicate, RDFS.domain):
            found.add((subject, domain))
        if isinstance(obj, (URIRef, BNode)):
            for target in schema_graph.objects(predicate, RDFS.range):
                found.add((obj, target))
    hierarchy = {}
    for child, parent in schema_graph.subject_objects(RDFS.subClassOf):
        if isinstance(parent, URIRef):
            hierarchy.setdefault(child, set()).add(parent)
    agenda = list(found)
    while agenda:
        subject, kind = agenda.pop()
        for parent in hierarchy.get(kind, ()):  # class hierarchy, with witness edges
            pair = (subject, parent)
            if pair not in found:
                found.add(pair)
                agenda.append(pair)
    return found


TRADE_MEASUREMENT_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?mechanism ?account ?trade ?measurement WHERE {
  ?mechanism e:pricingMarket ?market ; e:pricingSubject ?subject ;
             e:pricingTradingAccount ?account ; e:pricingTransaction ?trade ;
             e:pricingMeasurement ?measurement ; e:pricingSource ?source ;
             e:mechanismContext ?context .
  ?account e:tradingMarket ?market ; e:tradingSubject ?subject ;
           e:tradingTransaction ?trade ; e:tradingSource ?source ;
           e:tradingContext ?context .
  ?trade a e:MarketTransaction ; e:transactionMarket ?market ;
         e:activityContext ?context .
  ?measurement e:measurementSubject ?subject ; e:measurementContext ?context .
}'''

QUOTE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?mechanism ?quotation WHERE {
  ?mechanism e:pricingTradingAccount ?account ; e:pricingRepresentation ?quotation ;
             e:pricingSource ?source ; e:mechanismContext ?context .
  ?account e:tradingQuotation ?quotation ; e:tradingSource ?source ;
           e:tradingContext ?context .
}'''

SOURCE_EVIDENCE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?mechanism ?claim ?source WHERE {
  ?mechanism e:pricingSource ?source ; e:mechanismClaim ?claim .
  ?assertion a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance ?prov .
  ?prov e:sourceVersion ?source .
  ?assessment a e:EvidenceAssessment ; e:assessmentTarget ?claim ; e:hasEvidence ?evidence .
  ?evidence e:evidenceSource ?source .
}'''

MODEL_CANDIDATE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?mechanism ?candidate WHERE {
  ?mechanism e:pricingTradingAccount ?account ; e:pricingSource ?source ;
             e:mechanismContext ?context ; e:mechanismSpecification ?model ;
             e:pricingEquilibriumCandidate ?candidate .
  ?candidate e:equilibriumSpecification ?model .
  ?account e:tradingSource ?source ; e:tradingContext ?context .
  FILTER NOT EXISTS { ?mechanism e:pricingTransaction ?anyTrade . }
}'''

CROSS_STAGE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?mechanism ?clearing WHERE {
  ?mechanism e:pricingTradingAccount ?account ; e:pricingTransaction ?tx ;
             e:pricingSource ?source ; e:mechanismContext ?context .
  ?clearing e:clearingTradingAccount ?account ; e:clearingTransaction ?tx ;
            e:clearingSource ?source ; e:clearingContext ?context .
}'''


def test_contract_is_additive_and_constrained_to_reuse():
    c = contract()
    assert c['stage'] == 'FIM5'
    assert c['baseline_commit'].startswith('0759b54c')
    assert c['module'] == str(MODULE)
    assert c['optional_review'] == str(REVIEW)
    assert c['new_vocabulary']['classes'] == []
    assert {E[x] for x in c['new_vocabulary']['properties']} == set(PROPERTIES)
    assert c['replaces_existing_files'] is False
    assert len(c['competencies']) >= 16
    assert len({x['id'] for x in c['competencies']}) == len(c['competencies'])
    assert all((ROOT / p).is_file() for p in [c['module'], c['optional_review'],
           *c['fixtures'], *c['reused_fixtures'], *c['reused_ontology']])


def test_module_uses_existing_pricing_mechanism_class():
    g = load(MODULE)
    ontology = URIRef('https://w3id.org/effo/ontology/domains/financial-instruments-markets/market-information-price-formation')
    assert (ontology, RDF.type, OWL.Ontology) in g
    for source in contract()['owl_imports']:
        assert (ontology, OWL.imports, URIRef(source)) in g
    assert set(g.subjects(RDF.type, OWL.Class)) == set()
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPERTIES)
    assert not set(g.subjects(RDF.type, OWL.DatatypeProperty))
    for prop, range_type in PROPERTIES.items():
        assert (prop, RDFS.domain, E.PricingMechanismRecord) in g
        assert (prop, RDFS.range, range_type) in g
    assert not any(g.triples((None, OWL.disjointWith, None)))
    assert not any(g.triples((None, OWL.equivalentClass, None)))
    assert not any(g.triples((None, OWL.inverseOf, None)))
    assert not any(g.triples((None, OWL.propertyChainAxiom, None)))
    assert not any(g.triples((None, RDF.type, OWL.Restriction)))


def test_existing_pricing_theory_and_evidence_remain_reusable(schema: Graph):
    assert (E.PricingMechanismRecord, RDFS.subClassOf, E.EconomicMechanismRecord) in schema
    assert (E.EconomicMechanismRecord, RDFS.subClassOf, E.InformationContent) in schema
    assert (E.PricingMechanismRecord, OWL.disjointWith, E.Occurrence) in schema
    for relation in (E.mechanismClaim, E.mechanismSpecification, E.mechanismEvidence,
                     E.mechanismContext, E.competingMechanism, E.pricingMarket,
                     E.pricingResult, E.pricingEquilibriumCandidate, E.pricingAssessment):
        assert (relation, RDF.type, OWL.ObjectProperty) in schema


@pytest.mark.parametrize('entity,kind', [
    (P.untypedMechanism, E.PricingMechanismRecord),
    (P.untypedMechanism, E.EconomicMechanismRecord),
    (P.untypedMechanism, E.InformationContent),
    (P.incompleteMechanism, E.PricingMechanismRecord),
    (P.reportedPriceMeasurement, E.EconomicMeasurementRecord),
    (P.reportedPriceMeasurement, E.InformationContent),
    (P.modelEquilibriumCandidate, E.ModelEquilibriumSolution),
    (F.secondaryTransaction, E.MarketTransaction),
    (F.secondaryTransaction, E.EconomicActivity),
    (F.dealerReport, E.SourceVersion),
    (P.researchMemorandum, E.InformationContent),
    (F.bond, E.FinancialInstrument),
])
def test_bounded_rdfs_finance_entailments(schema: Graph, finance: Graph, entity, kind):
    assert (entity, kind) in bounded_rdfs_types(schema, finance)


@pytest.mark.parametrize('entity,kind', [
    (X.unfamiliarPriceIdea, E.PricingMechanismRecord),
    (X.unfamiliarPriceIdea, E.EconomicMechanismRecord),
    (X.novelHabitatCredit, E.Entity),
    (X.communityValueMeasurement, E.EconomicMeasurementRecord),
    (X.wetlandAllocationMechanism, E.PricingMechanismRecord),
    (U.exchange, E.MarketTransaction),
    (W.fieldAccessTrading, E.MarketTradingSpecification),
])
def test_bounded_rdfs_unseen_entailments(schema: Graph, unseen: Graph, entity, kind):
    assert (entity, kind) in bounded_rdfs_types(schema, unseen)


@pytest.mark.parametrize('entity,forbidden', [
    (P.theoreticalModelMechanism, E.Occurrence),
    (P.theoreticalModelMechanism, E.MarketTransaction),
    (P.theoreticalModelMechanism, E.PaymentActivity),
    (P.modelEquilibriumCandidate, E.MarketTransaction),
    (T.unmatchedOrder, E.MarketTransaction),
    (F.dealerQuote, E.MarketTransaction),
    (P.reportedPriceMeasurement, E.MarketTransaction),
])
def test_no_unwarranted_finance_entailment(schema: Graph, finance: Graph, entity, forbidden):
    # Non-entailment in this fragment is NOT an assertion that a statement is false.
    assert (entity, forbidden) not in bounded_rdfs_types(schema, finance)


@pytest.mark.parametrize('entity,forbidden', [
    (X.wetlandAllocationMechanism, E.MarketTransaction),
    (W.fieldAccessTrading, E.MarketTransaction),
    (X.unfamiliarPriceIdea, E.PaymentActivity),
    (X.novelHabitatCredit, E.FinancialInstrument),
])
def test_no_unwarranted_unseen_entailment(schema: Graph, unseen: Graph, entity, forbidden):
    assert (entity, forbidden) not in bounded_rdfs_types(schema, unseen)


def test_finance_trade_and_measurement_join(finance: Graph):
    assert rows(finance, TRADE_MEASUREMENT_JOIN) == {
        (P.reportedTradingMechanism, T.secondaryBondTrading,
         F.secondaryTransaction, P.reportedPriceMeasurement)
    }


def test_unfamiliar_trade_and_measurement_join(unseen: Graph):
    assert rows(unseen, TRADE_MEASUREMENT_JOIN) == {
        (X.cooperativePriceAccount, W.communityCertificateTrading,
         U.exchange, X.communityValueMeasurement)
    }


def test_source_attribution_is_separate_from_verification(finance: Graph, unseen: Graph):
    assert rows(finance, SOURCE_EVIDENCE_JOIN) == {
        (P.reportedTradingMechanism, F.reportedQuoteClaim, F.dealerReport),
        (P.theoreticalModelMechanism, F.modelValueClaim, F.pricingStudy),
    }
    assert (X.cooperativePriceAccount, U.favourableClaim, U.reportOne) in rows(unseen, SOURCE_EVIDENCE_JOIN)
    assert (X.wetlandAllocationMechanism, U.competingClaim, U.reportTwo) not in rows(unseen, SOURCE_EVIDENCE_JOIN)


def test_competing_theoretical_result_is_not_executed(finance: Graph):
    assert rows(finance, MODEL_CANDIDATE_JOIN) == {
        (P.theoreticalModelMechanism, P.modelEquilibriumCandidate)
    }
    assert (P.theoreticalModelMechanism, E.competingMechanism, P.reportedTradingMechanism) in finance
    assert not list(finance.objects(P.theoreticalModelMechanism, E.pricingTransaction))
    assert not list(finance.objects(P.theoreticalModelMechanism, E.pricingMeasurement))


def test_quote_join_keeps_quotation_distinct_from_trade(finance: Graph, unseen: Graph):
    assert (P.reportedTradingMechanism, F.dealerQuote) in rows(finance, QUOTE_JOIN)
    assert (P.theoreticalModelMechanism, T.indicativeQuotation) in rows(finance, QUOTE_JOIN)
    assert (X.cooperativePriceAccount, W.proposedExchangeTerms) in rows(unseen, QUOTE_JOIN)
    assert (X.wetlandAllocationMechanism, W.fieldQuote) in rows(unseen, QUOTE_JOIN)


def test_fim4_clearing_is_only_an_explicit_cross_stage_link(finance: Graph, unseen: Graph):
    assert (P.reportedTradingMechanism, URIRef('urn:effo:fim4:finance:secondarySettlementSpecification')) in rows(finance, CROSS_STAGE_JOIN)
    assert (X.cooperativePriceAccount, URIRef('urn:effo:fim4:unseen:cooperativeSettlement')) in rows(unseen, CROSS_STAGE_JOIN)
    assert P.theoreticalModelMechanism not in {row[0] for row in rows(finance, CROSS_STAGE_JOIN)}
    assert X.wetlandAllocationMechanism not in {row[0] for row in rows(unseen, CROSS_STAGE_JOIN)}


@pytest.mark.parametrize('triple', [
    (P.reportedTradingMechanism, E.pricingSource, F.dealerReport),
    (P.reportedTradingMechanism, E.mechanismContext, F.secondaryContext),
    (P.reportedTradingMechanism, E.pricingMeasurement, P.reportedPriceMeasurement),
    (P.reportedPriceMeasurement, E.measurementSubject, F.bond),
    (P.reportedPriceMeasurement, E.measurementContext, F.secondaryContext),
    (T.secondaryBondTrading, E.tradingSource, F.dealerReport),
    (T.secondaryBondTrading, E.tradingTransaction, F.secondaryTransaction),
    (F.secondaryTransaction, E.activityContext, F.secondaryContext),
    (F.secondaryTransaction, E.transactionMarket, F.secondaryMarket),
])
def test_trade_join_sensitive_to_independent_correspondences(finance: Graph, triple):
    mutated = clone(finance)
    assert triple in mutated
    mutated.remove(triple)
    assert rows(mutated, TRADE_MEASUREMENT_JOIN) == set()
    assert rows(finance, TRADE_MEASUREMENT_JOIN)  # module-scoped mutation


@pytest.mark.parametrize('triple', [
    (P.reportedTradingMechanism, E.pricingRepresentation, F.dealerQuote),
    (T.secondaryBondTrading, E.tradingQuotation, F.dealerQuote),
    (T.secondaryBondTrading, E.tradingContext, F.secondaryContext),
])
def test_quote_join_requires_explicit_matching_triples(finance: Graph, triple):
    altered = clone(finance)
    altered.remove(triple)
    assert (P.reportedTradingMechanism, F.dealerQuote) not in rows(altered, QUOTE_JOIN)
    # The independently asserted trade is not erased by a missing quote.
    assert (F.secondaryTransaction, RDF.type, E.MarketTransaction) in altered


@pytest.mark.parametrize('triple', [
    (P.reportedTradingMechanism, E.mechanismClaim, F.reportedQuoteClaim),
    (F.quoteAssertion, E.hasProvenance, F.dealerTrail),
    (F.dealerTrail, E.sourceVersion, F.dealerReport),
    (F.dealerEvidence, E.evidenceSource, F.dealerReport),
    (F.quoteAssessment, E.hasEvidence, F.dealerEvidence),
])
def test_documentary_evidence_join_is_sensitive_to_provenance(finance: Graph, triple):
    altered = clone(finance)
    altered.remove(triple)
    assert (P.reportedTradingMechanism, F.reportedQuoteClaim, F.dealerReport) not in rows(altered, SOURCE_EVIDENCE_JOIN)
    assert (P.theoreticalModelMechanism, F.modelValueClaim, F.pricingStudy) in rows(altered, SOURCE_EVIDENCE_JOIN)


def test_unseen_prospective_mechanism_requires_no_execution(unseen: Graph):
    assert not list(unseen.objects(X.wetlandAllocationMechanism, E.pricingTransaction))
    assert not list(unseen.objects(X.wetlandAllocationMechanism, E.pricingMeasurement))
    assert (X.wetlandAllocationMechanism, W.fieldQuote) in rows(unseen, QUOTE_JOIN)
    assert (X.wetlandAllocationMechanism, E.pricingSubject, W.fieldAccess) in unseen


def test_unfamiliar_record_survives_novel_external_facts(unseen: Graph):
    original = rows(unseen, TRADE_MEASUREMENT_JOIN)
    g = clone(unseen)
    novelty = Namespace('urn:effo:fim5:novel-research:')
    g.add((novelty.unknownPriceProcess, E.pricingSubject, novelty.newEcologicalAsset))
    g.add((novelty.unknownPriceProcess, E.pricingInformation, novelty.unreviewedPaper))
    g.add((novelty.unreviewedPaper, RDF.type, novelty.NewResearchOutput))
    assert rows(g, TRADE_MEASUREMENT_JOIN) == original


def test_review_is_opt_in_and_has_valid_sparql_syntax(finance: Graph):
    shapes = load(REVIEW)
    assert (R.PriceFormationReviewShape, SH.targetClass, R.ReadyForPriceFormationReview) in shapes
    assert not list(shapes.triples((None, SH.targetSubjectsOf, None)))
    assert not list(shapes.triples((None, SH.targetObjectsOf, None)))
    queries = [str(shapes.value(node, SH.select)) for node in shapes.objects(R.PriceFormationReviewShape, SH.sparql)]
    assert len(queries) == 4
    assert all('VALUES ' not in q.upper() for q in queries)
    for query in queries:
        assert not rows(finance, query.replace('$this', '?this'))


@pytest.mark.parametrize('triple', [
    (P.reportedTradingMechanism, E.pricingSource, F.dealerReport),
    (P.reportedTradingMechanism, E.pricingSubject, F.bond),
    (P.reportedTradingMechanism, E.pricingRepresentation, F.dealerQuote),
    (P.reportedTradingMechanism, E.pricingMeasurement, P.reportedPriceMeasurement),
    (P.reportedTradingMechanism, E.pricingTransaction, F.secondaryTransaction),
    (F.quoteAssertion, E.assertsContent, F.reportedQuoteClaim),
])
def test_review_detects_selected_mismatches_without_truth_claim(finance: Graph, triple):
    altered = clone(finance)
    altered.remove(triple)
    shapes = load(REVIEW)
    queries = [str(shapes.value(node, SH.select)) for node in shapes.objects(R.PriceFormationReviewShape, SH.sparql)]
    assert any((P.reportedPriceReview,) in rows(altered, q.replace('$this', '?this')) for q in queries)


def test_review_does_not_target_unselected_theoretical_records(finance: Graph):
    altered = clone(finance)
    altered.remove((P.theoreticalModelMechanism, E.pricingSource, F.pricingStudy))
    shapes = load(REVIEW)
    for node in shapes.objects(R.PriceFormationReviewShape, SH.sparql):
        query = str(shapes.value(node, SH.select)).replace('$this', '?this')
        assert not rows(altered, query)


def test_pyshacl_finance_optional_quality_review(finance: Graph):
    pyshacl = pytest.importorskip('pyshacl')
    conforms, _, report = pyshacl.validate(finance, shacl_graph=load(REVIEW), inference='none')
    assert conforms, report


def test_pyshacl_unseen_optional_quality_review(unseen: Graph):
    pyshacl = pytest.importorskip('pyshacl')
    conforms, _, report = pyshacl.validate(unseen, shacl_graph=load(REVIEW), inference='none')
    assert conforms, report


def test_pyshacl_selected_violation_does_not_invalidate_other_claims(finance: Graph):
    pyshacl = pytest.importorskip('pyshacl')
    altered = clone(finance)
    altered.remove((P.reportedPriceMeasurement, E.measurementContext, F.secondaryContext))
    conforms, _, _ = pyshacl.validate(altered, shacl_graph=load(REVIEW), inference='none')
    assert not conforms
    assert (P.theoreticalModelMechanism, RDF.type, E.PricingMechanismRecord) in altered


def test_review_queries_accept_selected_unfamiliar_market_without_payment(unseen: Graph):
    shapes = load(REVIEW)
    for query_node in shapes.objects(R.PriceFormationReviewShape, SH.sparql):
        query = str(shapes.value(query_node, SH.select)).replace('$this', '?this')
        assert not rows(unseen, query)
    assert not list(unseen.objects(X.cooperativePriceAccount, E.pricingPayment))
    assert not list(unseen.objects(X.wetlandAllocationMechanism, E.pricingTransaction))


def test_unfamiliar_review_source_change_is_documentary_failure_only(unseen: Graph):
    altered = clone(unseen)
    altered.remove((X.cooperativePriceAccount, E.pricingSource, U.reportOne))
    shapes = load(REVIEW)
    queries = [str(shapes.value(node, SH.select)).replace('$this', '?this')
               for node in shapes.objects(R.PriceFormationReviewShape, SH.sparql)]
    assert any((X.communityPriceReview,) in rows(altered, query) for query in queries)
    assert (X.cooperativePriceAccount, RDF.type, E.PricingMechanismRecord) in altered
    assert (U.exchange, RDF.type, E.MarketTransaction) in altered
