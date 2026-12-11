"""C3: theory-neutral, context-scoped relationships among claims and finance choices.

RDF/SPARQL and local structural tests are distinguished from full OWL 2 DL
reasoning. The opt-in SHACL case is also checked by pySHACL when available.
C3 records descriptions; they do not certify priority, legal effect or payment.
"""
from pathlib import Path
import importlib.util

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:cf3:firm:')
U = Namespace('urn:effo:cf3:unseen:')
P = Namespace('urn:effo:cf3:review:')
ONTO = Path('ontology/domains/corporate-finance/corporate-finance-claims.ttl')
SHAPES = Path('constraints/domains/corporate-finance/corporate-finance-claims-review.ttl')
FIXTURES = Path('tests/fixtures/domains/corporate-finance')
IRI = E['ontology/domains/corporate-finance-claims']
PARENT = E['ontology/domains/corporate-finance-allocation']
RELATIONS = {
    'claimRelationFirst': E.Entity,
    'claimRelationSecond': E.Entity,
    'claimRelationContent': E.Proposition,
    'claimRelationContext': E.Context,
    'claimRelationCondition': E.Proposition,
    'claimRelationModel': E.ModelSpecification,
    'claimRelationSource': E.SourceVersion,
    'claimRelationAllocation': E.ResourceAllocationSpecification,
}


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def ontology():
    return load(ONTO)


@pytest.fixture(scope='module')
def shapes():
    return load(SHAPES)


@pytest.fixture(scope='module')
def company():
    return load(FIXTURES / 'c3_claims_firm.ttl')


@pytest.fixture(scope='module')
def unseen():
    return load(FIXTURES / 'c3_unseen_claims.ttl')


def test_minimal_additive_owl_vocabulary_and_import(ontology):
    assert (IRI, RDF.type, OWL.Ontology) in ontology
    assert set(ontology.objects(IRI, OWL.imports)) == {PARENT}
    assert set(ontology.subjects(RDF.type, OWL.Class)) == {E.ClaimRelationSpecification}
    assert (E.ClaimRelationSpecification, RDFS.subClassOf, E.InformationContent) in ontology
    assert not (E.ClaimRelationSpecification, RDFS.subClassOf, E.EconomicRight) in ontology
    assert not (E.ClaimRelationSpecification, RDFS.subClassOf, E.PaymentActivity) in ontology
    assert not set(ontology.predicates()) & {
        OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom,
        OWL.hasKey, OWL.minCardinality, OWL.maxCardinality, OWL.cardinality,
        OWL.someValuesFrom, OWL.allValuesFrom, OWL.disjointWith,
        OWL.inverseOf,
    }


@pytest.mark.parametrize('property_name,range_class', sorted(RELATIONS.items()))
def test_relation_properties_are_domain_scoped_and_open(ontology, property_name, range_class):
    property_iri = E[property_name]
    assert (property_iri, RDF.type, OWL.ObjectProperty) in ontology
    assert (property_iri, RDFS.domain, E.ClaimRelationSpecification) in ontology
    assert (property_iri, RDFS.range, range_class) in ontology
    assert not list(ontology.triples((property_iri, OWL.propertyDisjointWith, None)))


