"""C2 reusable resource allocation and financing/investment competencies.

The local RDF/SPARQL checks are structural. Full OWL 2 DL entailment and
consistency are separate from these checks. The opt-in SHACL profile is
exercised with pySHACL when present, with a narrow structural fallback.
"""
from pathlib import Path
import importlib.util

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:cf2:firm:')
U = Namespace('urn:effo:cf2:unseen:')
P = Namespace('urn:effo:cf2:review:')
ONTO_PATH = Path('ontology/domains/corporate-finance/corporate-finance-allocation.ttl')
SHAPE_PATH = Path('constraints/domains/corporate-finance/corporate-finance-allocation-review.ttl')
FIX_PATH = Path('tests/fixtures/domains/corporate-finance')
ONTOLOGY_IRI = E['ontology/domains/corporate-finance-allocation']
CORE_IRI = E['ontology/core/decisions']
PROPERTIES = {
    'allocationSource': E.Entity,
    'allocationUse': E.Entity,
    'allocationDecision': E.DecisionSituation,
    'allocationAlternative': E.DecisionAlternative,
    'allocationContext': E.Context,
    'allocationCondition': E.Proposition,
}


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def ontology():
    return load(ONTO_PATH)


@pytest.fixture(scope='module')
def shapes():
    return load(SHAPE_PATH)


@pytest.fixture(scope='module')
def firm():
    return load(FIX_PATH / 'c2_investment_financing.ttl')


@pytest.fixture(scope='module')
def unfamiliar():
    return load(FIX_PATH / 'c2_unseen_domain.ttl')


def test_module_is_opt_in_and_has_no_import_expansion(ontology):
    assert (ONTOLOGY_IRI, RDF.type, OWL.Ontology) in ontology
    assert set(ontology.objects(ONTOLOGY_IRI, OWL.imports)) == {CORE_IRI}
    assert (E.ResourceAllocationSpecification, RDFS.subClassOf, E.InformationContent) in ontology
    # No textbook axioms, identity rules, cardinalities or hard-coded objectives.
    assert set(ontology.subjects(RDF.type, OWL.Class)) == {E.ResourceAllocationSpecification}
    assert not set(ontology.predicates()) & {
        OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom,
        OWL.hasKey, OWL.minCardinality, OWL.maxCardinality, OWL.cardinality,
        OWL.someValuesFrom, OWL.allValuesFrom, OWL.disjointWith,
    }


@pytest.mark.parametrize('name,target_class', list(PROPERTIES.items()))
def test_reusable_properties_have_correct_scope(ontology, name, target_class):
    property_iri = E[name]
    assert (property_iri, RDF.type, OWL.ObjectProperty) in ontology
    assert (property_iri, RDFS.domain, E.ResourceAllocationSpecification) in ontology
    assert (property_iri, RDFS.range, target_class) in ontology


def test_property_domain_supports_general_classification(ontology):
    # Sound domain + subclass RDFS steps; not an external OWL reasoner run.
    data = Graph()
    data.add((F.untaggedAllocation, E.allocationSource, F.cashReserve))
    domains = set(ontology.objects(E.allocationSource, RDFS.domain))
    inferred = {(F.untaggedAllocation, RDF.type, domain) for domain in domains}
    assert (F.untaggedAllocation, RDF.type, E.ResourceAllocationSpecification) in inferred
    assert (E.ResourceAllocationSpecification, RDFS.subClassOf, E.InformationContent) in ontology
    assert (F.untaggedAllocation, RDF.type, E.InvestmentActivity) not in inferred
    assert (F.untaggedAllocation, RDF.type, E.PaymentActivity) not in inferred


def test_financing_is_not_exhausted_by_debt_equity(firm):
    assert (F.variableIncomeInstrument, RDF.type, E.FinancialInstrument) in firm
    assert (F.variableIncomeInstrument, RDF.type, E.DebtInstrument) not in firm
    assert (F.variableIncomeInstrument, RDF.type, E.EquityInstrument) not in firm
    alternatives = set(firm.objects(F.fundingChoice, E.feasibleAlternative))
    assert alternatives == {F.borrow, F.useReserves, F.issueEquity, F.hybrid}


