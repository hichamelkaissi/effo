"""D6: open-world, cross-domain symbolic reasoning and opt-in graph reviews.

All instance data are synthetic. Bounded RDFS consequences, SPARQL retrieval,
source-qualified assessments and SHACL integrity review are NOT interchangeable.
The absence of an asserted triple does not establish its negation. No financial
forecast, paper, belief or modelled loss here is a real-world claim.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef, Variable
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:derivatives:d6:finance:')
U = Namespace('urn:effo:derivatives:d6:unseen:')
R = Namespace('urn:effo:derivatives:d6:review:')
MODULE = Path('ontology/domains/derivatives/cross-domain-reasoning.ttl')
SHAPES = Path('constraints/domains/derivatives/cross-domain-reasoning-review.ttl')
FINANCE = Path('tests/fixtures/domains/derivatives/d6_hedge_liquidity_network_models.ttl')
UNSEEN = Path('tests/fixtures/domains/derivatives/d6_unseen_science_contract_claims.ttl')
SPEC = Path('docs/specifications/domains/derivatives-d6-competencies.json')
REUSED = (
    Path('ontology/foundations/context.ttl'),
    Path('ontology/core/value-money.ttl'),
    Path('ontology/core/financial-instruments.ttl'),
    Path('ontology/domains/asset-pricing/asset-pricing-payoffs.ttl'),
    Path('ontology/domains/derivatives/forward-futures-commitments.ttl'),
    Path('ontology/domains/derivatives/options-contingent-rights.ttl'),
    Path('ontology/domains/derivatives/swaps-multiperiod-performance.ttl'),
    Path('ontology/domains/financial-networks/financial-network-foundations.ttl'),
    Path('ontology/domains/banking/banking-balance-sheet-liquidity.ttl'),
    Path('ontology/domains/corporate-finance/corporate-finance-valuation-scenarios.ttl'),
    Path('ontology/domains/game-theory/game-theory.ttl'),
    Path('ontology/domains/fixed-income-credit/debt-cash-flow-obligations.ttl'),
)


def parse(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def clone(g: Graph) -> Graph:
    result = Graph()
    result += g
    return result


@pytest.fixture(scope='module')
def module() -> Graph:
    return parse(MODULE)


@pytest.fixture(scope='module')
def shapes() -> Graph:
    return parse(SHAPES)


@pytest.fixture(scope='module')
def finance() -> Graph:
    return parse(FINANCE)


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return parse(UNSEEN)


@pytest.fixture(scope='module')
def schema() -> Graph:
    g = Graph()
    for path in REUSED:
        g += parse(path)
    return g


@pytest.fixture(scope='module')
def spec() -> dict:
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


def bounded_rdfs(schema: Graph, data: Graph) -> Graph:
    """Materialise a deliberately bounded RDFS subproperty, domain, range and type fragment.

    This is NOT full OWL 2 DL, does not perform scientific inference,
    and never uses missing data as a negative premise.
    """
    g = clone(data)
    super_props = defaultdict(set)
    for child, parent in schema.subject_objects(RDFS.subPropertyOf):
        super_props[child].add(parent)
    parents = defaultdict(set)
    for child, parent in schema.subject_objects(RDFS.subClassOf):
        if isinstance(parent, URIRef):
            parents[child].add(parent)
    changed = True
    while changed:
        changed = False
        additions = set()
        for s, p, o in g:
            for parent in super_props.get(p, ()):
                additions.add((s, parent, o))
            for cls in schema.objects(p, RDFS.domain):
                additions.add((s, RDF.type, cls))
            if isinstance(o, (URIRef, BNode)):
                for cls in schema.objects(p, RDFS.range):
                    additions.add((o, RDF.type, cls))
            if p == RDF.type:
                for cls in parents.get(o, ()):
                    additions.add((s, RDF.type, cls))
        new = additions - set(g)
        if new:
            for triple in new:
                g.add(triple)
            changed = True
    return g


def violations(data: Graph, shapes: Graph, target: URIRef, shape: URIRef) -> set[int]:
    """Execute actual embedded SHACL SELECT text as SPARQL (not a SHACL engine)."""
    errors = set()
    for index, constraint in enumerate(shapes.objects(shape, SH.sparql), start=1):
        q = list(shapes.objects(constraint, SH.select))
        assert len(q) == 1
        if list(data.query(str(q[0]), initBindings={Variable('this'): target})):
            errors.add(index)
    return errors


def finance_path_rows(g: Graph) -> set[tuple]:
    q = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?instrument ?flow ?entry ?scenario ?stress ?source WHERE {
  ?instrument e:instrumentAgreement ?agreement .
  ?agreement e:arrangementPerformancePlan ?plan ; e:agreementObligation ?obligation .
  ?plan e:performancePlanComponent ?flow .
  ?flow e:cashFlowInstrument ?instrument ; e:cashFlowObligation ?obligation .
  ?entry e:financialNetworkLiabilityEntryScheduledFlow ?flow ; e:financialNetworkLiabilityEntryObligation ?obligation ;
         e:financialNetworkLiabilityEntrySource ?source .
  ?assessment e:financialNetworkExposureAssessmentEntry ?entry ; e:financialNetworkExposureAssessmentExposure ?exposure .
  ?scenario e:liquidityScenarioFlow ?flow ; e:liquidityScenarioAssessment ?assessment ;
            e:liquidityScenarioModel ?model ; e:liquidityScenarioSource ?source .
  ?stress e:financialNetworkStressTransmissionHypothesisEntry ?entry ; e:financialNetworkStressTransmissionHypothesisModel ?model ; e:financialNetworkStressTransmissionHypothesisSource ?source .
}'''
    return {tuple(row) for row in g.query(q)}


def scientific_rows(g: Graph) -> set[tuple]:
    q = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?model ?claim ?source ?assessment WHERE {
  ?result a e:ScientificResult ; e:resultSpecification ?model ; e:resultContent ?claim .
  ?assertion e:assertsContent ?claim ; e:hasProvenance/e:sourceVersion ?source .
  ?comparison e:comparisonTarget ?model .
  ?assessment e:assessmentTarget ?comparison ; e:hasEvidence/e:evidenceSource ?evidenceSource .
}'''
    return {tuple(row) for row in g.query(q)}


def model_rows(g: Graph) -> set[tuple]:
    q = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?subject ?first ?second ?comparison ?source WHERE {
  ?comparison e:comparisonBaseline ?a ; e:comparisonTarget ?b ;
              e:comparisonAssertion/e:hasProvenance/e:sourceVersion ?source .
  ?first e:valuationSpecification ?a ; e:valueSubject ?subject ;
         e:valuationPayoff ?payoff ; e:valueContext ?context .
  ?second e:valuationSpecification ?b ; e:valueSubject ?subject ;
          e:valuationPayoff ?payoff ; e:valueContext ?context .
  FILTER(?first != ?second && ?a != ?b)
}'''
    return {tuple(row) for row in g.query(q)}


def test_d6_contract_and_questions(spec):
    assert spec['stage'] == 'D6' and spec['workstream'] == 'derivatives'
    assert spec['new_canonical_vocabulary'] == {
        'classes': [], 'object_properties': [], 'datatype_properties': [], 'named_individuals': []}
    cq = spec['competency_questions']
    assert len(cq) >= 25
    assert len({q['id'] for q in cq}) == len(cq)
    assert all(q['id'].startswith('D6-CQ') and q['question'] and q['epistemic_boundary'] for q in cq)
    references = ' '.join(spec['reference_basis'])
    assert all(author in references for author in ('Nagel', 'Godfrey-Smith', 'Hull', 'McDonald', 'Mazzoni', 'Ross'))


def test_d6_no_new_classes_properties_or_global_rules(module):
    assert len(set(module.subjects(RDF.type, OWL.Ontology))) == 1
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual):
        assert not list(module.subjects(RDF.type, kind))
    for predicate in (OWL.equivalentClass, OWL.disjointWith, OWL.sameAs,
                      OWL.propertyChainAxiom, OWL.cardinality, OWL.minCardinality,
                      OWL.maxCardinality, OWL.hasKey, OWL.oneOf):
        assert not list(module.triples((None, predicate, None)))


def test_d6_optional_composition_imports(module):
    ontology = E['ontology/domains/derivatives/cross-domain-reasoning']
    assert (ontology, RDF.type, OWL.Ontology) in module
    assert set(module.objects(ontology, OWL.imports)) == set(map(lambda p: E[p], (
        'ontology/domains/derivatives/forward-futures-commitments',
        'ontology/domains/derivatives/options-contingent-rights',
        'ontology/domains/derivatives/swaps-multiperiod-performance',
        'ontology/domains/derivatives/valuation-model-comparison',
        'ontology/domains/financial-network-foundations',
        'ontology/domains/banking-balance-sheet-liquidity',
        'ontology/domains/corporate-finance-valuation-scenarios',
        'ontology/domains/game-theory',
        'ontology/domains/fixed-income-credit/debt-cash-flow-obligations',
    )))
    assert not list(module.triples((ontology, OWL.imports, E['ontology/domains/derivatives/d6-fixture'])))


def test_two_opt_in_review_shapes_not_targeting_canonical_class(shapes):
    assert set(shapes.subjects(RDF.type, SH.NodeShape)) == {
        R.InstrumentNetworkReviewShape, R.CrossModelReviewShape}
    assert set(shapes.objects(R.InstrumentNetworkReviewShape, SH.targetClass)) == {R.InstrumentNetworkReview}
    assert set(shapes.objects(R.CrossModelReviewShape, SH.targetClass)) == {R.CrossModelReview}
    assert len(list(shapes.objects(R.InstrumentNetworkReviewShape, SH.sparql))) == 3
    assert len(list(shapes.objects(R.CrossModelReviewShape, SH.sparql))) == 2
    assert len(list(shapes.objects(R.InstrumentNetworkReviewShape, SH.property))) == 7
    assert len(list(shapes.objects(R.CrossModelReviewShape, SH.property))) == 8
    assert not list(shapes.triples((None, SH.closed, None)))
    for cls in (E.DerivativeInstrument, E.ValuationRecord, E.EconomicAgreement):
        assert not list(shapes.triples((None, SH.targetClass, cls)))


def test_reused_ontology_declares_needed_semantics(schema):
    for term in ('SwapArrangement', 'MultiPeriodPerformancePlan', 'DeferredExchangeCommitment',
                 'ElectiveContractualRight', 'ValuationRecord', 'ModelComparison',
                 'FinancialNetworkLiabilityEntry', 'FundingLiquidityScenarioSpecification',
                 'ValuationScenarioSpecification', 'GameBeliefAttribution'):
        assert (E[term], RDF.type, OWL.Class) in schema, term
    for term in ('instrumentAgreement', 'arrangementPerformancePlan', 'performancePlanComponent',
                 'cashFlowObligation', 'financialNetworkLiabilityEntryScheduledFlow', 'financialNetworkStressTransmissionHypothesisModel',
                 'liquidityScenarioAssessment', 'scenarioValuation', 'gameBeliefAttributionClaim',
                 'hasEvidence', 'comparisonBaseline', 'valuationSpecification'):
        assert (E[term], RDF.type, OWL.ObjectProperty) in schema, term


def test_financial_join_across_independent_domains(finance):
    assert (F.hedge, F.dueFlow, F.networkEntry, F.liquidityCase,
            F.stressIdea, F.networkMemo) in finance_path_rows(finance)


def test_financial_join_respects_obligation_identity(finance):
    assert (F.dueFlow, E.cashFlowObligation, F.payDuty) in finance
    assert (F.networkEntry, E.financialNetworkLiabilityEntryObligation, F.payDuty) in finance
    assert (F.swapAgreement, E.agreementObligation, F.payDuty) in finance


def test_stress_direction_not_same_as_liability_direction(finance):
    assert (F.networkEntry, E.financialNetworkLiabilityEntryDebtor, F.bankA) in finance
    assert (F.networkEntry, E.financialNetworkLiabilityEntryCreditor, F.bankB) in finance
    assert (F.stressIdea, E.financialNetworkStressTransmissionHypothesisFrom, F.bankB) in finance
    assert (F.stressIdea, E.financialNetworkStressTransmissionHypothesisTo, F.bankA) in finance


def test_banking_and_network_source_alignment(finance):
    assert (F.liquidityCase, E.liquidityScenarioSource, F.networkMemo) in finance
    assert (F.networkAssessment, E.financialNetworkExposureAssessmentSource, F.networkMemo) in finance
    assert (F.networkEntry, E.financialNetworkLiabilityEntrySource, F.networkMemo) in finance
    assert F.modelMemo != F.networkMemo


def test_corporate_scenario_join_uses_same_valuation_and_payoff(finance):
    assert (F.corporateScenario, E.scenarioValuation, F.valueStress) in finance
    assert (F.corporateScenario, E.scenarioPayoff, F.hedgePayoff) in finance
    assert (F.valueStress, E.valuationPayoff, F.hedgePayoff) in finance


def test_strategic_belief_is_model_indexed_not_observed(finance):
    assert (F.beliefAttribution, E.gameBeliefAttributionModel, F.stressModel) in finance
    assert (F.beliefAttribution, E.gameBeliefAttributionClaim, F.beliefClaim) in finance
    assert (F.beliefAttribution, E.gameBeliefAttributionSource, F.networkMemo) in finance
    assert not list(finance.subjects(RDF.type, E.ObservedChoiceRecord))


@pytest.mark.parametrize('data,review,shape', [
    ('finance', F.reviewNetwork, R.InstrumentNetworkReviewShape),
    ('finance', F.reviewModels, R.CrossModelReviewShape),
    ('unseen', U.reviewModels, R.CrossModelReviewShape),
])
def test_valid_embedded_sparql_review(request, shapes, data, review, shape):
    assert violations(request.getfixturevalue(data), shapes, review, shape) == set()


def test_model_comparison_financial(finance):
    assert (F.hedge, F.valueBase, F.valueStress, F.comparison, F.modelMemo) in model_rows(finance)
    assert F.valueBase != F.valueStress


def test_model_comparison_unseen(unseen):
    assert (U.wetlandAgreement, U.baselineCost, U.revisedCost,
            U.comparison, U.futurePaper) in model_rows(unseen)


def test_values_model_specific_not_traded_prices(finance):
    assert (F.valueBase, RDF.type, E.ValuationRecord) in finance
    assert (F.valueStress, RDF.type, E.ValuationRecord) in finance
    assert (F.quote, RDF.type, E.QuotedPriceRecord) in finance
    assert not list(finance.triples((None, E.priceExchangeOccurrence, None)))


def test_model_assumptions_are_roles_not_observations(finance, unseen):
    assert (F.baseRole, E.roleContext, F.baseModel) in finance
    assert (F.stressRole, E.roleContext, F.stressModel) in finance
    assert (U.revisedRole, E.roleContext, U.revisedModel) in unseen
    assert not list(finance.subjects(RDF.type, E.OutputObservation))


def test_independent_evidence_may_have_different_source(finance):
    assert (F.comparisonProvenance, E.sourceVersion, F.modelMemo) in finance
    assert (F.evidence, E.evidenceSource, F.independentStudy) in finance
    assert F.modelMemo != F.independentStudy


def test_uncertainty_and_defeater_not_truth_assertions(finance, unseen):
    assert (F.uncertainty, E.uncertaintyTarget, F.valueStress) in finance
    assert (F.challenge, E.defeaterTargetAssessment, F.assessment) in finance
    assert (U.defeater, E.defeaterTargetAssessment, U.assessment) in unseen
    assert (U.counterAssessment, E.assessmentTarget, U.comparison) in unseen
    assert U.reviewConclusion != U.counterConclusion


def test_unseen_contract_not_automatically_financial(unseen):
    assert (U.wetlandAgreement, RDF.type, E.DeferredExchangeCommitment) in unseen
    assert (U.restorationPlan, E.performancePlanComponent, U.inspectionPlan) in unseen
    assert (U.restorationPlan, E.performancePlanComponent, U.plantingPlan) in unseen
    assert (U.accessRight, E.exerciseEligibilityCondition, U.waterThreshold) in unseen
    assert not list(unseen.subjects(RDF.type, E.DerivativeInstrument))


def test_unseen_new_paper_claim_is_retrievable(unseen):
    results = scientific_rows(unseen)
    assert (U.revisedModel, U.claim, U.futurePaper, U.assessment) in results
    assert (U.revisedModel, U.claim, U.futurePaper, U.counterAssessment) in results


def test_unseen_assertion_does_not_imply_empirical_truth(unseen):
    assert (U.comparisonAssertion, E.assertsContent, U.claim) in unseen
    assert (U.scienceResult, E.resultContent, U.claim) in unseen
    assert (U.waterThreshold, RDF.type, E.Proposition) in unseen
    assert not list(unseen.subjects(RDF.type, E.PaymentActivity))


@pytest.mark.parametrize('subject,superclass', [
    (F.swapAgreement, E.EconomicAgreement),
    (F.fixedPlan, E.InformationContent),
    (F.networkEntry, E.InformationContent),
    (F.liquidityCase, E.InformationContent),
    (F.valueStress, E.MonetaryValueRecord),
    (F.comparison, E.InformationContent),
    (U.wetlandAgreement, E.EconomicAgreement),
    (U.restorationPlan, E.InformationContent),
    (U.accessRight, E.DirectedClaim),
    (U.scienceResult, E.InformationContent),
])
def test_bounded_real_rdfs_subclass_inference(schema, finance, unseen, subject, superclass):
    data = finance if str(subject).startswith(str(F)) else unseen
    assert (subject, RDF.type, superclass) in bounded_rdfs(schema, data)


def test_subproperty_inference_without_extra_canonical_rule(schema, unseen):
    inferred = bounded_rdfs(schema, unseen)
    assert (U.wetlandAgreement, E.agreementObligation, U.restorationDuty) in inferred
    assert (U.wetlandAgreement, RDF.type, E.EconomicAgreement) in inferred


def test_sparse_domain_range_entailment_for_new_unseen_record(schema):
    sparse = Graph()
    unknown = U.newUnknownValue
    sparse.add((unknown, E.valuationSpecification, U.newModel))
    sparse.add((unknown, E.valuationPayoff, U.newPayoff))
    inferred = bounded_rdfs(schema, sparse)
    assert (unknown, RDF.type, E.ValuationRecord) in inferred
    assert (U.newModel, RDF.type, E.ModelSpecification) in inferred
    assert (U.newPayoff, RDF.type, E.PayoffSpecification) in inferred
    assert (unknown, RDF.type, E.TransactionPriceRecord) not in inferred
    assert (unknown, RDF.type, E.PaymentActivity) not in inferred


def test_no_payment_default_or_contagion_event_from_model(schema, finance):
    inferred = bounded_rdfs(schema, finance)
    for cls in (E.PaymentActivity, E.FinancialLossEvent, E.SettlementActivity):
        assert not list(inferred.subjects(RDF.type, cls))
    assert (F.stressIdea, RDF.type, E.FinancialNetworkStressTransmissionHypothesis) in inferred
    assert (F.networkEntry, RDF.type, E.FinancialNetworkLiabilityEntry) in inferred


def test_source_swap_does_not_break_unrelated_financial_join(finance):
    altered = clone(finance)
    altered.set((F.comparisonProvenance, E.sourceVersion, F.unrelatedSource))
    assert finance_path_rows(altered) == finance_path_rows(finance)


def test_corrupt_flow_identity_breaks_financial_join(finance, shapes):
    changed = clone(finance)
    changed.set((F.dueFlow, E.cashFlowInstrument, F.unrelatedInstrument))
    assert not finance_path_rows(changed)
    assert 1 in violations(changed, shapes, F.reviewNetwork, R.InstrumentNetworkReviewShape)


def test_corrupt_contractual_plan_breaks_review(finance, shapes):
    changed = clone(finance)
    changed.remove((F.fixedPlan, E.performancePlanComponent, F.dueFlow))
    assert 1 in violations(changed, shapes, F.reviewNetwork, R.InstrumentNetworkReviewShape)


def test_corrupt_obligation_breaks_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.networkEntry, E.financialNetworkLiabilityEntryObligation, F.otherDuty))
    assert 2 in violations(changed, shapes, F.reviewNetwork, R.InstrumentNetworkReviewShape)
    assert not finance_path_rows(changed)


def test_wrong_network_source_breaks_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.networkEntry, E.financialNetworkLiabilityEntrySource, F.unrelatedSource))
    assert 2 in violations(changed, shapes, F.reviewNetwork, R.InstrumentNetworkReviewShape)


def test_wrong_network_exposure_breaks_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.networkAssessment, E.financialNetworkExposureAssessmentExposure, F.unrelatedExposure))
    assert 2 in violations(changed, shapes, F.reviewNetwork, R.InstrumentNetworkReviewShape)


def test_wrong_stress_model_breaks_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.stressIdea, E.financialNetworkStressTransmissionHypothesisModel, F.baseModel))
    assert 3 in violations(changed, shapes, F.reviewNetwork, R.InstrumentNetworkReviewShape)
    assert not finance_path_rows(changed)


def test_reversed_stress_direction_does_not_break_structural_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.stressIdea, E.financialNetworkStressTransmissionHypothesisFrom, F.bankA))
    changed.set((F.stressIdea, E.financialNetworkStressTransmissionHypothesisTo, F.bankB))
    assert violations(changed, shapes, F.reviewNetwork, R.InstrumentNetworkReviewShape) == set()


def test_corrupt_model_identity_breaks_model_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.comparison, E.comparisonTarget, F.baseModel))
    assert 1 in violations(changed, shapes, F.reviewModels, R.CrossModelReviewShape)


def test_corrupt_model_context_breaks_model_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.valueStress, E.valueContext, F.otherContext))
    assert 1 in violations(changed, shapes, F.reviewModels, R.CrossModelReviewShape)


def test_corrupt_model_payoff_breaks_model_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.valueStress, E.valuationPayoff, F.otherPayoff))
    assert 1 in violations(changed, shapes, F.reviewModels, R.CrossModelReviewShape)


def test_corrupt_provenance_breaks_model_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.comparisonProvenance, E.sourceVersion, F.unrelatedSource))
    assert 2 in violations(changed, shapes, F.reviewModels, R.CrossModelReviewShape)


def test_corrupt_evidence_target_breaks_model_review(finance, shapes):
    changed = clone(finance)
    changed.set((F.assessment, E.assessmentTarget, F.otherComparison))
    assert 2 in violations(changed, shapes, F.reviewModels, R.CrossModelReviewShape)


def test_unseen_corrupt_source_breaks_review(unseen, shapes):
    changed = clone(unseen)
    changed.set((U.provenance, E.sourceVersion, U.unrelatedPaper))
    assert 2 in violations(changed, shapes, U.reviewModels, R.CrossModelReviewShape)


def test_unseen_corrupt_model_context_breaks_review(unseen, shapes):
    changed = clone(unseen)
    changed.set((U.revisedCost, E.valueContext, U.otherContext))
    assert 1 in violations(changed, shapes, U.reviewModels, R.CrossModelReviewShape)


def test_unreviewed_sparse_records_are_not_globally_rejected(shapes, finance):
    # SHACL targets ONLY an explicit review class; an unreviewed partial record
    # is not interpreted as impossible or false.
    assert (F.unrelatedInstrument, RDF.type, E.DerivativeInstrument) in finance
    assert not list(finance.triples((F.unrelatedInstrument, RDF.type, R.InstrumentNetworkReview)))
    assert not list(shapes.triples((None, SH.targetClass, E.DerivativeInstrument)))


def test_nonfinancial_graph_is_not_force_classified_by_domain_review(schema, unseen):
    inferred = bounded_rdfs(schema, unseen)
    for cls in (E.DerivativeInstrument, E.FinancialNetworkLiabilityEntry,
                E.FinancialNetworkStressTransmissionHypothesis):
        assert not list(inferred.subjects(RDF.type, cls))


def test_pyshacl_positive_optional(shapes, finance, unseen):
    validator = pytest.importorskip('pyshacl')
    for data in (finance, unseen):
        conforms, _, report = validator.validate(data, shacl_graph=shapes,
                                                  inference='none', advanced=True)
        assert conforms, report


def test_pyshacl_negative_optional(shapes, finance):
    validator = pytest.importorskip('pyshacl')
    changed = clone(finance)
    changed.set((F.networkEntry, E.financialNetworkLiabilityEntryObligation, F.unrelatedDuty))
    conforms, _, _ = validator.validate(changed, shacl_graph=shapes,
                                        inference='none', advanced=True)
    assert not conforms
