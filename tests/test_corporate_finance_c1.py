"""C1: reuse-first, theory-neutral corporate finance competency tests.

These exercise explicit RDF queries and selected RDFS subclass entailments; they
are NOT HermiT/OWL 2 DL model checking, proof checking, empirical validation,
or a global certification of corporate finance. The live-schema tests run only
when the patch is placed at the root of the complete EFFO repository.
"""
from pathlib import Path
import json

import pytest
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
B = Namespace('urn:effo:cf1:business:')
U = Namespace('urn:effo:cf1:unseen:')
FIXTURE = Path('tests/fixtures/domains/corporate-finance')
SCHEMA = [
    'ontology/foundations/entity.ttl',
    'ontology/foundations/relation.ttl',
    'ontology/foundations/epistemology.ttl',
    'ontology/foundations/context.ttl',
    'ontology/core/agents.ttl',
    'ontology/core/resources.ttl',
    'ontology/core/rights-obligations.ttl',
    'ontology/core/value-money.ttl',
    'ontology/core/activities.ttl',
    'ontology/core/financial-instruments.ttl',
    'ontology/core/measurement.ttl',
    'ontology/core/decisions.ttl',
    'ontology/domains/accounting/accounting-ledger-reporting.ttl',
]


def load(filename):
    return Graph().parse(ROOT / FIXTURE / filename, format='turtle')


@pytest.fixture(scope='module')
def business():
    return load('c1_business_decisions.ttl')


@pytest.fixture(scope='module')
def unfamiliar():
    return load('c1_unseen_interdisciplinary.ttl')


@pytest.fixture(scope='module')
def schema():
    if not all((ROOT / p).is_file() for p in SCHEMA):
        pytest.skip('Full EFFO ontology checkout needed for live vocabulary/entailment checks')
    graph = Graph()
    for p in SCHEMA:
        graph.parse(ROOT / p, format='turtle')
    return graph


def test_business_decision_has_non_exhaustive_alternatives(business):
    alternatives = set(business.objects(B.fundingDecision, E.feasibleAlternative))
    assert alternatives == {B.debtAlternative, B.equityAlternative, B.hybridAlternative}
    assert (B.fundingDecision, E.decisionMaker, B.firm) in business
    assert all((a, RDF.type, E.DecisionAlternative) in business for a in alternatives)
    assert (B.boardChoice, E.selectedAlternative, B.hybridAlternative) in business
    # A choice record is not an executed issuance, loan, settlement or payment.
    assert not list(business.subjects(RDF.type, E.PaymentActivity))
    assert not list(business.subjects(RDF.type, E.EconomicTransaction))


def test_plan_vs_actual_occurrence(business):
    assert (B.projectPlan, RDF.type, E.ActivityPlan) in business
    assert (B.previousInvestment, RDF.type, E.InvestmentActivity) in business
    assert (B.previousInvestment, E.realisesActivityPlan, B.previousPlan) in business
    assert (B.previousInvestment, E.realisesActivityPlan, B.projectPlan) not in business
    assert (B.projectPlan, RDF.type, E.InvestmentActivity) not in business


def test_financing_claim_position_and_scheduled_flow_are_distinct(business):
    assert (B.bond, RDF.type, E.BondInstrument) in business
    assert (B.share, RDF.type, E.EquityInstrument) in business
    assert (B.borrowingPosition, E.positionInstrument, B.bond) in business
    assert (B.borrowingPosition, E.positionBearer, B.firm) in business
    assert (B.promisedFlow, E.cashFlowInstrument, B.bond) in business
    assert (B.ownerInterest, E.rightHolder, B.owner) in business
    assert (B.exposure, E.exposurePosition, B.borrowingPosition) in business
    assert (B.promisedFlow, RDF.type, E.PaymentActivity) not in business
    assert (B.borrowingPosition, RDF.type, E.FinancialInstrument) not in business


