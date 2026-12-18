"""Phase 3.9 adversarial SHACL and OWL-import regression contracts.

This checks data/shape constraints. Mathematical truth and empirical support need
separate evidence; semantic OWL consistency is checked by the Java CI gate.
"""
from pathlib import Path
import pytest
from rdflib import Graph, Literal, RDF, RDFS, Namespace, XSD, URIRef
from scripts.check_cross_domain_integration_profile import check
from tests.domains.game_theory import test_domain_game_theory as gt
from tests.domains.game_theory import test_domain_epistemic_game_information as eg
from tests.domains.game_theory import test_domain_signalling_screening as ss
from tests.domains.game_theory import test_domain_equilibrium_refinements as er
from tests.domains.game_theory import test_domain_global_games_selection as gg

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')

# All five Phase 3.8 application types, plus their Phase 3.7 parent mechanism.
CASES = [
    ('game-theory', gt, E.GameConditionalApplication, E.gameConditionalApplicationStatus, E.gameConditionalApplicationRule, E.gameConditionalApplicationAssessment, E.gameConditionalRulePremise),
    ('epistemic', eg, E.EpistemicConditionalApplication, E.epistemicConditionalApplicationStatus, E.epistemicConditionalApplicationRule, E.epistemicConditionalApplicationAssessment, E.epistemicConditionalRulePremise),
    ('information', eg, E.GameInformationConditionalApplication, E.gameInformationConditionalApplicationStatus, E.gameInformationConditionalApplicationRule, E.gameInformationConditionalApplicationAssessment, E.gameInformationConditionalRulePremise),
    ('signalling', ss, E.SignallingConditionalApplication, E.signallingConditionalApplicationStatus, E.signallingConditionalApplicationRule, E.signallingConditionalApplicationAssessment, E.signallingConditionalRulePremise),
    ('refinements', er, E.RefinementConditionalApplication, E.refinementConditionalApplicationStatus, E.refinementConditionalApplicationRule, E.refinementConditionalApplicationAssessment, E.refinementConditionalRulePremise),
    ('global-games', gg, E.GlobalGameConditionalApplication, E.globalGameConditionalApplicationStatus, E.globalGameConditionalApplicationRule, E.globalGameConditionalApplicationAssessment, E.globalGameConditionalRulePremise),
]


def instance(case):
    name, module, klass, status, rule_prop, assessment_prop, premise_prop = case
    data = module.fixture() if hasattr(module, 'fixture') else module.graph(module.FIXTURE)
    if name == 'global-games':
        for selection in data.subjects(RDF.type, E.GlobalGameSelectionAssessment):
            data.set((selection, E.globalGameSelectionAssessmentStatus, Literal('proposed', datatype=XSD.string)))
    node = next(data.subjects(RDF.type, klass))
    rule = next(data.objects(node, rule_prop))
    assessments = list(data.objects(node, assessment_prop))
    assert assessments
    return data, node, rule, assessments


def change_status(data, node, prop, value):
    data.set((node, prop, Literal(value, datatype=XSD.string)))


def test_versioned_cross_domain_profile():
    assert check() == 30


@pytest.mark.parametrize('case', CASES, ids=[x[0] for x in CASES])
def test_all_adopted_cannot_be_labelled_violated(case):
    data, node, _, _ = instance(case)
    change_status(data, node, case[3], 'assumptions-violated')
    assert not case[1].conforms(data)


@pytest.mark.parametrize('case', CASES, ids=[x[0] for x in CASES])
def test_all_adopted_cannot_be_labelled_unresolved(case):
    data, node, _, _ = instance(case)
    change_status(data, node, case[3], 'unresolved')
    assert not case[1].conforms(data)


@pytest.mark.parametrize('case', CASES, ids=[x[0] for x in CASES])
def test_rejected_assumption_cannot_be_labelled_unresolved(case):
    data, node, _, assessments = instance(case)
    data.set((assessments[0], E.assumptionDisposition, Literal('rejected', datatype=XSD.string)))
    change_status(data, node, case[3], 'unresolved')
    assert not case[1].conforms(data)


@pytest.mark.parametrize('case', CASES, ids=[x[0] for x in CASES])
def test_rejected_assumption_allows_violated_status(case):
    data, node, _, assessments = instance(case)
    data.set((assessments[0], E.assumptionDisposition, Literal('rejected', datatype=XSD.string)))
    change_status(data, node, case[3], 'assumptions-violated')
    assert case[1].conforms(data)


