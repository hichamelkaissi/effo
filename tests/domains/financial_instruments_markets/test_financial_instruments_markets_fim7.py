"""FIM7 final acceptance: reuse, research disagreement and open-world transfer.

Synthetic datasets, not real empirical evidence. Bounded named-class RDFS
classification is not full OWL reasoning. SPARQL joins witness recorded
correspondences rather than proving a theory, causal explanation or truth.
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
T = Namespace('urn:effo:fim3:finance:')
R = Namespace('urn:effo:fim7:research:')
N = Namespace('urn:external:unseen-wetland-paper:')
CONTRACT = Path('docs/specifications/domains/financial-instruments-markets-fim7-acceptance.json')
FOLDER = Path('tests/fixtures/domains/financial-instruments-markets')
RESEARCH = FOLDER / 'fim7_research_disputes.ttl'
UNSEEN = FOLDER / 'fim7_unseen_interdisciplinary.ttl'


def parsed(path: Path | str) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def merged(paths) -> Graph:
    graph = Graph()
    for path in paths:
        graph += parsed(path)
    return graph


def copied(graph: Graph) -> Graph:
    result = Graph()
    result += graph
    return result


def rows(graph: Graph, query: str) -> set[tuple]:
    return {tuple(row) for row in graph.query(query)}


def rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """Only rdf:type plus named-class RDFS domain, range, subclass closure."""
    known = set(data.subject_objects(RDF.type))
    parents = {}
    for child, parent in schema.subject_objects(RDFS.subClassOf):
        if isinstance(parent, URIRef):
            parents.setdefault(child, set()).add(parent)
    for subject, predicate, obj in data:
        known.update((subject, c) for c in schema.objects(predicate, RDFS.domain)
                     if isinstance(c, URIRef))
        if isinstance(obj, (URIRef, BNode)):
            known.update((obj, c) for c in schema.objects(predicate, RDFS.range)
                         if isinstance(c, URIRef))
    agenda = list(known)
    while agenda:
        subject, cls = agenda.pop()
        for parent in parents.get(cls, ()):
            pair = (subject, parent)
            if pair not in known:
                known.add(pair)
                agenda.append(pair)
    return known


@pytest.fixture(scope='module')
def contract() -> dict:
    return json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def finance() -> Graph:
    return merged([FOLDER / 'fim1_instruments_and_markets.ttl',
                   FOLDER / 'fim3_trading_markets.ttl', RESEARCH])


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return parsed(UNSEEN)


@pytest.fixture(scope='module')
def schema(contract) -> Graph:
    return merged(contract['reused_ontology'])


# Source and contextual correspondence are DOCUMENTARY joins: no automatic
# causal confirmation, agreement of estimates or truth is thereby inferred.
RESEARCH_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX r: <urn:effo:fim7:research:>
SELECT DISTINCT ?case ?subject ?main ?alternative ?quote ?claim ?counterclaim WHERE {
 ?case r:subject ?subject ; r:trading ?trade ; r:mechanism ?main ;
       r:competing ?alternative ; r:context ?context ;
       r:theorySource ?sourceA ; r:comparisonSource ?sourceB ;
       r:reportedMeasurement ?quote ; r:claim ?claim ; r:counterclaim ?counterclaim .
 ?trade e:tradingSubject ?subject ; e:tradingContext ?context .
 ?main a e:PricingMechanismRecord ; e:pricingSubject ?subject ;
       e:pricingTradingAccount ?trade ; e:mechanismContext ?context ;
       e:pricingSource ?sourceA ; e:pricingMeasurement ?quote ;
       e:mechanismClaim ?claim ; e:competingMechanism ?alternative .
 ?alternative a e:PricingMechanismRecord ; e:pricingSubject ?subject ;
              e:pricingSource ?sourceB ; e:mechanismContext ?context ;
              e:mechanismClaim ?counterclaim .
 ?quote e:measurementSubject ?subject ; e:measurementContext ?context .
 ?assertionA e:assertsContent ?claim ; e:hasProvenance ?provA .
 ?provA e:sourceVersion ?sourceA .
 ?assertionB e:assertsContent ?counterclaim ; e:hasProvenance ?provB .
 ?provB e:sourceVersion ?sourceB .
 ?assessmentA e:assessmentTarget ?claim ; e:hasEvidence ?evidenceA .
 ?evidenceA e:evidenceSource ?sourceA .
 ?assessmentB e:assessmentTarget ?counterclaim ; e:hasEvidence ?evidenceB .
 ?evidenceB e:evidenceSource ?sourceB .
}'''

UNSEEN_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX n: <urn:external:unseen-wetland-paper:>
SELECT DISTINCT ?case ?subject ?mechanism ?alternative ?allocation ?valuation WHERE {
 ?case n:subject ?subject ; n:trading ?trade ; n:mechanism ?mechanism ;
       n:alternative ?alternative ; n:allocation ?allocation ; n:valuation ?valuation ;
       n:context ?context ; n:source ?source ; n:alternativeSource ?sourceB ;
       n:claim ?claim ; n:counterclaim ?counterclaim .
 ?trade a e:MarketTradingSpecification ; e:tradingSubject ?subject ;
       e:tradingContext ?context ; e:tradingSource ?source .
 ?mechanism a e:PricingMechanismRecord ; e:pricingSubject ?subject ;
            e:pricingTradingAccount ?trade ; e:pricingSource ?source ;
            e:mechanismContext ?context ; e:mechanismClaim ?claim ;
            e:competingMechanism ?alternative .
 ?alternative e:pricingSubject ?subject ; e:pricingSource ?sourceB ;
              e:mechanismClaim ?counterclaim .
 ?allocation a e:ResourceAllocationSpecification ; e:allocationSource ?subject ;
             e:allocationContext ?context ; e:allocationCondition ?claim .
 ?valuation a e:ValuationScenarioSpecification ; e:scenarioSubject ?subject ;
            e:scenarioFinancing ?allocation ; e:scenarioContext ?context ;
            e:scenarioSource ?source .
 ?assertionA e:assertsContent ?claim ; e:hasProvenance ?provA .
 ?provA e:sourceVersion ?source .
 ?assertionB e:assertsContent ?counterclaim ; e:hasProvenance ?provB .
 ?provB e:sourceVersion ?sourceB .
 ?reviewA e:assessmentTarget ?claim ; e:hasEvidence ?evidenceA .
 ?evidenceA e:evidenceSource ?source .
 ?reviewB e:assessmentTarget ?counterclaim ; e:hasEvidence ?evidenceB .
 ?evidenceB e:evidenceSource ?sourceB .
}'''


def test_fim7_is_non_destructive_final_acceptance(contract):
    assert contract['stage'] == 'FIM7'
    assert contract['stage_kind'] == 'final-acceptance'
    assert contract['baseline_commit'].startswith('2afc4944')
    assert contract['new_vocabulary'] == {'classes': [], 'properties': [], 'individuals': []}
    assert contract['modifies_existing_files'] is False
    assert contract['new_ontology_modules'] == []
    assert len(contract['competencies']) >= 20
    assert len({x['id'] for x in contract['competencies']}) == len(contract['competencies'])
    assert all((ROOT / p).is_file() for p in (contract['new_fixtures'] +
        contract['reused_ontology'] + contract['reused_fixtures'] +
        contract['audited_ontology'] + contract['optional_review_profiles'] +
        [contract['ontology_profile']]))


def test_fim_module_class_and_property_reuse_without_duplicate_minting(contract):
    classes = []
    properties = []
    for path in contract['audited_ontology']:
        graph = parsed(path)
        classes.extend(graph.subjects(RDF.type, OWL.Class))
        properties.extend(graph.subjects(RDF.type, OWL.ObjectProperty))
        properties.extend(graph.subjects(RDF.type, OWL.DatatypeProperty))
    assert set(classes) == {
        E.InstrumentIssuanceSpecification,
        E.MarketTradingSpecification,
        E.ClearingSettlementSpecification,
    }
    assert len(classes) == len(set(classes))
    assert len(properties) == len(set(properties))
    assert len(properties) == 42  # FIM2:11, FIM3:11, FIM4:14, FIM5:6


def test_fim_modules_do_not_create_universal_exclusions(contract):
    forbidden = [OWL.disjointWith, OWL.equivalentClass, OWL.equivalentProperty,
                 OWL.propertyChainAxiom, OWL.sameAs, OWL.unionOf,
                 OWL.intersectionOf, OWL.oneOf, OWL.minCardinality,
                 OWL.maxCardinality, OWL.cardinality, OWL.allValuesFrom]
    for path in contract['audited_ontology']:
        g = parsed(path)
        assert not list(g.subjects(RDF.type, OWL.Restriction)), path
        assert not list(g.subjects(RDF.type, OWL.FunctionalProperty)), path
        assert not list(g.subjects(RDF.type, OWL.InverseFunctionalProperty)), path
        for predicate in forbidden:
            assert not list(g.triples((None, predicate, None))), (path, predicate)


def test_fim_profile_is_import_only_and_optional(contract):
    graph = parsed(contract['ontology_profile'])
    profile = URIRef('https://w3id.org/effo/ontology/profiles/effo-financial-instruments-markets')
    assert (profile, RDF.type, OWL.Ontology) in graph
    assert set(graph.objects(profile, OWL.imports)) == {
        URIRef(term) for term in contract['profile_imports']}
    for t in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
              OWL.NamedIndividual, OWL.Restriction):
        assert not list(graph.subjects(RDF.type, t))
    assert not list(graph.triples((None, RDFS.domain, None)))
    assert not list(graph.triples((None, RDFS.range, None)))
    assert not list(graph.triples((None, OWL.equivalentClass, None)))


def test_review_profiles_are_opt_in_not_universal(contract):
    for path in contract['optional_review_profiles']:
        g = parsed(path)
        shapes = set(g.subjects(RDF.type, SH.NodeShape))
        assert len(shapes) >= 1
        for shape in shapes:
            targets = list(g.objects(shape, SH.targetClass))
            assert len(targets) == 1
            assert str(targets[0]).startswith('urn:effo:fim')
            assert not list(g.objects(shape, SH.targetSubjectsOf))
            assert not list(g.objects(shape, SH.targetObjectsOf))
            assert not list(g.objects(shape, SH.targetNode))


def test_research_join_has_competing_versioned_claims(finance):
    assert rows(finance, RESEARCH_JOIN) == {(
        R.case, F.bond, R.liquidityTheory, R.informationTheory,
        R.indicativeQuote, R.liquidityClaim, R.informationClaim,
    )}
    assert R.paperVersion != R.replicationVersion
    assert (R.paperReview, E.assessmentConclusion, E.Inconclusive) in finance
    assert (R.replicationReview, E.assessmentConclusion, E.Inconclusive) in finance


def test_research_primary_and_secondary_market_not_conflated(finance):
    assert (R.case, R.trading, T.secondaryBondTrading) in finance
    assert (R.liquidityTheory, RDF.type, E.PaymentActivity) not in finance
    assert (R.prospectiveMechanism, E.pricingTransaction, F.secondaryTransaction) not in finance
    assert (R.indicativeQuote, E.measurementSubject, F.bond) in finance
    assert not list(finance.triples((None, OWL.sameAs, None)))


def test_research_clashing_explanations_remain_distinct(finance):
    assert (R.liquidityTheory, E.competingMechanism, R.informationTheory) in finance
    assert (R.liquidityTheory, E.mechanismSpecification, R.liquidityModel) in finance
    assert (R.informationTheory, E.mechanismSpecification, R.informationModel) in finance
    assert R.liquidityModel != R.informationModel
    assert (R.liquidityClaim, E.hasApplicability, R.theoryApplicability) in finance


@pytest.mark.parametrize('subject,predicate,object_', [
    (R.case, R.subject, F.bond),
    (R.case, R.context, F.secondaryContext),
    (R.case, R.theorySource, R.paperVersion),
    (R.case, R.comparisonSource, R.replicationVersion),
    (R.case, R.reportedMeasurement, R.indicativeQuote),
    (R.liquidityTheory, E.pricingTradingAccount, T.secondaryBondTrading),
    (R.liquidityTheory, E.pricingSource, R.paperVersion),
    (R.liquidityTheory, E.competingMechanism, R.informationTheory),
    (R.informationTheory, E.pricingSource, R.replicationVersion),
    (R.indicativeQuote, E.measurementContext, F.secondaryContext),
    (R.paperProvenance, E.sourceVersion, R.paperVersion),
    (R.replicationProvenance, E.sourceVersion, R.replicationVersion),
    (R.paperEvidence, E.evidenceSource, R.paperVersion),
    (R.replicationEvidence, E.evidenceSource, R.replicationVersion),
])
def test_research_mutation_breaks_correspondence(finance, subject, predicate, object_):
    changed = copied(finance)
    assert (subject, predicate, object_) in changed
    changed.remove((subject, predicate, object_))
    assert rows(changed, RESEARCH_JOIN) == set()
    assert rows(finance, RESEARCH_JOIN)


def test_unfamiliar_interdisciplinary_join_without_financial_instrument(unseen):
    assert rows(unseen, UNSEEN_JOIN) == {(
        N.researchCase, N.seasonalWetlandAccess, N.capacityModel,
        N.participatoryModel, N.possibleAllocation, N.conditionalValuation,
    )}
    assert (N.seasonalWetlandAccess, RDF.type, E.FinancialInstrument) not in unseen
    assert not list(unseen.triples((N.proposedExchange, E.tradingTransaction, None)))
    assert (N.researchCase, N.unanticipatedRelation, N.climateAdaptationHypothesis) in unseen


@pytest.mark.parametrize('subject,predicate,object_', [
    (N.researchCase, N.context, N.seasonalContext),
    (N.researchCase, N.source, N.versionOne),
    (N.researchCase, N.alternativeSource, N.versionTwo),
    (N.proposedExchange, E.tradingSource, N.versionOne),
    (N.proposedExchange, E.tradingContext, N.seasonalContext),
    (N.capacityModel, E.pricingTradingAccount, N.proposedExchange),
    (N.capacityModel, E.competingMechanism, N.participatoryModel),
    (N.participatoryModel, E.pricingSource, N.versionTwo),
    (N.possibleAllocation, E.allocationCondition, N.capacityClaim),
    (N.conditionalValuation, E.scenarioFinancing, N.possibleAllocation),
    (N.capacityProvenance, E.sourceVersion, N.versionOne),
    (N.consultationProvenance, E.sourceVersion, N.versionTwo),
    (N.consultationEvidence, E.evidenceSource, N.versionTwo),
])
def test_unfamiliar_mutation_breaks_correspondence(unseen, subject, predicate, object_):
    changed = copied(unseen)
    assert (subject, predicate, object_) in changed
    changed.remove((subject, predicate, object_))
    assert rows(changed, UNSEEN_JOIN) == set()
    assert rows(unseen, UNSEEN_JOIN)


@pytest.mark.parametrize('node,kind', [
    (R.inferredMechanism, E.PricingMechanismRecord),
    (R.inferredMechanism, E.EconomicMechanismRecord),
    (R.inferredMechanism, E.InformationContent),
    (R.inferredProvenance, E.ProvenanceRecord),
    (R.paperVersion, E.InformationArtefact),
    (R.indicativeQuote, E.EconomicMeasurementRecord),
    (R.liquidityTheory, E.EconomicMechanismRecord),
    (N.untypedMechanism, E.PricingMechanismRecord),
    (N.untypedMechanism, E.EconomicMechanismRecord),
    (N.untypedExchange, E.MarketTradingSpecification),
    (N.untypedAllocation, E.ResourceAllocationSpecification),
    (N.conditionalValuation, E.InformationContent),
    (N.exoplanetAssertion, E.InformationContent),
    (N.consultationProvenance, E.InformationContent),
])
def test_bounded_rdfs_classifies_new_and_known_cases(schema, finance, unseen, node, kind):
    data = finance if str(node).startswith(str(R)) else unseen
    assert (node, kind) in rdfs_types(schema, data)


@pytest.mark.parametrize('node,nonconsequence', [
    (R.liquidityTheory, E.MarketTransaction),
    (R.indicativeQuote, E.MarketTransaction),
    (R.prospectiveMechanism, E.SettlementActivity),
    (R.inferredMechanism, E.PaymentActivity),
    (N.seasonalWetlandAccess, E.FinancialInstrument),
    (N.proposedExchange, E.MarketTransaction),
    (N.proposedExchange, E.PaymentActivity),
    (N.capacityModel, E.CausalMechanismHypothesis),
    (N.possibleAllocation, E.ResourceTransfer),
    (N.exoplanetResult, E.MarketTransaction),
])
def test_bounded_rdfs_does_not_entail_unjustified_class(schema, finance, unseen,
                                                       node, nonconsequence):
    data = finance if str(node).startswith(str(R)) else unseen
    assert (node, nonconsequence) not in rdfs_types(schema, data)
    # Absence of an entailment is NOT a claim that the proposition is false.


def test_unrelated_new_vocabulary_does_not_change_known_joins(finance, unseen, schema):
    extended = copied(finance)
    agent = URIRef('urn:newly-arrived-study:observer-alpha')
    predicate = URIRef('urn:newly-arrived-study:undefined-relationship')
    extended.add((agent, predicate, URIRef('urn:newly-arrived-study:state')))
    assert rows(extended, RESEARCH_JOIN) == rows(finance, RESEARCH_JOIN)
    assert (R.inferredMechanism, E.PricingMechanismRecord) in rdfs_types(schema, extended)
    extended2 = copied(unseen)
    extended2.add((agent, predicate, N.spectralFeature))
    assert rows(extended2, UNSEEN_JOIN) == rows(unseen, UNSEEN_JOIN)


def test_identifier_renaming_does_not_require_new_ontology_term(unseen, schema):
    old = N.seasonalWetlandAccess
    new = URIRef('urn:unanticipated:field-research:resource-2046')
    remapped = Graph()
    for subject, predicate, obj in unseen:
        remapped.add((new if subject == old else subject, predicate,
                      new if obj == old else obj))
    results = rows(remapped, UNSEEN_JOIN)
    assert len(results) == 1 and next(iter(results))[1] == new
    assert (new, E.FinancialInstrument) not in rdfs_types(schema, remapped)


def test_fim7_fixtures_are_instance_graphs_not_minted_ontology():
    for path in (RESEARCH, UNSEEN):
        g = parsed(path)
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology):
            assert not list(g.subjects(RDF.type, kind))
        assert not list(g.triples((None, RDFS.domain, None)))
        assert not list(g.triples((None, RDFS.range, None)))
        assert not list(g.triples((None, OWL.sameAs, None)))


def test_exoplanet_claim_needs_no_market_or_financial_class(schema, unseen):
    kinds = rdfs_types(schema, unseen)
    assert (N.exoplanetResult, E.Proposition) in kinds
    assert (N.exoplanetAssertion, E.AssertionRecord) in kinds
    assert (N.exoplanetResult, E.FinancialInstrument) not in kinds
    assert (N.exoplanetResult, E.Market) not in kinds
    assert (N.exoplanetAssertion, E.MarketTransaction) not in kinds


def test_competing_claims_keep_independent_sources_after_mutation(unseen):
    changed = copied(unseen)
    changed.remove((N.capacityProvenance, E.sourceVersion, N.versionOne))
    assert not rows(changed, UNSEEN_JOIN)
    assert (N.consultationProvenance, E.sourceVersion, N.versionTwo) in changed
    assert (N.consultationReview, E.assessmentConclusion, E.Inconclusive) in changed


def test_no_automatic_execution_settlement_finality_or_truth(finance, unseen):
    assert not list(finance.triples((R.prospectiveMechanism, E.pricingTransaction, None)))
    assert not list(unseen.triples((N.proposedExchange, E.tradingTransaction, None)))
    assert not list(unseen.triples((N.proposedExchange, E.clearingPayment, None)))
    assert not list(unseen.triples((N.seasonalWetlandAccess, E.rightHolder, None)))
    assert (N.capacityReview, E.assessmentConclusion, E.Inconclusive) in unseen
    assert (R.paperReview, E.assessmentConclusion, E.Inconclusive) in finance

# Final-cycle continuity with the already-established FIM6 inter-domain
# competency. It must survive FIM7 without adding domain-specific axioms.
Q = Namespace('urn:effo:fim6:finance:')

CROSS_DOMAIN_CONTINUITY = '''PREFIX e: <https://w3id.org/effo/>
PREFIX q: <urn:effo:fim6:finance:>
SELECT DISTINCT ?case ?instrument WHERE {
 ?case q:instrument ?instrument ; q:issuance ?issue ;
       q:trading ?trade ; q:pricing ?pricing ; q:clearing ?clearing ;
       q:statement ?statement ; q:liquidity ?liquidity ;
       q:allocation ?allocation ; q:valuation ?valuation ;
       q:network ?network ; q:primarySource ?issuerSource ;
       q:secondarySource ?dealerSource ;
       q:primaryContext ?issueContext ; q:secondaryContext ?tradeContext .
 ?issue e:issuanceInstrument ?instrument ; e:issuanceContext ?issueContext ;
        e:issuanceSource ?issuerSource .
 ?trade e:tradingSubject ?instrument ; e:tradingContext ?tradeContext ;
        e:tradingSource ?dealerSource ; e:tradingTransaction ?transaction .
 ?pricing e:pricingTradingAccount ?trade ; e:pricingTransaction ?transaction ;
          e:pricingSource ?dealerSource .
 ?clearing e:clearingTradingAccount ?trade ;
           e:clearingTransaction ?transaction ; e:clearingSource ?dealerSource .
 ?statement e:accountingFinancialStatementSource ?issuerSource ; e:accountingFinancialStatementLine ?line .
 ?line e:accountingStatementLineMeasurement ?measurement .
 ?liquidity e:liquidityScenarioContext ?issueContext ;
            e:liquidityScenarioSource ?issuerSource .
 ?allocation e:allocationContext ?issueContext .
 ?valuation e:scenarioFinancing ?allocation ; e:scenarioSource ?issuerSource .
 ?network e:financialNetworkSnapshotSource ?issuerSource ; e:financialNetworkSnapshotEntry ?entry .
 FILTER(?issuerSource != ?dealerSource && ?issueContext != ?tradeContext)
}'''


@pytest.fixture(scope='module')
def prior_integrated() -> Graph:
    base = FOLDER
    return merged([base / filename for filename in (
        'fim1_instruments_and_markets.ttl',
        'fim2_issuance_ownership.ttl',
        'fim3_trading_markets.ttl',
        'fim4_clearing_settlement.ttl',
        'fim5_price_formation.ttl',
        'fim6_cross_domain_markets.ttl',
    )])


def test_previous_six_phase_integration_remains_queryable(prior_integrated):
    assert rows(prior_integrated, CROSS_DOMAIN_CONTINUITY) == {
        (Q.integratedCase, F.bond)}


@pytest.mark.parametrize('subject,predicate,object_', [
    (Q.integratedCase, Q.issuance, URIRef('urn:effo:fim2:finance:issueBond')),
    (Q.integratedCase, Q.trading, T.secondaryBondTrading),
    (Q.integratedCase, Q.primarySource, F.issuerReport),
    (Q.integratedCase, Q.secondarySource, F.dealerReport),
    (Q.integratedCase, Q.primaryContext, F.primaryContext),
    (Q.integratedCase, Q.secondaryContext, F.secondaryContext),
    (Q.integratedCase, Q.statement, Q.issuerStatement),
    (Q.integratedCase, Q.liquidity, Q.fundingScenario),
    (Q.integratedCase, Q.allocation, Q.conditionalAllocation),
    (Q.integratedCase, Q.valuation, Q.issuerValuationScenario),
    (Q.integratedCase, Q.network, Q.issuerLiabilityNetwork),
])
def test_previous_interdomain_join_requires_correspondences(prior_integrated,
                                                             subject, predicate, object_):
    changed = copied(prior_integrated)
    assert (subject, predicate, object_) in changed
    changed.remove((subject, predicate, object_))
    assert rows(changed, CROSS_DOMAIN_CONTINUITY) == set()
    assert rows(prior_integrated, CROSS_DOMAIN_CONTINUITY)