@pytest.mark.parametrize('allocation,source,alternative', [
    (F.debtFunding, F.debtInstrument, F.borrow),
    (F.retainedFunding, F.cashReserve, F.useReserves),
    (F.equityFunding, F.equityInstrument, F.issueEquity),
])
def test_sources_and_uses_are_explicit_not_proven_occurrences(firm, allocation, source, alternative):
    assert (allocation, RDF.type, E.ResourceAllocationSpecification) in firm
    assert (allocation, E.allocationSource, source) in firm
    assert (allocation, E.allocationUse, F.equipmentPlan) in firm
    assert (allocation, E.allocationAlternative, alternative) in firm
    assert (allocation, E.allocationDecision, F.fundingChoice) in firm
    assert (source, RDF.type, E.PaymentActivity) not in firm


def test_multiple_hybrid_inputs_and_uses_do_not_assert_pairwise_transfers(firm):
    assert set(firm.objects(F.hybridFunding, E.allocationSource)) == {
        F.cashReserve, F.variableIncomeInstrument}
    assert set(firm.objects(F.hybridFunding, E.allocationUse)) == {
        F.equipmentPlan, F.employeeTrainingPlan}
    assert set(firm.objects(F.hybridFunding, E.allocationCondition)) == {
        F.operatingForecastApplicable, F.stakeholderAgreement}
    assert not list(firm.subjects(RDF.type, E.ResourceTransfer))
    assert not list(firm.subjects(RDF.type, E.PaymentActivity))
    assert not list(firm.subjects(RDF.type, E.InvestmentActivity))
    # A pooled proposed allocation does not create separate source-to-use edges.
    assert (F.cashReserve, E.allocationUse, F.equipmentPlan) not in firm
    assert (F.variableIncomeInstrument, E.allocationUse, F.employeeTrainingPlan) not in firm


def test_recorded_choice_does_not_execute_financing(firm):
    assert (F.boardSelection, E.selectedAlternative, F.hybrid) in firm
    assert (F.boardSelection, E.choiceSource, F.boardRecord) in firm
    assert (F.boardSelection, RDF.type, E.PaymentActivity) not in firm
    assert not list(firm.subjects(RDF.type, E.FinancialLiabilityPosition))


def test_same_resources_may_be_considered_across_rival_decisions(firm):
    source_allocations = set(firm.subjects(E.allocationSource, F.cashReserve))
    assert {F.retainedFunding, F.hybridFunding, F.payoutAllocation,
            F.reinvestmentAllocation} <= source_allocations
    assert {F.payoutAllocation, F.reinvestmentAllocation} <= set(
        firm.subjects(E.allocationDecision, F.payoutChoice))
    # No unprovided accounting identity or cash-availability axiom is inferred.
    assert not list(firm.subjects(RDF.type, E.PaymentActivity))


def test_investment_appraisal_separates_target_objective_and_source(firm):
    assert (F.valuationA, E.valuationMethod, F.methodA) in firm
    assert (F.valuationB, E.valueContext, F.allocationContextB) in firm
    assert set(firm.subjects(E.valueSubject, F.project)) == {F.valuationA, F.valuationB}
    assert (F.recommendationForOwners, E.conditionalObjective, F.shareholderObjective) in firm
    assert (F.recommendationForCommunity, E.conditionalObjective, F.communityObjective) in firm
    assert (F.appraisalA, E.assessmentConclusion, E.Supports) in firm
    assert (F.appraisalB, E.assessmentConclusion, E.Inconclusive) in firm
    assert (F.evidenceA, E.evidenceSource, F.cashflowProjection) in firm
    assert (F.valuationA, OWL.sameAs, F.valuationB) not in firm


