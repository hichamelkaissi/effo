"""C5: conditional governance, incentives, decision rights and epistemic scope.

These tests demonstrate bounded RDF/RDFS and SHACL-SPARQL behaviour only.
They do not claim full OWL 2 DL classification, validated empirical theory or
that source-authentic governance statements are legally or scientifically true.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
C = Namespace('urn:effo:cf5:firm:')
U = Namespace('urn:effo:cf5:unseen:')
P = Namespace('urn:effo:cf5:review:')
SCHEMA = Path('ontology/domains/corporate-finance/corporate-finance-governance.ttl')
SHAPES = Path('constraints/domains/corporate-finance/corporate-finance-governance-review.ttl')
FIXTURES = Path('tests/fixtures/domains/corporate-finance')
ONTOLOGY_IRI = E['ontology/domains/corporate-finance-governance']
LINKS = {
    'governanceParticipant': E.Entity,
    'governanceRole': E.RoleAssignment,
    'governanceDecision': E.DecisionSituation,
    'governanceIncentive': E.IncentiveDescription,
    'governanceRule': E.InstitutionalRule,
    'governanceContent': E.Proposition,
    'governanceContext': E.Context,
    'governanceSource': E.SourceVersion,
}


def parse(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def schema():
    return parse(SCHEMA)


@pytest.fixture(scope='module')
def shapes():
    return parse(SHAPES)


@pytest.fixture(scope='module')
def firm():
    return parse(FIXTURES / 'c5_governance_firm.ttl')


@pytest.fixture(scope='module')
def unseen():
    return parse(FIXTURES / 'c5_governance_unseen.ttl')


def test_one_optional_domain_neutral_class_and_minimal_import(schema):
    assert (ONTOLOGY_IRI, RDF.type, OWL.Ontology) in schema
    assert set(schema.objects(ONTOLOGY_IRI, OWL.imports)) == {
        E['ontology/core/decisions']}
    assert set(schema.subjects(RDF.type, OWL.Class)) == {
        E.GovernanceArrangementSpecification}
    assert (E.GovernanceArrangementSpecification, RDFS.subClassOf,
            E.InformationContent) in schema
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == {
        E[name] for name in LINKS}
    for forbidden in (OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs,
                      OWL.propertyChainAxiom, OWL.disjointWith,
                      OWL.allValuesFrom, OWL.someValuesFrom):
        assert not list(schema.triples((None, forbidden, None)))
    assert not list(schema.subjects(RDF.type, OWL.TransitiveProperty))
    assert not list(schema.subjects(RDF.type, OWL.FunctionalProperty))


@pytest.mark.parametrize('property_name,range_class', sorted(LINKS.items()))
def test_governance_properties_are_general_and_not_mandatory(schema, property_name,
                                                              range_class):
    prop = E[property_name]
    assert (prop, RDFS.domain, E.GovernanceArrangementSpecification) in schema
    assert (prop, RDFS.range, range_class) in schema
    assert (prop, RDF.type, OWL.ObjectProperty) in schema
    assert not list(schema.objects(prop, OWL.inverseOf))
    assert not list(schema.objects(prop, RDFS.subPropertyOf))


def test_actual_rdfs_classification_from_governance_properties(schema):
    g = Graph()
    g += schema
    g.add((C.untypedArrangement, E.governanceDecision, C.untypedDecision))
    g.add((C.untypedArrangement, E.governanceIncentive, C.untypedIncentive))
    g.add((C.untypedArrangement, E.governanceContent, C.uncertainClaim))
    g.add((C.untypedArrangement, E.governanceContext, C.unknownSetting))
    while True:
        before = len(g)
        for p, domain in list(g.subject_objects(RDFS.domain)):
            for s in list(g.subjects(p, None)):
                g.add((s, RDF.type, domain))
        for p, range_class in list(g.subject_objects(RDFS.range)):
            for obj in list(g.objects(None, p)):
                if not isinstance(obj, Literal):
                    g.add((obj, RDF.type, range_class))
        for subclass, parent in list(g.subject_objects(RDFS.subClassOf)):
            for s in list(g.subjects(RDF.type, subclass)):
                g.add((s, RDF.type, parent))
        if len(g) == before:
            break
    for triple in (
        (C.untypedArrangement, RDF.type, E.GovernanceArrangementSpecification),
        (C.untypedArrangement, RDF.type, E.InformationContent),
        (C.untypedDecision, RDF.type, E.DecisionSituation),
        (C.untypedIncentive, RDF.type, E.IncentiveDescription),
        (C.uncertainClaim, RDF.type, E.Proposition),
        (C.unknownSetting, RDF.type, E.Context),
    ):
        assert triple in g
    for forbidden in (E.EconomicTransaction, E.ObservedChoiceRecord,
                      E.EconomicAgreement, E.GameEquilibriumCandidate,
                      E.RealisedOutcomeRecord, E.LegalEnforceabilityAssessment):
        assert (C.untypedArrangement, RDF.type, forbidden) not in g


def test_firm_distinguishes_participants_from_roles_and_types(firm):
    assert (C.firm, RDF.type, E.Firm) in firm
    assert (C.management, RDF.type, E.Person) in firm
    assert (C.board, RDF.type, E.CollectiveAgent) in firm
    assert (C.initialArrangement, E.governanceParticipant, C.creditors) in firm
    assert (C.managerRole, E.roleBearer, C.management) in firm
    assert (C.managerRole, E.roleType, C.managerType) in firm
    assert (C.boardRole, E.roleBearer, C.board) in firm
    assert (C.boardRole, E.roleType, C.oversightType) in firm
    assert (C.boardRole, E.roleBearer, C.management) not in firm
    assert (C.managerRole, E.roleType, C.oversightType) not in firm
    assert not list(firm.subjects(RDF.type, E.LegalEnforceabilityAssessment))


def test_firm_governance_and_incentives_are_scoped_to_decisions(firm):
    values = set(map(tuple, firm.query('''PREFIX e: <https://w3id.org/effo/>
SELECT ?arrangement ?scope ?decision ?incentive WHERE {
    ?arrangement e:governanceContext ?scope ;
       e:governanceDecision ?decision ;
       e:governanceIncentive ?incentive .
    ?incentive e:incentiveSituation ?decision .
}''')))
    assert values == {
        (C.initialArrangement, C.originalContext, C.investmentDecision,
         C.shortTermBonus),
        (C.revisedArrangement, C.revisedContext, C.revisedDecision,
         C.revisedBonus),
    }
    assert (C.investmentDecision, E.decisionMaker, C.management) in firm
    assert (C.revisedDecision, E.decisionScope, C.revisedContext) in firm
    assert (C.shortTermBonus, E.incentiveContent,
            C.bonusMayInfluenceChoice) in firm
    assert not list(firm.subjects(RDF.type, E.ObservedChoiceRecord))
    assert not list(firm.subjects(RDF.type, E.RealisedOutcomeRecord))


def test_corporate_governance_can_join_c2_allocation_and_game_theory(firm):
    result = set(map(tuple, firm.query('''PREFIX e: <https://w3id.org/effo/>
SELECT ?governance ?allocation ?game ?claim WHERE {
  ?governance e:governanceDecision ?decision ; e:governanceContent ?claim .
  ?allocation e:allocationDecision ?decision .
  ?game e:gameSpecificationClaim ?claim .
}''')))
    assert result == {(C.initialArrangement, C.investmentAllocation,
                       C.strategicGame, C.bonusMayInfluenceChoice)}
    assert (C.strategicGame, RDF.type, E.GameSpecification) in firm
    assert not list(firm.subjects(RDF.type, E.GameEquilibriumAssessment))
    assert not list(firm.subjects(RDF.type, E.PaymentActivity))


def test_context_change_does_not_copy_old_governance_claims(firm):
    assert (C.initialArrangement, E.governanceContent,
            C.monitoringMayReduceConflict) in firm
    assert (C.revisedArrangement, E.governanceContent,
            C.monitoringMayReduceConflict) not in firm
    assert (C.initialArrangement, E.governanceContext, C.revisedContext) not in firm
    assert (C.revisedArrangement, E.governanceIncentive, C.shortTermBonus) not in firm
    assert (C.monitoringMayReduceConflict, RDF.type, E.Proposition) in firm
    assert (C.managerActuallyChoseShortTerm, RDF.type, E.Proposition) in firm
    assert (C.managerActuallyChoseShortTerm, RDF.type, E.ObservedChoiceRecord) not in firm


def test_evidence_about_claims_is_not_evidence_of_real_behaviour(firm):
    assert (C.uncertainOriginal, E.assessmentTarget,
            C.monitoringMayReduceConflict) in firm
    assert (C.uncertainOriginal, E.assessmentConclusion, E.Inconclusive) in firm
    assert (C.independentClaimAssessment, E.assessmentTarget,
            C.monitoringIsEffective) in firm
    assert (C.independentClaimAssessment, E.assessmentConclusion, E.Supports) in firm
    assert (C.commentaryEvidence, E.evidenceSource, C.policyDraft) in firm
    assert not list(firm.triples((C.monitoringIsEffective, OWL.sameAs, None)))
    assert not list(firm.subjects(RDF.type, E.ObservedChoiceRecord))


def test_unseen_consortium_uses_same_form_without_standard_company_roles(unseen):
    assert (U.consortium, RDF.type, E.CollectiveAgent) in unseen
    assert (U.ordinaryGovernance, RDF.type,
            E.GovernanceArrangementSpecification) in unseen
    assert (U.ordinaryGovernance, E.governanceParticipant,
            U.communityReviewer) in unseen
    assert (U.reviewerRole, E.roleType, U.reviewerRoleType) in unseen
    assert (U.reviewerRole, E.roleBearer, U.communityReviewer) in unseen
    for standard in (E.Firm, E.EquityInstrument, E.DebtInstrument,
                     E.BondInstrument, E.FinancialDebtObligation):
        assert not list(unseen.subjects(RDF.type, standard))
    assert not list(unseen.subjects(RDF.type, E.GameEquilibriumCandidate))


def test_unseen_target_has_independent_support_but_transfer_unresolved(unseen):
    assert (U.emergencyGovernance, E.governanceContext,
            U.emergencyContext) in unseen
    assert (U.emergencyGovernance, E.governanceSource, U.steeringNotes) not in unseen
    assert (U.emergencyGovernance, E.governanceContent,
            U.reviewMaySupportReproducibility) not in unseen
    assert (U.originalTransferReview, E.assessmentTarget,
            U.transferToEmergency) in unseen
    assert (U.originalTransferReview, E.assessmentConclusion,
            E.Inconclusive) in unseen
    assert (U.independentTargetReview, E.assessmentTarget,
            U.reproducibilityInEmergency) in unseen
    assert (U.independentTargetReview, E.assessmentConclusion,
            E.Supports) in unseen
    assert (U.independentEvidence, E.evidenceSource,
            U.independentReport) in unseen
    assert (U.transferToEmergency, OWL.sameAs,
            U.reproducibilityInEmergency) not in unseen


def test_partial_or_unfamiliar_arrangement_is_not_globally_rejected(schema, unseen, shapes):
    assert (U.emergencyGovernance, RDF.type,
            E.GovernanceArrangementSpecification) in unseen
    assert (U.emergencyGovernance, E.governanceSource, None) not in unseen
    assert (U.emergencyGovernance, RDF.type,
            P.ReadyForGovernanceReview) not in unseen
    assert (P.GovernanceReadyForReviewShape, SH.targetClass,
            P.ReadyForGovernanceReview) in shapes
    assert not list(shapes.triples((None, SH.targetClass,
                                    E.GovernanceArrangementSpecification)))
    assert not list(schema.triples((None, OWL.minCardinality, None)))


def review_queries(shapes):
    shape = P.GovernanceReadyForReviewShape
    queries = [str(q) for rule in shapes.objects(shape, SH.sparql)
               for q in shapes.objects(rule, SH.select)]
    assert len(queries) == 3
    return [q.replace('$this', '?this') for q in queries]


def review_violations(data, shapes, subject):
    return [index for index, q in enumerate(review_queries(shapes))
            if list(data.query(q, initBindings={'this': subject}))]


@pytest.mark.parametrize('dataset,item', [
    ('firm', C.reviewInitial), ('firm', C.reviewRevised),
    ('unseen', U.reviewOrdinary),
])
def test_opt_in_review_passes_for_traceable_claims(shapes, firm, unseen,
                                                    dataset, item):
    data = firm if dataset == 'firm' else unseen
    assert (item, RDF.type, P.ReadyForGovernanceReview) in data
    assert review_violations(data, shapes, item) == []


@pytest.mark.parametrize('predicate,bad_value', [
    (P.reviewContext, C.revisedContext),
    (P.reviewSource, C.revisedMinutes),
    (P.reviewClaim, C.monitoringIsEffective),
    (P.reviewRole, C.boardRole),
    (P.reviewParticipant, C.creditors),
    (P.reviewDecision, C.revisedDecision),
    (P.reviewIncentive, C.revisedBonus),
])
def test_review_flags_surgically_mismatched_links(shapes, firm, predicate,
                                                    bad_value):
    data = Graph()
    data += firm
    original = next(data.objects(C.reviewInitial, predicate))
    data.remove((C.reviewInitial, predicate, original))
    data.add((C.reviewInitial, predicate, bad_value))
    assert review_violations(data, shapes, C.reviewInitial)
    assert not review_violations(firm, shapes, C.reviewInitial)


def test_source_missing_fails_only_voluntary_review_property_rule(shapes, firm):
    shape = P.GovernanceReadyForReviewShape
    props = [p for p in shapes.objects(shape, SH.property)
             if (p, SH.path, P.reviewSource) in shapes]
    assert len(props) == 1
    assert (props[0], SH.minCount, Literal(1)) in shapes
    data = Graph()
    data += firm
    data.remove((C.reviewInitial, P.reviewSource, C.policyDraft))
    assert not list(data.objects(C.reviewInitial, P.reviewSource))
    assert not list(data.subjects(RDF.type, E.RealisedOutcomeRecord))


def test_optional_real_pyshacl_positive_and_adversarial(shapes, firm, unseen):
    pyshacl = pytest.importorskip('pyshacl')
    for data in (firm, unseen):
        valid, _, report = pyshacl.validate(
            data_graph=data, shacl_graph=shapes, inference='none', advanced=True)
        assert valid, str(report)
    mutant = Graph()
    mutant += firm
    mutant.set((C.reviewInitial, P.reviewSource, C.revisedMinutes))
    valid, _, _ = pyshacl.validate(
        data_graph=mutant, shacl_graph=shapes, inference='none', advanced=True)
    assert not valid
    no_source = Graph()
    no_source += firm
    no_source.remove((C.reviewInitial, P.reviewSource, C.policyDraft))
    valid, _, _ = pyshacl.validate(
        data_graph=no_source, shacl_graph=shapes, inference='none', advanced=True)
    assert not valid


def test_live_vocabulary_and_import_closure_when_repository_available(schema,
                                                                        firm, unseen):
    if not (ROOT / 'ontology/core/agents.ttl').is_file():
        pytest.skip('Full repository is unavailable in a standalone upload package')
    full = Graph()
    for path in (sorted((ROOT / 'ontology/foundations').glob('*.ttl')) +
                 sorted((ROOT / 'ontology/core').glob('*.ttl'))):
        full.parse(path, format='turtle')
    for rel in (
        'ontology/domains/corporate-finance/corporate-finance-allocation.ttl',
        'ontology/domains/game-theory/game-theory.ttl',
        SCHEMA,
    ):
        full.parse(ROOT / rel, format='turtle')
    terms = {k for k in (OWL.Class, OWL.ObjectProperty,
                         OWL.DatatypeProperty, OWL.NamedIndividual)}
    for fixture in (firm, unseen):
        for subj, pred, obj in fixture:
            if str(pred).startswith(str(E)):
                assert any((pred, RDF.type, cls) in full for cls in terms), str(pred)
            if pred == RDF.type and str(obj).startswith(str(E)):
                assert any((obj, RDF.type, cls) in full for cls in terms), str(obj)
    assert set(schema.objects(ONTOLOGY_IRI, OWL.imports)) == {
        E['ontology/core/decisions']}
    assert (E['ontology/core/decisions'], RDF.type, OWL.Ontology) in full