def test_rdfs_domain_range_and_subclass_inferences_are_scoped(ontology):
    """Actually materialise only the relevant RDFS rules, not simulate HermiT."""
    inferred = Graph()
    inferred += ontology
    inferred.add((F.implicitSpecification, E.claimRelationContent, F.unseenClaim))
    inferred.add((F.implicitSpecification, E.claimRelationFirst, F.unclassifiedClaim))
    # Minimal forward-chaining fragment: rdfs2/rdfs3/rdfs9, until a fixpoint.
    while True:
        before = len(inferred)
        for property_iri, domain in list(inferred.subject_objects(RDFS.domain)):
            for subject in list(inferred.subjects(property_iri, None)):
                inferred.add((subject, RDF.type, domain))
        for property_iri, value_range in list(inferred.subject_objects(RDFS.range)):
            for value in list(inferred.objects(None, property_iri)):
                if not isinstance(value, Literal):
                    inferred.add((value, RDF.type, value_range))
        for subtype, parent in list(inferred.subject_objects(RDFS.subClassOf)):
            for subject in list(inferred.subjects(RDF.type, subtype)):
                inferred.add((subject, RDF.type, parent))
        if len(inferred) == before:
            break
    assert (F.implicitSpecification, RDF.type, E.ClaimRelationSpecification) in inferred
    assert (F.implicitSpecification, RDF.type, E.InformationContent) in inferred
    assert (F.unseenClaim, RDF.type, E.Proposition) in inferred
    assert (F.unclassifiedClaim, RDF.type, E.Entity) in inferred
    assert (F.implicitSpecification, RDF.type, E.PaymentActivity) not in inferred
    assert (F.unclassifiedClaim, RDF.type, E.DirectedClaim) not in inferred



def test_original_and_restructured_contexts_coexist_without_global_priority(company):
    rows = list(company.query('''PREFIX e: <https://w3id.org/effo/>
SELECT ?relation ?context ?content WHERE {
  ?relation a e:ClaimRelationSpecification ;
    e:claimRelationFirst ?first ; e:claimRelationSecond ?second ;
    e:claimRelationContext ?context ; e:claimRelationContent ?content .
}''', initBindings={'first': F.debtClaim, 'second': F.ownershipInterest}))
    assert set(map(tuple, rows)) == {
        (F.contractualRelation, F.contractContext, F.originalRank),
        (F.restructuringRelation, F.restructuringContext, F.restructuredRank),
    }
    # Neither published relation is the unconditional ranking fact itself.
    assert (F.debtClaim, E.hasPriorityOver, F.ownershipInterest) not in company
    assert not list(company.subjects(RDF.type, E.PaymentActivity))
    assert not list(company.subjects(RDF.type, E.SettlementActivity))


def test_right_obligation_and_liability_are_distinct(company):
    assert (F.debtClaim, RDF.type, E.DirectedClaim) in company
    assert (F.debtClaim, E.correspondingObligation, F.repaymentObligation) in company
    assert (F.repaymentObligation, E.obligor, F.issuer) in company
    assert (F.issuerLiability, E.positionObligation, F.repaymentObligation) in company
    assert (F.debtPosition, E.positionClaim, F.debtClaim) in company
    assert F.debtClaim != F.issuerLiability != F.repaymentObligation
    assert (F.debtPosition, RDF.type, E.FinancialLiabilityPosition) not in company
    assert (F.issuerLiability, RDF.type, E.FinancialAssetPosition) not in company


def test_hybrid_instrument_can_remain_unclassified(company):
    assert (F.convertible, RDF.type, E.FinancialInstrument) in company
    assert (F.convertible, RDF.type, E.DebtInstrument) not in company
    assert (F.convertible, RDF.type, E.EquityInstrument) not in company
    assert (F.fundingMix, E.allocationSource, F.convertible) in company
    assert set(company.objects(F.fundingMix, E.allocationSource)) == {F.debt, F.share, F.convertible}
    assert (F.fundingMix, RDF.type, E.PaymentActivity) not in company


def test_conditional_frictionless_theory_is_not_universal(company):
    assert (F.frictionlessRelation, E.claimRelationModel, F.frictionlessModel) in company
    assert (F.frictionlessRelation, E.claimRelationCondition, F.frictionlessAssumptions) in company
    assert (F.frictionlessRelation, E.claimRelationContent, F.noValueChangeInModel) in company
    assert not list(company.triples((F.issuer, E.hasApplicability, F.frictionlessContext)))
    assert (F.frictionlessAssumptions, RDF.type, E.Proposition) in company
    assert (F.noValueChangeInModel, RDF.type, E.Proposition) in company
    assert (F.issuer, RDF.type, E.Firm) in company
    assert not list(company.triples((F.issuer, E.isValueInvariantUnderLeverage, None)))