def test_expected_versus_realised_economic_outcomes(firm):
    assert (F.projection, E.expectationSource, F.cashflowProjection) in firm
    assert (F.projection, E.expectationPeriod, F.futurePeriod) in firm
    assert not list(firm.subjects(RDF.type, E.RealisedOutcomeRecord))


def test_unseen_application_reuses_terms_without_financial_or_legal_type_restrictions(unfamiliar):
    assert (U.regionalConsortium, RDF.type, E.Organisation) in unfamiliar
    assert (U.unclassifiedResource, RDF.type, E.Entity) in unfamiliar
    assert (U.unclassifiedModel, RDF.type, E.ModelSpecification) in unfamiliar
    assert not list(unfamiliar.objects(U.unclassifiedModel, E.memberOfFamily))
    assert set(unfamiliar.objects(U.careProposal, E.allocationSource)) == {
        U.waterCapacity, U.volunteerTime}
    assert (U.careProposal, E.allocationUse, U.clinicPlan) in unfamiliar
    assert (U.careProposal, E.allocationCondition, U.climatePressure) in unfamiliar
    assert (U.unresolvedProposal, RDF.type, E.ResourceAllocationSpecification) in unfamiliar
    assert (U.unresolvedProposal, E.allocationSource, None) not in unfamiliar
    assert not list(unfamiliar.subjects(RDF.type, E.PaymentActivity))


def test_original_publication_does_not_entail_new_context(unfamiliar):
    assert (U.requireCleanWater, E.hasApplicability, U.originalStudyContext) in unfamiliar
    assert (U.climatePressure, E.hasApplicability, U.targetSetting) in unfamiliar
    assert (U.originalClaim, E.assertsContent, U.requireCleanWater) in unfamiliar
    assert (U.originalProvenance, E.sourceVersion, U.laterPaper) in unfamiliar
    assert (U.targetAssessment, E.assessmentConclusion, E.Inconclusive) in unfamiliar
    assert (U.originalClaim, E.assertsContent, U.climatePressure) not in unfamiliar


def review_ready_structurally(graph):
    """Bounded local equivalent for the explicit review fields and guarded join."""
    reviews = set(graph.subjects(RDF.type, P.ReadyForDecisionReview))
    for review in reviews:
        fields = []
        for property_iri in (P.reviewAllocation, P.reviewDecision, P.reviewAlternative):
            values = set(graph.objects(review, property_iri))
            if len(values) != 1:
                return False
            fields.append(next(iter(values)))
        allocation, decision, alternative = fields
        for node, cls in ((allocation, E.ResourceAllocationSpecification),
                          (decision, E.DecisionSituation),
                          (alternative, E.DecisionAlternative)):
            if (node, RDF.type, cls) not in graph:
                return False
        if (allocation, E.allocationDecision, decision) not in graph:
            return False
        if (allocation, E.allocationAlternative, alternative) not in graph:
            return False
        if (decision, E.feasibleAlternative, alternative) not in graph:
            return False
        for property_iri in (E.allocationSource, E.allocationUse, E.allocationContext):
            if not any(not isinstance(v, Literal) for v in graph.objects(allocation, property_iri)):
                return False
    return True


def review_ready(graph, shapes):
    local = review_ready_structurally(graph)
    if importlib.util.find_spec('pyshacl') is not None:
        from pyshacl import validate
        conforms, _, report = validate(data_graph=graph, shacl_graph=shapes,
                                       inference='none', advanced=True)
        assert bool(conforms) == local, str(report)
    return local


def test_review_profile_only_applies_to_opted_in_records(shapes, firm, unfamiliar):
    assert (P.ReadyForDecisionReviewShape, SH.targetClass, P.ReadyForDecisionReview) in shapes
    assert (P.ReadyForDecisionReviewShape, SH.targetClass, E.ResourceAllocationSpecification) not in shapes
    assert review_ready(firm, shapes)
    assert review_ready(unfamiliar, shapes)
    # An incomplete specification is not a failed review unless it opts in.
    orphan = Graph()
    orphan.add((U.hypothetical, RDF.type, E.ResourceAllocationSpecification))
    assert review_ready(orphan, shapes)


