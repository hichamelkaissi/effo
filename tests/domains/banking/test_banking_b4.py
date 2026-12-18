"""B4: risk, funding vulnerability and conditional transmission competencies.

A B4 transmission is attributed information, never an observed contagion event.
SPARQL joins test recorded relationships; bounded RDFS tests valid classification;
opt-in pySHACL tests a separately chosen documentary inspection policy.
Neither method establishes scientific truth, causal identification or solvency.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
B1 = Namespace('urn:effo:banking:b1:bank:')
B2 = Namespace('urn:effo:banking:b2:bank:')
B3 = Namespace('urn:effo:banking:b3:bank:')
B4 = Namespace('urn:effo:banking:b4:bank:')
U1 = Namespace('urn:effo:banking:b1:unseen:')
U2 = Namespace('urn:effo:banking:b2:unseen:')
U3 = Namespace('urn:effo:banking:b3:unseen:')
U4 = Namespace('urn:effo:banking:b4:unseen:')
P = Namespace('urn:effo:banking-b4:review:')
FIX = Path('tests/fixtures/domains/banking')
MODULE = Path('ontology/domains/banking/banking-risk-transmission.ttl')
POLICY = Path('constraints/domains/banking/banking-risk-transmission-review.ttl')
CONTRACT = Path('docs/specifications/domains/banking-b4-competencies.json')
B2_MODULE = Path('ontology/domains/banking/banking-intermediation.ttl')
B3_MODULE = Path('ontology/domains/banking/banking-balance-sheet-liquidity.ttl')
FN_MODULE = Path('ontology/domains/financial-networks/financial-network-foundations.ttl')
CORE = (
    'ontology/foundations/entity.ttl',
    'ontology/foundations/relation.ttl',
    'ontology/foundations/epistemology.ttl',
    'ontology/foundations/context.ttl',
    'ontology/core/agents.ttl',
    'ontology/core/resources.ttl',
    'ontology/core/rights-obligations.ttl',
    'ontology/core/value-money.ttl',
    'ontology/core/activities.ttl',
    'ontology/core/financial-instruments.ttl',
    'ontology/core/measurement.ttl',
    'ontology/core/decisions.ttl',
)
BANK = tuple(FIX / name for name in (
    'b1_intermediation.ttl', 'b2_banking_arrangement.ttl',
    'b3_banking_liquidity.ttl', 'b4_banking_risk_transmission.ttl'))
UNSEEN = tuple(FIX / name for name in (
    'b1_unseen_intermediary.ttl', 'b2_unseen_arrangement.ttl',
    'b3_unseen_liquidity.ttl', 'b4_unseen_risk_transmission.ttl'))
NEW_CLASS = E.RiskTransmissionSpecification
NEW_PROPERTIES = {E[name] for name in (
    'riskTransmissionFrom', 'riskTransmissionTo', 'riskTransmissionScenario',
    'riskTransmissionHypothesis', 'riskTransmissionExposure',
    'riskTransmissionAssessment', 'riskTransmissionCondition',
    'riskTransmissionContext', 'riskTransmissionSource', 'riskTransmissionModel',
)}


def load(path: Path | str) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def combine(*paths: Path | str) -> Graph:
    result = Graph()
    for path in paths:
        result += load(path)
    return result


def clone(source: Graph) -> Graph:
    copied = Graph()
    copied += source
    return copied


@pytest.fixture(scope='module')
def bank() -> Graph:
    return combine(*BANK)


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return combine(*UNSEEN)


@pytest.fixture(scope='module')
def tbox() -> Graph:
    return combine(*CORE, B2_MODULE, B3_MODULE, MODULE, FN_MODULE)


@pytest.fixture(scope='module')
def shapes() -> Graph:
    return load(POLICY)


def bounded_rdfs_types(tbox: Graph, data: Graph) -> set[tuple]:
    """Class, domain and range closure only; not a full OWL 2 DL reasoner."""
    result = set(data.subject_objects(RDF.type))
    for subject, predicate, obj in data:
        for domain in tbox.objects(predicate, RDFS.domain):
            result.add((subject, domain))
        if isinstance(obj, (URIRef, BNode)):
            for range_class in tbox.objects(predicate, RDFS.range):
                result.add((obj, range_class))
    parents = {}
    for child, superclass in tbox.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(superclass)
    stack = list(result)
    while stack:
        subject, kind = stack.pop()
        for superclass in parents.get(kind, ()):
            inferred = (subject, superclass)
            if inferred not in result:
                result.add(inferred)
                stack.append(inferred)
    return result


COMPOSITION_QUERY = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?path ?origin ?recipient ?scenario ?source ?position WHERE {
    ?path a e:RiskTransmissionSpecification ;
        e:riskTransmissionFrom ?origin ;
        e:riskTransmissionTo ?recipient ;
        e:riskTransmissionScenario ?scenario ;
        e:riskTransmissionContext ?ctx ;
        e:riskTransmissionSource ?source .
    ?scenario a e:FundingLiquidityScenarioSpecification ;
        e:liquidityScenarioSubject ?origin ;
        e:liquidityScenarioComposition ?composition ;
        e:liquidityScenarioContext ?ctx ;
        e:liquidityScenarioSource ?source .
    ?composition e:positionCompositionSubject ?origin ;
        e:positionCompositionPosition ?position ;
        e:positionCompositionContext ?ctx ;
        e:positionCompositionSource ?source .
    ?arrangement a e:IntermediationArrangementSpecification ;
        e:intermediationIntermediary ?origin ;
        e:intermediationFundingPosition ?position ;
        e:intermediationContext ?ctx ;
        e:intermediationSource ?source .
    ?position e:positionBearer ?origin ; e:positionContext ?ctx .
}'''

NETWORK_QUERY = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?path ?hypothesis ?origin ?recipient WHERE {
    ?path e:riskTransmissionHypothesis ?hypothesis ;
        e:riskTransmissionFrom ?origin ;
        e:riskTransmissionTo ?recipient ;
        e:riskTransmissionModel ?model ;
        e:riskTransmissionSource ?source .
    ?hypothesis a e:FinancialNetworkStressTransmissionHypothesis ;
        e:financialNetworkStressTransmissionHypothesisFrom ?origin ; e:financialNetworkStressTransmissionHypothesisTo ?recipient ;
        e:financialNetworkStressTransmissionHypothesisModel ?model ; e:financialNetworkStressTransmissionHypothesisSource ?source .
}'''


def composed(g: Graph) -> set[tuple]:
    return set(map(tuple, g.query(COMPOSITION_QUERY)))


def network_path(g: Graph) -> set[tuple]:
    return set(map(tuple, g.query(NETWORK_QUERY)))


def review_violations(g: Graph, shapes: Graph, focus: URIRef) -> int:
    selects = [str(shapes.value(node, SH.select)).replace('$this', '?focus')
               for node in shapes.objects(P.RiskTransmissionInspectionShape, SH.sparql)]
    assert len(selects) == 3
    return sum(len(list(g.query(query, initBindings={'focus': focus})))
               for query in selects)


def test_manifest_is_exact_reuse_first_machine_contract():
    spec = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert (spec['stage'], spec['domain']) == ('B4', 'banking')
    assert 'reuse-before-minting' in spec['policy']
    assert 'optional-review-only' in spec['policy']
    assert spec['ontology_module'] == str(MODULE)
    assert spec['optional_review'] == str(POLICY)
    assert spec['owl_imports'] == [str(E['ontology/domains/banking-balance-sheet-liquidity'])]
    assert {E[n] for n in spec['new_vocabulary']['classes']} == {NEW_CLASS}
    assert {E[n] for n in spec['new_vocabulary']['properties']} == NEW_PROPERTIES
    assert set(spec['instance_graphs']) == {str(BANK[-1]), str(UNSEEN[-1])}
    cases = spec['competencies']
    assert len(cases) >= 10 and len({c['id'] for c in cases}) == len(cases)
    assert all(c['question'] and c['boundary'] for c in cases)
    for path in [spec['ontology_module'], spec['optional_review'],
                 *spec['reused_schema'], *spec['reused_graphs'], *spec['instance_graphs']]:
        rel = Path(path)
        assert not rel.is_absolute() and '..' not in rel.parts and (ROOT / rel).is_file(), path
    assert {'empirical_truth', 'observed_risk_transmission',
            'causal_identification', 'realised_financial_loss',
            'general_unseen_paper_performance'} <= set(spec['not_established'])


def test_owl_is_single_optional_information_module():
    g = load(MODULE)
    iri = E['ontology/domains/banking-risk-transmission']
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {iri}
    assert set(g.objects(iri, OWL.imports)) == {
        E['ontology/domains/banking-balance-sheet-liquidity']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {NEW_CLASS}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == NEW_PROPERTIES
    assert (NEW_CLASS, RDFS.subClassOf, E.InformationContent) in g
    for predicate in NEW_PROPERTIES:
        assert len(list(g.objects(predicate, RDFS.domain))) == 1
        assert (predicate, RDFS.domain, NEW_CLASS) in g
        assert len(list(g.objects(predicate, RDFS.range))) == 1
    assert (E.riskTransmissionFrom, RDFS.range, E.Entity) in g
    assert (E.riskTransmissionScenario, RDFS.range, E.InformationContent) in g
    assert (E.riskTransmissionHypothesis, RDFS.range, E.InformationContent) in g
    assert (E.riskTransmissionExposure, RDFS.range, E.FinancialExposureRecord) in g
    assert (E.riskTransmissionCondition, RDFS.range, E.Proposition) in g
    assert (E.riskTransmissionAssessment, RDFS.range, E.Entity) in g
    for axiom in (OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
                  OWL.someValuesFrom, OWL.allValuesFrom, OWL.oneOf, OWL.hasKey,
                  OWL.cardinality, OWL.qualifiedCardinality):
        assert not list(g.triples((None, axiom, None)))
    for role_kind in (OWL.FunctionalProperty, OWL.InverseFunctionalProperty):
        assert not list(g.subjects(RDF.type, role_kind))


@pytest.mark.parametrize('path', [BANK[-1], UNSEEN[-1]])
def test_new_knowledge_graphs_do_not_create_ontology_axioms(path):
    g = load(path)
    assert len(g) > 15
    for kind in (OWL.Class, OWL.Ontology, OWL.ObjectProperty, OWL.DatatypeProperty):
        assert not list(g.subjects(RDF.type, kind))
    assert not list(g.triples((None, OWL.sameAs, None)))


def test_b1_through_b4_context_source_position_join(bank, unseen):
    assert composed(bank) == {(
        B4.transmission, B1.mutual, B1.enterprise, B3.scenario,
        B1.researchReport, B1.depositLiability)}
    assert composed(unseen) == {(
        U4.transmission, U1.waterTrust, U1.fieldLab, U3.scenario,
        U1.studySource, U1.trustPosition)}


@pytest.mark.parametrize('subject,predicate,bad', [
    (B4.transmission, E.riskTransmissionContext, B1.futureContext),
    (B4.transmission, E.riskTransmissionSource, B1.alternativeReport),
    (B4.transmission, E.riskTransmissionFrom, B1.enterprise),
    (B4.transmission, E.riskTransmissionScenario, B3.futureScenario),
    (B3.scenario, E.liquidityScenarioSource, B1.alternativeReport),
    (B3.composition, E.positionCompositionContext, B1.futureContext),
    (B2.intermediation, E.intermediationFundingPosition, B1.householdDepositAsset),
    (B1.depositLiability, E.positionBearer, B1.household),
])
def test_bounded_join_detects_wrong_context_and_relationships_but_retains_claim(
        bank, subject, predicate, bad):
    altered = clone(bank)
    altered.remove((subject, predicate, None))
    altered.add((subject, predicate, bad))
    assert not composed(altered)
    # An inappropriate contextual application is not a deletion or rebuttal of a source.
    assert (B1.reportedArgument, E.assertsContent, B1.riskClaim) in altered
    assert (B1.assessment, E.assessmentConclusion, E.Inconclusive) in altered
    assert (B1.sourceTrail, E.sourceVersion, B1.researchReport) in altered


def test_financial_network_hypothesis_is_opt_in_and_direction_sensitive(bank, unseen):
    assert network_path(bank) == {(
        B4.transmission, B4.networkHypothesis, B1.mutual, B1.enterprise)}
    assert not network_path(unseen)
    assert (B4.networkHypothesis, E.financialNetworkStressTransmissionHypothesisSource, B1.researchReport) in bank
    assert (B4.vulnerability, E.vulnerabilityConclusion, B1.riskClaim) in bank
    assert (B1.liquidityExposure, E.exposurePosition, B1.depositLiability) in bank
    assert (B4.transmission, E.riskTransmissionExposure, B1.liquidityExposure) in bank
    assert (B4.transmission, RDF.type, E.FinancialLossEvent) not in bank
    # A different model can invert direction without making either account globally true.
    assert (B4.alternative, E.riskTransmissionFrom, B1.enterprise) in bank
    assert (B4.alternative, E.riskTransmissionTo, B1.mutual) in bank
    assert (B4.alternative, E.riskTransmissionSource, B1.alternativeReport) in bank


def test_novel_domain_allows_incomplete_path_and_model_actor(unseen):
    assert (U4.unreviewedAlternative, E.riskTransmissionFrom,
            U2.agentRepresentation) in unseen
    assert not list(unseen.objects(U4.transmission, E.riskTransmissionExposure))
    assert not list(unseen.objects(U4.transmission, E.riskTransmissionHypothesis))
    assert not list(unseen.objects(U4.unreviewedAlternative, E.riskTransmissionSource))
    assert (U1.conditionalCover, RDF.type, E.DepositInstrument) not in unseen
    assert not list(unseen.subjects(RDF.type, E.Bank))
    assert (U1.targetAssessment, E.assessmentConclusion, E.Inconclusive) in unseen


def test_rdfs_infers_information_content_and_position_exposure_types(tbox, bank, unseen):
    known = bounded_rdfs_types(tbox, bank)
    other = bounded_rdfs_types(tbox, unseen)
    for expected in [
        (B4.transmission, E.InformationContent),
        (B4.alternative, E.InformationContent),
        (B4.networkHypothesis, E.InformationContent),
        (B1.liquidityExposure, E.InformationContent),
        (B1.depositLiability, E.FinancialPosition),
        (B3.scenario, E.InformationContent),
    ]:
        assert expected in known, expected
    for expected in [
        (U4.transmission, E.InformationContent),
        (U4.unreviewedAlternative, E.InformationContent),
        (U2.agentRepresentation, E.InformationContent),
        (U1.waterTrust, E.EconomicAgent),
    ]:
        assert expected in other, expected
    assert (U2.agentRepresentation, E.EconomicAgent) not in other
    assert (U2.agentRepresentation, E.Organisation) not in other


def test_domain_range_entailments_work_for_unseen_untyped_instances(tbox):
    data = Graph()
    x = Namespace('urn:future:unknown:')
    data.add((x.description, E.riskTransmissionFrom, x.unclassifiedActor))
    data.add((x.description, E.riskTransmissionExposure, x.exposure))
    data.add((x.description, E.riskTransmissionCondition, x.condition))
    data.add((x.description, E.riskTransmissionScenario, x.scenario))
    inferred = bounded_rdfs_types(tbox, data)
    for expected in [
        (x.description, E.RiskTransmissionSpecification),
        (x.description, E.InformationContent),
        (x.unclassifiedActor, E.Entity),
        (x.exposure, E.FinancialExposureRecord),
        (x.exposure, E.InformationContent),
        (x.condition, E.Proposition),
        (x.scenario, E.InformationContent),
    ]:
        assert expected in inferred, expected
    assert (x.unclassifiedActor, E.EconomicAgent) not in inferred
    assert (x.description, E.PaymentActivity) not in inferred
    assert (x.description, E.FinancialLossEvent) not in inferred
    assert (x.description, E.FinancialNetworkStressTransmissionHypothesis) not in inferred


@pytest.mark.parametrize('case,subject', [('bank', B4.transmission),
                                          ('unseen', U4.transmission)])
def test_risk_scenario_is_not_realised_loss_or_payment(tbox, bank, unseen, case, subject):
    g = bank if case == 'bank' else unseen
    classification = bounded_rdfs_types(tbox, g)
    for forbidden in (E.PaymentActivity, E.SettlementActivity, E.EconomicTransaction,
                      E.RealisedOutcomeRecord, E.FinancialLossEvent,
                      E.FinancialRiskEstimate, E.FinancialLiabilityPosition,
                      E.AccountingFinancialStatement):
        assert (subject, forbidden) not in classification
    assert not list(g.subjects(RDF.type, E.FinancialLossEvent))


def test_existing_vulnerability_and_evidence_stay_independently_qualified(bank):
    assert (B4.vulnerability, RDF.type, E.VulnerabilityAssessment) in bank
    assert (B4.vulnerability, E.vulnerabilityMethod, B1.riskMethod) in bank
    assert (B1.estimatedLoss, RDF.type, E.PotentialLossEstimate) in bank
    assert (B1.estimatedLoss, E.potentialLossExposure, B1.liquidityExposure) in bank
    assert B4.vulnerability != B1.estimatedLoss != B4.networkHypothesis
    assert (B1.reportedArgument, E.hasProvenance, B1.sourceTrail) in bank
    assert (B1.reportEvidence, E.evidenceSource, B1.researchReport) in bank
    assert (B1.assessment, E.assessmentConclusion, E.Inconclusive) in bank


def test_new_external_specialism_does_not_require_effo_new_classes(unseen):
    ext = Namespace('urn:external:future:ecology:')
    altered = clone(unseen)
    altered.add((ext.DroughtFeedbackModel, RDFS.subClassOf, E.ModelSpecification))
    altered.add((ext.unfamiliarModel, RDF.type, ext.DroughtFeedbackModel))
    altered.add((ext.unfamiliarModel, ext.mayInfluence, U1.waterTrust))
    altered.add((U4.transmission, E.riskTransmissionModel, ext.unfamiliarModel))
    assert composed(altered) == composed(unseen)
    assert (ext.unfamiliarModel, RDF.type, E.Bank) not in altered
    assert (U4.transmission, E.riskTransmissionModel, ext.unfamiliarModel) in altered


def test_all_effo_terms_reused_in_new_fixtures_are_declared(tbox):
    terms = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual}
    for path in (BANK[-1], UNSEEN[-1]):
        for subj, pred, obj in load(path):
            if str(pred).startswith(str(E)):
                assert any((pred, RDF.type, kind) in tbox for kind in terms), pred
            if pred == RDF.type and str(obj).startswith(str(E)):
                assert any((obj, RDF.type, kind) in tbox for kind in terms), obj


def test_optional_shacl_profile_leaves_all_unreviewed_data_open(shapes):
    assert set(shapes.subjects(SH.targetClass, P.ReadyForRiskTransmissionReview))
    assert not list(shapes.triples((None, SH.targetClass, NEW_CLASS)))
    assert not list(shapes.triples((None, SH.closed, None)))
    assert len(list(shapes.objects(P.RiskTransmissionInspectionShape, SH.sparql))) == 3


def test_sparql_review_controls_accept_both_domains(bank, unseen, shapes):
    assert review_violations(bank, shapes, B4.inspection) == 0
    assert review_violations(unseen, shapes, U4.inspection) == 0


@pytest.mark.parametrize('predicate,replacement', [
    (P.origin, B1.enterprise),
    (P.recipient, B1.mutual),
    (P.scenario, B3.futureScenario),
    (P.hypothesis, B4.alternative),
    (P.exposure, B1.depositLiability),
    (P.assessment, B1.assessment),
    (P.condition, B1.alternativeRiskClaim),
    (P.model, B1.riskMethod),
    (P.context, B1.futureContext),
    (P.source, B1.alternativeReport),
])
def test_opt_in_review_rejects_wrong_selected_links(bank, shapes, predicate, replacement):
    changed = clone(bank)
    changed.set((B4.inspection, predicate, replacement))
    assert review_violations(changed, shapes, B4.inspection) > 0, predicate
    assert (B1.reportedArgument, E.assertsContent, B1.riskClaim) in changed


def test_opt_in_network_witness_detects_wrong_direction(bank, shapes):
    changed = clone(bank)
    changed.set((B4.networkHypothesis, E.financialNetworkStressTransmissionHypothesisFrom, B1.enterprise))
    assert not network_path(changed)
    assert review_violations(changed, shapes, B4.inspection) > 0
    assert (B4.alternative, E.riskTransmissionFrom, B1.enterprise) in changed


def test_actual_pyshacl_is_opt_in_with_mutation_controls(bank, unseen, shapes):
    # Strict repository CI supplies pySHACL and forbids skipped tests.
    from pyshacl import validate
    for data in (bank, unseen):
        valid, _, report = validate(data_graph=data, shacl_graph=shapes,
                                    inference='none', advanced=True)
        assert valid, str(report)
    changed = clone(bank)
    changed.set((B4.inspection, P.source, B1.alternativeReport))
    valid, _, report = validate(data_graph=changed, shacl_graph=shapes,
                                inference='none', advanced=True)
    assert not valid, str(report)
    changed = clone(bank)
    changed.set((B4.networkHypothesis, E.financialNetworkStressTransmissionHypothesisTo, B1.mutual))
    valid, _, report = validate(data_graph=changed, shacl_graph=shapes,
                                inference='none', advanced=True)
    assert not valid, str(report)
    # Incomplete future scenarios are allowed if not explicitly submitted for review.
    unreviewed = clone(unseen)
    unknown = URIRef('urn:effo:banking:b4:future:unknown')
    unreviewed.add((unknown, RDF.type, E.RiskTransmissionSpecification))
    unreviewed.add((unknown, E.riskTransmissionCondition, U1.targetClaim))
    valid, _, report = validate(data_graph=unreviewed, shacl_graph=shapes,
                                inference='none', advanced=True)
    assert valid, str(report)


def test_pure_ecology_path_can_reuse_schema_without_any_financial_exposure(tbox, unseen):
    assert (U4.ecologicalPath, RDF.type, E.RiskTransmissionSpecification) in unseen
    assert not list(unseen.objects(U4.ecologicalPath, E.riskTransmissionExposure))
    assert not list(unseen.objects(U4.ecologicalPath, E.riskTransmissionHypothesis))
    assert not list(unseen.objects(U4.ecologicalPath, E.riskTransmissionSource))
    inferred = bounded_rdfs_types(tbox, unseen)
    assert (U4.ecologicalPath, E.InformationContent) in inferred
    assert (U4.upstreamWetland, E.Entity) in inferred
    assert (U4.downstreamWetland, E.Entity) in inferred
    for kind in (E.Firm, E.FinancialPosition, E.DepositInstrument, E.EconomicAgent):
        assert (U4.upstreamWetland, kind) not in inferred
        assert (U4.downstreamWetland, kind) not in inferred


def test_b2_b3_b4_opt_in_shapes_avoid_nonportable_values_queries():
    """Regression for real pySHACL's SHACL-SPARQL restriction on VALUES."""
    profiles = (
        Path('constraints/domains/banking/banking-intermediation-review.ttl'),
        Path('constraints/domains/banking/banking-balance-sheet-liquidity-review.ttl'),
        POLICY,
    )
    for profile in profiles:
        graph = load(profile)
        queries = [str(obj) for obj in graph.objects(None, SH.select)]
        assert queries, profile
        assert all('VALUES' not in query.upper() for query in queries), profile
    spec = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert set(spec['compatibility_repairs']['files']) == {
        str(profiles[0]), str(profiles[1])}
