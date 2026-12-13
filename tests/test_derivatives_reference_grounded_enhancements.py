"""Post-D7, reference-grounded semantic reasoning acceptance.

No actual source is represented by the synthetic fixture instances. Tests
separate RDF retrieval, model-relative conditional deduction, finite numerical
expectations, empirical warrant, event occurrence and opt-in SHACL review.
The same rule engine must operate on financial and unfamiliar civic models.
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path
import sys

import pytest
from rdflib import Graph, URIRef, Namespace, Variable
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.scoped_conditional_reasoning import derive_model_results  # noqa: E402
from scripts.reference_reasoning_checks import (  # noqa: E402
    finite_measure_masses, possible_shared_evidence_sources, qualified_expectation,
)

E = Namespace('https://w3id.org/effo/')
H = Namespace('urn:effo:reference-enhancement:hedge:')
P = Namespace('urn:effo:reference-enhancement:pricing:')
D = Namespace('urn:effo:reference-enhancement:dynamic:')
U = Namespace('urn:effo:reference-enhancement:unseen:')
R = Namespace('urn:effo:reference-enhancement:review:')
FILES = {
    'ontology': 'ontology/extensions/reasoning/scoped-conditional-inference.ttl',
    'hedge': 'tests/fixtures/domains/derivatives/d8_scoped_hedge_rules.ttl',
    'measure': 'tests/fixtures/domains/derivatives/d8_competing_probability_measures.ttl',
    'dynamic': 'tests/fixtures/domains/derivatives/d8_dynamic_derivatives_and_real_options.ttl',
    'unseen': 'tests/fixtures/domains/derivatives/d8_heldout_science.ttl',
    'shapes': 'constraints/domains/derivatives/reference-grounded-enhancement-review.ttl',
}


def load(name: str) -> Graph:
    return Graph().parse(ROOT / FILES[name], format='turtle')


def clone(g: Graph) -> Graph:
    h = Graph()
    h += g
    return h


def conclusions(g: Graph, application: URIRef):
    result = derive_model_results(g)
    return {claim for node in result.subjects(E.resultApplication, application)
            for claim in result.objects(node, E.resultContent)}


def violations(data: Graph, shape: URIRef, subject: URIRef):
    shapes = load('shapes')
    output = set()
    for i, rule in enumerate(shapes.objects(shape, SH.sparql), 1):
        query = list(shapes.objects(rule, SH.select))
        assert len(query) == 1
        if list(data.query(str(query[0]), initBindings={Variable('this'): subject})):
            output.add(i)
    return output


@pytest.fixture(scope='module')
def model_data(): return load('hedge')


@pytest.fixture(scope='module')
def measures(): return load('measure')


@pytest.fixture(scope='module')
def dynamic(): return load('dynamic')


@pytest.fixture(scope='module')
def unseen(): return load('unseen')


@pytest.mark.parametrize('name', tuple(FILES))
def test_all_new_turtle_files_parse(name):
    assert len(load(name)) >= 30


def test_module_can_be_independently_imported():
    g = load('ontology')
    ontology = URIRef('https://w3id.org/effo/ontology/extensions/scoped-conditional-inference')
    assert (ontology, RDF.type, OWL.Ontology) in g
    assert (ontology, OWL.imports, URIRef('https://w3id.org/effo/ontology/context')) in g


def test_vocab_is_minimal_and_no_asserted_instances():
    g = load('ontology')
    assert len(set(g.subjects(RDF.type, OWL.Class))) == 1
    # The optional G1 proof-witness vocabulary extends this same module.
    # Guard the exact reviewed interface rather than freezing the pre-G1 count.
    legacy = {'rulePremise', 'ruleConclusion', 'ruleSpecification', 'ruleContext',
              'applicationRule', 'applicationPremise', 'applicationContext',
              'resultApplication', 'modelProbabilitySpace'}
    g1 = {'resultAppliedRule', 'resultPremise', 'resultDependency'}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == {E[name] for name in legacy | g1}
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))
    assert (E.ScopedInferenceRule, RDFS.subClassOf, E.InformationContent) in g


@pytest.mark.parametrize('name', ('hedge', 'measure', 'dynamic', 'unseen'))
def test_fixture_reuses_only_existing_canonical_classes_or_optional_schema(name):
    g = load(name)
    for thing in (E.PaymentActivity, E.ValuationRecord, E.FinancialInstrument):
        assert (thing, RDF.type, OWL.Class) not in g
    assert not list(g.subjects(RDF.type, OWL.Ontology))


def test_three_chained_derivations_require_joint_premises(model_data):
    expected = {H.marginFeasible, H.hedgeFeasible, H.conditionalRisk}
    assert conclusions(model_data, H.application) == expected


def test_model_result_is_non_world_level(model_data):
    result = derive_model_results(model_data)
    assert len(result) == 12
    assert not any(p in {E.hasEvidence, E.assertsContent, E.cashFlowRelatedPayment,
                         E.clearingPayment, E.assessmentConclusion} for _, p, _ in result)
    assert set(result.subjects(RDF.type, E.ScientificResult))
    assert not list(result.subjects(RDF.type, E.Proposition))
    assert (H.conditionalRisk, RDF.type, E.EconomicActivity) not in result


def test_derivation_does_not_mutate_source(model_data):
    before = set(model_data)
    derive_model_results(model_data)
    assert set(model_data) == before


def test_derivation_is_deterministic(model_data):
    assert set(derive_model_results(model_data)) == set(derive_model_results(model_data))


def test_challenged_assumptions_remain_epistemic_not_logical_retractions(model_data):
    assert (H.challenger, E.defeaterTargetAssessment, H.assessment) in model_data
    assert conclusions(model_data, H.application) == {H.marginFeasible, H.hedgeFeasible, H.conditionalRisk}
    # Warrant requires a separate assessment; the model-local 'if' remains conditional.


@pytest.mark.parametrize('missing', (H.matchedHedge, H.fundingAvailable))
def test_missing_premise_does_not_trigger_chained_conclusion(model_data, missing):
    g = clone(model_data)
    g.remove((H.application, E.applicationPremise, missing))
    assert conclusions(g, H.application) == set()


def test_wrong_model_rule_not_applied(model_data):
    assert H.unwarrantedOutcome not in conclusions(model_data, H.wrongApplication)


def test_mismatched_context_prevents_inference(model_data):
    g = clone(model_data)
    g.remove((H.application, E.applicationContext, H.scenario))
    g.add((H.application, E.applicationContext, H.otherScenario))
    assert not conclusions(g, H.application)


def test_mismatched_model_prevents_inference(model_data):
    g = clone(model_data)
    g.remove((H.application, E.usesSpecification, H.model))
    g.add((H.application, E.usesSpecification, H.alternateModel))
    assert not conclusions(g, H.application)


@pytest.mark.parametrize('predicate,object_', [
    (E.usesSpecification, H.alternateModel),
    (E.applicationContext, H.otherScenario),
])
def test_ambiguous_model_or_context_prevents_inference(model_data, predicate, object_):
    g = clone(model_data)
    g.add((H.application, predicate, object_))
    assert not conclusions(g, H.application)


def test_unscoped_conclusion_is_not_inferred(model_data):
    g = clone(model_data)
    g.remove((H.ruleFunding, E.ruleContext, H.scenario))
    assert not conclusions(g, H.application)


def test_empty_premises_not_treated_as_universal_axiom(model_data):
    g = clone(model_data)
    for item in list(g.objects(H.ruleFunding, E.rulePremise)):
        g.remove((H.ruleFunding, E.rulePremise, item))
    assert not conclusions(g, H.application)


def test_multiple_conclusions_without_explicit_selection_skipped(model_data):
    g = clone(model_data)
    g.add((H.ruleFunding, E.ruleConclusion, H.unwarrantedOutcome))
    assert not conclusions(g, H.application)


def test_bound_on_result_count_is_enforced(model_data):
    with pytest.raises(ValueError, match='bound'):
        derive_model_results(model_data, max_results=2)


def test_derived_result_ids_retain_model_and_application(model_data):
    out = derive_model_results(model_data)
    for result in out.subjects(RDF.type, E.ScientificResult):
        assert (result, E.resultSpecification, H.model) in out
        assert (result, E.resultApplication, H.application) in out


def test_novel_scientific_domain_uses_same_inference_engine(unseen):
    assert conclusions(unseen, U.trial) == {U.interventionFeasible, U.inferredEcologicalEffect}


def test_novel_claim_is_not_a_payment_a_financial_contract_or_fact(unseen):
    out = derive_model_results(unseen)
    for term in [E.PaymentActivity, E.FinancialInstrument, E.FinancialDebtObligation]:
        assert not list(out.subjects(RDF.type, term))
    assert (U.optionalGateAccess, RDF.type, E.ElectiveContractualRight) in unseen
    assert (U.tidalCommitment, RDF.type, E.DeferredExchangeCommitment) in unseen
    assert (U.inferredEcologicalEffect, RDF.type, E.Proposition) not in out


def test_heldout_rules_fail_closed_on_missing_second_premise(unseen):
    g = clone(unseen)
    g.remove((U.trial, E.applicationPremise, U.gateReliabilityAssumed))
    assert conclusions(g, U.trial) == set()


def test_heldout_revision_and_defeater_remain_distinct(unseen):
    assert (U.assertionTwo, E.supersedes, U.assertionOne) in unseen
    assert (U.defeater, E.defeaterTargetAssessment, U.scientificAssessment) in unseen
    assert (U.assertionOne, E.assertsContent, U.paperClaimOne) in unseen
    assert (U.assertionTwo, E.assertsContent, U.paperClaimTwo) in unseen
    assert (U.paperClaimTwo, RDF.type, E.ScientificResult) not in unseen


def test_distinct_price_models_have_distinct_probability_spaces(measures):
    assert (P.pricingModelOne, E.modelProbabilitySpace, P.Q1) in measures
    assert (P.pricingModelTwo, E.modelProbabilitySpace, P.Q2) in measures
    assert (P.empiricalModel, E.modelProbabilitySpace, P.P) in measures
    assert len({P.Q1, P.Q2, P.P}) == 3


@pytest.mark.parametrize('space', (P.Q1, P.Q2, P.P))
def test_all_three_finite_probability_spaces_are_complete(measures, space):
    masses = finite_measure_masses(measures, space)
    assert set(masses) == {P.down, P.flat, P.up}
    assert sum(masses.values(), Decimal(0)) == 1


def test_two_risk_neutral_candidates_price_one_option_differently(measures):
    underlying = {P.down: Decimal(50), P.flat: Decimal(100), P.up: Decimal(200)}
    payoff = {k: max(Decimal(0), v - 150) for k, v in underlying.items()}
    assert qualified_expectation(measures, P.Q1, underlying) == Decimal(100)
    assert qualified_expectation(measures, P.Q2, underlying) == Decimal(100)
    assert qualified_expectation(measures, P.Q1, payoff) == Decimal(10)
    assert qualified_expectation(measures, P.Q2, payoff) == Decimal(5)
    assert (P.valOne, E.valuationSpecification, P.pricingModelOne) in measures
    assert (P.valTwo, E.valuationSpecification, P.pricingModelTwo) in measures
    assert P.valOne != P.valTwo


def test_physical_probability_need_not_match_pricing_measure(measures):
    underlying = {P.down: Decimal(50), P.flat: Decimal(100), P.up: Decimal(200)}
    empirical_mean = qualified_expectation(measures, P.P, underlying)
    assert empirical_mean == Decimal('157.5')
    assert empirical_mean != qualified_expectation(measures, P.Q1, underlying)
    assert empirical_mean != qualified_expectation(measures, P.Q2, underlying)


def test_valuation_amounts_are_model_specific_not_quotes(measures):
    assert [Decimal(str(v)) for v in measures.objects(P.valNumberOne, E.quantityNumber)] == [Decimal(10)]
    assert [Decimal(str(v)) for v in measures.objects(P.valNumberTwo, E.quantityNumber)] == [Decimal(5)]
    assert not list(measures.subjects(RDF.type, E.TransactionPriceRecord))
    assert not list(measures.subjects(RDF.type, E.QuotedPriceRecord))


def test_finite_measure_never_fills_in_missing_probabilities(measures):
    g = clone(measures)
    for value in list(g.objects(P.q1Up, E.massNumber)):
        g.remove((P.q1Up, E.massNumber, value))
    with pytest.raises(ValueError):
        finite_measure_masses(g, P.Q1)


def test_finite_measure_rejects_unnormalised_mass(measures):
    g = clone(measures)
    for value in list(g.objects(P.q1Up, E.massNumber)):
        g.remove((P.q1Up, E.massNumber, value))
    from rdflib import Literal
    from rdflib.namespace import XSD
    g.add((P.q1Up, E.massNumber, Literal(Decimal('0.3'), datatype=XSD.decimal)))
    with pytest.raises(ValueError, match='sum to one'):
        finite_measure_masses(g, P.Q1)


def test_finite_measure_requires_all_payoffs(measures):
    with pytest.raises(ValueError, match='precisely'):
        qualified_expectation(measures, P.Q1, {P.up: Decimal(50)})


def test_finite_measure_requires_explicit_positive_discount(measures):
    with pytest.raises(ValueError, match='positive'):
        qualified_expectation(measures, P.Q1,
                              {P.down: Decimal(0), P.flat: Decimal(0), P.up: Decimal(50)},
                              discount_factor=Decimal(0))


def test_reused_epistemic_dependence_links_two_sources(measures):
    assert (P.dependence, E.evidenceDependenceMember, P.evidenceA) in measures
    assert (P.dependence, E.evidenceDependenceMember, P.evidenceB) in measures
    assert (P.dependence, E.dependenceBasis, P.sharedDataset) in measures
    assert (P.assessment, E.hasEvidence, P.evidenceA) in measures
    assert (P.assessment, E.hasEvidence, P.evidenceB) in measures


def test_shared_source_is_candidate_not_proof_of_dependence(measures):
    candidates = possible_shared_evidence_sources(measures, P.assessment)
    assert candidates == ((P.evidenceA, P.evidenceB, P.sharedDataset),)
    assert not list(measures.subjects(RDF.type, E.ScientificKnowledge))


def test_distinct_evidence_sources_are_not_falsely_flagged(measures):
    g = clone(measures)
    g.remove((P.evidenceB, E.evidenceSource, P.sharedDataset))
    g.add((P.evidenceB, E.evidenceSource, P.paperTwo))
    assert not possible_shared_evidence_sources(g, P.assessment)


def test_two_scheduled_futures_flows_remain_distinct(dynamic):
    flows = set(dynamic.objects(D.marginPlan, E.performancePlanComponent))
    assert flows == {D.marginDayOne, D.marginDayTwo}
    assert (D.marginDayOne, E.cashFlowPayer, D.partyA) in dynamic
    assert (D.marginDayTwo, E.cashFlowPayer, D.partyB) in dynamic


def test_planned_margin_is_not_actual_payment(dynamic):
    assert (D.clearing, E.clearingInstruction, D.plannedPaymentTwo) in dynamic
    assert (D.plannedPaymentTwo, RDF.type, E.PaymentActivity) not in dynamic
    assert (D.marginDayTwo, E.cashFlowRelatedPayment, D.plannedPaymentTwo) not in dynamic
    assert not list(dynamic.objects(D.marginDayTwo, E.cashFlowRelatedPayment))


def test_recorded_margin_payment_is_independent(dynamic):
    assert (D.paidDayOne, RDF.type, E.PaymentActivity) in dynamic
    assert (D.marginDayOne, E.cashFlowRelatedPayment, D.paidDayOne) in dynamic
    assert (D.paidDayOne, E.paymentAmount, D.marginAmountOne) in dynamic
    assert (D.clearing, E.clearingPayment, D.paidDayOne) in dynamic
    assert (D.marginObligation, RDF.type, E.EconomicObligation) in dynamic


def test_swap_netting_record_is_not_discharge_or_payment(dynamic):
    assert (D.swap, RDF.type, E.SwapArrangement) in dynamic
    assert len(set(dynamic.objects(D.swapPlan, E.performancePlanComponent))) == 4
    assert (D.swapClearing, E.clearingNettingRecord, D.possibleNetting) in dynamic
    assert not list(dynamic.objects(D.swapClearing, E.clearingPayment))
    assert (D.possibleNetting, RDF.type, E.PaymentActivity) not in dynamic


def test_option_right_separate_from_choice_and_exercise(dynamic):
    assert (D.exerciseRight, RDF.type, E.ElectiveContractualRight) in dynamic
    assert (D.observedDecision, RDF.type, E.ObservedChoiceRecord) in dynamic
    assert (D.exerciseRight, RDF.type, E.PaymentActivity) not in dynamic
    assert (D.observedDecision, RDF.type, E.PaymentActivity) not in dynamic


def test_managerial_real_option_not_forced_into_financial_option_class(dynamic):
    assert (D.deferProject, RDF.type, E.DecisionAlternative) in dynamic
    assert (D.deferProject, RDF.type, E.ElectiveContractualRight) not in dynamic
    assert (D.investmentChoice, RDF.type, E.OptionArrangement) not in dynamic
    assert (D.deferValuation, E.valueSubject, D.deferProject) in dynamic


def test_opt_in_shacl_shapes_are_isolated():
    shapes = load('shapes')
    expected = {R.ReviewedInferenceApplicationShape, R.ProbabilityMeasureReviewShape,
                R.EvidenceDependenceReviewShape}
    assert set(shapes.subjects(RDF.type, SH.NodeShape)) == expected
    for shape in expected:
        assert list(shapes.objects(shape, SH.targetClass))
    assert not list(shapes.triples((None, SH.targetNode, None)))


def test_nominal_rule_review_has_no_violations(model_data):
    assert not violations(model_data, R.ReviewedInferenceApplicationShape, H.application)


def test_rule_review_detects_context_mutation(model_data):
    g = clone(model_data)
    g.remove((H.ruleHedge, E.ruleContext, H.scenario))
    assert violations(g, R.ReviewedInferenceApplicationShape, H.application)


def test_nominal_measure_review_has_no_violations(measures):
    assert not violations(measures, R.ProbabilityMeasureReviewShape, P.measureReview)


def test_measure_review_detects_wrong_model(measures):
    g = clone(measures)
    g.remove((P.pricingModelOne, E.modelProbabilitySpace, P.Q1))
    assert violations(g, R.ProbabilityMeasureReviewShape, P.measureReview)


def test_nominal_dependence_review_has_no_violations(measures):
    assert not violations(measures, R.EvidenceDependenceReviewShape, P.evidenceReview)


def test_dependence_review_detects_broken_record(measures):
    g = clone(measures)
    g.remove((P.dependence, E.evidenceDependenceMember, P.evidenceB))
    assert violations(g, R.EvidenceDependenceReviewShape, P.evidenceReview)


def test_heldout_review_passes_same_nominated_rule_shape(unseen):
    assert not violations(unseen, R.ReviewedInferenceApplicationShape, U.trial)


def test_shacl_pyshacl_optional_crosscheck(model_data, measures, unseen):
    pyshacl = pytest.importorskip('pyshacl')
    merged = Graph()
    for g in (model_data, measures, unseen):
        merged += g
    conforms, _, text = pyshacl.validate(data_graph=merged, shacl_graph=load('shapes'),
                                         inference='none', advanced=False, meta_shacl=False)
    assert conforms, text


def test_no_domain_specific_literals_in_scoped_reasoner():
    source = (ROOT / 'scripts/scoped_conditional_reasoning.py').read_text()
    for term in ('BlackScholes', 'Hedge', 'futures', 'bank', 'ecology', 'ValueAtRisk'):
        assert term not in source


def test_existing_derivatives_modules_remain_standalone():
    for name in ('forward-futures-commitments', 'options-contingent-rights',
                 'swaps-multiperiod-performance', 'valuation-model-comparison',
                 'cross-domain-reasoning'):
        path = ROOT / 'ontology/domains/derivatives' / (name + '.ttl')
        assert path.is_file(), path
        assert len(Graph().parse(path, format='turtle')) > 5
