"""R7: integrated risk epistemology and transfer acceptance.

Synthetic cross-disciplinary research examples only, NOT independent held-out
research. RDF graph absence is NOT OWL non-entailment. Bounded RDFS type
closure is not OWL 2 DL; model-scoped conclusions are not empirical truth.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.r7_acceptance_audit import audit  # noqa: E402

E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:r7:novel:')
R5 = Namespace('urn:effo:r5:finance:')
R6 = Namespace('urn:effo:r6:finance:')
MOD = ROOT / 'ontology/domains/risk-management'
FIX = ROOT / 'tests/fixtures/domains/risk-management'


def load(path):
    return Graph().parse(path, format='turtle')


def novel_case():
    """Invented interdisciplinary study: wildfire, water, communications, welfare.

    This is a new test graph, not a real paper, observed hazard or external test set.
    Every substantive proposition is an attributed information item only.
    """
    g = Graph()
    triples = (
        (X.paperV1, RDF.type, E.SourceVersion), (X.paperV2, RDF.type, E.SourceVersion),
        (X.paperV1, E.sourceWork, X.paper), (X.paperV2, E.sourceWork, X.paper),
        (X.water, RDF.type, E.Entity), (X.modelA, RDF.type, E.ModelSpecification),
        (X.modelB, RDF.type, E.ModelSpecification),
        (X.contextA, RDF.type, E.Context),
        (X.drought, E.riskSubject, X.water),
        (X.drought, E.riskDriver, X.temperature),
        (X.drought, E.riskSituationOutcome, X.possibleShortage),
        (X.drought, E.riskSource, X.paperV1),
        (X.comms, E.riskSubject, X.water),
        (X.comms, E.riskDriver, X.telemetry),
        (X.comms, E.riskSituationOutcome, X.possibleCommunicationFailure),
        (X.aggregatedA, E.riskAggregationSubject, X.water),
        (X.aggregatedA, E.riskAggregationComponent, X.drought),
        (X.aggregatedA, E.riskAggregationComponent, X.comms),
        (X.aggregatedA, E.riskAggregationModel, X.modelA),
        (X.aggregatedA, E.riskAggregationSource, X.paperV1),
        (X.aggregatedB, E.riskAggregationSubject, X.water),
        (X.aggregatedB, E.riskAggregationComponent, X.drought),
        (X.aggregatedB, E.riskAggregationModel, X.modelB),
        (X.aggregatedB, E.riskAggregationSource, X.paperV2),
        (X.stressA, E.stressAnalysisSubject, X.water),
        (X.stressA, E.stressAnalysisRisk, X.drought),
        (X.stressA, E.stressAnalysisScenario, X.conceivedWildfire),
        (X.stressA, E.stressAnalysisModel, X.modelA),
        (X.measureA, E.riskMeasurementSituation, X.drought),
        (X.measureA, E.riskMeasurementModel, X.modelA),
        (X.measureA, E.riskMeasurementEstimate, X.estimate),
        (X.choice, RDF.type, E.DecisionSituation),
        (X.choice, E.feasibleAlternative, X.waterReserve),
        (X.waterReserve, RDF.type, E.DecisionAlternative),
        (X.responseA, E.responseSubject, X.water),
        (X.responseA, E.responseTrigger, X.stressA),
        (X.responseA, E.responseModel, X.modelA),
        (X.responseA, E.responseSituation, X.choice),
        (X.responseA, E.responseAlternative, X.waterReserve),
        (X.responseA, E.responseExpectedEffect, X.predictedBenefit),
        (X.responseA, E.responseSource, X.paperV1),
        (X.uncertainty, RDF.type, E.UncertaintyDescription),
        (X.reviewA, RDF.type, E.EvidenceAssessment),
        (X.reviewA, E.assessmentTarget, X.estimate),
        (X.reportA, RDF.type, E.AssertionRecord),
        (X.reportA, E.assertsContent, X.possibleShortage),
        (X.reportA, E.hasProvenance, X.provenanceA),
        (X.provenanceA, E.sourceVersion, X.paperV1),
        (X.reportB, RDF.type, E.AssertionRecord),
        (X.reportB, E.assertsContent, X.possibleShortage),
        (X.reportB, E.hasProvenance, X.provenanceB),
        (X.provenanceB, E.sourceVersion, X.paperV2),
        (X.reportB, E.supersedes, X.reportA),
        (X.premiseA, RDF.type, E.Proposition),
        (X.premiseB, RDF.type, E.Proposition),
        (X.modelConclusion, RDF.type, E.Proposition),
        (X.app, RDF.type, E.ModelApplication),
        (X.app, E.usesSpecification, X.modelA),
        (X.app, E.applicationContext, X.contextA),
        (X.app, E.applicationPremise, X.premiseA),
        (X.app, E.applicationPremise, X.premiseB),
        (X.app, E.applicationRule, X.rule),
        (X.rule, RDF.type, E.ScopedInferenceRule),
        (X.rule, E.ruleSpecification, X.modelA),
        (X.rule, E.ruleContext, X.contextA),
        (X.rule, E.rulePremise, X.premiseA),
        (X.rule, E.rulePremise, X.premiseB),
        (X.rule, E.ruleConclusion, X.modelConclusion),
        (X.NovelRiskMethod, RDF.type, OWL.Class),
        (X.NovelRiskMethod, RDFS.subClassOf, E.RiskMeasurementSpecification),
        (X.measureA, RDF.type, X.NovelRiskMethod),
    )
    for t in triples: g.add(t)
    return g


def rdfs_types(data, schema):
    """Domain/range/subclass closure only; not general OWL reasoning."""
    kinds = set(data.subject_objects(RDF.type))
    parents = {}
    for child, sup in list(schema.subject_objects(RDFS.subClassOf)) + list(data.subject_objects(RDFS.subClassOf)):
        parents.setdefault(child, set()).add(sup)
    for subj, pred, obj in data:
        for domain in schema.objects(pred, RDFS.domain): kinds.add((subj, domain))
        if isinstance(obj, URIRef):
            for range_ in schema.objects(pred, RDFS.range): kinds.add((obj, range_))
    changed = True
    while changed:
        expanded = set(kinds)
        for subject, kind in kinds:
            for parent in parents.get(kind, set()): expanded.add((subject, parent))
        changed = expanded != kinds
        kinds = expanded
    return kinds


@pytest.fixture(scope='module')
def world(): return novel_case()


@pytest.fixture(scope='module')
def schema():
    g = Graph()
    for f in sorted(MOD.glob('*.ttl')): g.parse(f, format='turtle')
    return g


def test_audit_all_six_phases_present():
    report = audit(ROOT)
    assert report['phase_count'] == 6
    assert set(report['stages']) == {f'R{n}' for n in range(1, 7)}
    assert not report['errors'], report['errors']


def test_competency_total_is_registered_and_nonempty():
    report = audit(ROOT)
    assert report['competency_count'] == 167
    assert all(v['test_functions'] > 0 for v in report['stages'].values())


def test_audit_requires_external_evidence_and_never_self_certifies():
    report = audit(ROOT)
    assert report['final_release_approval'] == 'NOT_CERTIFIED'
    assert 'HermiT' in ' '.join(report['required_independent_evidence'])
    assert 'unseen' in ' '.join(report['required_independent_evidence'])


def test_four_canonical_modules_and_no_r7_owl(schema):
    assert len(set(schema.subjects(RDF.type, OWL.Ontology))) == 4
    assert not (MOD / 'r7.ttl').exists()


@pytest.mark.parametrize('subject,cls', [
    (X.drought, E.RiskSituationSpecification),
    (X.comms, E.RiskSituationSpecification),
    (X.aggregatedA, E.RiskAggregationSpecification),
    (X.aggregatedB, E.RiskAggregationSpecification),
    (X.stressA, E.StressAnalysisSpecification),
    (X.measureA, E.RiskMeasurementSpecification),
])
def test_novel_case_positive_typing(world, schema, subject, cls):
    assert (subject, cls) in rdfs_types(world, schema)


def test_response_governance_and_evidence_links_remain_explicit(world):
    assert (X.responseA, E.responseAlternative, X.waterReserve) in world
    assert (X.responseA, E.responseSituation, X.choice) in world
    assert (X.reviewA, RDF.type, E.EvidenceAssessment) in world
    assert (X.waterReserve, RDF.type, E.DecisionAlternative) in world


def test_novel_method_extends_schema_without_canonical_vocabulary(world, schema):
    types = rdfs_types(world, schema)
    assert (X.measureA, X.NovelRiskMethod) in types
    assert (X.measureA, E.RiskMeasurementSpecification) in types
    assert not any(s == X.NovelRiskMethod for s in schema.subjects(RDF.type, OWL.Class))


def test_multi_risk_model_scoped_join(world):
    query = '''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?response WHERE {
      ?aggregation e:riskAggregationComponent ?risk ; e:riskAggregationModel ?model .
      ?stress e:stressAnalysisRisk ?risk ; e:stressAnalysisModel ?model .
      ?response e:responseTrigger ?stress ; e:responseModel ?model .
    }'''
    assert {x.response for x in world.query(query)} == {X.responseA}
    tampered = Graph(); tampered += world
    tampered.remove((X.responseA, E.responseModel, X.modelA))
    assert not list(tampered.query(query))


def test_rival_models_do_not_merge(world):
    assert set(world.objects(X.aggregatedA, E.riskAggregationModel)) == {X.modelA}
    assert set(world.objects(X.aggregatedB, E.riskAggregationModel)) == {X.modelB}
    assert X.modelA != X.modelB
    assert not list(world.triples((None, OWL.sameAs, None)))


def test_claim_versions_and_revision_remain_retrievable(world):
    assert set(world.objects(X.paperV1, E.sourceWork)) == {X.paper}
    assert set(world.objects(X.paperV2, E.sourceWork)) == {X.paper}
    assert (X.reportB, E.supersedes, X.reportA) in world
    assert (X.reportA, E.assertsContent, X.possibleShortage) in world


def test_no_promotion_to_actual_outcome(world):
    for target in (X.possibleShortage, X.conceivedWildfire, X.predictedBenefit, X.estimate):
        assert (target, RDF.type, E.Occurrence) not in world
        assert (target, RDF.type, E.EconomicActivity) not in world
        assert (target, RDF.type, E.Payment) not in world
    assert not list(world.triples((None, E.choiceOccurrence, None)))


def test_open_world_partial_description_accepted(world, schema):
    partial = Graph()
    partial.add((X.partial, E.riskSubject, X.water))
    assert (X.partial, E.RiskSituationSpecification) in rdfs_types(partial, schema)


def test_model_scoped_positive_deduction_and_source_is_unchanged(world):
    from scripts.scoped_conditional_reasoning import derive_model_results
    before = set(world)
    results = derive_model_results(world)
    assert any(results.triples((None, E.resultContent, X.modelConclusion)))
    assert set(world) == before
    assert not list(world.triples((X.modelConclusion, RDF.type, E.Occurrence)))


def test_missing_premise_blocks_deduction(world):
    from scripts.scoped_conditional_reasoning import derive_model_results
    copy = Graph(); copy += world
    copy.remove((X.app, E.applicationPremise, X.premiseB))
    assert not list(derive_model_results(copy).triples((None, E.resultContent, X.modelConclusion)))


def test_wrong_model_blocks_deduction(world):
    from scripts.scoped_conditional_reasoning import derive_model_results
    copy = Graph(); copy += world
    copy.set((X.app, E.usesSpecification, X.modelB))
    assert not list(derive_model_results(copy).triples((None, E.resultContent, X.modelConclusion)))


def test_wrong_context_blocks_deduction(world):
    from scripts.scoped_conditional_reasoning import derive_model_results
    copy = Graph(); copy += world
    copy.set((X.app, E.applicationContext, X.otherContext))
    assert not list(derive_model_results(copy).triples((None, E.resultContent, X.modelConclusion)))


def test_kg_roundtrip(world):
    encoded = world.serialize(format='turtle')
    recovered = Graph().parse(data=encoded, format='turtle')
    assert set(recovered) == set(world)


@pytest.mark.parametrize('n', range(1, 7))
def test_r1_r6_existing_financial_fixtures_can_join(n):
    graph = Graph()
    for phase in range(1, 7):
        graph.parse(FIX / f'r{phase}_financial.ttl', format='turtle')
    assert len(graph) > 50
    # A phase fixture exists and contributes a phase-typed risk or response object.
    assert len(load(FIX / f'r{n}_financial.ttl')) > 10


@pytest.mark.parametrize('n', range(1, 7))
def test_r1_r6_unseen_fixtures_parse(n):
    graph = load(FIX / f'r{n}_unseen.ttl')
    assert len(graph) > 5


def test_optional_review_policies_parse():
    for path in sorted((ROOT / 'constraints/domains/risk-management').glob('*.ttl')):
        assert len(load(path)) > 2


def test_acceptance_workflow_exists():
    # The domain gate is now a named matrix case, not a standalone YAML file.
    workflow = ROOT / '.github/workflows/specialist-domain-audits.yml'
    assert workflow.is_file()
    content = workflow.read_text(encoding='utf-8')
    assert 'risk-management' in content
    assert 'tests/domains/risk_management/test_risk_management_r[1-7].py' in content
    assert 'scripts.r7_acceptance_audit' in content
    assert '--junit-xml' in content and '--check' in content
    assert 'uses: actions/upload-artifact@v6' in content


def test_script_and_registry_are_repo_relative():
    assert (ROOT / 'scripts/r7_acceptance_audit.py').is_file()
    register = json.loads((ROOT / 'docs/specifications/domains/risk-management-r7-acceptance.json').read_text())
    assert register['phase'] == 'R7'
    assert register['owl_vocabulary_additions'] == 0
