"""FIC5: source-qualified competing credit models using ONLY existing EFFO terms.

The synthetic graphs encode candidate interpretations, not observed credit events.
Plain SPARQL joins are not OWL entailments; the bounded RDFS closure below tests
only domain, range and subclass inference, never scientific truth or legality.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fic5:credit:')
U = Namespace('urn:effo:fic5:unseen:')
SIX = Namespace('urn:effo:fic6:integrated:')
SPEC = Path('docs/specifications/domains/fixed-income-credit-fic5-competencies.json')
FINANCE = Path('tests/fixtures/domains/fixed-income-credit/fic5_competing_credit_models.ttl')
UNSEEN = Path('tests/fixtures/domains/fixed-income-credit/fic5_unseen_valuation_models.ttl')
PREVIOUS = Path('tests/fixtures/domains/fixed-income-credit/fic6_integrated_credit_research.ttl')


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def copy_graph(graph: Graph) -> Graph:
    new = Graph()
    new += graph
    return new


def rows(graph: Graph, query: str) -> set[tuple]:
    return {tuple(row) for row in graph.query(query)}


def rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """Bounded RDFS domain/range/subclass inference; not a full OWL reasoner."""
    types = set(data.subject_objects(RDF.type))
    parent: dict = {}
    for child, base in schema.subject_objects(RDFS.subClassOf):
        parent.setdefault(child, set()).add(base)
    for subject, predicate, obj in data:
        types.update((subject, cls) for cls in schema.objects(predicate, RDFS.domain))
        if isinstance(obj, (URIRef, BNode)):
            types.update((obj, cls) for cls in schema.objects(predicate, RDFS.range))
    todo = list(types)
    while todo:
        subject, cls = todo.pop()
        for ancestor in parent.get(cls, ()):  # subclasses are not assumed disjoint
            candidate = (subject, ancestor)
            if candidate not in types:
                types.add(candidate)
                todo.append(candidate)
    return types


@pytest.fixture(scope='module')
def contract() -> dict:
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def finance() -> Graph:
    return load(FINANCE)


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return load(UNSEEN)


@pytest.fixture(scope='module')
def tbox(contract) -> Graph:
    result = Graph()
    for path in contract['reused_ontology']:
        result += load(Path(path))
    return result


# Requires independent agreement on model, source, payoff, risk method,
# valuation context and exposure. RDF does not equate these by itself.
CREDIT_PAIR = '''PREFIX e: <https://w3id.org/effo/>
PREFIX f: <urn:effo:fic5:credit:>
SELECT ?scenario ?valuation ?model ?risk ?source WHERE {
 ?scenario a e:ValuationScenarioSpecification ; e:scenarioSubject f:bond ;
           e:scenarioSource ?source ; e:scenarioValuation ?valuation ;
           e:scenarioAssessment ?risk ; e:scenarioContext ?context ;
           e:scenarioPayoff ?payoff .
 ?valuation e:valueSubject f:bond ; e:valueContext ?context ;
            e:valuationSpecification ?model ; e:valuationPayoff ?payoff ;
            e:valuationMethod ?method .
 ?risk a e:FinancialRiskEstimate ; e:riskExposure f:exposure ; e:riskMethod ?method .
 ?mechanism a e:PricingMechanismRecord ; e:mechanismSpecification ?model ;
            e:pricingSource ?source .
}'''

ASSUMPTION_PAIR = '''PREFIX e: <https://w3id.org/effo/>
PREFIX f: <urn:effo:fic5:credit:>
SELECT DISTINCT ?scenario ?model ?condition WHERE {
  ?scenario e:scenarioSubject f:bond ; e:scenarioSource ?source ;
            e:scenarioCondition ?condition ; e:scenarioValuation ?valuation .
  ?valuation e:valuationSpecification ?model .
  ?mechanism e:mechanismSpecification ?model ; e:pricingSource ?source ;
             e:mechanismAssumption ?role .
  ?role e:roleContent ?condition ; e:roleContext ?model ; e:scientificRole e:AssumptionRole .
}'''

UNSEEN_PAIR = '''PREFIX e: <https://w3id.org/effo/>
PREFIX u: <urn:effo:fic5:unseen:>
SELECT ?scenario ?valuation ?model ?review ?source WHERE {
  ?scenario a e:ValuationScenarioSpecification ; e:scenarioSubject u:wetland ;
            e:scenarioValuation ?valuation ; e:scenarioAssessment ?review ;
            e:scenarioContext ?context ; e:scenarioSource ?source .
  ?valuation e:valueSubject u:wetland ; e:valueContext ?context ;
             e:valuationSpecification ?model .
  ?review e:assessmentTarget ?model ; e:assessmentConclusion ?conclusion .
  ?attribution e:assertsContent ?conclusion ; e:hasProvenance ?provenance .
  ?provenance e:sourceVersion ?source .
}'''

SOURCES = '''PREFIX e: <https://w3id.org/effo/>
PREFIX f: <urn:effo:fic5:credit:>
SELECT ?assertion ?claim ?source WHERE {
  ?assertion a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance ?provenance .
  ?provenance e:sourceVersion ?source .
  FILTER(?assertion IN (f:assertionA, f:assertionB))
}'''


@pytest.mark.parametrize('path', [FINANCE, UNSEEN, PREVIOUS])
def test_fixture_parses_without_external_graphs(path):
    assert len(load(path)) > 35


def test_all_38_competencies_have_stable_unique_ids(contract):
    entries = contract['competency_questions']
    assert len(entries) == 38
    assert [x['id'] for x in entries] == [f'FIC5-CQ{i:02d}' for i in range(1, 39)]
    assert all(len(x['question']) > 38 for x in entries)


def test_no_new_canonical_vocabulary_or_implicit_restrictions(contract):
    assert contract['new_vocabulary'] == {'classes': [], 'properties': [], 'restrictions': []}
    assert contract['canonical_ontology_changes'] == []
    assert not contract['replaces_existing_files']
    assert not contract['readme_change']


def test_use_only_existing_terms_for_competency_graphs(tbox, finance, unseen):
    # Schema IRIs must be declared in the reused canonical ontology.
    for term in [E.ValuationScenarioSpecification, E.scenarioValuation, E.scenarioAssessment,
                 E.scenarioSource, E.ValuationRecord, E.valuationSpecification,
                 E.PricingMechanismRecord, E.pricingSource, E.FinancialRiskEstimate,
                 E.PotentialLossEstimate, E.ObligationPerformanceAssessment,
                 E.ScientificRoleAssignment, E.riskOutcome, E.cashFlowObligation]:
        assert (term, RDF.type, OWL.Class) in tbox or (term, RDF.type, OWL.ObjectProperty) in tbox
    assert len(finance) > 190 and len(unseen) > 75


@pytest.mark.parametrize('class_name,parent', [
    ('BondInstrument', 'DebtInstrument'),
    ('DebtInstrument', 'FinancialInstrument'),
    ('ValuationRecord', 'MonetaryValueRecord'),
    ('ValuationScenarioSpecification', 'InformationContent'),
    ('FinancialRiskEstimate', 'InformationContent'),
    ('PotentialLossEstimate', 'InformationContent'),
    ('PricingMechanismRecord', 'EconomicMechanismRecord'),
    ('ObligationPerformanceAssessment', 'EvidenceAssessment'),
    ('ScheduledCashFlow', 'ContractualCashFlow'),
])
def test_reused_subclass_axioms_are_present(tbox, class_name, parent):
    assert (E[class_name], RDFS.subClassOf, E[parent]) in tbox


@pytest.mark.parametrize('property_name,domain,range_name', [
    ('scenarioValuation', 'ValuationScenarioSpecification', 'ValuationRecord'),
    ('scenarioSource', 'ValuationScenarioSpecification', 'SourceVersion'),
    ('scenarioContext', 'ValuationScenarioSpecification', 'Context'),
    ('scenarioCondition', 'ValuationScenarioSpecification', 'Proposition'),
    ('scenarioPayoff', 'ValuationScenarioSpecification', 'PayoffSpecification'),
    ('valuationSpecification', 'ValuationRecord', 'ModelSpecification'),
    ('valuationPayoff', 'ValuationRecord', 'PayoffSpecification'),
    ('riskExposure', 'FinancialRiskEstimate', 'FinancialExposureRecord'),
    ('riskOutcome', 'FinancialRiskEstimate', 'Proposition'),
    ('performanceExposure', 'ObligationPerformanceAssessment', 'FinancialExposureRecord'),
])
def test_reused_domain_range_axioms(tbox, property_name, domain, range_name):
    assert (E[property_name], RDFS.domain, E[domain]) in tbox
    assert (E[property_name], RDFS.range, E[range_name]) in tbox


def test_two_credit_model_joins_have_exact_identity(finance):
    assert rows(finance, CREDIT_PAIR) == {
        (F.scenarioA, F.valuationA, F.modelA, F.riskA, F.paperA),
        (F.scenarioB, F.valuationB, F.modelB, F.riskB, F.paperB),
    }


def test_assumptions_remain_model_local(finance):
    observed = rows(finance, ASSUMPTION_PAIR)
    assert observed == {
        (F.scenarioA, F.modelA, F.assumptionA),
        (F.scenarioA, F.modelA, F.recoveryAssumptionA),
        (F.scenarioB, F.modelB, F.assumptionB),
        (F.scenarioB, F.modelB, F.recoveryAssumptionB),
    }


def test_competing_credit_quantities_are_not_conflated(finance):
    a = finance.value(F.valuationA, E.monetaryValue)
    b = finance.value(F.valuationB, E.monetaryValue)
    quoted = finance.value(F.marketQuote, E.monetaryValue)
    assert len({a, b, quoted}) == 3
    assert str(finance.value(a, E.quantityNumber)) == '944'
    assert str(finance.value(b, E.quantityNumber)) == '865'
    assert str(finance.value(quoted, E.quantityNumber)) == '908'


def test_probability_estimates_are_method_and_horizon_qualified(finance):
    for risk, method, probability in [(F.riskA, F.methodA, F.probabilityA),
                                     (F.riskB, F.methodB, F.probabilityB)]:
        assert (risk, E.riskMethod, method) in finance
        assert (risk, E.riskProbability, probability) in finance
        assert (risk, E.riskHorizon, F.horizon) in finance
        assert (risk, E.riskOutcome, F.defaultHypothesis) in finance
    assert finance.value(F.probabilityA, E.quantityNumber) != finance.value(F.probabilityB, E.quantityNumber)


def test_possible_losses_are_not_realised_losses(finance):
    for estimate, method in [(F.lossA, F.methodA), (F.lossB, F.methodB)]:
        assert (estimate, RDF.type, E.PotentialLossEstimate) in finance
        assert (estimate, E.potentialLossExposure, F.exposure) in finance
        assert (estimate, E.potentialLossMethod, method) in finance
        assert (estimate, RDF.type, E.RealisedLossRecord) not in finance


def test_credit_payoffs_are_contract_descriptions_not_payments(finance):
    assert (F.payoff, E.payoffContractualFlow, F.couponFlow) in finance
    assert (F.payoff, E.payoffContractualFlow, F.principalFlow) in finance
    assert (F.couponFlow, E.cashFlowObligation, F.couponDuty) in finance
    assert (F.principalFlow, E.cashFlowObligation, F.principalDuty) in finance
    assert (F.couponDuty, RDF.type, E.FinancialDebtObligation) in finance


def test_science_model_roles_preserve_explicit_assumption_scope(finance):
    assert (F.roleA, E.roleContext, F.modelA) in finance
    assert (F.roleB, E.roleContext, F.modelB) in finance
    assert (F.roleA, E.scientificRole, E.AssumptionRole) in finance
    assert (F.roleA, E.roleContent, F.assumptionA) in finance
    assert (F.roleB, E.roleContent, F.assumptionB) in finance


def test_independent_source_versions_for_competing_claims(finance):
    assert rows(finance, SOURCES) == {
        (F.assertionA, F.explanationA, F.paperA),
        (F.assertionB, F.explanationB, F.paperB),
    }


def test_evidence_assessments_refer_to_distinct_models(finance):
    for assessment, model, evidence, claim in [
        (F.reviewA, F.modelA, F.disclosureA, F.explanationA),
        (F.reviewB, F.modelB, F.disclosureB, F.explanationB),
    ]:
        assert (assessment, E.assessmentTarget, model) in finance
        assert (assessment, E.hasEvidence, evidence) in finance
        assert (assessment, E.assessmentConclusion, claim) in finance
    assert (F.comparison, E.hasEvidence, F.disclosureA) in finance
    assert (F.comparison, E.hasEvidence, F.disclosureB) in finance


@pytest.mark.parametrize('node,forbidden', [
    (F.scenarioA, E.Occurrence),
    (F.scenarioB, E.Occurrence),
    (F.valuationA, E.PaymentActivity),
    (F.valuationB, E.TransactionPriceRecord),
    (F.riskA, E.FinancialLossEvent),
    (F.riskB, E.FinancialLossEvent),
    (F.lossA, E.FinancialLossEvent),
    (F.lossB, E.FinancialLossEvent),
    (F.marketQuote, E.MarketTransaction),
    (F.marketQuote, E.TransactionPriceRecord),
    (F.proposedRecovery, E.PaymentActivity),
    (F.proposedRecovery, E.FinancialLossEvent),
    (F.defaultHypothesis, E.FinancialLossEvent),
    (F.performanceA, E.FinancialLossEvent),
])
def test_no_unwarranted_occurrence_inference(tbox, finance, node, forbidden):
    assert (node, forbidden) not in rdfs_types(tbox, finance)


@pytest.mark.parametrize('node,expected', [
    (F.bond, E.DebtInstrument),
    (F.bond, E.FinancialInstrument),
    (F.scenarioA, E.InformationContent),
    (F.scenarioB, E.InformationContent),
    (F.riskA, E.InformationContent),
    (F.riskB, E.InformationContent),
    (F.valuationA, E.EconomicValueRecord),
    (F.mechanismA, E.EconomicMechanismRecord),
    (F.performanceA, E.EvidenceAssessment),
    (F.principalFlow, E.ContractualCashFlow),
])
def test_positive_rdfs_reuse_inference(tbox, finance, node, expected):
    assert (node, expected) in rdfs_types(tbox, finance)


@pytest.mark.parametrize('subject,predicate,correct,replacement', [
    (F.scenarioA, E.scenarioSource, F.paperA, F.paperB),
    (F.scenarioA, E.scenarioContext, F.valuationContextA, F.valuationContextB),
    (F.scenarioA, E.scenarioValuation, F.valuationA, F.valuationB),
    (F.scenarioA, E.scenarioAssessment, F.riskA, F.riskB),
    (F.scenarioA, E.scenarioPayoff, F.payoff, F.otherPayoff),
    (F.valuationA, E.valuationSpecification, F.modelA, F.modelB),
    (F.valuationA, E.valueContext, F.valuationContextA, F.valuationContextB),
    (F.valuationA, E.valuationPayoff, F.payoff, F.otherPayoff),
    (F.valuationA, E.valuationMethod, F.methodA, F.methodB),
    (F.riskA, E.riskExposure, F.exposure, F.otherExposure),
    (F.riskA, E.riskMethod, F.methodA, F.methodB),
    (F.mechanismA, E.pricingSource, F.paperA, F.paperB),
    (F.mechanismA, E.mechanismSpecification, F.modelA, F.modelB),
    (F.scenarioB, E.scenarioSource, F.paperB, F.paperA),
    (F.scenarioB, E.scenarioContext, F.valuationContextB, F.valuationContextA),
    (F.scenarioB, E.scenarioValuation, F.valuationB, F.valuationA),
    (F.valuationB, E.valuationSpecification, F.modelB, F.modelA),
    (F.valuationB, E.valuationMethod, F.methodB, F.methodA),
    (F.riskB, E.riskExposure, F.exposure, F.otherExposure),
    (F.mechanismB, E.pricingSource, F.paperB, F.paperA),
])
def test_cross_model_join_rejects_mutated_evidence_links(finance, subject, predicate, correct, replacement):
    assert (subject, predicate, correct) in finance
    altered = copy_graph(finance)
    altered.remove((subject, predicate, correct))
    altered.add((subject, predicate, replacement))
    assert len(rows(finance, CREDIT_PAIR)) == 2
    assert len(rows(altered, CREDIT_PAIR)) == 1


@pytest.mark.parametrize('subject,predicate,correct,replacement', [
    (F.scenarioA, E.scenarioCondition, F.assumptionA, F.assumptionB),
    (F.scenarioA, E.scenarioCondition, F.recoveryAssumptionA, F.recoveryAssumptionB),
    (F.roleA, E.roleContext, F.modelA, F.modelB),
    (F.roleA, E.roleContent, F.assumptionA, F.assumptionB),
    (F.mechanismA, E.pricingSource, F.paperA, F.paperB),
])
def test_assumption_join_detects_wrong_scope(finance, subject, predicate, correct, replacement):
    assert (subject, predicate, correct) in finance
    altered = copy_graph(finance)
    altered.remove((subject, predicate, correct))
    altered.add((subject, predicate, replacement))
    assert len(rows(altered, ASSUMPTION_PAIR)) < len(rows(finance, ASSUMPTION_PAIR))


def test_unfamiliar_scientific_valuations_join_without_financial_domain(unseen):
    assert rows(unseen, UNSEEN_PAIR) == {
        (U.scenarioA, U.valuationA, U.modelA, U.reviewA, U.fieldSource),
        (U.scenarioB, U.valuationB, U.modelB, U.reviewB, U.simulationSource),
    }


@pytest.mark.parametrize('node,forbidden', [
    (U.wetland, E.FinancialInstrument),
    (U.wetland, E.BondInstrument),
    (U.accessDuty, E.FinancialDebtObligation),
    (U.reviewA, E.FinancialRiskEstimate),
    (U.reviewB, E.FinancialRiskEstimate),
    (U.scenarioA, E.Occurrence),
    (U.proposedInspection, E.PaymentActivity),
    (U.proposedInspection, E.SettlementActivity),
])
def test_unfamiliar_domain_avoids_forced_financial_classification(tbox, unseen, node, forbidden):
    assert (node, forbidden) not in rdfs_types(tbox, unseen)


@pytest.mark.parametrize('subject,predicate,correct,replacement', [
    (U.scenarioA, E.scenarioSource, U.fieldSource, U.simulationSource),
    (U.scenarioA, E.scenarioValuation, U.valuationA, U.valuationB),
    (U.scenarioA, E.scenarioContext, U.scienceContextA, U.scienceContextB),
    (U.scenarioA, E.scenarioAssessment, U.reviewA, U.reviewB),
    (U.valuationA, E.valuationSpecification, U.modelA, U.modelB),
    (U.valuationA, E.valueContext, U.scienceContextA, U.scienceContextB),
    (U.reviewA, E.assessmentTarget, U.modelA, U.modelB),
])
def test_unfamiliar_join_rejects_source_and_model_conflation(unseen, subject, predicate, correct, replacement):
    assert (subject, predicate, correct) in unseen
    altered = copy_graph(unseen)
    altered.remove((subject, predicate, correct))
    altered.add((subject, predicate, replacement))
    assert len(rows(altered, UNSEEN_PAIR)) == 1


def test_unfamiliar_obligation_not_collapsed_into_valuation(unseen):
    assert (U.accessDuty, RDF.type, E.EconomicObligation) in unseen
    assert (U.performanceAssessment, E.assessmentTarget, U.accessDuty) in unseen
    assert (U.performanceAssessment, E.performanceSource, U.localSource) in unseen
    assert not list(unseen.subjects(RDF.type, E.FinancialLossEvent))


def test_unfamiliar_claims_have_distinct_attributions(unseen):
    a = unseen.value(U.assertionA, E.hasProvenance)
    b = unseen.value(U.assertionB, E.hasProvenance)
    assert a != b
    assert unseen.value(a, E.sourceVersion) == U.localSource
    assert unseen.value(b, E.sourceVersion) == U.fieldSource


def test_pre_existing_fic6_bond_scenario_still_joins_without_fic5_vocabulary():
    prior = load(PREVIOUS)
    assert (SIX.valuation, E.valuationSpecification, SIX.discountModel) in prior
    assert (SIX.corporateScenario, RDF.type, E.ValuationScenarioSpecification) in prior
    assert (SIX.assessment, E.performanceExposure, SIX.exposure) in prior
    assert (SIX.risk, E.riskExposure, SIX.exposure) in prior
    assert (SIX.quote, RDF.type, E.QuotedPriceRecord) in prior


def test_overlapping_new_paper_does_not_erase_previous_evidence(finance, unseen):
    both = copy_graph(finance)
    both += unseen
    assert rows(both, CREDIT_PAIR) == rows(finance, CREDIT_PAIR)
    assert rows(both, UNSEEN_PAIR) == rows(unseen, UNSEEN_PAIR)
    assert len(both) == len(finance) + len(unseen)


def test_absence_of_event_triples_does_not_claim_event_impossibility(finance):
    # Open-world RDF: this only confirms no event assertion in this fixture.
    assert not list(finance.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(finance.subjects(RDF.type, E.PaymentActivity))
    assert not list(finance.subjects(RDF.type, E.TransactionPriceRecord))
    assert (F.marketQuote, RDF.type, E.QuotedPriceRecord) in finance


def test_reusing_scenarios_does_not_require_any_new_owl_axioms(contract):
    assert not any('fixed-income-credit/credit-valuation' in path for path in contract['reused_ontology'])
    assert len(contract['non_entailments']) >= 6
    assert len(contract['references']) >= 5
