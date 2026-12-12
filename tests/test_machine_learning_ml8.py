"""ML8 integrated ML1--ML7 evidence audit, not final release certification.

All generated examples are novel, fictional and test-local. Explicit RDF absence
is not OWL DL non-entailment; bounded RDFS is not HermiT; evidence assessments
are not certifications of truth; open-world knowledge is not closed-world data.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.ml8_acceptance_audit import audit  # noqa: E402

E = Namespace('https://w3id.org/effo/')
N = Namespace('urn:effo:ml8:heldout:climate-governance:')
PHASES = range(1, 8)
MODULE_DIR = ROOT / 'ontology/domains/machine-learning'


def schema() -> Graph:
    g = Graph()
    for p in sorted(MODULE_DIR.glob('*.ttl')):
        g.parse(p, format='turtle')
    return g


def synthetic_unseen() -> Graph:
    """Construct a new unseen paper & policy evaluation, not a copy of ML1-ML7 fixtures."""
    g = Graph()
    for subj, pred, obj in (
        (N.training, E.learningTask, N.task),
        (N.training, E.learningOutput, N.policy),
        (N.task, E.taskTarget, N.target),
        (N.plan, E.validationTask, N.task),
        (N.plan, E.validationEvaluation, N.review),
        (N.step, E.interactionTargetPolicy, N.policy),
        (N.explanation, E.explanationModel, N.policy),
        (N.explanation, E.explanationClaim, N.proposition),
        (N.explanation, E.explanationAssessment, N.review),
        (N.explanation, E.explanationSource, N.paperV1),
        (N.report1, E.assertsContent, N.proposition),
        (N.report1, E.stance, E.Affirmed),
        (N.report1, E.hasProvenance, N.provenance1),
        (N.provenance1, E.sourceVersion, N.paperV1),
        (N.paperV1, E.sourceWork, N.paper),
        (N.report2, E.assertsContent, N.proposition),
        (N.report2, E.stance, E.Questioned),
        (N.report2, E.hasProvenance, N.provenance2),
        (N.provenance2, E.sourceVersion, N.paperV2),
        (N.paperV2, E.sourceWork, N.paper),
        (N.report2, E.supersedes, N.report1),
        (N.review, E.assessmentTarget, N.explanation),
        (N.review, E.assessmentConclusion, E.Inconclusive),
    ):
        g.add((subj, pred, obj))
    # Only fixture-level new terms; canonical vocabulary is never redefined.
    g.add((N.NewResiliencePolicy, RDF.type, OWL.Class))
    g.add((N.NewResiliencePolicy, RDFS.subClassOf, E.ModelSpecification))
    g.add((N.policy, RDF.type, N.NewResiliencePolicy))
    return g


def rdfs_types(g: Graph, s: Graph):
    """Bounded domain/range and subclass closure, explicitly NOT OWL 2 DL."""
    types = {(subj, cls) for subj, cls in g.subject_objects(RDF.type)}
    triples = tuple(g)
    classes = list(s.triples((None, RDFS.subClassOf, None))) + list(g.triples((None, RDFS.subClassOf, None)))
    domain = list(s.triples((None, RDFS.domain, None)))
    ranges = list(s.triples((None, RDFS.range, None)))
    for subj, prop, obj in triples:
        types.update((subj, cls) for p, _, cls in domain if p == prop)
        if isinstance(obj, URIRef):
            types.update((obj, cls) for p, _, cls in ranges if p == prop)
    for _ in range(15):
        more = set(types)
        for subj, cl in types:
            more.update((subj, sup) for sub, _, sup in classes if sub == cl)
        if len(more) == len(types):
            return types
        types = more
    raise AssertionError('Bounded RDFS fixpoint did not converge')


@pytest.fixture(scope='module')
def world():
    return synthetic_unseen()


@pytest.fixture(scope='module')
def vocabulary():
    return schema()


def test_ml8_audit_report_has_seven_phases_and_no_failures():
    result = audit(ROOT)
    assert result['audit_stage'] == 'ML8'
    assert set(result['stages']) == {f'ML{x}' for x in PHASES}
    assert result['registered_competencies'] == 260
    assert not result['errors'], result['errors']


def test_audit_never_grants_final_release_approval():
    assert audit(ROOT)['final_release_approval'] == 'NOT_CERTIFIED'


def test_required_external_gates_are_explicit():
    text = ' '.join(audit(ROOT)['external_required'])
    for needle in ('Foundation', 'Modular', 'HermiT', 'pySHACL', 'Unified Evidence', 'unseen-paper'):
        assert needle in text


def test_all_canonical_ml_modules_are_individually_identified(vocabulary):
    assert len(list(vocabulary.subjects(RDF.type, OWL.Ontology))) == 5
    assert len(set(vocabulary.subjects(RDF.type, OWL.Ontology))) == 5


def test_ml8_introduces_no_production_vocabulary():
    assert not (ROOT / 'ontology/domains/machine-learning/ml8.ttl').exists()
    assert audit(ROOT)['new_ml8_owl_vocabulary'] == 0


def test_heldout_uses_all_five_implemented_ml_semantic_layers(world):
    for term in (E.learningTask, E.learningOutput, E.validationTask,
                 E.interactionTargetPolicy, E.explanationModel):
        assert any(True for _ in world.triples((None, term, None)))


@pytest.mark.parametrize('subject, cls', [
    (N.training, E.MachineLearningActivity),
    (N.task, E.LearningTaskSpecification),
    (N.plan, E.LearningValidationPlan),
    (N.step, E.LearningInteractionRecord),
    (N.explanation, E.LearningExplanationRecord),
    (N.explanation, E.InformationContent),
    (N.review, E.EvidenceAssessment),
    (N.policy, E.ModelSpecification),
])
def test_rdfs_positive_classifications_on_unseen_instances(world, vocabulary, subject, cls):
    assert (subject, cls) in rdfs_types(world, vocabulary)


def test_an_unfamiliar_method_class_is_not_rejected_by_ml_schema(world, vocabulary):
    assert (N.policy, E.ModelSpecification) in rdfs_types(world, vocabulary)
    assert (N.policy, N.NewResiliencePolicy) in rdfs_types(world, vocabulary)


def test_documentary_source_version_identity_remains_distinct(world):
    assert N.paperV1 != N.paperV2
    assert set(world.objects(N.paperV1, E.sourceWork)) == {N.paper}
    assert set(world.objects(N.paperV2, E.sourceWork)) == {N.paper}


def test_competing_assertions_are_retrieved_with_provenance(world):
    rows = world.query('''PREFIX e: <https://w3id.org/effo/>
    SELECT ?record ?source ?stance WHERE {
      ?record e:assertsContent ?claim ; e:stance ?stance ;
              e:hasProvenance/e:sourceVersion ?source .
    }''', initBindings={'claim': N.proposition})
    assert set(map(tuple, rows)) == {
        (N.report1, N.paperV1, E.Affirmed),
        (N.report2, N.paperV2, E.Questioned),
    }


def test_scoped_integrated_ml_join_is_real(world):
    rows = world.query('''PREFIX e: <https://w3id.org/effo/>
    SELECT ?policy ?claim ?review WHERE {
       ?learning e:learningTask ?task ; e:learningOutput ?policy .
       ?plan e:validationTask ?task ; e:validationEvaluation ?review .
       ?interaction e:interactionTargetPolicy ?policy .
       ?explanation e:explanationModel ?policy ;
                    e:explanationClaim ?claim ; e:explanationAssessment ?review .
    }''')
    assert set(map(tuple, rows)) == {(N.policy, N.proposition, N.review)}


def test_cross_phase_join_fails_without_common_model(world):
    changed = Graph()
    changed += world
    changed.remove((N.explanation, E.explanationModel, N.policy))
    changed.add((N.explanation, E.explanationModel, N.otherPolicy))
    rows = changed.query('''PREFIX e: <https://w3id.org/effo/>
    SELECT ?policy WHERE {
       ?activity e:learningOutput ?policy .
       ?explanation e:explanationModel ?policy .
       ?interaction e:interactionTargetPolicy ?policy .
    }''')
    assert not list(rows)


def test_claim_does_not_create_real_world_events(world):
    for class_ in (E.PaymentActivity, E.FinancialLossEvent, E.MarketTransaction):
        assert not list(world.subjects(RDF.type, class_))
    assert (N.proposition, RDF.type, E.Proposition) not in world  # generated through ranges only
    assert (N.proposition, E.causes, N.actualEvent) not in world


def test_epistemic_review_not_certificate_of_truth(world):
    assert (N.review, E.assessmentConclusion, E.Inconclusive) in world
    assert (N.proposition, RDF.type, E.ScientificResult) not in world
    assert (N.report1, E.supersedes, N.report2) not in world


def test_revision_preserves_old_and_new_assertions(world):
    assert (N.report2, E.supersedes, N.report1) in world
    assert (N.report1, E.assertsContent, N.proposition) in world
    assert (N.report2, E.assertsContent, N.proposition) in world


def test_graph_roundtrip_supports_kg_building(world):
    serialised = world.serialize(format='nt')
    parsed = Graph().parse(data=serialised, format='nt')
    assert set(parsed) == set(world)
    assert not list(parsed.subjects(RDF.type, OWL.Ontology))


def test_new_unknown_classes_are_fixture_scoped(world):
    assert set(world.subjects(RDF.type, OWL.Class)) == {N.NewResiliencePolicy}
    assert not list(world.subjects(RDF.type, OWL.Ontology))


def test_audit_command_writes_machine_readable_report(tmp_path):
    p = tmp_path / 'ml8-evidence.json'
    completed = subprocess.run([sys.executable, '-m', 'scripts.ml8_acceptance_audit',
                                '--repo', str(ROOT), '--output', str(p), '--check'],
                               cwd=ROOT, capture_output=True, text=True)
    assert completed.returncode == 0, completed.stderr
    data = json.loads(p.read_text())
    assert data['final_release_approval'] == 'NOT_CERTIFIED'
    assert data['registered_competencies'] == 260


def test_audit_fails_closed_if_competency_register_missing(tmp_path):
    # Deliberately incomplete root is not a successful audit.
    result = audit(tmp_path)
    assert result['local_verdict'] == 'FAIL'
    assert any('missing competency' in reason for reason in result['errors'])


def test_ml8_source_map_has_all_eight_uploaded_reference_families():
    source = json.loads((ROOT / 'docs/specifications/domains/machine-learning-ml8-acceptance-register.json').read_text())
    assert source['stage'] == 'ML8'
    assert len(source['sources']) == 8
    assert all(x['inspected'] and x['supported'] and x['not_entailed'] for x in source['sources'])
    assert any(x['id'] == 'NAGEL' for x in source['sources'])
    assert any(x['id'] == 'GODFREY_SMITH' for x in source['sources'])


def test_ml8_criteria_do_not_substitute_synthetic_for_external_evaluation():
    source = json.loads((ROOT / 'docs/specifications/domains/machine-learning-ml8-acceptance-register.json').read_text())
    criteria = {x['id']: x for x in source['acceptance_requirements']}
    assert len(criteria) == 9
    assert criteria['ML8-A09']['status'] == 'not_demonstrated'
    assert source['release_decision'] == 'NOT_CERTIFIED'


def test_missing_junit_evidence_fails_closed(tmp_path):
    data = audit(ROOT, tmp_path / 'absent-junit.xml')
    assert data['local_verdict'] == 'FAIL'
    assert data['junit_evidence']['status'] == 'MISSING'


def test_skipped_junit_tests_are_not_counted_as_success(tmp_path):
    evidence = tmp_path / 'skipped.xml'
    evidence.write_text('<testsuite tests="2"><testcase name="first"/><testcase name="second"><skipped/></testcase></testsuite>')
    data = audit(ROOT, evidence)
    assert data['local_verdict'] == 'FAIL'
    assert data['junit_evidence']['passed'] == 1
    assert data['junit_evidence']['skipped'] == 1