def test_link_to_c2_financing_still_requires_separate_executed_activity(company):
    assert (F.contractualRelation, E.claimRelationAllocation, F.fundingMix) in company
    assert (F.fundingMix, E.allocationDecision, F.fundingDecision) in company
    assert set(company.objects(F.fundingDecision, E.feasibleAlternative)) == {
        F.issueDebt, F.issueEquity, F.hybridFunding}
    assert not list(company.subjects(RDF.type, E.InvestmentActivity))
    assert not list(company.subjects(RDF.type, E.ResourceTransfer))
    assert not list(company.subjects(RDF.type, E.PaymentActivity))


def test_unfamiliar_collective_claims_need_no_corporation_or_debt_equity(unseen):
    assert (U.collective, RDF.type, E.Organisation) in unseen
    assert (U.collective, RDF.type, E.Firm) not in unseen
    assert (U.sharedServiceArrangement, RDF.type, E.FinancialInstrument) in unseen
    assert (U.sharedServiceArrangement, RDF.type, E.DebtInstrument) not in unseen
    assert (U.sharedServiceArrangement, RDF.type, E.EquityInstrument) not in unseen
    assert (U.normalRegime, E.claimRelationFirst, U.capacityEntitlement) in unseen
    assert (U.scarcityRegime, E.claimRelationSecond, U.repairClaim) in unseen
    assert (U.scarcityRegime, E.claimRelationCondition, U.shortageTrigger) in unseen
    assert (U.scarcityRegime, E.claimRelationAllocation, U.revenuePlan) in unseen
    assert not list(unseen.subjects(RDF.type, E.PaymentActivity))


def test_context_shift_does_not_erase_original_result_or_assert_its_negation(unseen):
    assert (U.normalRegime, E.claimRelationContent, U.normalAccess) in unseen
    assert (U.scarcityRegime, E.claimRelationContent, U.shortageAccess) in unseen
    assert U.operationalContext != U.shortageContext
    assert (U.normalAccess, RDF.type, E.Proposition) in unseen
    assert (U.shortageAccess, RDF.type, E.Proposition) in unseen
    assert (U.normalAccess, E.stance, E.Denied) not in unseen


def _review_conforms(g, shapes):
    """Narrow local equivalent of this shape; pySHACL is authoritative in CI."""
    required = {
        P.reviewRelation: E.ClaimRelationSpecification,
        P.reviewContent: E.Proposition,
        P.reviewContext: E.Context,
        P.reviewSource: E.SourceVersion,
    }
    for record in g.subjects(RDF.type, P.DocumentedRelationReview):
        values = {}
        for predicate, klass in required.items():
            observed = list(g.objects(record, predicate))
            if len(observed) != 1 or isinstance(observed[0], Literal):
                return False
            if (observed[0], RDF.type, klass) not in g:
                return False
            values[predicate] = observed[0]
        rel = values[P.reviewRelation]
        for predicate, selected in (
            (E.claimRelationContent, values[P.reviewContent]),
            (E.claimRelationContext, values[P.reviewContext]),
            (E.claimRelationSource, values[P.reviewSource]),
        ):
            if (rel, predicate, selected) not in g:
                return False
        if not any(not isinstance(x, Literal) for x in g.objects(rel, E.claimRelationFirst)):
            return False
        if not any(not isinstance(x, Literal) for x in g.objects(rel, E.claimRelationSecond)):
            return False
    return True