@pytest.mark.parametrize('case', CASES, ids=[x[0] for x in CASES])
def test_missing_adoption_allows_unresolved_status(case):
    data, node, _, assessments = instance(case)
    data.set((assessments[0], E.assumptionDisposition, Literal('unresolved', datatype=XSD.string)))
    change_status(data, node, case[3], 'unresolved')
    assert case[1].conforms(data)


@pytest.mark.parametrize('case', CASES, ids=[x[0] for x in CASES])
def test_two_conflicting_assessments_of_same_premise_rejected(case):
    data, node, _, assessments = instance(case)
    original = assessments[0]
    p = next(data.objects(original, E.assessedProposition))
    m = next(data.objects(original, E.modelAssumptionAssessment))
    contradiction = URIRef(str(original) + '-contradictory')
    data.add((contradiction, RDF.type, E.AssumptionAssessment))
    data.add((contradiction, E.assessedProposition, p))
    data.add((contradiction, E.modelAssumptionAssessment, m))
    data.add((contradiction, E.assumptionDisposition, Literal('rejected', datatype=XSD.string)))
    data.add((node, case[5], contradiction))
    change_status(data, node, case[3], 'assumptions-violated')
    assert not case[1].conforms(data)


def test_alignment_inference_is_precisely_scoped():
    bridge = Graph().parse(ROOT / 'ontology/profiles/effo-cross-domain-integration.ttl')
    for child, parent in (
        (E.GlobalGameSpecification, E.GlobalGame),
        (E.GlobalGameEquilibriumCandidate, E.GameEquilibriumCandidate),
        (E.ThresholdStrategyCandidate, E.GameStrategySpecification),
    ):
        assert (child, RDFS.subClassOf, parent) in bridge
    assert (E.globalGameSpecificationModel, RDFS.subPropertyOf, E.gameSpecificationModel) in bridge
    assert (E.globalGameEquilibriumCandidateModel, RDFS.subPropertyOf, E.gameEquilibriumCandidateModel) in bridge
    # This bridge cannot certify any candidate or turn a belief into knowledge.
    for child, parent in (
        (E.GlobalGameEquilibriumCandidate, E.GameEquilibriumAssessment),
        (E.GlobalGameSpecification, E.EconomicAgent),
        (E.ThresholdStrategyCandidate, E.GameEquilibriumAssessment),
        (E.GlobalGameSelectionAssessment, E.GameEquilibriumAssessment),
    ):
        assert (child, RDFS.subClassOf, parent) not in bridge


def test_old_profile_hashes_are_preserved():
    assert check() == 30


def integrated_fixture():
    """Merge positive instances and explicitly project only declared RDFS bridges."""
    data = Graph()
    for name in ('game_theory_positive.ttl', 'epistemic_game_information_positive.ttl',
                 'signalling_screening_positive.ttl', 'equilibrium_refinements_positive.ttl',
                 'global_games_selection_positive.ttl', 'cross_domain_integration_positive.ttl'):
        data.parse(ROOT / 'tests/fixtures/domains' / name, format='turtle')
    bridge = Graph().parse(ROOT / 'ontology/profiles/effo-cross-domain-integration.ttl', format='turtle')
    # Explicitly apply only the curated domain bridges, rather than inventing
    # unrecorded information structures, solution proofs or participant identities.
    for child, _, parent in bridge.triples((None, RDFS.subClassOf, None)):
        for node in list(data.subjects(RDF.type, child)):
            data.add((node, RDF.type, parent))
    for child, _, parent in bridge.triples((None, RDFS.subPropertyOf, None)):
        for node, _, value in list(data.triples((None, child, None))):
            data.add((node, parent, value))
    return data


def test_combined_game_theory_shacl_profiles():
    data = integrated_fixture()
    assert all(module.conforms(data) for module in (gt, eg, ss, er, gg))


def test_cross_domain_signal_information_is_not_inferred_without_evidence():
    data = integrated_fixture()
    T = Namespace('https://w3id.org/effo/fixture/domains/epistemic-information/')
    data.remove((T.privateSignal, E.gameSignalSpecificationInformation, None))
    assert not gt.conforms(data)


def test_cross_domain_candidate_requires_explicit_strategy_profile():
    data = integrated_fixture()
    F = Namespace('https://w3id.org/effo/fixture/domains/global-games/')
    data.remove((F.candidate, E.gameEquilibriumCandidateProfile, None))
    assert not gt.conforms(data)


def test_cross_domain_strategy_model_must_agree():
    data = integrated_fixture()
    F = Namespace('https://w3id.org/effo/fixture/domains/global-games/')
    data.set((F.threshold, E.gameStrategySpecificationModel, F.differentModel))
    # The specialised threshold model must not contradict the general projection.
    assert not gt.conforms(data)
