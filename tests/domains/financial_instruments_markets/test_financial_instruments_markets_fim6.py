"""FIM6: cross-domain reuse, finite RDFS entailment and epistemic boundaries.

Synthetic fixtures are illustrative knowledge graphs, NOT a populated EFFO
ontology or authenticated real-world financial data. SPARQL results witness
explicit joins; type closure proves only the selected RDFS fragment. Neither
implies market efficacy, model validity, observed prices, discharge or truth.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fim1:finance:')
M = Namespace('urn:effo:fim2:finance:')
T = Namespace('urn:effo:fim3:finance:')
S = Namespace('urn:effo:fim4:finance:')
P = Namespace('urn:effo:fim5:finance:')
Q = Namespace('urn:effo:fim6:finance:')
U = Namespace('urn:effo:fim1:unseen:')
W = Namespace('urn:effo:fim3:unseen:')
Z = Namespace('urn:effo:fim4:unseen:')
X = Namespace('urn:effo:fim5:unseen:')
V = Namespace('urn:effo:fim6:unseen:')
PROFILE = Path('ontology/profiles/effo-financial-instruments-markets.ttl')
CONTRACT = Path('docs/specifications/domains/financial-instruments-markets-fim6-acceptance.json')
FOLDER = Path('tests/fixtures/domains/financial-instruments-markets')
FINANCE = (
    'fim1_instruments_and_markets.ttl',
    'fim2_issuance_ownership.ttl',
    'fim3_trading_markets.ttl',
    'fim4_clearing_settlement.ttl',
    'fim5_price_formation.ttl',
    'fim6_cross_domain_markets.ttl',
)
UNSEEN = (
    'fim1_unseen_markets.ttl',
    'fim2_unseen_issuance.ttl',
    'fim3_unseen_trading.ttl',
    'fim4_unseen_settlement.ttl',
    'fim5_unseen_price_formation.ttl',
    'fim6_unseen_cross_domain.ttl',
)


def contract() -> dict:
    return json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))


def parse(path: Path | str) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def collect(paths) -> Graph:
    graph = Graph()
    for path in paths:
        graph += parse(path)
    return graph


def clone(source: Graph) -> Graph:
    result = Graph()
    result += source
    return result


def query_rows(graph: Graph, query: str) -> set[tuple]:
    return {tuple(row) for row in graph.query(query)}


def rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """Bounded type closure: RDF types, RDFS domain/range and named superclass.

    This is not the full RDFS entailment regime, OWL 2 DL, a rules engine, or
    a mechanism to prove that absent classifications are false.
    """
    known = set(data.subject_objects(RDF.type))
    parent = {}
    for child, superclass in schema.subject_objects(RDFS.subClassOf):
        if isinstance(superclass, URIRef):
            parent.setdefault(child, set()).add(superclass)
    for subject, property_, object_ in data:
        known.update((subject, cls) for cls in schema.objects(property_, RDFS.domain))
        if isinstance(object_, (URIRef, BNode)):
            known.update((object_, cls) for cls in schema.objects(property_, RDFS.range))
    agenda = list(known)
    while agenda:
        subject, cls = agenda.pop()
        for superclass in parent.get(cls, ()):
            consequence = (subject, superclass)
            if consequence not in known:
                known.add(consequence)
                agenda.append(consequence)
    return known


@pytest.fixture(scope='module')
def finance() -> Graph:
    return collect(FOLDER / name for name in FINANCE)


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return collect(FOLDER / name for name in UNSEEN)


@pytest.fixture(scope='module')
def schema() -> Graph:
    return collect(contract()['reused_ontology'])


# A *documentary join*: primary and secondary contexts and sources are
# deliberately separate. It is not an OWL property chain, a proof of legal
# issuance or a financial accounting verification.
FINANCE_ALIGNMENT = '''PREFIX e: <https://w3id.org/effo/>
PREFIX q: <urn:effo:fim6:finance:>
SELECT DISTINCT ?case ?bond ?issue ?trading ?pricing ?clearing ?statement
                ?liquidity ?allocation ?valuation ?network WHERE {
  ?case q:instrument ?bond ; q:issuer ?issuer ; q:issuance ?issue ;
        q:trading ?trading ; q:pricing ?pricing ; q:clearing ?clearing ;
        q:statement ?statement ; q:liquidity ?liquidity ;
        q:allocation ?allocation ; q:valuation ?valuation ; q:network ?network ;
        q:primarySource ?primarySource ; q:secondarySource ?secondarySource ;
        q:primaryContext ?primaryContext ; q:secondaryContext ?secondaryContext .
  ?issue a e:InstrumentIssuanceSpecification ; e:issuanceInstrument ?bond ;
         e:issuanceOriginator ?issuer ; e:issuancePosition ?issuerPosition ;
         e:issuanceContext ?primaryContext ; e:issuanceSource ?primarySource ;
         e:issuanceRelatedActivity ?primaryTransaction .
  ?primaryTransaction a e:MarketTransaction ; e:activityContext ?primaryContext .
  ?trading a e:MarketTradingSpecification ; e:tradingSubject ?bond ;
           e:tradingMarket ?secondaryMarket ; e:tradingContext ?secondaryContext ;
           e:tradingSource ?secondarySource ; e:tradingTransaction ?secondaryTransaction .
  ?secondaryTransaction a e:MarketTransaction ;
                        e:transactionMarket ?secondaryMarket ;
                        e:activityContext ?secondaryContext .
  FILTER (?primaryTransaction != ?secondaryTransaction)
  ?pricing a e:PricingMechanismRecord ; e:pricingSubject ?bond ;
           e:pricingTradingAccount ?trading ; e:pricingTransaction ?secondaryTransaction ;
           e:pricingSource ?secondarySource ; e:mechanismContext ?secondaryContext .
  ?clearing a e:ClearingSettlementSpecification ; e:clearingSubject ?bond ;
            e:clearingTradingAccount ?trading ; e:clearingTransaction ?secondaryTransaction ;
            e:clearingContext ?secondaryContext ; e:clearingSource ?secondarySource .
  ?liquidity a e:FundingLiquidityScenarioSpecification ;
             e:liquidityScenarioSubject ?issuer ; e:liquidityScenarioComposition ?composition ;
             e:liquidityScenarioContext ?primaryContext ;
             e:liquidityScenarioSource ?primarySource .
  ?composition e:positionCompositionSubject ?issuer ;
               e:positionCompositionPosition ?issuerPosition ;
               e:positionCompositionMeasurement ?measurement ;
               e:positionCompositionContext ?primaryContext ;
               e:positionCompositionSource ?primarySource .
  ?issuerPosition e:positionObligation ?obligation ; e:positionInstrument ?bond .
  ?measurement a e:StockMeasurement ; e:measurementSubject ?issuerPosition ;
               e:measurementContext ?primaryContext .
  ?statement a e:AccountingFinancialStatement ; e:accountingFinancialStatementSource ?primarySource ;
             e:accountingFinancialStatementLine ?line .
  ?line e:accountingStatementLineMeasurement ?measurement .
  ?allocation a e:ResourceAllocationSpecification ;
              e:allocationSource ?issuerPosition ; e:allocationContext ?primaryContext .
  ?valuation a e:ValuationScenarioSpecification ; e:scenarioSubject ?issuer ;
             e:scenarioFinancing ?allocation ; e:scenarioContext ?primaryContext ;
             e:scenarioSource ?primarySource .
  ?network a e:FinancialNetworkSnapshot ; e:financialNetworkSnapshotMember ?issuer ;
           e:financialNetworkSnapshotSource ?primarySource ; e:financialNetworkSnapshotEntry ?entry .
  ?entry e:financialNetworkLiabilityEntryDebtor ?issuer ; e:financialNetworkLiabilityEntryObligation ?obligation ;
         e:financialNetworkLiabilityEntrySource ?primarySource .
}'''


SOURCE_EVIDENCE_ALIGNMENT = '''PREFIX e: <https://w3id.org/effo/>
PREFIX q: <urn:effo:fim6:finance:>
SELECT DISTINCT ?case ?issuanceClaim ?pricingClaim WHERE {
 ?case q:issuance ?issue ; q:pricing ?pricing ;
       q:primarySource ?sourceA ; q:secondarySource ?sourceB .
 ?issue e:issuanceSource ?sourceA ; e:issuanceProposition ?issuanceClaim .
 ?pricing e:pricingSource ?sourceB ; e:mechanismClaim ?pricingClaim .
 ?assertionA a e:AssertionRecord ; e:assertsContent ?issuanceClaim ;
             e:hasProvenance ?provenanceA .
 ?provenanceA e:sourceVersion ?sourceA .
 ?assertionB a e:AssertionRecord ; e:assertsContent ?pricingClaim ;
             e:hasProvenance ?provenanceB .
 ?provenanceB e:sourceVersion ?sourceB .
 ?assessmentA a e:EvidenceAssessment ; e:assessmentTarget ?issuanceClaim ;
              e:hasEvidence ?evidenceA .
 ?evidenceA e:evidenceSource ?sourceA .
 ?assessmentB a e:EvidenceAssessment ; e:assessmentTarget ?pricingClaim ;
              e:hasEvidence ?evidenceB .
 ?evidenceB e:evidenceSource ?sourceB .
}'''


UNSEEN_ALIGNMENT = '''PREFIX e: <https://w3id.org/effo/>
PREFIX q: <urn:effo:fim6:unseen:>
SELECT DISTINCT ?case ?subject ?trading ?clearing ?pricing ?allocation ?valuation WHERE {
 ?case q:subject ?subject ; q:trading ?trading ;
       q:clearing ?clearing ; q:pricing ?pricing ;
       q:allocation ?allocation ; q:valuation ?valuation ;
       q:context ?context ; q:source ?source .
 ?trading a e:MarketTradingSpecification ; e:tradingSubject ?subject ;
          e:tradingContext ?context ; e:tradingSource ?source .
 ?clearing a e:ClearingSettlementSpecification ; e:clearingSubject ?subject ;
           e:clearingTradingAccount ?trading ;
           e:clearingContext ?context ; e:clearingSource ?source .
 ?pricing a e:PricingMechanismRecord ; e:pricingSubject ?subject ;
          e:pricingTradingAccount ?trading ;
          e:mechanismContext ?context ; e:pricingSource ?source .
 ?allocation a e:ResourceAllocationSpecification ; e:allocationSource ?subject ;
             e:allocationContext ?context .
 ?valuation a e:ValuationScenarioSpecification ; e:scenarioSubject ?subject ;
            e:scenarioFinancing ?allocation ; e:scenarioSource ?source ;
            e:scenarioContext ?context .
}'''


PROPOSED_UNSEEN_ALIGNMENT = '''PREFIX e: <https://w3id.org/effo/>
PREFIX q: <urn:effo:fim6:unseen:>
SELECT DISTINCT ?case ?subject ?trading ?pricing WHERE {
 ?case q:subject ?subject ; q:trading ?trading ; q:pricing ?pricing ;
       q:context ?context ; q:source ?source .
 ?trading e:tradingSubject ?subject ; e:tradingSource ?source ;
          e:tradingContext ?context .
 ?pricing e:pricingSubject ?subject ; e:pricingTradingAccount ?trading ;
          e:pricingSource ?source ; e:mechanismContext ?context .
 FILTER NOT EXISTS { ?trading e:tradingTransaction ?trade . }
}'''


def test_contract_has_only_imports_and_acceptance():
    c = contract()
    assert c['stage'] == 'FIM6' and c['stage_kind'] == 'cross-domain-integration'
    assert c['baseline_commit'].startswith('6e3c21a5')
    assert c['ontology_profile'] == str(PROFILE)
    assert c['new_vocabulary'] == {'classes': [], 'properties': [], 'individuals': []}
    assert c['new_axioms'] == 'none beyond OWL import and ontology metadata'
    assert c['replaces_existing_files'] is False
    assert len(c['competencies']) >= 16
    assert len({x['id'] for x in c['competencies']}) == len(c['competencies'])
    assert c['instance_graphs'] == [str(FOLDER / FINANCE[-1]), str(FOLDER / UNSEEN[-1])]
    required = (c['instance_graphs'] + c['reused_graphs'] + c['reused_ontology'] +
                [c['ontology_profile']])
    assert all((ROOT / path).is_file() for path in required)


def test_profile_is_import_only_and_not_a_global_requirement():
    g = parse(PROFILE)
    name = URIRef('https://w3id.org/effo/ontology/profiles/effo-financial-instruments-markets')
    c = contract()
    assert (name, RDF.type, OWL.Ontology) in g
    assert set(g.objects(name, OWL.imports)) == {URIRef(x) for x in c['profile_imports']}
    assert len(c['profile_imports']) == 4
    assert {x for x in g.subjects(RDF.type, OWL.Class)} == set()
    assert {x for x in g.subjects(RDF.type, OWL.ObjectProperty)} == set()
    assert {x for x in g.subjects(RDF.type, OWL.DatatypeProperty)} == set()
    for forbidden in (OWL.disjointWith, OWL.equivalentClass, OWL.sameAs,
                      OWL.equivalentProperty, OWL.propertyChainAxiom, RDFS.subClassOf,
                      RDFS.subPropertyOf, RDFS.domain, RDFS.range):
        assert not list(g.triples((None, forbidden, None)))
    assert not list(g.subjects(RDF.type, OWL.Restriction))
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))


def test_reused_core_and_domain_semantics_present(schema):
    for cls in (E.InstrumentIssuanceSpecification, E.MarketTradingSpecification,
                E.ClearingSettlementSpecification, E.PricingMechanismRecord,
                E.PositionCompositionSpecification, E.FundingLiquidityScenarioSpecification,
                E.AccountingFinancialStatement, E.ResourceAllocationSpecification,
                E.ValuationScenarioSpecification, E.FinancialNetworkSnapshot,
                E.EvidenceAssessment, E.ModelSpecification):
        assert (cls, RDF.type, OWL.Class) in schema, cls
    for prop in (E.issuanceInstrument, E.tradingTransaction, E.clearingTransaction,
                 E.pricingTradingAccount, E.scenarioFinancing,
                 E.accountingFinancialStatementLine, E.liquidityScenarioComposition,
                 E.financialNetworkLiabilityEntryObligation, E.mechanismEvidence):
        assert (prop, RDF.type, OWL.ObjectProperty) in schema, prop


@pytest.mark.parametrize('node,kind', [
    (Q.fundingScenario, E.FundingLiquidityScenarioSpecification),
    (Q.fundingScenario, E.InformationContent),
    (Q.fundingComposition, E.PositionCompositionSpecification),
    (Q.issuerStatement, E.AccountingFinancialStatement),
    (Q.issuerStatement, E.InformationContent),
    (Q.bondLiabilityLine, E.AccountingStatementLine),
    (Q.bondLiabilityMeasurement, E.MonetaryMeasurement),
    (Q.bondLiabilityMeasurement, E.EconomicMeasurementRecord),
    (Q.conditionalAllocation, E.ResourceAllocationSpecification),
    (Q.issuerValuationScenario, E.ValuationScenarioSpecification),
    (Q.issuerLiabilityNetwork, E.FinancialNetworkSnapshot),
    (Q.issuerDebtEntry, E.FinancialNetworkLiabilityEntry),
    (Q.inferredAccountingRecord, E.AccountingFinancialStatement),
    (Q.inferredAllocation, E.ResourceAllocationSpecification),
    (Q.inferredNetwork, E.FinancialNetworkSnapshot),
    (Q.inferredLiquidity, E.FundingLiquidityScenarioSpecification),
    (Q.inferredPricing, E.PricingMechanismRecord),
    (Q.inferredPricing, E.EconomicMechanismRecord),
    (F.bond, E.DebtInstrument),
    (F.secondaryTransaction, E.MarketTransaction),
    (P.reportedTradingMechanism, E.PricingMechanismRecord),
])
def test_finance_rdfs_type_witnesses(schema, finance, node, kind):
    assert (node, kind) in rdfs_types(schema, finance)


@pytest.mark.parametrize('node,kind', [
    (V.restorationAllocation, E.ResourceAllocationSpecification),
    (V.restorationValuation, E.ValuationScenarioSpecification),
    (V.previouslyUnseenValuation, E.ValuationScenarioSpecification),
    (V.previouslyUnseenValuation, E.InformationContent),
    (V.newDomainPricingAccount, E.PricingMechanismRecord),
    (V.newDomainPricingAccount, E.EconomicMechanismRecord),
    (X.wetlandAllocationMechanism, E.PricingMechanismRecord),
    (U.communityCertificate, E.FinancialInstrument),
    (W.fieldAccessTrading, E.MarketTradingSpecification),
])
def test_unseen_rdfs_type_witnesses(schema, unseen, node, kind):
    assert (node, kind) in rdfs_types(schema, unseen)


def test_multi_domain_finance_join_requires_real_relationships(finance):
    assert query_rows(finance, FINANCE_ALIGNMENT) == {(
        Q.integratedCase, F.bond, M.issueBond, T.secondaryBondTrading,
        P.reportedTradingMechanism, S.secondarySettlementSpecification,
        Q.issuerStatement, Q.fundingScenario, Q.conditionalAllocation,
        Q.issuerValuationScenario, Q.issuerLiabilityNetwork,
    )}


def test_distinct_primary_and_secondary_contexts_are_not_equated(finance):
    assert (Q.integratedCase, Q.primaryContext, F.primaryContext) in finance
    assert (Q.integratedCase, Q.secondaryContext, F.secondaryContext) in finance
    assert F.primaryContext != F.secondaryContext
    assert F.issuerReport != F.dealerReport
    assert not list(finance.triples((None, OWL.sameAs, None)))
    assert (F.primaryTransaction, RDF.type, E.MarketTransaction) in finance
    assert (F.secondaryTransaction, RDF.type, E.MarketTransaction) in finance


def test_two_source_evidence_alignment_preserves_attribution(finance):
    assert query_rows(finance, SOURCE_EVIDENCE_ALIGNMENT) == {
        (Q.integratedCase, M.bondIssuanceClaim, F.reportedQuoteClaim)
    }
    assert (F.quoteAssessment, E.assessmentConclusion, E.Inconclusive) in finance
    assert (M.bondIssuanceAssessment, E.assessmentConclusion, E.Inconclusive) in finance


@pytest.mark.parametrize('subject,predicate,object_', [
    (Q.integratedCase, Q.primarySource, F.issuerReport),
    (Q.integratedCase, Q.secondarySource, F.dealerReport),
    (Q.integratedCase, Q.primaryContext, F.primaryContext),
    (Q.integratedCase, Q.secondaryContext, F.secondaryContext),
    (M.issueBond, E.issuancePosition, F.issuerBondLiability),
    (T.secondaryBondTrading, E.tradingTransaction, F.secondaryTransaction),
    (P.reportedTradingMechanism, E.pricingTradingAccount, T.secondaryBondTrading),
    (S.secondarySettlementSpecification, E.clearingSource, F.dealerReport),
    (Q.fundingComposition, E.positionCompositionMeasurement, Q.bondLiabilityMeasurement),
    (Q.bondLiabilityLine, E.accountingStatementLineMeasurement, Q.bondLiabilityMeasurement),
    (Q.conditionalAllocation, E.allocationContext, F.primaryContext),
    (Q.issuerValuationScenario, E.scenarioFinancing, Q.conditionalAllocation),
    (Q.issuerLiabilityNetwork, E.financialNetworkSnapshotSource, F.issuerReport),
    (Q.issuerDebtEntry, E.financialNetworkLiabilityEntryObligation, F.issuerDebt),
])
def test_finance_alignment_mutations_break_witness(finance, subject, predicate, object_):
    changed = clone(finance)
    assert (subject, predicate, object_) in changed
    changed.remove((subject, predicate, object_))
    assert query_rows(changed, FINANCE_ALIGNMENT) == set()
    assert query_rows(finance, FINANCE_ALIGNMENT)  # do not mutate shared fixture


@pytest.mark.parametrize('subject,predicate,object_', [
    (M.bondIssuanceAssertion, E.assertsContent, M.bondIssuanceClaim),
    (M.bondIssuanceProvenance, E.sourceVersion, F.issuerReport),
    (F.dealerTrail, E.sourceVersion, F.dealerReport),
    (F.dealerEvidence, E.evidenceSource, F.dealerReport),
])
def test_finance_source_and_evidence_mutations_break_witness(finance, subject, predicate, object_):
    changed = clone(finance)
    assert (subject, predicate, object_) in changed
    changed.remove((subject, predicate, object_))
    assert not query_rows(changed, SOURCE_EVIDENCE_ALIGNMENT)


def test_unseen_cooperative_joins_without_monetary_assumptions(unseen):
    assert query_rows(unseen, UNSEEN_ALIGNMENT) == {(
        V.communityCase, U.communityCertificate, W.communityCertificateTrading,
        Z.cooperativeSettlement, X.cooperativePriceAccount,
        V.restorationAllocation, V.restorationValuation,
    )}
    assert not list(unseen.triples((Z.cooperativeSettlement, E.clearingPayment, None)))
    assert not list(unseen.triples((V.communityCase, OWL.sameAs, None)))
    assert (V.communityCase, V.unfamiliarRelation, V.unseenEnvironmentalMechanism) in unseen


def test_unfamiliar_future_proposal_is_retained_without_executed_trade(unseen):
    results = query_rows(unseen, PROPOSED_UNSEEN_ALIGNMENT)
    assert (V.futureWetlandCase, W.fieldAccess, W.fieldAccessTrading,
            X.wetlandAllocationMechanism) in results
    assert (W.fieldAccessTrading, E.tradingTransaction, U.exchange) not in unseen
    assert (V.futureWetlandCase, V.unexpectedPredicate, V.unknownEcologicalPathway) in unseen


@pytest.mark.parametrize('subject,predicate,object_', [
    (V.communityCase, V.source, U.reportOne),
    (V.communityCase, V.context, U.seasonalContext),
    (X.cooperativePriceAccount, E.pricingTradingAccount, W.communityCertificateTrading),
    (Z.cooperativeSettlement, E.clearingSource, U.reportOne),
    (V.restorationValuation, E.scenarioFinancing, V.restorationAllocation),
])
def test_unseen_alignment_mutations_break_witness(unseen, subject, predicate, object_):
    changed = clone(unseen)
    assert (subject, predicate, object_) in changed
    changed.remove((subject, predicate, object_))
    assert not query_rows(changed, UNSEEN_ALIGNMENT)


def test_graph_extensions_and_new_identifiers_do_not_break_reasoning(finance, unseen, schema):
    enlarged = clone(finance)
    other = URIRef('urn:entirely-new-domain:unfamiliar-agent')
    predicate = URIRef('urn:entirely-new-domain:new-attribute')
    enlarged.add((other, predicate, URIRef('urn:entirely-new-domain:value')))
    assert query_rows(enlarged, FINANCE_ALIGNMENT) == query_rows(finance, FINANCE_ALIGNMENT)
    renamed = clone(unseen)
    fresh = URIRef('urn:external:novel-market:valuation-description')
    for s, p, o in list(renamed.triples((V.restorationValuation, None, None))):
        renamed.remove((s, p, o))
        renamed.add((fresh, p, o))
    renamed.remove((V.communityCase, V.valuation, V.restorationValuation))
    renamed.add((V.communityCase, V.valuation, fresh))
    assert (V.communityCase, U.communityCertificate, W.communityCertificateTrading,
            Z.cooperativeSettlement, X.cooperativePriceAccount,
            V.restorationAllocation, fresh) in query_rows(renamed, UNSEEN_ALIGNMENT)
    assert (fresh, E.ValuationScenarioSpecification) in rdfs_types(schema, renamed)


def test_information_records_not_silently_realised(schema, finance, unseen):
    finance_types = rdfs_types(schema, finance)
    unseen_types = rdfs_types(schema, unseen)
    for node in (Q.fundingScenario, Q.conditionalAllocation,
                 Q.issuerValuationScenario, Q.issuerStatement,
                 Q.issuerLiabilityNetwork, P.theoreticalModelMechanism,
                 S.proposedClearing, T.unmatchedOrder):
        assert (node, E.InformationContent) in finance_types
        for realised in (E.PaymentActivity, E.SettlementActivity, E.FinancialLossEvent):
            assert (node, realised) not in finance_types
    for node in (V.futureAllocation, V.previouslyUnseenValuation,
                 X.wetlandAllocationMechanism, W.fieldAccessTrading):
        assert (node, E.InformationContent) in unseen_types
        assert (node, E.PaymentActivity) not in unseen_types
        assert (node, E.MarketTransaction) not in unseen_types
    # Open-world non-entailment probes, NOT claims of falsity.
    assert (W.fieldAccess, E.FinancialInstrument) not in unseen_types
    assert (V.futureWetlandCase, E.FinancialNetworkSnapshot) not in unseen_types


def test_knowledge_theory_reality_boundaries_are_documented():
    text = (ROOT / CONTRACT).read_text(encoding='utf-8')
    c = json.loads(text)
    for statement in ('evidence_is_not_truth', 'model_is_not_empirical_confirmation',
                      'graph_join_is_not_entailment', 'no_closed_world_falsehood',
                      'no_automatic_settlement', 'no_auto_bank_classification',
                      'new_papers_require_extraction_and_review'):
        assert statement in c['epistemic_boundaries']
