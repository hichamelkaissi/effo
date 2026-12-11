"""C4: general valuation scenarios, risk, contingency and evidential boundaries.

Structural and SPARQL tests are local checks. Small RDFS materialisation is not
full OWL 2 DL classification; GitHub's standard reasoning workflow is separate.
"""
from pathlib import Path
import importlib.util

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
C = Namespace('urn:effo:cf4:corporate:')
U = Namespace('urn:effo:cf4:unseen:')
P = Namespace('urn:effo:cf4:review:')
ONTOLOGY = Path('ontology/domains/corporate-finance/corporate-finance-valuation-scenarios.ttl')
SHAPES = Path('constraints/domains/corporate-finance/corporate-finance-valuation-review.ttl')
FIXTURES = Path('tests/fixtures/domains/corporate-finance')
IRI = E['ontology/domains/corporate-finance-valuation-scenarios']
IMPORTS = {E['ontology/domains/corporate-finance-claims'],
           E['ontology/domains/asset-pricing-payoffs']}
LINKS = {
    'scenarioSubject': E.Entity,
    'scenarioContext': E.Context,
    'scenarioCondition': E.Proposition,
    'scenarioValuation': E.ValuationRecord,
    'scenarioPayoff': E.PayoffSpecification,
    'scenarioAssessment': E.Entity,
    'scenarioFinancing': E.ResourceAllocationSpecification,
    'scenarioSource': E.SourceVersion,
}