@pytest.mark.parametrize('case,expected', [
    ('valid', True), ('missing_source', False), ('wrong_source', False),
    ('wrong_context', False), ('wrong_proposition', False),
    ('missing_first', False), ('literal_second', False),
    ('literal_review_source', False), ('two_review_contexts', False),
    ('wrong_relation_type', False), ('unknown_relation', False),
])
def test_opt_in_review_rejects_misaligned_claim_records(case, expected, company, shapes):
    data = Graph()
    data += company
    if case == 'missing_source':
        data.remove((F.readyReview, P.reviewSource, None))
    elif case == 'wrong_source':
        data.set((F.readyReview, P.reviewSource, F.restructuringSource))
    elif case == 'wrong_context':
        data.set((F.readyReview, P.reviewContext, F.restructuringContext))
    elif case == 'wrong_proposition':
        data.set((F.readyReview, P.reviewContent, F.restructuredRank))
    elif case == 'missing_first':
        data.remove((F.contractualRelation, E.claimRelationFirst, None))
    elif case == 'literal_second':
        data.set((F.contractualRelation, E.claimRelationSecond, Literal('the equity holders')))
    elif case == 'literal_review_source':
        data.set((F.readyReview, P.reviewSource, Literal('an unnamed document')))
    elif case == 'two_review_contexts':
        data.add((F.readyReview, P.reviewContext, F.restructuringContext))
    elif case == 'wrong_relation_type':
        data.remove((F.contractualRelation, RDF.type, E.ClaimRelationSpecification))
    elif case == 'unknown_relation':
        data.set((F.readyReview, P.reviewRelation, F.frictionlessRelation))
    assert _review_conforms(data, shapes) is expected, case
    # Independently execute the SPARQL part of the shape, not just Python fallback.
    selections = [str(x) for x in shapes.objects(None, SH.select)]
    assert len(selections) == 1
    rows = list(data.query(selections[0], initBindings={'this': F.readyReview}))
    if case in ('valid', 'missing_source', 'literal_review_source',
                'two_review_contexts', 'wrong_relation_type'):
        # Cardinality, nodeKind and class violations are property-shape concerns.
        if case == 'valid':
            assert not rows
    else:
        assert rows, case
    # The repository CI installs pySHACL. If available, test genuine SHACL result.
    if importlib.util.find_spec('pyshacl') is not None:
        from pyshacl import validate
        conforms, _, report = validate(data_graph=data, shacl_graph=shapes,
                                       inference='none', advanced=True)
        assert bool(conforms) is expected, (case, str(report))


def test_optional_review_policy_never_targets_arbitrary_claims(shapes, unseen):
    shape = P.DocumentedRelationReviewShape
    assert (shape, SH.targetClass, P.DocumentedRelationReview) in shapes
    assert (U.scarcityRegime, RDF.type, P.DocumentedRelationReview) not in unseen
    assert (U.normalRegime, RDF.type, P.DocumentedRelationReview) not in unseen
    assert not list(unseen.subjects(RDF.type, P.DocumentedRelationReview))
    assert not list(unseen.subjects(RDF.type, E.Firm))


def test_ontology_and_fixtures_declare_only_existing_shared_types(ontology, company, unseen):
    """Check new predicates are locally defined and shared legacy terms are unchanged.

    In the complete repository, also check shared declarations in their source files.
    """
    declared_new = set(ontology.subjects(RDF.type, OWL.ObjectProperty))
    assert declared_new == {E[x] for x in RELATIONS}
    baseline = ROOT / 'ontology/core/financial-instruments.ttl'
    if baseline.is_file():
        old = load('ontology/core/financial-instruments.ttl')
        for klass in [E.FinancialInstrument, E.FinancialAssetPosition,
                      E.FinancialLiabilityPosition, E.DebtInstrument, E.EquityInstrument]:
            assert (klass, RDF.type, OWL.Class) in old
    assert set(company.subjects(RDF.type, E.ClaimRelationSpecification)) == {
        F.contractualRelation, F.restructuringRelation, F.frictionlessRelation}
    assert set(unseen.subjects(RDF.type, E.ClaimRelationSpecification)) == {
        U.normalRegime, U.scarcityRegime}


def test_import_planner_validates_new_module_in_full_repository():
    baseline = ROOT / 'ontology/core/financial-instruments.ttl'
    if not baseline.is_file():
        return  # Local patch-only staging lacks historical modules, CI does not.
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    closure = [row['iri'] for row in plan(modules, [str(IRI)])]
    assert closure[-1] == str(IRI)
    assert str(PARENT) in closure
    assert str(E['ontology/core/financial-instruments']) in closure
    assert str(E['ontology/epistemic-evaluation']) not in closure
