"""FIC7: final generality, provenance and integration acceptance, not a new KG.

All examples are synthetic; OWL ontology modules specify reusable concepts.
SPARQL tests explicit joins. The bounded RDFS helper tests subclass/domain/range
inference only, not full OWL 2 DL reasoning or evidence of scientific truth.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fic7:credit:')
U = Namespace('urn:effo:fic7:unseen:')
SIX = Namespace('urn:effo:fic6:integrated:')
FIVE = Namespace('urn:effo:fic5:credit:')
PROFILE_PATH = Path('ontology/profiles/effo-fixed-income-credit.ttl')
SPEC_PATH = Path('docs/specifications/domains/fixed-income-credit-fic7-acceptance.json')
PROFILE_IRI = URIRef('https://w3id.org/effo/ontology/profiles/effo-fixed-income-credit')


def load(path: str | Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def data_union(*paths: str | Path) -> Graph:
    result = Graph()
    for path in paths:
        result += load(path)
    return result


def rows(graph: Graph, query: str) -> set[tuple]:
    return {tuple(r) for r in graph.query(query)}


def copy_graph(g: Graph) -> Graph:
    out = Graph()
    out += g
    return out


def rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """Restricted domain, range and transitive subclass closure; not an OWL reasoner."""
    typ = set(data.subject_objects(RDF.type))
    parents = {}
    for child, parent in schema.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(parent)
    for subject, predicate, obj in data:
        typ.update((subject, cls) for cls in schema.objects(predicate, RDFS.domain))
        if isinstance(obj, (URIRef, BNode)):
            typ.update((obj, cls) for cls in schema.objects(predicate, RDFS.range))
    todo = list(typ)
    while todo:
        node, cls = todo.pop()
        for parent in parents.get(cls, ()):
            candidate = (node, parent)
            if candidate not in typ:
                typ.add(candidate)
                todo.append(candidate)
    return typ


@pytest.fixture(scope='module')
def contract() -> dict:
    return json.loads((ROOT / SPEC_PATH).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def schema(contract) -> Graph:
    g = Graph()
    for path in contract['reused_ontology']:
        g += load(path)
    return g


@pytest.fixture(scope='module')
def finance(contract) -> Graph:
    return data_union(contract['prior_integration_fixtures'][2], contract['fixtures'][0])


@pytest.fixture(scope='module')
def unseen(contract) -> Graph:
    return load(contract['fixtures'][1])


# Requires actual shared subject, model, source, context, method, risk, payoff,
# explanation, provenance and FIC6 banking/accounting/network connections.
# This is a SPARQL documentary join, not a theorem that a model is valid.
FINANCE_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX s: <urn:effo:fic6:integrated:>
SELECT DISTINCT ?scenario ?valuation ?model ?risk ?source ?claim WHERE {
  s:bond a e:BondInstrument ; e:instrumentAgreement ?agreement .
  ?agreement e:agreementObligation s:couponDuty .
  s:couponFlow e:cashFlowObligation s:couponDuty ; e:cashFlowInstrument s:bond .
  s:exposure e:exposurePosition s:position .
  s:position e:positionInstrument s:bond .
  ?network a e:FinancialNetworkLiabilityEntry ; e:financialNetworkLiabilityEntryObligation s:couponDuty ;
            e:financialNetworkLiabilityEntryScheduledFlow s:couponFlow .
  ?bankScenario a e:FundingLiquidityScenarioSpecification ;
                e:liquidityScenarioFlow s:couponFlow .
  ?report a e:AccountingFinancialStatement ; e:accountingFinancialStatementLine ?line .
  ?line e:accountingStatementLineMeasurement ?measurement .
  ?measurement e:measurementSubject s:position .
  ?scenario a e:ValuationScenarioSpecification ; e:scenarioSubject s:bond ;
            e:scenarioSource ?source ; e:scenarioContext ?context ;
            e:scenarioValuation ?valuation ; e:scenarioAssessment ?risk ;
            e:scenarioPayoff s:payoff .
  ?valuation a e:ValuationRecord ; e:valueSubject s:bond ;
             e:valueContext ?context ; e:valuationPayoff s:payoff ;
             e:valuationSpecification ?model ; e:valuationMethod ?method .
  ?risk a e:FinancialRiskEstimate ; e:riskExposure s:exposure ; e:riskMethod ?method .
  ?mechanism a e:PricingMechanismRecord ; e:mechanismSpecification ?model ;
             e:pricingSource ?source ; e:mechanismClaim ?claim .
  ?assertion a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance ?prov .
  ?prov e:sourceVersion ?source .
}'''

UNSEEN_JOIN = '''PREFIX e: <https://w3id.org/effo/>
PREFIX u: <urn:effo:fic7:unseen:>
SELECT DISTINCT ?scenario ?value ?model ?source ?claim WHERE {
  ?scenario a e:ValuationScenarioSpecification ; e:scenarioSubject u:sensorReservoir ;
           e:scenarioSource ?source ; e:scenarioContext ?context ;
           e:scenarioValuation ?value ; e:scenarioAssessment ?review .
  ?value a e:ValuationRecord ; e:valueSubject u:sensorReservoir ;
         e:valueContext ?context ; e:valuationSpecification ?model ;
         e:valuationMethod ?method .
  ?review a e:EvidenceAssessment ; e:assessmentTarget ?model ;
          e:assessmentConclusion ?claim ; e:assessmentMethod ?method .
  ?assertion a e:AssertionRecord ; e:assertsContent ?claim ; e:hasProvenance ?prov .
  ?prov e:sourceVersion ?source .
}'''


def test_contract_truth_and_validation_boundaries(contract):
    assert contract['stage'] == 'FIC7'
    assert contract['stage_kind'] == 'final-acceptance'
    assert contract['workstream'] == 'fixed-income-credit'
    assert contract['architecture']['new_classes'] == 0
    assert contract['architecture']['new_properties'] == 0
    assert contract['architecture']['new_restrictions'] == 0
    assert contract['architecture']['canonical_module_changes'] == 0
    assert 'SPARQL' in contract['validation']['sparql'] or 'graph pattern' in contract['validation']['sparql']
    assert 'OWL 2 DL' in contract['validation']['owl']
    assert 'GitHub' in contract['validation']['closure_rule']
    assert len(contract['competency_questions']) >= 30
    assert [item['id'] for item in contract['competency_questions']] == [
        f'FIC7-CQ{i:02d}' for i in range(1, len(contract['competency_questions']) + 1)
    ]
    assert all(item['question'] and item['acceptance_test'] for item in contract['competency_questions'])
    assert all(item['acceptance_test'] in globals() for item in contract['competency_questions'])
    assert 'no_ontology_module_phases' in contract['architecture']


def test_all_paths_exist(contract):
    for key in ('audited_modules', 'reused_ontology', 'fixtures', 'prior_integration_fixtures', 'prior_contracts'):
        for entry in contract[key]:
            assert (ROOT / entry).is_file(), entry
    assert (ROOT / PROFILE_PATH).is_file()


def test_all_phase_contracts_still_present(contract):
    phases = []
    for path in contract['prior_contracts']:
        phases.append(json.loads((ROOT / path).read_text(encoding='utf-8'))['stage'])
    assert phases == ['FIC1', 'FIC2', 'FIC3', 'FIC4', 'FIC5', 'FIC6']
    assert set(contract['architecture']['no_ontology_module_phases']) == {'FIC1', 'FIC5', 'FIC6', 'FIC7'}


def test_profile_imports_and_boundaries(contract):
    g = load(PROFILE_PATH)
    expected = {URIRef(iri) for iri in contract['profile_imports']}
    assert set(g.objects(PROFILE_IRI, OWL.imports)) == expected
    assert (PROFILE_IRI, RDF.type, OWL.Ontology) in g
    assert len(expected) == 3
    assert all('fixed-income-credit/' in str(x) for x in expected)
    assert all(not any(word in str(x) for word in ('banking', 'financial-networks', 'accounting', 'corporate-finance')) for x in expected)
    assert (PROFILE_IRI, OWL.versionIRI, None) in g


def test_profile_has_no_vocabulary_or_instances():
    g = load(PROFILE_PATH)
    assert not list(g.subjects(RDF.type, OWL.Class))
    assert not list(g.subjects(RDF.type, OWL.ObjectProperty))
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))
    assert not any(any(g.triples((None, p, None))) for p in (
        OWL.disjointWith, OWL.equivalentClass, OWL.propertyChainAxiom,
        OWL.minCardinality, OWL.maxCardinality, OWL.cardinality,
        OWL.allValuesFrom, OWL.someValuesFrom, OWL.hasValue,
    ))


def test_fic_modules_are_minimal(contract):
    modules = [load(p) for p in contract['audited_modules']]
    classes = [s for g in modules for s in g.subjects(RDF.type, OWL.Class)]
    props = [s for g in modules for p in (OWL.ObjectProperty, OWL.DatatypeProperty)
             for s in g.subjects(RDF.type, p)]
    assert len(classes) == 2  # FIC3 term structure, FIC4 contextual performance
    assert len(props) == 12  # FIC2 1, FIC3 5, FIC4 6
    assert len(classes) == len(set(classes))
    assert len(props) == len(set(props))
    assert not (set(classes) & set(props))
    for g in modules:
        for predicate in (OWL.minCardinality, OWL.maxCardinality, OWL.cardinality,
                          OWL.qualifiedCardinality, OWL.propertyChainAxiom,
                          OWL.equivalentClass, OWL.allValuesFrom, OWL.someValuesFrom):
            assert not list(g.triples((None, predicate, None)))


def test_existing_modules_do_not_import_fic7_profile(contract):
    for path in contract['reused_ontology']:
        assert PROFILE_IRI not in set(load(path).objects(None, OWL.imports)), path


def test_import_dependencies_acyclic(contract):
    graphs = [load(path) for path in contract['reused_ontology']]
    # Local phase-regression mirrors may omit ontology headers; the three
    # canonical FIC modules and the optional profile must always declare them.
    named = {}
    for graph in graphs:
        iris = list(graph.subjects(RDF.type, OWL.Ontology))
        if iris:
            assert len(iris) == 1
            named[iris[0]] = graph
    for path in contract['audited_modules']:
        assert list(load(path).subjects(RDF.type, OWL.Ontology)), path
    profile = load(PROFILE_PATH)
    named[PROFILE_IRI] = profile
    names = set(named)
    edges = {iri: set(g.objects(iri, OWL.imports)) & names for iri, g in named.items()}
    assert all(iri not in imports for iri, imports in edges.items())
    grey = set()
    black = set()

    def visit(node):
        if node in black:
            return
        assert node not in grey, f'cycle at {node}'
        grey.add(node)
        for child in edges.get(node, ()):
            visit(child)
        grey.remove(node)
        black.add(node)

    for node in names:
        visit(node)
    assert len(black) == len(names)


def test_fixtures_are_not_ontology_modules(contract):
    for path in contract['fixtures']:
        g = load(path)
        assert not list(g.subjects(RDF.type, OWL.Ontology))
        assert not list(g.subjects(RDF.type, OWL.Class))
        assert not list(g.subjects(RDF.type, OWL.ObjectProperty))
        assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))
        assert not list(g.triples((None, OWL.imports, None)))


def test_all_fic7_terms_are_existing_vocabulary(contract, schema):
    declared = {s for s, p, o in schema if isinstance(s, URIRef) and str(s).startswith(str(E))}
    used = set()
    for path in contract['fixtures']:
        g = load(path)
        for s, p, o in g:
            for value in (s, p, o):
                if isinstance(value, URIRef) and str(value).startswith(str(E)):
                    used.add(value)
    assert used <= declared, sorted(map(str, used - declared))


def test_fic6_contractual_baseline(finance):
    assert (SIX.bond, RDF.type, E.BondInstrument) in finance
    assert (SIX.agreement, E.agreementObligation, SIX.couponDuty) in finance
    assert (SIX.agreement, E.agreementObligation, SIX.principalDuty) in finance
    assert SIX.couponDuty != SIX.principalDuty
    assert (SIX.couponFlow, E.cashFlowObligation, SIX.couponDuty) in finance
    assert (SIX.principalFlow, E.cashFlowObligation, SIX.principalDuty) in finance
    assert (SIX.couponFlow, E.cashFlowObligation, SIX.principalDuty) not in finance


def test_finance_end_to_end_join(finance):
    result = rows(finance, FINANCE_JOIN)
    assert result == {
        (F.scenarioA, F.valuationA, F.modelA, F.riskA, F.researchA, F.explanationA),
        (F.scenarioB, F.valuationB, F.modelB, F.riskB, F.researchB, F.explanationB),
    }


def test_finance_competing_models(finance):
    assert len(rows(finance, FINANCE_JOIN)) == 2
    assert F.modelA != F.modelB and F.researchA != F.researchB
    assert F.contextA != F.contextB and F.methodA != F.methodB
    assert (F.valuationA, E.valueSubject, SIX.bond) in finance
    assert (F.valuationB, E.valueSubject, SIX.bond) in finance
    assert (F.scenarioA, E.scenarioSource, F.researchB) not in finance
    assert (F.valuationA, E.valuationSpecification, F.modelB) not in finance


@pytest.mark.parametrize('subject,predicate,obj', [
    (F.scenarioA, E.scenarioSource, F.researchA),
    (F.scenarioA, E.scenarioContext, F.contextA),
    (F.scenarioA, E.scenarioValuation, F.valuationA),
    (F.scenarioA, E.scenarioAssessment, F.riskA),
    (F.valuationA, E.valuationMethod, F.methodA),
    (F.valuationA, E.valuationSpecification, F.modelA),
    (F.valuationA, E.valuationPayoff, SIX.payoff),
    (F.riskA, E.riskExposure, SIX.exposure),
    (F.riskA, E.riskMethod, F.methodA),
    (F.pricingA, E.pricingSource, F.researchA),
    (F.pricingA, E.mechanismClaim, F.explanationA),
    (F.assertionA, E.hasProvenance, F.provenanceA),
    (F.provenanceA, E.sourceVersion, F.researchA),
])
def test_finance_join_mutations(finance, subject, predicate, obj):
    assert (subject, predicate, obj) in finance
    broken = copy_graph(finance)
    broken.remove((subject, predicate, obj))
    result = rows(broken, FINANCE_JOIN)
    assert result == {(F.scenarioB, F.valuationB, F.modelB, F.riskB, F.researchB, F.explanationB)}


def test_model_assumptions_are_not_events(finance, schema):
    inferred = rdfs_types(schema, finance)
    for assumption in (F.defaultAssumptionA, F.defaultAssumptionB,
                       F.recoveryAssumptionA, F.recoveryAssumptionB):
        assert (assumption, E.Proposition) in inferred
        for kind in (E.Occurrence, E.PaymentActivity, E.FinancialLossEvent):
            assert (assumption, kind) not in inferred
    assert (F.roleA, E.ScientificRoleAssignment) in inferred
    assert (F.recoveryRoleB, E.ScientificRoleAssignment) in inferred


def test_performance_dispute_source_qualification(finance):
    result = rows(finance, '''PREFIX e: <https://w3id.org/effo/>
        PREFIX s: <urn:effo:fic6:integrated:>
        SELECT ?review ?claim ?source WHERE {
          ?review a e:ObligationPerformanceAssessment ; e:assessmentTarget s:couponDuty ;
                  e:performanceCashFlow s:couponFlow ; e:assessmentConclusion ?claim ;
                  e:performanceSource ?source .
          ?assertion e:assertsContent ?claim ; e:hasProvenance ?p .
          ?p e:sourceVersion ?source .
        }''')
    assert (F.performanceA, F.claimedNonpayment, F.noticeSourceA) in result
    assert (F.performanceB, F.claimedWaiver, F.noticeSourceB) in result
    assert (F.performanceA, F.claimedNonpayment, F.noticeSourceB) not in result


def test_partial_payment_is_not_discharge(finance, schema):
    inferred = rdfs_types(schema, finance)
    assert (F.partialPayment, E.PaymentActivity) in inferred
    assert (F.partialPayment, E.Occurrence) in inferred
    assert (F.partialPayment, E.FinancialLossEvent) not in inferred
    assert (F.partialPayment, E.FinancialNetworkDischargeAssessment) not in inferred
    assert (F.partialPayment, E.TransactionPriceRecord) not in inferred
    assert (F.partialPayment, E.paymentRelatedObligation, SIX.couponDuty) in finance
    assert (SIX.couponFlow, E.cashFlowRelatedPayment, F.partialPayment) in finance


def test_proposal_is_not_observation(finance, schema):
    inferred = rdfs_types(schema, finance)
    assert (F.proposedFullRecovery, E.Entity) in inferred
    for kind in (E.PaymentActivity, E.Occurrence, E.FinancialLossEvent, E.RealisedLossRecord):
        assert (F.proposedFullRecovery, kind) not in inferred


def test_correction_does_not_change_world(finance):
    assert (F.correctedAssertionA, E.supersedes, F.assertionA) in finance
    assert (F.correctedAssertionA, E.assertsContent, F.revisedExplanationA) in finance
    assert (F.assertionA, E.assertsContent, F.explanationA) in finance
    assert (F.correctedProvenance, E.sourceVersion, F.correctionSource) in finance
    assert not list(finance.triples((F.correctedAssertionA, RDF.type, E.Occurrence)))
    assert (F.revisedExplanationA, RDF.type, E.Proposition) in finance


@pytest.mark.parametrize('resource,kind', [
    (SIX.bond, E.DebtInstrument),
    (SIX.couponFlow, E.ContractualCashFlow),
    (SIX.couponFlow, E.InformationContent),
    (F.performanceA, E.EvidenceAssessment),
    (F.scenarioA, E.InformationContent),
    (F.riskA, E.InformationContent),
    (F.partialPayment, E.EconomicActivity),
    (F.partialPayment, E.Occurrence),
    (F.assertionA, E.InformationContent),
    (F.valuationA, E.MonetaryValueRecord),
])
def test_rdfs_positive_classification(finance, schema, resource, kind):
    assert (resource, kind) in rdfs_types(schema, finance)


@pytest.mark.parametrize('resource,kind', [
    (F.modelA, E.ModelSpecification),
    (F.modelB, E.ModelSpecification),
    (F.researchA, E.SourceVersion),
    (F.contextA, E.Context),
    (F.probabilityA, E.QuantityValue),
    (F.explanationA, E.Proposition),
])
def test_rdfs_range_inference(finance, schema, resource, kind):
    assert (resource, kind) in rdfs_types(schema, finance)


def test_additive_claim_monotonicity(finance):
    baseline = copy_graph(finance)
    baseline.remove((F.scenarioB, E.scenarioValuation, F.valuationB))
    prior = rows(baseline, FINANCE_JOIN)
    expanded = rows(finance, FINANCE_JOIN)
    assert prior == {(F.scenarioA, F.valuationA, F.modelA, F.riskA, F.researchA, F.explanationA)}
    assert prior < expanded


def test_prior_fic5_cases_preserved(contract, finance):
    together = copy_graph(finance)
    together += load(contract['prior_integration_fixtures'][0])
    candidates = rows(together, '''PREFIX e: <https://w3id.org/effo/>
        SELECT ?bond ?scenario WHERE { ?scenario a e:ValuationScenarioSpecification ;
          e:scenarioSubject ?bond ; e:scenarioValuation ?v . }''')
    assert (FIVE.bond, FIVE.scenarioA) in candidates
    assert (FIVE.bond, FIVE.scenarioB) in candidates
    assert (SIX.bond, F.scenarioA) in candidates
    assert (SIX.bond, F.scenarioB) in candidates
    assert FIVE.bond != SIX.bond
    assert (FIVE.bond, OWL.sameAs, SIX.bond) not in together


def test_unseen_competing_scientific_models(unseen):
    result = rows(unseen, UNSEEN_JOIN)
    assert result == {
        (U.scenarioA, U.valuationA, U.hydrologyModelA, U.scientificSourceA, U.forecastClaimA),
        (U.scenarioB, U.valuationB, U.hydrologyModelB, U.scientificSourceB, U.forecastClaimB),
    }


def test_unseen_not_financial_by_default(unseen, schema):
    inferred = rdfs_types(schema, unseen)
    assert (U.sensorReservoir, E.Entity) in inferred
    assert (U.maintenanceDuty, E.EconomicObligation) in inferred
    for n in (U.sensorReservoir, U.maintenanceDuty, U.proposedRepair):
        assert (n, E.FinancialInstrument) not in inferred
        assert (n, E.DebtInstrument) not in inferred
        assert (n, E.BondInstrument) not in inferred
        assert (n, E.FinancialDebtObligation) not in inferred


def test_unseen_temporal_generalisation(unseen, schema):
    pts = set(unseen.objects(U.qualityTrajectory, E.termStructurePoint))
    assert pts == {U.qualityRelation1, U.qualityRelation2}
    assert (U.qualityTrajectory, E.termStructureSubject, U.sensorReservoir) in unseen
    assert (U.qualityRelation1, E.intertemporalInformationBasis, U.scientificSourceA) in unseen
    assert (U.qualityRelation2, E.intertemporalInformationBasis, U.scientificSourceB) in unseen
    inferred = rdfs_types(schema, unseen)
    assert (U.qualityTrajectory, E.InformationContent) in inferred
    assert (U.qualityRelation1, E.InformationContent) in inferred
    assert (U.qualityRelation2, E.InformationContent) in inferred
    assert (U.qualityTrajectory, E.FinancialInstrument) not in inferred


def test_unseen_proposed_action_is_not_event(unseen, schema):
    inferred = rdfs_types(schema, unseen)
    assert (U.performanceReview, E.EvidenceAssessment) in inferred
    assert (U.proposedRepair, E.Entity) in inferred
    for kind in (E.Occurrence, E.EconomicActivity, E.PaymentActivity, E.SettlementActivity):
        assert (U.proposedRepair, kind) not in inferred


def test_unseen_performance_independence(unseen):
    assert (U.performanceReview, E.assessmentTarget, U.maintenanceDuty) in unseen
    assert (U.performanceReview, E.assessmentConclusion, U.operationalClaim) in unseen
    assert (U.performanceReview, E.performanceSource, U.communitySource) in unseen
    assert (U.scenarioA, E.scenarioSource, U.scientificSourceA) in unseen
    assert U.operationalClaim != U.forecastClaimA
    assert (U.performanceReview, E.assessmentConclusion, U.forecastClaimA) not in unseen


def test_unrelated_science_claim_is_isolated(unseen, schema):
    assert (U.astrophysicsAssertion, E.assertsContent, U.astrophysicsClaim) in unseen
    assert (U.astrophysicsProvenance, E.sourceVersion, U.unrelatedAstrophysicsSource) in unseen
    assert U.astrophysicsClaim not in {r[-1] for r in rows(unseen, UNSEEN_JOIN)}
    assert (U.astrophysicsClaim, E.Proposition) in rdfs_types(schema, unseen)


def test_unreviewed_knowledge_incomplete(unseen, schema):
    assert (U.unreviewedAssertion, E.assertsContent, U.newUnreviewedClaim) in unseen
    assert (U.unreviewedClaim, RDF.type, E.Proposition) not in unseen
    assert (U.newUnreviewedClaim, RDF.type, E.Proposition) not in unseen
    assert (U.newUnreviewedClaim, E.Proposition) in rdfs_types(schema, unseen)
    assert (U.unreviewedAssertion, E.reviewStatus, E.Affirmed) not in unseen


@pytest.mark.parametrize('subject,predicate,obj', [
    (U.scenarioA, E.scenarioSource, U.scientificSourceA),
    (U.scenarioA, E.scenarioValuation, U.valuationA),
    (U.valuationA, E.valuationSpecification, U.hydrologyModelA),
    (U.valuationA, E.valuationMethod, U.methodA),
    (U.reviewA, E.assessmentConclusion, U.forecastClaimA),
    (U.forecastAssertionA, E.hasProvenance, U.forecastProvenanceA),
    (U.forecastProvenanceA, E.sourceVersion, U.scientificSourceA),
])
def test_unseen_source_mutations(unseen, subject, predicate, obj):
    assert (subject, predicate, obj) in unseen
    changed = copy_graph(unseen)
    changed.remove((subject, predicate, obj))
    assert rows(changed, UNSEEN_JOIN) == {
        (U.scenarioB, U.valuationB, U.hydrologyModelB, U.scientificSourceB, U.forecastClaimB)
    }
    # The graph remains an admissible partial statement under open-world RDF.
    assert (U.sensorReservoir, RDF.type, E.Entity) in changed


def test_unseen_additive_new_paper(unseen, schema):
    more = copy_graph(unseen)
    extra = URIRef('urn:effo:fic7:unseen:followupStudy')
    more.add((extra, E.scenarioSubject, U.sensorReservoir))
    more.add((extra, E.scenarioSource, U.newUnreviewedSource))
    inferred = rdfs_types(schema, more)
    assert (extra, E.ValuationScenarioSpecification) in inferred
    assert (extra, E.InformationContent) in inferred
    assert (extra, E.FinancialInstrument) not in inferred
    assert rows(unseen, UNSEEN_JOIN) <= rows(more, UNSEEN_JOIN)


def test_non_entailment_categories(finance, unseen, schema):
    a = rdfs_types(schema, finance)
    b = rdfs_types(schema, unseen)
    for value in (F.valuationA, F.valuationB, F.riskA, F.riskB, F.pricingA, F.pricingB):
        assert (value, E.Occurrence) not in a
        assert (value, E.PaymentActivity) not in a
        assert (value, E.FinancialLossEvent) not in a
    for value in (U.valuationA, U.valuationB, U.qualityTrajectory, U.performanceReview):
        assert (value, E.Occurrence) not in b
        assert (value, E.PaymentActivity) not in b
    assert (F.proposedFullRecovery, E.FinancialLossEvent) not in a
    assert (U.proposedRepair, E.Occurrence) not in b