def parse(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def schema():
    return parse(ONTOLOGY)


@pytest.fixture(scope='module')
def shapes():
    return parse(SHAPES)


@pytest.fixture(scope='module')
def firm():
    return parse(FIXTURES / 'c4_corporate_valuation.ttl')


@pytest.fixture(scope='module')
def unseen():
    return parse(FIXTURES / 'c4_unseen_valuation.ttl')


def test_new_vocabulary_is_one_optional_class_with_local_imports(schema):
    assert (IRI, RDF.type, OWL.Ontology) in schema
    assert set(schema.objects(IRI, OWL.imports)) == IMPORTS
    assert set(schema.subjects(RDF.type, OWL.Class)) == {E.ValuationScenarioSpecification}
    assert (E.ValuationScenarioSpecification, RDFS.subClassOf, E.InformationContent) in schema
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == set(E[x] for x in LINKS)
    assert not list(schema.triples((None, OWL.equivalentClass, None)))
    assert not list(schema.triples((None, OWL.propertyChainAxiom, None)))
    assert not list(schema.triples((None, OWL.allValuesFrom, None)))
    assert not list(schema.triples((None, OWL.someValuesFrom, None)))
    assert not list(schema.triples((None, OWL.disjointWith, None)))


@pytest.mark.parametrize('name,range_class', sorted(LINKS.items()))
def test_links_are_reusable_and_do_not_require_a_finance_theory(schema, name, range_class):
    prop = E[name]
    assert (prop, RDF.type, OWL.ObjectProperty) in schema
    assert (prop, RDFS.domain, E.ValuationScenarioSpecification) in schema
    assert (prop, RDFS.range, range_class) in schema
    assert not list(schema.triples((prop, OWL.inverseOf, None)))
    assert not list(schema.triples((prop, OWL.propertyDisjointWith, None)))
    assert not list(schema.triples((prop, RDF.type, OWL.FunctionalProperty)))


def test_rdfs_entailment_without_false_empirical_conclusions(schema):
    """Check actual domain/range/subclass entailment with a tiny RDFS fragment."""
    graph = Graph()
    graph += schema
    graph.add((C.untypedAnalysis, E.scenarioValuation, C.unknownValue))
    graph.add((C.untypedAnalysis, E.scenarioCondition, C.uncheckedCondition))
    graph.add((C.untypedAnalysis, E.scenarioSubject, C.unclassifiedSubject))
    while True:
        before = len(graph)
        for pred, domain in list(graph.subject_objects(RDFS.domain)):
            for subj in list(graph.subjects(pred, None)):
                graph.add((subj, RDF.type, domain))
        for pred, range_class in list(graph.subject_objects(RDFS.range)):
            for obj in list(graph.objects(None, pred)):
                if not isinstance(obj, Literal):
                    graph.add((obj, RDF.type, range_class))
        for cls, superclass in list(graph.subject_objects(RDFS.subClassOf)):
            for subj in list(graph.subjects(RDF.type, cls)):
                graph.add((subj, RDF.type, superclass))
        if len(graph) == before:
            break
    for triple in ((C.untypedAnalysis, RDF.type, E.ValuationScenarioSpecification),
                   (C.untypedAnalysis, RDF.type, E.InformationContent),
                   (C.unknownValue, RDF.type, E.ValuationRecord),
                   (C.uncheckedCondition, RDF.type, E.Proposition),
                   (C.unclassifiedSubject, RDF.type, E.Entity)):
        assert triple in graph
    for forbidden in (E.PaymentActivity, E.FinancialLossEvent,
                      E.TransactionPriceRecord, E.EquityInstrument):
        assert (C.untypedAnalysis, RDF.type, forbidden) not in graph
        assert (C.unclassifiedSubject, RDF.type, forbidden) not in graph


def test_firm_has_distinct_model_contexts_and_valuations(firm):
    result = list(firm.query('''PREFIX e: <https://w3id.org/effo/>
SELECT ?scenario ?context ?valuation ?model WHERE {
  ?scenario e:scenarioSubject ?firm ; e:scenarioContext ?context ;
            e:scenarioValuation ?valuation .
  ?valuation e:valuationSpecification ?model .
}''', initBindings={'firm': C.firm}))
    assert set(map(tuple, result)) == {
        (C.originalScenario, C.originalContext, C.originalValue, C.discountModel),
        (C.stressScenario, C.stressContext, C.stressValue, C.stressModel),
    }
    assert (C.originalScenario, E.scenarioCondition, C.originalAssumption) in firm
    assert (C.stressScenario, E.scenarioCondition, C.stressAssumption) in firm


def test_multiple_stress_valuations_can_coexist_without_forced_agreement(firm):
    assert set(firm.objects(C.stressScenario, E.scenarioValuation)) == {
        C.stressValue, C.independentStressValue}
    assert (C.stressValue, E.valuationMethod, C.stressMethod) in firm
    assert (C.independentStressValue, E.valuationMethod, C.marketBasedMethod) in firm
    assert (C.stressValue, OWL.sameAs, C.independentStressValue) not in firm
    assert (C.stressValue, RDF.type, E.TransactionPriceRecord) not in firm
    assert (C.independentStressValue, RDF.type, E.TransactionPriceRecord) not in firm


def test_risk_estimate_does_not_imply_realised_loss_or_payment(firm):
    assert (C.stressRisk, RDF.type, E.FinancialRiskEstimate) in firm
    assert (C.stressRisk, E.riskOutcome, C.lossProposition) in firm
    assert (C.stressScenario, E.scenarioAssessment, C.potentialLoss) in firm
    assert (C.potentialLoss, RDF.type, E.PotentialLossEstimate) in firm
    assert (C.lossProposition, RDF.type, E.FinancialLossEvent) not in firm
    assert not list(firm.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(firm.subjects(RDF.type, E.PaymentActivity))
    assert not list(firm.subjects(RDF.type, E.SettlementActivity))


def test_financing_and_claims_are_related_but_not_executed(firm):
    assert (C.stressScenario, E.scenarioFinancing, C.financePlan) in firm
    assert (C.financePlan, RDF.type, E.ResourceAllocationSpecification) in firm
    assert (C.financePlan, E.allocationSource, C.hybridInstrument) in firm
    assert (C.hybridInstrument, RDF.type, E.FinancialInstrument) in firm
    assert (C.hybridInstrument, RDF.type, E.DebtInstrument) not in firm
    assert (C.hybridInstrument, RDF.type, E.EquityInstrument) not in firm
    assert (C.claimSpec, E.claimRelationContext, C.stressContext) in firm
    assert (C.claimSpec, RDF.type, E.ClaimRelationSpecification) in firm
    assert not list(firm.subjects(RDF.type, E.EconomicTransaction))


def test_source_and_evidence_do_not_establish_empirical_truth(firm):
    assert (C.stressScenario, E.scenarioSource, C.sourceTwo) in firm
    assert (C.stressEvidence, E.evidenceSource, C.sourceTwo) in firm
    assert (C.stressEvaluation, E.assessmentConclusion, E.Inconclusive) in firm
    assert (C.stressEvaluation, E.assessmentTarget, C.stressValue) in firm
    assert not list(firm.triples((C.stressAssumption, E.isTrue, None)))
    assert not list(firm.triples((C.stressScenario, E.hasEstablishedTruth, None)))


def test_unfamiliar_noncorporate_case_still_uses_same_ontology(unseen):
    assert (U.community, RDF.type, E.Organisation) in unseen
    assert (U.community, RDF.type, E.Firm) not in unseen
    assert (U.floodBarrier, RDF.type, E.MaterialResource) in unseen
    assert (U.ordinaryScenario, RDF.type, E.ValuationScenarioSpecification) in unseen
    assert (U.stormScenario, RDF.type, E.ValuationScenarioSpecification) in unseen
    assert (U.stormScenario, E.scenarioSubject, U.floodBarrier) in unseen
    assert not list(unseen.subjects(RDF.type, E.DebtInstrument))
    assert not list(unseen.subjects(RDF.type, E.EquityInstrument))


def test_context_change_preserves_original_analysis_but_not_transfer(unseen):
    assert (U.ordinaryScenario, E.scenarioContext, U.ordinarySeason) in unseen
    assert (U.stormScenario, E.scenarioContext, U.severeStorm) in unseen
    assert (U.ordinaryScenario, E.scenarioCondition, U.ordinaryCondition) in unseen
    assert (U.stormScenario, E.scenarioCondition, U.extremeCondition) in unseen
    assert (U.ordinaryValue, E.valueContext, U.ordinarySeason) in unseen
    assert (U.stormValue, E.valueContext, U.severeStorm) in unseen
    assert (U.stormScenario, E.scenarioAssessment, U.uncertaintyReview) in unseen
    assert (U.uncertaintyReview, E.assessmentConclusion, E.Inconclusive) in unseen
    assert (U.ordinaryValue, E.valueContext, U.severeStorm) not in unseen


def _shacl_select(shapes):
    shape = P.ReadyForValuationReviewShape
    assert (shape, SH.targetClass, P.ReadyForValuationReview) in shapes
    values = []
    for node in shapes.objects(shape, SH.sparql):
        values.extend(str(v) for v in shapes.objects(node, SH.select))
    assert len(values) == 1
    return values[0].replace('$this', '?this')


def _violations(data, shapes, item):
    query = _shacl_select(shapes)
    return list(data.query(query, initBindings={'this': item}))


@pytest.mark.parametrize('case_fixture,review', [
    ('firm', C.reviewOriginal),
    ('firm', C.reviewStress),
    ('unseen', U.reviewStorm),
])
def test_opt_in_review_succeeds_when_scope_is_traceable(shapes, firm, unseen,
                                                            case_fixture, review):
    g = firm if case_fixture == 'firm' else unseen
    assert (review, RDF.type, P.ReadyForValuationReview) in g
    assert not _violations(g, shapes, review)


@pytest.mark.parametrize('predicate,replacement', [
    (P.reviewContext, C.originalContext),
    (P.reviewSource, C.sourceOne),
    (P.reviewValuation, C.originalValue),
    (P.reviewSubject, C.hybridInstrument),
])
def test_opt_in_review_flags_wrong_link_without_changing_the_ontology(shapes, firm,
                                                                         predicate, replacement):
    g = Graph()
    g += firm
    old = next(g.objects(C.reviewStress, predicate))
    g.remove((C.reviewStress, predicate, old))
    g.add((C.reviewStress, predicate, replacement))
    assert _violations(g, shapes, C.reviewStress)
    assert not _violations(firm, shapes, C.reviewStress)


def test_new_unchecked_scenario_needs_no_source_or_method_to_exist(schema, firm):
    g = Graph()
    g += schema
    g += firm
    g.add((C.unverifiedNewTheoryScenario, RDF.type, E.ValuationScenarioSpecification))
    g.add((C.unverifiedNewTheoryScenario, E.scenarioCondition, C.unknownAssumption))
    assert (C.unverifiedNewTheoryScenario, RDF.type,
            P.ReadyForValuationReview) not in g
    assert (C.unverifiedNewTheoryScenario, RDF.type,
            E.ValuationScenarioSpecification) in g


def test_review_shape_not_global_and_no_automatic_causal_rankings(shapes, schema):
    assert set(shapes.objects(None, SH.targetClass)) == {P.ReadyForValuationReview}
    assert not list(shapes.triples((None, SH.targetClass, E.ValuationScenarioSpecification)))
    assert not list(schema.triples((None, OWL.TransitiveProperty, None)))
    assert not list(schema.triples((None, OWL.FunctionalProperty, None)))


def test_live_repository_import_closure_and_fixture_vocabulary_if_available(schema, firm, unseen):
    """Validate against actual checkout when present; independent ZIP can run locally."""
    if not (ROOT / 'scripts/inspect_ontology_modules.py').is_file():
        # The standalone patch's tests still check its declared dependency IRIs.
        assert set(schema.objects(IRI, OWL.imports)) == IMPORTS
        return
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    closure = plan(modules, [str(IRI)])
    assert {str(iri) for iri in IMPORTS} <= {row['iri'] for row in closure}
    complete = Graph()
    for row in closure:
        complete.parse(ROOT / row['path'], format='turtle')
    for graph in (firm, unseen):
        for subj, pred, obj in graph:
            if str(pred).startswith(str(E)):
                assert ((pred, RDF.type, OWL.ObjectProperty) in complete or
                        (pred, RDF.type, OWL.DatatypeProperty) in complete), (subj, pred)
            if pred == RDF.type and str(obj).startswith(str(E)):
                assert (obj, RDF.type, OWL.Class) in complete, obj


def test_pyshacl_if_installed_does_not_report_bad_ready_case(shapes, firm, unseen):
    """In GitHub CI pySHACL is pinned; ZIP-local mode uses SPARQL checks above."""
    if importlib.util.find_spec('pyshacl') is None:
        assert not _violations(firm, shapes, C.reviewStress)
        return
    from pyshacl import validate
    for graph in (firm, unseen):
        conforms, _, report = validate(graph, shacl_graph=shapes, advanced=True,
                                        inference='none', abort_on_first=False)
        assert conforms, report