def test_competing_valuations_are_neither_market_quotes_nor_truth(business):
    rows = business.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?v ?basis ?method WHERE {
          ?v a e:ValuationRecord ; e:valueSubject ?project ;
             e:valueBasis ?basis ; e:valuationMethod ?method .
        }''', initBindings={'project': B.project})
    assert set(map(tuple, rows)) == {
        (B.valuationA, B.valuationBasisA, B.valuationMethodA),
        (B.valuationB, B.valuationBasisB, B.valuationMethodB),
    }
    assert (B.quote, RDF.type, E.QuotedPriceRecord) in business
    assert (B.quote, RDF.type, E.ValuationRecord) not in business
    assert (B.valuationA, OWL.sameAs, B.valuationB) not in business


def test_accounting_measurement_is_not_financial_position(business):
    assert (B.financialStatement, RDF.type, E.AccountingFinancialStatement) in business
    assert (B.financialStatement, E.accStatementSource, B.accountsSource) in business
    assert (B.financialStatement, E.accStatementLine, B.statementLine) in business
    assert (B.statementLine, E.accLineMeasurement, B.reportedPosition) in business
    assert (B.reportedPosition, E.measurementSubject, B.borrowingPosition) in business
    assert (B.reportedPosition, RDF.type, E.StockMeasurement) in business
    assert B.reportedPosition != B.borrowingPosition


def test_payout_plan_is_not_an_executed_distribution(business):
    assert (B.payoutDecision, E.decisionMaker, B.firm) in business
    assert set(business.objects(B.payoutDecision, E.feasibleAlternative)) == {
        B.payoutAlternative, B.retentionAlternative}
    assert (B.payoutPlan, RDF.type, E.ActivityPlan) in business
    assert not list(business.subjects(RDF.type, E.PaymentActivity))


def test_forecast_not_outcome_and_source_preserved(business):
    assert (B.forecast, RDF.type, E.EconomicForecastRecord) in business
    assert (B.forecast, E.expectationSource, B.forecastReport) in business
    assert (B.forecast, E.expectationPeriod, B.futurePeriod) in business
    assert not list(business.subjects(RDF.type, E.RealisedOutcomeRecord))


def test_unseen_organisation_and_non_standard_instrument(unfamiliar):
    assert (U.consortium, RDF.type, E.Organisation) in unfamiliar
    assert (U.newFinancingInstrument, RDF.type, E.FinancialInstrument) in unfamiliar
    assert (U.newFinancingInstrument, RDF.type, E.DebtInstrument) not in unfamiliar
    assert (U.newFinancingInstrument, RDF.type, E.EquityInstrument) not in unfamiliar
    assert (U.communityEnergyModel, RDF.type, E.ModelSpecification) in unfamiliar
    assert not list(unfamiliar.objects(U.communityEnergyModel, E.memberOfFamily))
    assert (U.regionalDecision, E.decisionMaker, U.consortium) in unfamiliar


def test_competing_objectives_remain_conditional(unfamiliar):
    assert (U.ownerRecommendation, E.conditionalObjective, U.ownerObjective) in unfamiliar
    assert (U.communityRecommendation, E.conditionalObjective, U.communityObjective) in unfamiliar
    assert U.ownerObjective != U.communityObjective
    assert not list(unfamiliar.triples((None, OWL.sameAs, None)))
    assert not list(unfamiliar.triples((None, RDF.type, E.PaymentActivity)))


def test_original_report_not_target_application(unfamiliar):
    assert (U.sourceClaim, E.hasApplicability, U.sourceSetting) in unfamiliar
    assert (U.targetClaim, E.hasApplicability, U.targetSetting) in unfamiliar
    assert (U.publishedStatement, E.assertsContent, U.sourceClaim) in unfamiliar
    assert (U.publishedStatement, E.assertsContent, U.targetClaim) not in unfamiliar
    assert (U.provenance, E.sourceVersion, U.researchReport) in unfamiliar
    assert (U.targetAssessment, E.assessmentTarget, U.targetClaim) in unfamiliar
    assert (U.targetAssessment, E.assessmentConclusion, E.Inconclusive) in unfamiliar
    assert (U.sourceAssessment, E.assessmentConclusion, E.Supports) in unfamiliar


def test_manifest_is_non_prescriptive_and_cross_domain():
    p = ROOT / 'docs/specifications/domains/corporate-finance-c1-competencies.json'
    document = json.loads(p.read_text(encoding='utf-8'))
    ids = [x['id'] for x in document['competencies']]
    assert len(ids) >= 8 and len(ids) == len(set(ids))
    assert all(x['expected_boundary'] for x in document['competencies'])
    assert document['canonical_owl_changes'] == 0
    assert document['policy'] == 'reuse-before-minting'


def test_fixture_uses_only_live_effo_vocabulary(schema, business, unfamiliar):
    """Guard against inventing EFFO IRIs in synthetic examples."""
    kinds = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual}
    for graph in (business, unfamiliar):
        for s, p, o in graph:
            if str(p).startswith(str(E)):
                assert any((p, RDF.type, kind) in schema for kind in kinds), str(p)
            if p == RDF.type and str(o).startswith(str(E)):
                assert (o, RDF.type, OWL.Class) in schema, str(o)


def subclass_closure(schema, klass):
    """Only sound RDFS subclass chaining, not a general OWL 2 DL reasoner."""
    discovered = {klass}
    frontier = [klass]
    while frontier:
        for parent in schema.objects(frontier.pop(), RDFS.subClassOf):
            if parent not in discovered:
                discovered.add(parent)
                frontier.append(parent)
    return discovered


@pytest.mark.parametrize('specific,general', [
    ('Firm', 'EconomicAgent'),
    ('InvestmentActivity', 'EconomicActivity'),
    ('BondInstrument', 'FinancialInstrument'),
    ('FinancialLiabilityPosition', 'FinancialPosition'),
    ('ValuationRecord', 'MonetaryValueRecord'),
    ('EconomicForecastRecord', 'EconomicExpectationRecord'),
])
def test_live_rdfs_classification(schema, specific, general):
    assert E[general] in subclass_closure(schema, E[specific])


def test_no_c1_schema_module_or_universal_axiom_added():
    """C1 is a competency-first audit: there are no TBox amendments."""
    # Inspect the dedicated C1 deliverables, not unrelated pre-existing files.
    package_paths = [
        ROOT / 'docs/architecture/corporate-finance-c1-reuse-audit.md',
        ROOT / 'docs/specifications/domains/corporate-finance-c1-competencies.json',
        ROOT / 'docs/validation/corporate-finance-c1-upload-guide.md',
        ROOT / FIXTURE / 'c1_business_decisions.ttl',
        ROOT / FIXTURE / 'c1_unseen_interdisciplinary.ttl',
    ]
    assert all(p.is_file() for p in package_paths)
    for p in package_paths[-2:]:
        graph = Graph().parse(p, format='turtle')
        assert not list(graph.subjects(RDF.type, OWL.Class))
        assert not list(graph.subjects(RDF.type, OWL.Ontology))
