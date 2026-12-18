"""D7: final cross-domain derivatives acceptance, not an exhaustive ontology.

All ABoxes here and in D1-D6 are synthetic tests, never real financial or
scientific observations. The direct SPARQL joins below are graph retrieval;
our bounded RDFS algorithm performs *only* schema entailments. SHACL targets
only explicitly nominated reviews. Neither evidence nor model output proves
truth, settlement, default, causal transmission or an executed decision.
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
W = Namespace('urn:effo:derivatives:d6:unseen:')
N = Namespace('urn:effo:derivatives:d7:unseen:')
A = Namespace('urn:effo:derivatives:d7:acceptance:')
R = Namespace('urn:effo:derivatives:d7:review:')

MODULES = {
    'D2': 'ontology/domains/derivatives/forward-futures-commitments.ttl',
    'D3': 'ontology/domains/derivatives/options-contingent-rights.ttl',
    'D4': 'ontology/domains/derivatives/swaps-multiperiod-performance.ttl',
    'D5': 'ontology/domains/derivatives/valuation-model-comparison.ttl',
    'D6': 'ontology/domains/derivatives/cross-domain-reasoning.ttl',
}
BASE = [
    'ontology/foundations/context.ttl',
    'ontology/foundations/epistemology.ttl',
    'ontology/core/value-money.ttl',
    'ontology/core/financial-instruments.ttl',
    'ontology/domains/asset-pricing/asset-pricing-payoffs.ttl',
    'ontology/domains/statistics/statistical-inference.ttl',
    'ontology/domains/financial-networks/financial-network-foundations.ttl',
    'ontology/domains/banking/banking-balance-sheet-liquidity.ttl',
    'ontology/domains/corporate-finance/corporate-finance-valuation-scenarios.ttl',
    'ontology/domains/fixed-income-credit/debt-cash-flow-obligations.ttl',
    'ontology/extensions/epistemology/epistemic-evaluation.ttl',
]
SHAPES = 'constraints/domains/derivatives/final-acceptance-review.ttl'
REVIEWS = 'tests/fixtures/domains/derivatives/d7_existing_chain_reviews.ttl'
UNSEEN = 'tests/fixtures/domains/derivatives/d7_unseen_claim_revision.ttl'
F6 = 'tests/fixtures/domains/derivatives/d6_hedge_liquidity_network_models.ttl'
W6 = 'tests/fixtures/domains/derivatives/d6_unseen_science_contract_claims.ttl'
SPEC = 'docs/specifications/domains/derivatives-d7-acceptance.json'


def parse(path: str) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def merge(*graphs: Graph) -> Graph:
    result = Graph()
    for graph in graphs:
        result += graph
    return result


def rows(graph: Graph, query: str) -> set[tuple]:
    return {tuple(r) for r in graph.query(query)}


def selected_review_graph(all_reviews: Graph, *subjects: URIRef) -> Graph:
    selected = Graph()
    for subject in subjects:
        for p, obj in all_reviews.predicate_objects(subject):
            selected.add((subject, p, obj))
    return selected


def rdfs_materialise(schema: Graph, data: Graph) -> Graph:
    """Bounded RDFS: subclass, subproperty, property domain and range only."""
    result = merge(data)
    parents = defaultdict(set)
    superprops = defaultdict(set)
    domains = defaultdict(set)
    ranges = defaultdict(set)
    for subclass, superclass in schema.subject_objects(RDFS.subClassOf):
        if isinstance(subclass, URIRef) and isinstance(superclass, URIRef):
            parents[subclass].add(superclass)
    for subprop, superprop in schema.subject_objects(RDFS.subPropertyOf):
        if isinstance(subprop, URIRef) and isinstance(superprop, URIRef):
            superprops[subprop].add(superprop)
    for pred, cl in schema.subject_objects(RDFS.domain):
        if isinstance(cl, URIRef):
            domains[pred].add(cl)
    for pred, cl in schema.subject_objects(RDFS.range):
        if isinstance(cl, URIRef):
            ranges[pred].add(cl)
    # The actual materialised closure is bounded to the schema fragment loaded;
    # this does not claim full OWL 2 DL or arbitrary RDFS entailment.
    for _ in range(20):
        additions = set()
        for s, p, o in result:
            if p == RDF.type:
                additions.update((s, RDF.type, parent) for parent in parents[o])
            else:
                additions.update((s, superprop, o) for superprop in superprops[p])
                additions.update((s, RDF.type, cl) for cl in domains[p])
                if isinstance(o, (URIRef, BNode)):
                    additions.update((o, RDF.type, cl) for cl in ranges[p])
        additions.difference_update(result)
        if not additions:
            return result
        for triple in additions:
            result.add(triple)
    raise AssertionError('Bounded RDFS closure did not terminate')


def violations(graph: Graph, shape_graph: Graph, review: URIRef, shape: URIRef) -> set[int]:
    """Execute embedded SHACL SPARQL SELECT checks with the nominated focus node."""
    broken = set()
    for i, check in enumerate(shape_graph.objects(shape, SH.sparql), 1):
        query = list(shape_graph.objects(check, SH.select))
        assert len(query) == 1
        if list(graph.query(str(query[0]), initBindings={Variable('this'): review})):
            broken.add(i)
    return broken


FINANCE_QUERY = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?i ?flow ?entry ?v ?m WHERE {
 ?i e:instrumentAgreement ?a .
 ?a e:arrangementPerformancePlan ?plan ; e:agreementObligation ?duty .
 ?plan e:performancePlanComponent ?flow .
 ?flow e:cashFlowInstrument ?i ; e:cashFlowObligation ?duty .
 ?entry e:financialNetworkLiabilityEntryScheduledFlow ?flow ; e:financialNetworkLiabilityEntryObligation ?duty .
 ?scenario e:liquidityScenarioFlow ?flow ; e:liquidityScenarioModel ?m ;
   e:liquidityScenarioAssessment/e:financialNetworkExposureAssessmentEntry ?entry .
 ?v e:valueSubject ?i ; e:valuationSpecification ?m ; e:valuationPayoff ?payoff .
 ?payoff e:payoffSubject ?i .
}'''

MODELS_QUERY = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?subject ?first ?second ?modelOne ?modelTwo WHERE {
 ?c e:comparisonBaseline ?modelOne ; e:comparisonTarget ?modelTwo .
 ?first e:valuationSpecification ?modelOne ; e:valueSubject ?subject ;
       e:valuationPayoff ?p ; e:valueContext ?context .
 ?second e:valuationSpecification ?modelTwo ; e:valueSubject ?subject ;
       e:valuationPayoff ?p ; e:valueContext ?context .
 FILTER(?first != ?second && ?modelOne != ?modelTwo)
}'''

PROVENANCE_QUERY = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?assertion ?claim ?source WHERE {
 ?assertion a e:AssertionRecord ; e:assertsContent ?claim ;
    e:hasProvenance/e:sourceVersion ?source .
}'''


@pytest.fixture(scope='module')
def schema() -> Graph:
    return merge(*(parse(p) for p in (*BASE, *MODULES.values())))


@pytest.fixture(scope='module')
def shapes() -> Graph:
    return parse(SHAPES)


@pytest.fixture(scope='module')
def spec() -> dict:
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def existing_reviews() -> Graph:
    return parse(REVIEWS)


@pytest.fixture(scope='module')
def finance(existing_reviews) -> Graph:
    return merge(parse(F6), selected_review_graph(existing_reviews, A.financeChain, A.financeEvidence))


@pytest.fixture(scope='module')
def wetland(existing_reviews) -> Graph:
    return merge(parse(W6), selected_review_graph(existing_reviews, A.wetlandEvidence))


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return parse(UNSEEN)


@pytest.fixture(scope='module')
def full(finance, wetland, unseen) -> Graph:
    return merge(finance, wetland, unseen)


def test_acceptance_contract_complete(spec):
    assert spec['stage'] == 'D7'
    assert spec['workstream'] == 'derivatives'
    assert spec['objective'] == 'final integration, generality, epistemic acceptance'
    assert len(spec['competency_questions']) >= 30
    assert len({q['id'] for q in spec['competency_questions']}) == len(spec['competency_questions'])
    assert all(q['id'].startswith('D7-CQ') and q['question'] and q['boundary'] for q in spec['competency_questions'])


def test_reference_basis_preserves_scientific_pluralism(spec):
    joined = ' '.join(spec['references'])
    for author in ('Nagel', 'Godfrey-Smith', 'Hull', 'McDonald', 'Mazzoni', 'Ross'):
        assert author in joined
    for term in ('open-world', 'unseen', 'provenance', 'model'):
        assert term in ' '.join(spec['principles']).lower()


def test_no_new_canonical_vocabulary(spec):
    assert spec['new_canonical_vocabulary'] == {'classes': [], 'object_properties': [],
                                                'datatype_properties': [], 'named_individuals': []}
    assert not any(p.startswith('ontology/') for p in spec['added_files'])


@pytest.mark.parametrize('stage,path', list(MODULES.items()))
def test_previous_module_exists_and_is_compositional(stage, path):
    graph = parse(path)
    ids = set(graph.subjects(RDF.type, OWL.Ontology))
    assert len(ids) == 1, stage
    assert all(isinstance(value, URIRef) for ont in ids for value in graph.objects(ont, OWL.imports))


def test_d1_core_semantics_are_preserved(schema):
    # D1 audited the PRE-EXISTING instrument, contract, cash-flow and value
    # semantics; D7 does not create a replacement derivatives root class.
    expected = (
        (E.DerivativeInstrument, E.FinancialInstrument),
        (E.ScheduledCashFlow, E.ContractualCashFlow),
        (E.ContingentCashFlow, E.ContractualCashFlow),
        (E.ContractualCashFlow, E.InformationContent),
        (E.ValuationRecord, E.MonetaryValueRecord),
    )
    for sub, sup in expected:
        assert (sub, RDFS.subClassOf, sup) in schema
    assert (E.instrumentAgreement, RDFS.range, E.EconomicAgreement) in schema


def test_d1_semantics_do_not_force_performance_or_truth(schema):
    assert (E.DerivativeInstrument, RDFS.subClassOf, E.PaymentActivity) not in schema
    assert (E.ContractualCashFlow, RDFS.subClassOf, E.PaymentActivity) not in schema
    assert (E.ValuationRecord, RDFS.subClassOf, E.TransactionPriceRecord) not in schema


def test_d6_imports_prior_derivative_modules():
    g = parse(MODULES['D6'])
    imports = set(g.objects(E['ontology/domains/derivatives/cross-domain-reasoning'], OWL.imports))
    for stage in ('D2', 'D3', 'D4', 'D5'):
        module_id = next(parse(MODULES[stage]).subjects(RDF.type, OWL.Ontology))
        assert module_id in imports, stage
    assert not list(g.subjects(RDF.type, OWL.Class))
    assert not list(g.subjects(RDF.type, OWL.ObjectProperty))


def test_module_vocabulary_reused_without_name_collision():
    seen = {}
    for stage, path in MODULES.items():
        graph = parse(path)
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
            for term in graph.subjects(RDF.type, kind):
                assert term not in seen, (term, seen.get(term), stage)
                seen[term] = stage
    assert E.OptionArrangement in seen and E.SwapArrangement in seen


def test_no_new_ontology_axioms_in_review_files():
    for path in (SHAPES, REVIEWS, UNSEEN):
        graph = parse(path)
        for kind in (OWL.Ontology, OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual):
            assert not list(graph.subjects(RDF.type, kind)), (path, kind)
        assert not list(graph.triples((None, OWL.imports, None)))


def test_review_shapes_are_explicit_opt_in(shapes):
    assert set(shapes.subjects(RDF.type, SH.NodeShape)) == {
        R.ContractNetworkValuationReviewShape, R.EvidenceTraceReviewShape}
    assert set(shapes.objects(R.ContractNetworkValuationReviewShape, SH.targetClass)) == {R.ContractNetworkValuationReview}
    assert set(shapes.objects(R.EvidenceTraceReviewShape, SH.targetClass)) == {R.EvidenceTraceReview}
    assert not list(shapes.triples((None, SH.targetClass, E.DerivativeInstrument)))
    assert not list(shapes.triples((None, SH.targetClass, E.SourceVersion)))


def test_review_rules_do_not_impose_global_cardinality(shapes):
    for name in (SH.closed, SH.maxCount, SH.minInclusive, SH.maxInclusive, SH.rule, SH.construct):
        assert not list(shapes.triples((None, name, None)))
    assert not list(shapes.triples((None, SH.targetSubjectsOf, None)))
    assert not list(shapes.triples((None, SH.targetObjectsOf, None)))


def test_review_content_is_plain_asserted_graph_shapes(shapes):
    assert len(list(shapes.triples((None, SH.sparql, None)))) == 6
    assert len(list(shapes.triples((None, SH.property, None)))) == 18
    for sh_sparql in shapes.objects(None, SH.sparql):
        text = str(next(shapes.objects(sh_sparql, SH.select)))
        assert 'SELECT $this' in text
        assert 'FILTER NOT EXISTS' in text


def test_all_earlier_phase_fixture_references_available():
    for p in (F6, W6,
              'tests/fixtures/domains/derivatives/d2_commitments.ttl',
              'tests/fixtures/domains/derivatives/d3_options_and_unseen_rights.ttl',
              'tests/fixtures/domains/derivatives/d4_swaps_and_unseen_performance.ttl',
              'tests/fixtures/domains/derivatives/d5_competing_derivative_valuations.ttl',
              'tests/fixtures/domains/derivatives/d5_unseen_competing_models.ttl'):
        assert parse(p)


def test_actual_cross_domain_path_finance(finance):
    assert (F.hedge, F.dueFlow, F.networkEntry, F.valueStress, F.stressModel) in rows(finance, FINANCE_QUERY)


def test_cross_domain_joins_preserve_distinct_objects(finance):
    assert len({F.hedge, F.swapAgreement, F.fixedPlan, F.dueFlow, F.payDuty,
                F.networkEntry, F.valueStress, F.liquidityCase}) == 8
    assert (F.dueFlow, E.cashFlowRelatedPayment, None) not in finance
    assert (F.networkEntry, RDF.type, E.PaymentActivity) not in finance


def test_funding_stress_direction_not_identical_to_claim_direction(finance):
    assert (F.networkEntry, E.financialNetworkLiabilityEntryDebtor, F.bankA) in finance
    assert (F.networkEntry, E.financialNetworkLiabilityEntryCreditor, F.bankB) in finance
    assert (F.stressIdea, E.financialNetworkStressTransmissionHypothesisFrom, F.bankB) in finance
    assert (F.stressIdea, E.financialNetworkStressTransmissionHypothesisTo, F.bankA) in finance


def test_finance_competing_models_join(finance):
    assert (F.hedge, F.valueBase, F.valueStress, F.baseModel, F.stressModel) in rows(finance, MODELS_QUERY)


def test_unseen_competing_models_join(wetland):
    assert (W.wetlandAgreement, W.baselineCost, W.revisedCost, W.baselineModel, W.revisedModel) in rows(wetland, MODELS_QUERY)


def test_new_research_competing_models_join(unseen):
    assert (N.restorationCompact, N.oldEstimate, N.newEstimate, N.methodOne, N.methodTwo) in rows(unseen, MODELS_QUERY)


def test_new_unseen_arrangement_reuses_general_rights(unseen):
    assert (N.restorationCompact, RDF.type, E.DeferredExchangeCommitment) in unseen
    assert (N.optionalAccess, RDF.type, E.ElectiveContractualRight) in unseen
    assert (N.monitoringPlan, RDF.type, E.MultiPeriodPerformancePlan) in unseen
    assert (N.optionalAccess, E.exerciseEligibilityCondition, N.thresholdProposition) in unseen


def test_new_unseen_domain_has_no_forced_financial_instrument_type(schema, unseen):
    inferred = rdfs_materialise(schema, unseen)
    for cls in (E.FinancialInstrument, E.DerivativeInstrument, E.FinancialPosition, E.PaymentActivity):
        assert not list(inferred.subjects(RDF.type, cls)), cls


@pytest.mark.parametrize('subject,kind', [
    (N.restorationCompact, E.EconomicAgreement),
    (N.optionalAccess, E.DirectedClaim),
    (N.monitoringPlan, E.InformationContent),
    (N.newEstimate, E.MonetaryValueRecord),
    (N.newResult, E.InformationContent),
    (N.newDefeater, E.EvidenceAssessment),
    (F.hedge, E.FinancialInstrument),
])
def test_real_bounded_rdfs_subclass_entailments(schema, full, subject, kind):
    inferred = rdfs_materialise(schema, full)
    assert (subject, RDF.type, kind) in inferred


def test_rdfs_subproperty_entails_generic_obligation(schema, unseen):
    inferred = rdfs_materialise(schema, unseen)
    assert (N.restorationCompact, E.agreementObligation, N.monitoringDuty) in inferred
    assert (N.monitoringDuty, RDF.type, E.EconomicObligation) in inferred


def test_domain_range_inference_from_sparse_relations(schema):
    g = Graph()
    g.add((N.unknownContract, E.commitmentPerformanceObligation, N.unknownDuty))
    g.add((N.unknownReview, E.assessmentTarget, N.unknownTarget))
    inferred = rdfs_materialise(schema, g)
    assert (N.unknownContract, RDF.type, E.DeferredExchangeCommitment) in inferred
    assert (N.unknownDuty, RDF.type, E.EconomicObligation) in inferred
    assert (N.unknownReview, RDF.type, E.EvidenceAssessment) in inferred
    assert (N.unknownDuty, RDF.type, E.PaymentActivity) not in inferred


def test_new_paper_versions_remain_independent(unseen):
    claims = rows(unseen, PROVENANCE_QUERY)
    assert (N.oldAssertion, N.oldClaim, N.paperVersionOne) in claims
    assert (N.revisedAssertion, N.newClaim, N.paperVersionTwo) in claims
    assert N.oldAssertion != N.revisedAssertion and N.paperVersionOne != N.paperVersionTwo


def test_revision_keeps_historical_claim_accessible(unseen):
    assert (N.oldAssertion, E.assertsContent, N.oldClaim) in unseen
    assert (N.revisedAssertion, E.assertsContent, N.newClaim) in unseen
    assert (N.newDefeater, E.defeaterTargetAssessment, N.oldAssessment) in unseen
    assert (N.oldClaim, OWL.sameAs, N.newClaim) not in unseen


def test_evidence_sources_are_not_automatically_independent(unseen):
    assert (N.newAssessment, E.hasEvidence, N.newEvidence) in unseen
    assert (N.newEvidence, E.evidenceSource, N.independentSurvey) in unseen
    assert (N.revisedAssertion, E.hasProvenance, N.newProvenance) in unseen
    assert not list(unseen.triples((None, OWL.differentFrom, None)))


def test_scientific_claim_attribution_not_observation(unseen):
    assert (N.newResult, RDF.type, E.ScientificResult) in unseen
    assert (N.newResult, E.resultContent, N.newClaim) in unseen
    assert (N.newClaim, RDF.type, E.Occurrence) not in unseen
    assert (N.newResult, RDF.type, E.PaymentActivity) not in unseen


def test_favourable_condition_not_measured_occurrence(unseen):
    assert (N.researchPayoff, E.payoffCondition, N.thresholdProposition) in unseen
    assert (N.thresholdProposition, RDF.type, E.Proposition) in unseen
    assert not list(unseen.triples((None, E.cashFlowRelatedPayment, None)))


def test_synthesis_does_not_collapse_assumptions_into_observations(unseen):
    assert (N.roleOne, E.scientificRole, E.AssumptionRole) in unseen
    assert (N.roleTwo, E.roleContext, N.methodTwo) in unseen
    assert N.assumptionOne != N.assumptionTwo
    assert not list(unseen.triples((N.assumptionOne, RDF.type, E.Occurrence)))


def test_model_uncertainty_has_specific_target(unseen):
    assert (N.uncertainty, E.uncertaintyTarget, N.newEstimate) in unseen
    assert (N.uncertainty, E.uncertaintyDescriptionSource, N.paperVersionTwo) in unseen
    assert (N.newEstimate, RDF.type, E.TransactionPriceRecord) not in unseen


@pytest.mark.parametrize('review,shape', [
    (A.financeChain, R.ContractNetworkValuationReviewShape),
    (A.financeEvidence, R.EvidenceTraceReviewShape),
    (A.wetlandEvidence, R.EvidenceTraceReviewShape),
    (N.reviewNewPaper, R.EvidenceTraceReviewShape),
    (N.reviewOldPaper, R.EvidenceTraceReviewShape),
])
def test_positive_spatially_separate_reviews(full, shapes, review, shape):
    assert not violations(full, shapes, review, shape)


@pytest.mark.parametrize('subject,pred,object_,expected', [
    (F.hedge, E.instrumentAgreement, F.unrelatedInstrument, 1),
    (F.dueFlow, E.cashFlowObligation, F.unrelatedDuty, 1),
    (F.networkEntry, E.financialNetworkLiabilityEntryObligation, F.unrelatedDuty, 2),
    (F.liquidityCase, E.liquidityScenarioModel, F.baseModel, 2),
    (F.valueStress, E.valuationSpecification, F.baseModel, 3),
    (F.valueStress, E.valueContext, F.otherContext, 3),
    (F.hedgePayoff, E.payoffSubject, F.unrelatedInstrument, 3),
])
def test_adversarial_finance_cross_domain_links(full, shapes, subject, pred, object_, expected):
    changed = merge(full)
    changed.set((subject, pred, object_))
    assert expected in violations(changed, shapes, A.financeChain,
                                  R.ContractNetworkValuationReviewShape)


@pytest.mark.parametrize('subject,pred,object_,review,expected', [
    (F.comparisonAssertion, E.assertsContent, N.newClaim, A.financeEvidence, 1),
    (F.comparisonProvenance, E.sourceVersion, N.paperVersionTwo, A.financeEvidence, 1),
    (F.assessment, E.assessmentTarget, N.comparison, A.financeEvidence, 2),
    (F.evidence, E.evidenceSource, N.paperVersionTwo, A.financeEvidence, 2),
    (F.challenge, E.defeaterTargetAssessment, N.oldAssessment, A.financeEvidence, 3),
    (N.newProvenance, E.sourceVersion, N.paperVersionOne, N.reviewNewPaper, 1),
    (N.newAssessment, E.hasEvidence, N.oldEvidence, N.reviewNewPaper, 2),
    (N.newDefeater, E.defeaterTargetAssessment, N.newAssessment, N.reviewNewPaper, 3),
])
def test_adversarial_claim_provenance_evidence_links(full, shapes, subject, pred,
                                                        object_, review, expected):
    changed = merge(full)
    changed.set((subject, pred, object_))
    assert expected in violations(changed, shapes, review, R.EvidenceTraceReviewShape)


def test_unreviewed_partial_future_content_not_rejected(full, shapes):
    assert (N.unreadPreprint, RDF.type, E.SourceVersion) in full
    assert (N.unidentifiedHypothesis, RDF.type, E.Proposition) in full
    assert not list(full.triples((N.unreadPreprint, RDF.type, R.EvidenceTraceReview)))
    assert not list(shapes.triples((None, SH.targetClass, E.SourceVersion)))


def test_independent_new_claims_added_without_new_ontology_terms(schema, unseen):
    known = set(schema.subjects())
    for term in set(unseen.predicates()):
        if isinstance(term, URIRef) and str(term).startswith(str(E)):
            assert term in known, str(term)


def test_cross_graph_review_does_not_erase_original_claim(full):
    assert (W.comparisonAssertion, E.assertsContent, W.claim) in full
    assert (N.oldAssertion, E.assertsContent, N.oldClaim) in full
    assert (N.revisedAssertion, E.assertsContent, N.newClaim) in full
    assert (F.comparisonAssertion, E.assertsContent, F.comparisonClaim) in full


def test_no_accidental_real_payment_or_default_evidence(full):
    assert not list(full.subjects(RDF.type, E.PaymentActivity))
    assert not list(full.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(full.subjects(RDF.type, E.MarketTransaction))


def test_pyshacl_nominated_integrated_reviews(full, shapes):
    pyshacl = pytest.importorskip('pyshacl')
    conforms, _, report = pyshacl.validate(full, shacl_graph=shapes,
                                            inference='none', advanced=True)
    assert conforms, report


def test_pyshacl_rejects_targeted_corruption_but_not_unreviewed(full, shapes):
    pyshacl = pytest.importorskip('pyshacl')
    corrupted = merge(full)
    corrupted.set((N.newProvenance, E.sourceVersion, N.paperVersionOne))
    conforms, _, _ = pyshacl.validate(corrupted, shacl_graph=shapes,
                                       inference='none', advanced=True)
    assert not conforms
    unreviewed = Graph()
    unreviewed.add((N.futureClaim, RDF.type, E.Proposition))
    unreviewed.add((N.futureContract, RDF.type, E.DeferredExchangeCommitment))
    conforms, _, report = pyshacl.validate(unreviewed, shacl_graph=shapes,
                                            inference='none', advanced=True)
    assert conforms, report