@pytest.mark.parametrize('defect', [
    'missing_source', 'missing_use', 'missing_context', 'missing_allocation_decision',
    'missing_allocated_alternative', 'wrong_review_decision', 'wrong_review_alternative',
    'not_listed_feasible', 'literal_source', 'review_allocation_missing',
])
def test_decision_review_detects_bounded_traceability_defects(shapes, firm, defect):
    data = Graph()
    data += firm
    if defect == 'missing_source':
        data.remove((F.debtFunding, E.allocationSource, None))
    elif defect == 'missing_use':
        data.remove((F.debtFunding, E.allocationUse, None))
    elif defect == 'missing_context':
        data.remove((F.debtFunding, E.allocationContext, None))
    elif defect == 'missing_allocation_decision':
        data.remove((F.debtFunding, E.allocationDecision, None))
    elif defect == 'missing_allocated_alternative':
        data.remove((F.debtFunding, E.allocationAlternative, None))
    elif defect == 'wrong_review_decision':
        data.set((F.readyReview, P.reviewDecision, F.payoutChoice))
    elif defect == 'wrong_review_alternative':
        data.set((F.readyReview, P.reviewAlternative, F.issueEquity))
    elif defect == 'not_listed_feasible':
        data.remove((F.fundingChoice, E.feasibleAlternative, F.borrow))
    elif defect == 'literal_source':
        data.set((F.debtFunding, E.allocationSource, Literal('loans')))
    elif defect == 'review_allocation_missing':
        data.remove((F.readyReview, P.reviewAllocation, None))
    assert not review_ready(data, shapes), defect


def test_module_uses_no_global_shacl_validation(ontology, shapes):
    assert not set(ontology.predicates()) & {SH.minCount, SH.maxCount, SH.targetClass}
    assert not list(shapes.triples((None, SH.targetClass, E.Firm)))
    assert not list(shapes.triples((None, SH.targetClass, E.ResourceAllocationSpecification)))


def test_selected_import_closure_when_complete_repository_is_available(ontology):
    script = ROOT / 'scripts/inspect_ontology_modules.py'
    if script.is_file():
        from scripts.inspect_ontology_modules import inventory, plan
        modules = inventory(ROOT)
        selected = {x['iri'] for x in plan(modules, [str(ONTOLOGY_IRI)])}
        assert str(ONTOLOGY_IRI) in selected
        assert str(CORE_IRI) in selected
        assert str(E['ontology/domains/asset-pricing-portfolio']) not in selected
        assert str(E['ontology/domains/accounting-ledger-reporting']) not in selected
    else:
        assert set(ontology.objects(ONTOLOGY_IRI, OWL.imports)) == {CORE_IRI}


def test_fixture_vocabulary_when_complete_repository_is_available(ontology, firm, unfamiliar):
    core_paths = (
        'ontology/foundations/entity.ttl',
        'ontology/foundations/epistemology.ttl',
        'ontology/foundations/context.ttl',
        'ontology/core/agents.ttl',
        'ontology/core/resources.ttl',
        'ontology/core/rights-obligations.ttl',
        'ontology/core/value-money.ttl',
        'ontology/core/activities.ttl',
        'ontology/core/financial-instruments.ttl',
        'ontology/core/decisions.ttl',
    )
    if all((ROOT / p).is_file() for p in core_paths):
        declared = Graph()
        declared += ontology
        for path in core_paths:
            declared.parse(ROOT / path, format='turtle')
        allowed = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual}
        for fixture in (firm, unfamiliar):
            for _, p, o in fixture:
                if str(p).startswith(str(E)):
                    assert any((p, RDF.type, kind) in declared for kind in allowed), str(p)
                if p == RDF.type and str(o).startswith(str(E)):
                    assert (o, RDF.type, OWL.Class) in declared, str(o)
    else:
        assert len(PROPERTIES) == 6
        assert (E.ResourceAllocationSpecification, RDF.type, OWL.Class) in ontology
