"""FIC1: source-led fixed-income and credit ontology REUSE, not a new taxonomy.

Source attributions and finite SPARQL joins do not establish empirical truth,
knowledge, ownership, legal enforceability or causal effects. rdfs_types below
implements only domain, range and named-class subclass consequences; it does
NOT claim to implement a complete OWL 2 DL or SHACL validator.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fic1:bond:')
U = Namespace('urn:effo:fic1:unseen:')
X = Namespace('urn:effo:fic1:local:')
SPEC = Path('docs/specifications/domains/fixed-income-credit-fic1-competencies.json')
FILES = (
    Path('tests/fixtures/domains/fixed-income-credit/fic1_bond_credit_research.ttl'),
    Path('tests/fixtures/domains/fixed-income-credit/fic1_unseen_credit_relations.ttl'),
)


def parse(relative: Path) -> Graph:
    return Graph().parse(ROOT / relative, format='turtle')


def rows(g: Graph, query: str) -> set[tuple]:
    return {tuple(row) for row in g.query(query)}


def clone(g: Graph) -> Graph:
    cp = Graph()
    cp += g
    return cp


@pytest.fixture(scope='module')
def contract() -> dict:
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def finance() -> Graph:
    return parse(FILES[0])


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return parse(FILES[1])


@pytest.fixture(scope='module')
def schema(contract) -> Graph:
    g = Graph()
    for p in contract['ontology_modules_reused']:
        g += parse(Path(p))
    return g


def rdfs_types(tbox: Graph, data: Graph) -> set[tuple]:
    """Limited RDFS type closure (domain/range/subClassOf only)."""
    result = set(data.subject_objects(RDF.type))
    for subject, pred, obj in data:
        result.update((subject, cls) for cls in tbox.objects(pred, RDFS.domain))
        if isinstance(obj, (URIRef, BNode)):
            result.update((obj, cls) for cls in tbox.objects(pred, RDFS.range))
    parents: dict = {}
    for child, parent in tbox.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(parent)
    stack = list(result)
    while stack:
        individual, category = stack.pop()
        for ancestor in parents.get(category, ()):
            pair = individual, ancestor
            if pair not in result:
                result.add(pair)
                stack.append(pair)
    return result


CONTRACT_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?instrument ?issuer ?holder ?obligation ?claim WHERE {
 ?instrument a e:BondInstrument ; e:instrumentAgreement ?agreement ; e:instrumentTerms ?terms .
 ?agreement e:agreementObligation ?obligation ; e:agreementClaim ?claim .
 ?obligation e:obligor ?issuer ; e:obligationTerms ?terms .
 ?claim e:claimCounterparty ?issuer ; e:correspondingObligation ?obligation ; e:rightHolder ?holder .
 ?asset a e:FinancialAssetPosition ; e:positionInstrument ?instrument ; e:positionBearer ?holder ; e:positionClaim ?claim .
 ?liability a e:FinancialLiabilityPosition ; e:positionInstrument ?instrument ; e:positionBearer ?issuer ; e:positionObligation ?obligation .
}'''

COUPONS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?flow WHERE {
 ?flow a e:ScheduledCashFlow ; e:cashFlowInstrument ?bond ; e:cashFlowTerms ?terms ;
     e:cashFlowPayer ?payer ; e:cashFlowPayee ?payee ; e:cashFlowDue ?due ; e:cashFlowAmount ?amount .
 ?bond e:instrumentTerms ?terms .
 ?amount a e:QuantityValue ; e:quantityUnit ?unit .
 ?unit e:unitDimension e:MoneyDimension .
 ?claim a e:DirectedClaim ; e:claimCounterparty ?payer ; e:rightHolder ?payee .
}'''

PAID_COUPONS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?flow ?payment WHERE {
 ?flow a e:ScheduledCashFlow ; e:cashFlowRelatedPayment ?payment .
 ?payment a e:PaymentActivity .
}'''

VALUATIONS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?quote ?valuation ?bond WHERE {
 ?quote a e:QuotedPriceRecord ; e:valueSubject ?bond ; e:valueBasis ?quoteBasis ; e:valueContext ?quoteContext .
 ?valuation a e:ValuationRecord ; e:valueSubject ?bond ; e:valueBasis ?valueBasis ;
     e:valueContext ?modelContext ; e:valuationSpecification ?model ; e:valuationPayoff ?payoff ;
     e:valuationMethod ?method .
 ?payoff e:payoffSubject ?bond .
 FILTER(?quoteBasis != ?valueBasis && ?quoteContext != ?modelContext)
}'''

PAYOFF_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?flow WHERE {
 ?valuation a e:ValuationRecord ; e:valuationPayoff ?payoff .
 ?payoff e:payoffContractualFlow ?flow ; e:payoffSubject ?bond .
 ?flow e:cashFlowInstrument ?bond .
}'''

MODEL_ASSUMPTION = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?model ?assumption WHERE {
 ?value a e:ValuationRecord ; e:valuationSpecification ?model .
 ?role a e:ScientificRoleAssignment ; e:roleContext ?model ;
      e:roleContent ?assumption ; e:scientificRole e:AssumptionRole .
 ?assumption a e:Proposition ; e:hasApplicability ?context .
}'''

PRICING_MECHANISM = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?mechanism ?valuation ?source ?information WHERE {
 ?mechanism a e:PricingMechanismRecord ; e:mechanismSpecification ?model ;
      e:mechanismContext ?context ; e:pricingSource ?source ; e:pricingInformation ?information .
 ?valuation a e:ValuationRecord ; e:valuationSpecification ?model ; e:valueContext ?context .
 ?source a e:SourceVersion . ?information a e:InformationContent .
}'''


CREDIT_ESTIMATE = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?risk ?bond ?outcome ?method ?horizon WHERE {
 ?risk a e:FinancialRiskEstimate ; e:riskExposure ?exposure ;
   e:riskOutcome ?outcome ; e:riskMethod ?method ; e:riskHorizon ?horizon ; e:riskProbability ?prob .
 ?exposure e:exposurePosition ?position .
 ?position e:positionInstrument ?bond .
 ?method a e:AssessmentMethod .
 ?horizon a e:TemporalContext .
 ?prob e:quantityUnit ?unit . ?unit e:unitDimension e:RatioDimension .
}'''

REPORTS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?report ?claim ?source WHERE {
 ?report a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance/e:sourceVersion ?source .
 ?review a e:EvidenceAssessment ; e:assessmentTarget ?claim ; e:hasEvidence/e:evidenceSource ?source .
 ?claim a e:Proposition .
}'''

CURVE = '''PREFIX e: <https://w3id.org/effo/>
PREFIX x: <urn:effo:fic1:local:>
SELECT ?curve ?point ?source WHERE {
 ?curve a e:InformationContent ; x:rateObservation ?point ; x:curveSource ?source .
 ?point a e:QuantityValue ; e:quantityUnit ?unit ; e:quantityNumber ?amount .
 ?unit e:unitDimension e:RatioDimension .
 ?source a e:SourceVersion .
}'''

NOVEL_POSITION = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?instrument ?position ?holder WHERE {
 ?instrument a e:FinancialInstrument ; e:instrumentTerms ?terms .
 ?position a e:FinancialPosition ; e:positionInstrument ?instrument ;
   e:positionBearer ?holder ; e:positionContext ?context .
}'''

NOVEL_EVIDENCE = REPORTS


def test_stage_and_source_contract(contract):
    assert contract['stage'] == 'FIC1' and contract['workstream'] == 'fixed-income-credit'
    assert contract['baseline_commit'].startswith('0d4789f3')
    assert contract['canonical_ontology_changes'] is False
    assert contract['new_vocabulary'] == {'classes': [], 'properties': []}
    assert contract['phase_character'].startswith('reuse-')
    assert len(contract['reference_basis']) == 7
    assert len(contract['competencies']) == 26
    assert [x['id'] for x in contract['competencies']] == [f'FIC1-{i:02d}' for i in range(1, 27)]
    assert all(x['question'] and x['boundary'] for x in contract['competencies'])
    assert len(contract['candidate_gaps_for_future_review']) >= 4
    assert {'default_from_risk_estimate','payment_from_scheduled_cash_flow',
            'knowledge_from_assertion','OWL_2_DL_completeness_from_RDFS'} <= set(contract['not_established'])
    assert 'theory-neutral' in contract['policy'] and 'open-world' in contract['policy']
    assert contract['local_extension_namespace'] == str(X)
    assert set(contract['instance_graphs']) == {str(x) for x in FILES}
    for f in [*contract['ontology_modules_reused'], *contract['instance_graphs']]:
        path = Path(f)
        assert not path.is_absolute() and '..' not in path.parts and (ROOT / path).is_file(), f


@pytest.mark.parametrize('path', FILES)
def test_fixture_is_data_not_ontology(path):
    g = parse(path)
    assert len(g) > 40
    for cls in (OWL.Ontology, OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Restriction):
        assert not list(g.subjects(RDF.type, cls))
    for p in (OWL.sameAs, OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
              OWL.hasKey, OWL.oneOf):
        assert not list(g.triples((None, p, None)))


@pytest.mark.parametrize('path', FILES)
def test_fixture_effo_identifiers_are_existing_schema_terms(path, schema):
    g = parse(path)
    # EFFO also uses typed quantity dimensions/kinds/units as named individuals
    # (e.g. e:MoneyDimension a e:QuantityDimension) without an explicit
    # owl:NamedIndividual assertion. All declared RDF subjects are eligible.
    declared = {subject for subject in schema.subjects(RDF.type, None)
                if isinstance(subject, URIRef) and str(subject).startswith(str(E))}
    used = {node for triple in g for node in triple if isinstance(node, URIRef) and str(node).startswith(str(E))}
    assert used <= declared, {str(x) for x in used - declared}


def test_existing_core_class_hierarchies(schema):
    for sub, sup in [(E.BondInstrument, E.DebtInstrument), (E.DebtInstrument, E.FinancialInstrument),
                     (E.ScheduledCashFlow, E.ContractualCashFlow),
                     (E.ContingentCashFlow, E.ContractualCashFlow),
                     (E.FinancialAssetPosition, E.FinancialPosition)]:
        assert (sub, RDFS.subClassOf, sup) in schema


@pytest.mark.parametrize('predicate,source,target',[
    (E.cashFlowInstrument, E.ContractualCashFlow, E.FinancialInstrument),
    (E.cashFlowAmount, E.ScheduledCashFlow, E.QuantityValue),
    (E.cashFlowRelatedPayment, E.ContractualCashFlow, E.PaymentActivity),
    (E.riskOutcome, E.FinancialRiskEstimate, E.Proposition),
    (E.riskExposure, E.FinancialRiskEstimate, E.FinancialExposureRecord),
    (E.positionInstrument, E.FinancialPosition, E.FinancialInstrument),
    (E.valuationSpecification, E.ValuationRecord, E.ModelSpecification),
])
def test_existing_properties_have_expected_weak_domains_ranges(schema, predicate, source, target):
    assert (predicate, RDFS.domain, source) in schema
    assert (predicate, RDFS.range, target) in schema


@pytest.mark.parametrize('node,category',[
    (F.bond, E.BondInstrument), (F.bond, E.DebtInstrument),
    (F.bond, E.FinancialInstrument), (F.futureCoupon, E.ContractualCashFlow),
    (F.contingentRedemption, E.ContractualCashFlow),
    (F.assetPosition, E.FinancialPosition), (F.debt, E.EconomicObligation),
    (F.issuer, E.EconomicAgent), (F.defaultRisk, E.InformationContent),
    (F.creditExposure, E.InformationContent), (F.modelValuation, E.EconomicValueRecord),
])
def test_positive_bounded_rdfs_inferences(schema, finance, node, category):
    assert (node, category) in rdfs_types(schema, finance)


def test_property_domain_can_infer_type_without_type_assertion(schema):
    data = Graph()
    data.add((F.implicitFlow, E.cashFlowAmount, F.couponAmount))
    data.add((F.implicitRisk, E.riskOutcome, F.defaultHypothesis))
    inferred = rdfs_types(schema, data)
    assert (F.implicitFlow, E.ScheduledCashFlow) in inferred
    assert (F.implicitFlow, E.ContractualCashFlow) in inferred
    assert (F.implicitRisk, E.FinancialRiskEstimate) in inferred
    assert (F.couponAmount, E.QuantityValue) in inferred
    assert (F.implicitFlow, E.PaymentActivity) not in inferred
    assert (F.implicitRisk, E.FinancialLossEvent) not in inferred
    assert len(data) == 2  # entailment does not mutate the source KG


def test_contract_and_obligation_join(finance):
    assert rows(finance, CONTRACT_JOIN) == {(F.bond, F.issuer, F.investor, F.debt, F.claim)}


def test_contractual_cash_flows_are_not_payments(finance):
    assert rows(finance, COUPONS) == {(F.futureCoupon,), (F.pastCoupon,)}
    assert rows(finance, PAID_COUPONS) == {(F.pastCoupon, F.observedPayment)}
    assert (F.futureCoupon, E.cashFlowRelatedPayment, None) not in finance
    assert not list(finance.objects(F.futureCoupon, E.cashFlowRelatedPayment))


def test_contingency_is_a_modelled_condition_not_occurrence(finance):
    assert (F.contingentRedemption, E.cashFlowCondition, F.earlyRedemptionCondition) in finance
    assert (F.earlyRedemptionCondition, RDF.type, E.Proposition) in finance
    assert not list(finance.subjects(RDF.type, E.SettlementActivity))
    assert not list(finance.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(finance.subjects(RDF.type, E.TransactionPriceRecord))


def test_quote_and_model_value_remain_distinct(finance):
    assert rows(finance, VALUATIONS) == {(F.dealerQuote, F.modelValuation, F.bond)}
    assert (F.dealerQuote, RDF.type, E.ValuationRecord) not in finance
    assert not list(finance.subjects(RDF.type, E.MarketTransaction))


def test_model_payoff_relates_to_multiple_conditional_flows(finance):
    assert rows(finance, PAYOFF_JOIN) == {(F.futureCoupon,), (F.contingentRedemption,)}
    assert rows(finance, MODEL_ASSUMPTION) == {(F.discountModel, F.discountAssumption)}


def test_fim_and_asset_pricing_reuse_does_not_certify_model(finance):
    assert rows(finance, PRICING_MECHANISM) == {
        (F.mechanismAccount, F.modelValuation, F.academicSource, F.interestCurve)
    }
    assert not list(finance.subjects(RDF.type, E.ModelEquilibriumSolution))


@pytest.mark.parametrize('removed', [
    (F.mechanismAccount, E.mechanismSpecification, F.discountModel),
    (F.mechanismAccount, E.mechanismContext, F.modelContext),
    (F.mechanismAccount, E.pricingSource, F.academicSource),
    (F.mechanismAccount, E.pricingInformation, F.interestCurve),
    (F.modelValuation, E.valuationSpecification, F.discountModel),
])
def test_pricing_mechanism_join_requires_matching_model_and_inputs(finance, removed):
    g = clone(finance)
    g.remove(removed)
    assert not rows(g, PRICING_MECHANISM)
    assert (F.mechanismAccount, RDF.type, E.PricingMechanismRecord) in g


def test_method_qualified_default_risk_is_not_default(finance):
    assert rows(finance, CREDIT_ESTIMATE) == {
        (F.defaultRisk, F.bond, F.defaultHypothesis, F.creditMethod, F.assessmentHorizon)
    }
    for cls in (E.FinancialLossEvent, E.RealisedLossRecord, E.RealisedOutcomeRecord):
        assert not list(finance.subjects(RDF.type, cls))


def test_reported_claims_join_only_matching_source(finance):
    assert rows(finance, REPORTS) == {
        (F.marketReport, F.reportedSpreadClaim, F.deskSource),
        (F.academicReport, F.alternativeSpreadClaim, F.academicSource),
    }


def test_local_rate_quantity_does_not_misuse_monthly_flow_rate(finance):
    assert rows(finance, CURVE) == {(F.interestCurve, F.ratePoint, F.deskSource)}
    assert not list(finance.subjects(RDF.type, E.RateMeasurement))
    assert (F.ratePoint, E.quantityUnit, F.ratioUnit) in finance
    assert (F.couponAmount, E.quantityUnit, F.moneyUnit) in finance


@pytest.mark.parametrize('removed,expected',[
    ((F.bond, E.instrumentTerms, F.terms), 0),
    ((F.indenture, E.agreementObligation, F.debt), 0),
    ((F.claim, E.correspondingObligation, F.debt), 0),
    ((F.assetPosition, E.positionClaim, F.claim), 0),
    ((F.liabilityPosition, E.positionObligation, F.debt), 0),
])
def test_contract_join_sensitive_to_relevant_link(finance, removed, expected):
    g = clone(finance)
    g.remove(removed)
    assert len(rows(g, CONTRACT_JOIN)) == expected
    assert len(rows(finance, CONTRACT_JOIN)) == 1


@pytest.mark.parametrize('removed',[
    (F.futureCoupon, E.cashFlowPayer, F.issuer),
    (F.futureCoupon, E.cashFlowPayee, F.investor),
    (F.futureCoupon, E.cashFlowAmount, F.couponAmount),
    (F.futureCoupon, E.cashFlowDue, F.futureDue),
    (F.futureCoupon, E.cashFlowTerms, F.terms),
    (F.moneyUnit, E.unitDimension, E.MoneyDimension),
])
def test_coupon_join_requires_matching_terms_and_units(finance, removed):
    g = clone(finance)
    g.remove(removed)
    result = rows(g, COUPONS)
    assert (F.futureCoupon,) not in result
    assert rows(finance, COUPONS) == {(F.futureCoupon,), (F.pastCoupon,)}


@pytest.mark.parametrize('removed',[
    (F.modelValuation, E.valuationSpecification, F.discountModel),
    (F.modelValuation, E.valuationPayoff, F.bondPayoff),
    (F.dealerQuote, E.valueBasis, F.quoteBasis),
    (F.modelValuation, E.valuationMethod, F.discountMethod),
    (F.bondPayoff, E.payoffSubject, F.bond),
])
def test_valuation_join_needs_supported_inputs(finance, removed):
    g = clone(finance)
    g.remove(removed)
    assert not rows(g, VALUATIONS)


@pytest.mark.parametrize('removed',[
    (F.defaultRisk, E.riskExposure, F.creditExposure),
    (F.defaultRisk, E.riskOutcome, F.defaultHypothesis),
    (F.defaultRisk, E.riskProbability, F.estimatedProbability),
    (F.defaultRisk, E.riskHorizon, F.assessmentHorizon),
    (F.defaultRisk, E.riskMethod, F.creditMethod),
    (F.creditExposure, E.exposurePosition, F.assetPosition),
    (F.ratioUnit, E.unitDimension, E.RatioDimension),
])
def test_risk_join_requires_context_and_assessment_inputs(finance, removed):
    g = clone(finance)
    g.remove(removed)
    assert not rows(g, CREDIT_ESTIMATE)


@pytest.mark.parametrize('removed,report',[
    ((F.marketReport, E.hasProvenance, F.deskProvenance), F.marketReport),
    ((F.deskProvenance, E.sourceVersion, F.deskSource), F.marketReport),
    ((F.deskEvidence, E.evidenceSource, F.deskSource), F.marketReport),
    ((F.deskReview, E.assessmentTarget, F.reportedSpreadClaim), F.marketReport),
    ((F.academicReport, E.hasProvenance, F.academicProvenance), F.academicReport),
    ((F.studyEvidence, E.evidenceSource, F.academicSource), F.academicReport),
])
def test_source_provenance_mutations_do_not_destroy_other_report(finance, removed, report):
    g = clone(finance)
    g.remove(removed)
    assert report not in {row[0] for row in rows(g, REPORTS)}
    assert len(rows(g, REPORTS)) == 1
    assert len(rows(finance, REPORTS)) == 2
    assert (F.reportedSpreadClaim, RDF.type, E.Proposition) in g


def test_scientific_role_is_model_scoped(finance):
    g = clone(finance)
    g.set((F.assumptionAssignment, E.roleContext, F.unrelatedModel))
    assert not rows(g, MODEL_ASSUMPTION)
    assert (F.discountAssumption, RDF.type, E.Proposition) in g


def test_unseen_instrument_and_obligation_keep_independent_identity(unseen, schema):
    assert rows(unseen, NOVEL_POSITION) == {
        (U.communityArrangement, U.cooperativePosition, U.community)
    }
    inferred = rdfs_types(schema, unseen)
    assert (U.communityArrangement, E.FinancialInstrument) in inferred
    assert (U.deliveryDuty, E.EconomicObligation) in inferred
    for category in (E.BondInstrument, E.LoanInstrument, E.DebtInstrument,
                     E.FinancialDebtObligation):
        assert (U.communityArrangement, category) not in inferred
    assert not list(unseen.subjects(RDF.type, E.PaymentActivity))
    assert not list(unseen.subjects(RDF.type, E.ResourceTransfer))


def test_unseen_scientific_claim_preserves_source_scopes(unseen):
    assert rows(unseen, NOVEL_EVIDENCE) == {(U.studyReport, U.ecologyClaim, U.studySource)}
    assert (U.anotherReport, E.assertsContent, U.secondClaim) in unseen
    assert (U.ecologyClaim, E.hasApplicability, U.studyScope) in unseen
    assert (U.secondClaim, E.hasApplicability, U.forecastScope) in unseen
    assert not list(unseen.subjects(RDF.type, E.FinancialLossEvent))


def test_unseen_report_source_mutation_breaks_only_affected_join(unseen):
    g = clone(unseen)
    g.set((U.studyTrail, E.sourceVersion, U.anotherSource))
    assert not rows(g, NOVEL_EVIDENCE)
    assert (U.ecologyClaim, RDF.type, E.Proposition) in g
    assert (U.communityArrangement, RDF.type, E.FinancialInstrument) in g


@pytest.mark.parametrize('name', ('novel-issuer', 'cooperative-2', 'new-scientific-paper'))
def test_unfamiliar_identifiers_do_not_trigger_closed_world_typing(unseen, schema, name):
    g = clone(unseen)
    novel = URIRef('urn:effo:fic1:unseen:' + name)
    g.add((novel, RDF.type, E.Entity))
    g.add((novel, X.newStudyRelation, U.ecosystem))
    assert rows(g, NOVEL_POSITION) == rows(unseen, NOVEL_POSITION)
    assert rows(g, NOVEL_EVIDENCE) == rows(unseen, NOVEL_EVIDENCE)
    inferred = rdfs_types(schema, g)
    assert (novel, E.BondInstrument) not in inferred


def test_records_do_not_establish_empirical_truth_by_their_existences(finance, unseen):
    for g in (finance, unseen):
        for term in (E.FinancialLossEvent, E.RealisedLossRecord,
                     E.TransactionPriceRecord, E.MarketTransaction, E.SettlementActivity):
            assert not list(g.subjects(RDF.type, term))
        assert not list(g.triples((None, OWL.sameAs, None)))
        assert not list(g.triples((None, E.marketNoArbitrageAssessment, None)))


def test_ontology_does_not_claim_universal_default_or_payment_rules(schema):
    # Bounded syntactic guard; does NOT replace full OWL reasoner consistency.
    for predicate in (OWL.propertyChainAxiom, OWL.equivalentClass, OWL.sameAs):
        for obj in (E.PaymentActivity, E.FinancialLossEvent, E.TransactionPriceRecord):
            assert not list(schema.triples((None, predicate, obj)))
