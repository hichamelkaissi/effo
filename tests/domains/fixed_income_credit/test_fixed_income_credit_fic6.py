"""FIC6: prospective cross-domain integration using existing EFFO semantics.

This test suite explicitly does not substitute for FIC5, which was absent from
main at the implementation baseline. Graphs are synthetic examples for testing
OWL/RDFS entailments and SPARQL joins, not bank observations or evidence of
true pricing, contractual default, recovery, economic causality or knowledge.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fic6:integrated:')
U = Namespace('urn:effo:fic6:unseen:')
SPEC = Path('docs/specifications/domains/fixed-income-credit-fic6-acceptance.json')
FINANCE = Path('tests/fixtures/domains/fixed-income-credit/fic6_integrated_credit_research.ttl')
UNSEEN = Path('tests/fixtures/domains/fixed-income-credit/fic6_unseen_interdisciplinary.ttl')
JAVA = Path('tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java')
HISTORICAL = Path('tests/test_specialised_reasoning_closure.py')


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def rows(g: Graph, sparql: str) -> set[tuple]:
    return {tuple(row) for row in g.query(sparql)}


def copy_graph(g: Graph) -> Graph:
    other = Graph()
    other += g
    return other


def rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """Only explicit typing plus RDFS domain, range and subclass inference."""
    inferred = set(data.subject_objects(RDF.type))
    parents: dict = {}
    for child, parent in schema.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(parent)
    for subject, pred, obj in data:
        inferred.update((subject, parent) for parent in schema.objects(pred, RDFS.domain))
        if isinstance(obj, (URIRef, BNode)):
            inferred.update((obj, parent) for parent in schema.objects(pred, RDFS.range))
    todo = list(inferred)
    while todo:
        node, kind = todo.pop()
        for parent in parents.get(kind, ()):
            candidate = (node, parent)
            if candidate not in inferred:
                inferred.add(candidate)
                todo.append(candidate)
    return inferred


CROSS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?bond ?duty ?flow ?review ?network ?scenario ?valuation ?statement WHERE {
  ?bond a e:BondInstrument ; e:instrumentAgreement ?agreement .
  ?agreement e:agreementObligation ?duty .
  ?flow e:cashFlowInstrument ?bond ; e:cashFlowObligation ?duty .
  ?review a e:ObligationPerformanceAssessment ; e:assessmentTarget ?duty ; e:performanceCashFlow ?flow ; e:performanceExposure ?exposure .
  ?exposure e:exposurePosition ?position .
  ?network a e:FinancialNetworkLiabilityEntry ; e:financialNetworkLiabilityEntryObligation ?duty ; e:financialNetworkLiabilityEntryScheduledFlow ?flow .
  ?scenario a e:FundingLiquidityScenarioSpecification ; e:liquidityScenarioFlow ?flow .
  ?valuation a e:ValuationRecord ; e:valueSubject ?bond ; e:valuationPayoff ?payoff .
  ?payoff e:payoffSubject ?bond ; e:payoffContractualFlow ?flow .
  ?statement a e:AccountingFinancialStatement ; e:accountingFinancialStatementLine ?line .
  ?line e:accountingStatementLineMeasurement ?measurement .
  ?measurement e:measurementSubject ?position .
  ?position e:positionInstrument ?bond .
}'''

CURVE = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?structure ?relation ?source ?model WHERE {
  ?structure a e:TermStructureSpecification ; e:termStructureSubject ?subject ;
             e:termStructurePoint ?relation ; e:termStructureSource ?source ;
             e:termStructureModel ?model .
  ?relation e:intertemporalSubject ?subject2 ; e:intertemporalOrigin ?start ;
            e:intertemporalTarget ?end ; e:intertemporalInformationBasis ?source .
  ?subject2 e:cashFlowInstrument ?subject .
}'''

SOURCED_MODELS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?bond ?source WHERE {
  ?pricing a e:PricingMechanismRecord ; e:pricingSubject ?bond ; e:pricingSource ?source .
  ?curve a e:TermStructureSpecification ; e:termStructureSubject ?bond ; e:termStructureSource ?source .
  ?corporate a e:ValuationScenarioSpecification ; e:scenarioSubject ?bond ; e:scenarioSource ?source .
  ?liquidity a e:FundingLiquidityScenarioSpecification ; e:liquidityScenarioSource ?source .
}'''

SOURCED_REPORTS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?report ?source WHERE {
  ?report a e:AccountingFinancialStatement ; e:accountingFinancialStatementSource ?source ; e:accountingFinancialStatementLine ?line .
  ?composition a e:PositionCompositionSpecification ; e:positionCompositionSource ?source ;
               e:positionCompositionMeasurement ?measurement .
  ?line e:accountingStatementLineMeasurement ?measurement .
}'''

SOURCED_NETWORK = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?snapshot ?edge ?source WHERE {
  ?snapshot a e:FinancialNetworkSnapshot ; e:financialNetworkSnapshotEntry ?edge ; e:financialNetworkSnapshotSource ?source .
  ?edge a e:FinancialNetworkLiabilityEntry ; e:financialNetworkLiabilityEntrySource ?source .
}'''

UNSEEN_MODELS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?structure ?model ?source WHERE {
  ?structure a e:TermStructureSpecification ; e:termStructureSubject ?subject ;
             e:termStructureModel ?model ; e:termStructureSource ?source ;
             e:termStructurePoint ?point .
  ?point e:intertemporalSubject ?subject .
}'''

UNSEEN_ASSESSMENTS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?assessment ?claim ?source WHERE {
  ?assessment a e:ObligationPerformanceAssessment ; e:assessmentTarget ?duty ;
              e:assessmentConclusion ?claim ; e:performanceSource ?source .
  ?duty a e:EconomicObligation .
}'''


@pytest.fixture(scope='module')
def spec():
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def finance():
    return load(FINANCE)


@pytest.fixture(scope='module')
def unseen():
    return load(UNSEEN)


@pytest.fixture(scope='module')
def schema(spec):
    graph = Graph()
    for path in spec['reused_ontology']:
        graph += load(Path(path))
    return graph


def test_spec_declares_fic5_gap_without_claiming_fic5_exists(spec):
    assert spec['stage'] == 'FIC6'
    assert spec['baseline_commit'] == '7280f63b6751'
    assert spec['new_vocabulary'] == {'classes': [], 'properties': [], 'restrictions': []}
    assert 'not present' in spec['dependency_status']['FIC5']
    assert spec['acceptance']['requires_FIC5'] is False
    assert spec['acceptance']['full_repository_CI_required'] is True
    assert len(spec['competency_questions']) >= 30
    assert len(spec['non_entailments']) >= 12
    assert len(spec['fixtures']) == 2


@pytest.mark.parametrize('path', [
    str(SPEC), str(FINANCE), str(UNSEEN), str(JAVA), str(HISTORICAL),
])
def test_delivery_paths_exist(path):
    assert (ROOT / path).is_file()


def test_reused_schema_paths_are_real(spec):
    for path in spec['reused_ontology']:
        assert (ROOT / path).is_file(), path
    assert len(spec['reused_ontology']) >= 20


def test_existing_ontology_has_no_new_fic6_schema(spec, schema):
    assert (E.TermStructureSpecification, RDF.type, OWL.Class) in schema
    assert (E.ObligationPerformanceAssessment, RDF.type, OWL.Class) in schema
    assert (E.cashFlowObligation, RDF.type, OWL.ObjectProperty) in schema
    for name in ('FinancialDebtObligation','FinancialRiskEstimate','ValuationRecord',
                 'FinancialNetworkLiabilityEntry','FundingLiquidityScenarioSpecification'):
        assert (E[name], RDF.type, OWL.Class) in schema


def test_finance_and_unseen_graphs_are_distinct(finance, unseen):
    assert len(finance) >= 140
    assert len(unseen) >= 35
    assert not set(finance.subjects()).intersection(set(unseen.subjects()))


def test_fic6_has_no_new_ontology_or_constraint_module(spec):
    assert 'module' not in spec
    assert 'optional_review' not in spec
    assert all(not path.endswith('.ttl') or 'fixtures/' in path for path in spec['fixtures'])


def test_integrated_credit_query_has_expected_single_join(finance):
    result = rows(finance, CROSS)
    assert result == {(F.bond, F.couponDuty, F.couponFlow, F.assessment,
                       F.networkEntry, F.liquidityScenario, F.valuation, F.statement)}


@pytest.mark.parametrize('subject,predicate,obj', [
    (F.couponFlow,E.cashFlowObligation,F.couponDuty),
    (F.assessment,E.assessmentTarget,F.couponDuty),
    (F.assessment,E.performanceCashFlow,F.couponFlow),
    (F.networkEntry,E.financialNetworkLiabilityEntryObligation,F.couponDuty),
    (F.networkEntry,E.financialNetworkLiabilityEntryScheduledFlow,F.couponFlow),
    (F.liquidityScenario,E.liquidityScenarioFlow,F.couponFlow),
    (F.valuation,E.valuationPayoff,F.payoff),
    (F.payoff,E.payoffContractualFlow,F.couponFlow),
    (F.statementLine,E.accountingStatementLineMeasurement,F.positionMeasurement),
    (F.positionMeasurement,E.measurementSubject,F.position),
    (F.position,E.positionInstrument,F.bond),
])
def test_cross_domain_join_sensitive_to_explicit_relationships(finance,subject,predicate,obj):
    mutated=copy_graph(finance)
    assert (subject,predicate,obj) in mutated
    mutated.remove((subject,predicate,obj))
    assert rows(mutated, CROSS) == set()


def test_distinct_coupon_and_principal_duties(finance):
    assert (F.couponFlow,E.cashFlowObligation,F.couponDuty) in finance
    assert (F.principalFlow,E.cashFlowObligation,F.principalDuty) in finance
    assert (F.couponFlow,E.cashFlowObligation,F.principalDuty) not in finance
    assert (F.couponDuty,OWL.sameAs,F.principalDuty) not in finance


def test_curve_preserves_explainable_time_source_and_model(finance):
    assert rows(finance,CURVE) == {(F.termStructure,F.discountPoint,F.researchSource,F.discountModel)}


@pytest.mark.parametrize('subject,predicate,obj', [
    (F.discountPoint,E.intertemporalOrigin,F.issueTime),
    (F.discountPoint,E.intertemporalTarget,F.couponDue),
    (F.discountPoint,E.intertemporalInformationBasis,F.researchSource),
    (F.termStructure,E.termStructureSource,F.researchSource),
    (F.termStructure,E.termStructureModel,F.discountModel),
    (F.termStructure,E.termStructurePoint,F.discountPoint),
])
def test_curve_join_requires_explicit_scope(finance,subject,predicate,obj):
    mutated=copy_graph(finance)
    mutated.remove((subject,predicate,obj))
    assert rows(mutated,CURVE)==set()


def test_model_and_price_sources_have_exact_multidomain_join(finance):
    assert rows(finance,SOURCED_MODELS) == {(F.bond,F.researchSource)}
    assert rows(finance,SOURCED_REPORTS) == {(F.statement,F.filingSource)}
    assert rows(finance,SOURCED_NETWORK) == {(F.networkSnapshot,F.networkEntry,F.networkSource)}


@pytest.mark.parametrize('subject,predicate,obj,query', [
    (F.priceHypothesis,E.pricingSource,F.researchSource,SOURCED_MODELS),
    (F.termStructure,E.termStructureSource,F.researchSource,SOURCED_MODELS),
    (F.corporateScenario,E.scenarioSource,F.researchSource,SOURCED_MODELS),
    (F.liquidityScenario,E.liquidityScenarioSource,F.researchSource,SOURCED_MODELS),
    (F.statement,E.accountingFinancialStatementSource,F.filingSource,SOURCED_REPORTS),
    (F.composition,E.positionCompositionSource,F.filingSource,SOURCED_REPORTS),
    (F.networkEntry,E.financialNetworkLiabilityEntrySource,F.networkSource,SOURCED_NETWORK),
    (F.networkSnapshot,E.financialNetworkSnapshotSource,F.networkSource,SOURCED_NETWORK),
])
def test_source_mutation_breaks_corresponding_query(finance,subject,predicate,obj,query):
    altered=copy_graph(finance)
    assert (subject,predicate,obj) in altered
    altered.remove((subject,predicate,obj))
    altered.add((subject,predicate,F.marketSource))
    assert rows(altered,query)==set()


def test_attribution_does_not_assert_a_transaction(finance):
    assert (F.priceHypothesis,E.pricingTransaction,None) not in finance
    assert (F.quote,RDF.type,E.QuotedPriceRecord) in finance
    assert (F.quote,E.priceExchangeOccurrence,None) not in finance
    assert not list(finance.subjects(RDF.type,E.MarketTransaction))


def test_predicted_default_is_not_observed(finance):
    assert (F.risk,RDF.type,E.FinancialRiskEstimate) in finance
    assert (F.risk,E.riskOutcome,F.predictedDefault) in finance
    assert not list(finance.subjects(RDF.type,E.FinancialLossEvent))
    assert not list(finance.subjects(RDF.type,E.RealisedLossRecord))


def test_two_separately_attributed_credit_assessments(finance):
    assert (F.assessment,E.performanceSource,F.assessmentSource) in finance
    assert (F.alternativeAssessment,E.performanceSource,F.contractSource) in finance
    assert (F.assessment,E.assessmentConclusion,F.reportedDelay) in finance
    assert (F.alternativeAssessment,E.assessmentConclusion,F.alternativeExplanation) in finance
    assert (F.assessment,E.assessmentTarget,F.couponDuty) in finance
    assert (F.alternativeAssessment,E.assessmentTarget,F.couponDuty) in finance


def test_proposed_payment_stays_untyped_as_event(finance,schema):
    inferred=rdfs_types(schema,finance)
    assert (F.proposedPayment,E.Entity) in inferred
    for cls in (E.Occurrence,E.EconomicActivity,E.PaymentActivity,E.SettlementActivity):
        assert (F.proposedPayment,cls) not in inferred
    assert not list(finance.subjects(RDF.type,E.PaymentActivity))


def test_financial_type_entailments_are_genuine_rdfs(finance,schema):
    inferred=rdfs_types(schema,finance)
    for node,cls in [
        (F.bond,E.DebtInstrument),(F.bond,E.FinancialInstrument),
        (F.couponDuty,E.EconomicObligation),(F.couponFlow,E.ContractualCashFlow),
        (F.position,E.FinancialPosition),(F.assessment,E.EvidenceAssessment),
        (F.discountPoint,E.InformationContent),(F.termStructure,E.InformationContent),
        (F.statement,E.InformationContent),(F.liquidityScenario,E.InformationContent),
        (F.networkEntry,E.InformationContent),
    ]:
        assert (node,cls) in inferred,(node,cls)


@pytest.mark.parametrize('claim', [
    E.PaymentActivity,E.SettlementActivity,E.MarketTransaction,E.FinancialLossEvent,
    E.RealisedLossRecord,E.LegalEnforceabilityAssessment,
])
def test_no_unsupported_real_world_occurrences_are_inferred(finance,schema,claim):
    inferred=rdfs_types(schema,finance)
    assert (F.risk,claim) not in inferred
    assert (F.priceHypothesis,claim) not in inferred
    assert (F.assessment,claim) not in inferred
    assert (F.termStructure,claim) not in inferred


def test_unseen_curve_reuses_general_temporal_description(unseen):
    result=rows(unseen,UNSEEN_MODELS)
    assert result == {
        (U.timeSeries,U.ecologicalModel,U.communitySource),
        (U.alternativeTimeSeries,U.alternateModel,U.researchSource),
    }


def test_unseen_independent_claims_and_sources(unseen):
    assert rows(unseen,UNSEEN_ASSESSMENTS) == {
        (U.performanceAssessment,U.accessCondition,U.communitySource),
        (U.competingAssessment,U.contraryObservation,U.researchSource),
    }
    assert (U.reportedAccess,E.hasProvenance,U.provenanceA) in unseen
    assert (U.reportedNonAccess,E.hasProvenance,U.provenanceB) in unseen


@pytest.mark.parametrize('subject,predicate,obj', [
    (U.performanceAssessment,E.assessmentTarget,U.accessDuty),
    (U.performanceAssessment,E.performanceSource,U.communitySource),
    (U.competingAssessment,E.assessmentTarget,U.accessDuty),
    (U.competingAssessment,E.performanceSource,U.researchSource),
])
def test_unseen_claim_mutation_breaks_some_attribution(unseen,subject,predicate,obj):
    changed=copy_graph(unseen)
    changed.remove((subject,predicate,obj))
    assert len(rows(changed,UNSEEN_ASSESSMENTS))==1


@pytest.mark.parametrize('forbidden', [
    E.FinancialDebtObligation,E.BondInstrument,E.FinancialInstrument,
    E.PaymentActivity,E.MarketTransaction,E.FinancialLossEvent,
])
def test_unseen_domain_stays_nonfinancial(unseen,schema,forbidden):
    inferred=rdfs_types(schema,unseen)
    assert (U.accessDuty,forbidden) not in inferred
    assert (U.wetland,forbidden) not in inferred
    assert (U.accessCandidate,forbidden) not in inferred


def test_unseen_incomplete_record_not_invalidated_by_open_world(unseen,schema):
    inferred=rdfs_types(schema,unseen)
    assert (U.accessDuty,E.EconomicObligation) in inferred
    assert (U.performanceAssessment,E.EvidenceAssessment) in inferred
    assert (U.timeSeries,E.InformationContent) in inferred
    assert (U.accessCandidate,E.Entity) in inferred
    assert (U.accessCandidate,E.Occurrence) not in inferred
    assert not list(unseen.subjects(RDF.type,E.FinancialPosition))


def test_no_universal_arbitrage_default_or_causal_inference(finance,unseen,schema):
    inferred=rdfs_types(schema,finance)
    novel=rdfs_types(schema,unseen)
    assert (F.termStructure,E.MarketTransaction) not in inferred
    assert (F.liquidityScenario,E.Occurrence) not in inferred
    assert (F.priceHypothesis,E.FinancialLossEvent) not in inferred
    assert (U.alternativeTimeSeries,E.EconomicActivity) not in novel


def test_ap5_java_repair_preserves_archival_label_and_independent_tests():
    contents=(ROOT/JAVA).read_text(encoding='utf-8')
    assert 'require(documents.containsKey(intertemporalIRI), "AP5: independent intertemporal ontology head");' in contents
    assert 'heads.remove(intertemporalIRI); // Preserve independent closure and OWL 2 DL checks below.' in contents
    assert 'documents.containsKey(intertemporalIRI) && heads.remove(intertemporalIRI)' not in contents
    for fragment in (
        'AP5: independent six-document intertemporal closure',
        'AP5: intertemporal OWL 2 DL profile',
        'AP5: intertemporal consistency and named-class satisfiability',
        'AP5: intertemporal epistemic non-entailments',
    ):
        assert fragment in contents


def test_ap5_python_repair_retains_independent_closure_and_scope():
    """Check actual module dependency semantics, never a frozen source-code line.

    Independent importability is a property of a module's import closure;
    it does not require the module to remain a head of the global import graph.
    The standalone six-document closures are also tested by the historical
    specialised-reasoning suite.
    """
    base = URIRef('https://w3id.org/effo/ontology/effo')
    ap5 = URIRef('https://w3id.org/effo/ontology/domains/asset-pricing-intertemporal')
    e4 = URIRef('https://w3id.org/effo/ontology/domains/statistical-inference')
    d5 = URIRef('https://w3id.org/effo/ontology/domains/derivatives/valuation-model-comparison')
    def imports(path, iri):
        graph = load(Path(path))
        assert (iri, RDF.type, OWL.Ontology) in graph
        return set(graph.objects(iri, OWL.imports))

    # AP5 and E4 retain independent, foundation-only direct imports.
    assert imports('ontology/domains/asset-pricing/asset-pricing-intertemporal.ttl', ap5) == {base}
    assert imports('ontology/domains/statistics/statistical-inference.ttl', e4) == {base}
    # E4 is also a legitimate dependency of D5, not necessarily a graph head.
    assert e4 in imports('ontology/domains/derivatives/valuation-model-comparison.ttl', d5)
    assert ap5 != e4


def test_regression_exposes_model_and_reality_as_distinct_graphs(finance,unseen):
    assert (F.predictedDefault,RDF.type,E.Proposition) in finance
    assert (U.accessCondition,RDF.type,E.Proposition) in unseen
    assert not list(finance.subjects(RDF.type,E.FinancialLossEvent))
    assert not list(unseen.subjects(RDF.type,E.PaymentActivity))
