from pathlib import Path
from scripts.ontology_consolidation_v1 import migrate_vocabulary_removal_graph
import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
EX = Namespace('urn:effo:epistemic-review:')


def graph(path):
    return Graph().parse(ROOT / path, format='turtle')


def test_valid_turtle_and_import():
    onto = graph('ontology/extensions/epistemology/epistemic-evaluation.ttl')
    shapes = graph('constraints/extensions/epistemology/epistemic-evaluation.ttl')
    assert (E.EvidenceBearingAssessment, RDFS.subClassOf, E.EvidenceAssessment) in onto
    assert (E.MethodReliabilityAssessment, RDFS.subClassOf, E.EvidenceAssessment) in onto
    assert (E.EvidenceBearingAssessmentShape, RDF.type, SH.NodeShape) in shapes


def test_no_epistemic_overclaim_axioms():
    g = graph('ontology/extensions/epistemology/epistemic-evaluation.ttl')
    # No ontology assertion may make an epistemic evaluation equivalent to knowledge or truth.
    for _, p, _ in g:
        assert p not in {OWL.equivalentClass, OWL.equivalentProperty}
    assert not list(g.triples((E.EvidenceBearingAssessment, RDFS.subClassOf, E.Proposition)))


def test_evidence_dependence_is_explicit():
    g = graph('tests/fixtures/epistemology/positive.ttl')
    assert len(list(g.objects(EX.dependence, E.evidenceDependenceMember))) == 2
    assert (EX.dependence, E.dependenceBasis, EX.source) in g


def test_two_evaluations_can_disagree_without_entailing_truth():
    g = graph('tests/fixtures/epistemology/positive.ttl')
    g.add((EX.alternative, RDF.type, E.EvidenceBearingAssessment))
    g.add((EX.alternative, E.assessmentTarget, EX.claim))
    g.add((EX.alternative, E.epistemicContext, EX.context))
    g.add((EX.alternative, E.hasEvidence, EX.itemB))
    assert len(list(g.subjects(E.assessmentTarget, EX.claim))) == 2
    assert len(list(g.triples((EX.claim, E.stance, None)))) == 0


def test_candidate_defeater_kinds_qualify_an_open_challenge():
    from pyshacl import validate

    schema = graph('ontology/extensions/epistemology/epistemic-evaluation.ttl')
    behavioural = graph('ontology/domains/behavioural-economics/behavioural-economics-epistemic-generalisation.ttl')
    industrial = graph('ontology/domains/industrial-organisation/industrial-organisation-epistemic-generalisation.ttl')
    assert (E.defeaterEvidence, RDFS.domain, E.CandidateDefeaterRecord) in behavioural
    assert (E.industrialDefeaterAccountEvidence, RDFS.domain, E.CandidateDefeaterRecord) in industrial
    assert set(schema.objects(E.CandidateDefeaterRecord, RDFS.subClassOf)) == {E.InformationContent}

    shapes = graph('constraints/extensions/epistemology/epistemic-evaluation.ttl')
    data = Graph()
    data += behavioural
    data += industrial
    data.add((EX.claim, RDF.type, E.Proposition))
    for candidate, kind, challenge in (
        (EX.behavioural, 'rebutting', E.CandidateDefeaterRecord),
        (EX.industrial, 'undercutting', E.CandidateDefeaterRecord),
        (EX.unfamiliar, None, E.CandidateDefeaterRecord),
    ):
        data.add((candidate, RDF.type, challenge))
        data.add((candidate, E.candidateDefeaterTargetProposition, EX.claim))
        if kind is not None:
            data.add((candidate, E.candidateDefeaterChallengeKind, Literal(kind, datatype=XSD.string)))
    conforms, _, report = validate(data, shacl_graph=shapes, ont_graph=schema, inference='rdfs')
    assert conforms, report

    data.set((EX.industrial, E.candidateDefeaterChallengeKind, Literal('refuted', datatype=XSD.string)))
    conforms, results, _ = validate(data, shacl_graph=shapes, ont_graph=schema, inference='rdfs')
    assert not conforms
    result_paths = set(results.objects(None, SH.resultPath))
    assert result_paths == {E.candidateDefeaterChallengeKind}


def test_assessment_revisions_keep_assessment_and_disposition_endpoints_distinct():
    from owlrl import DeductiveClosure, RDFS_Semantics

    data = graph('ontology/extensions/epistemology/epistemic-evaluation.ttl')
    data += graph('ontology/domains/industrial-organisation/industrial-organisation-epistemic-generalisation.ttl')
    data += graph('ontology/extensions/epistemology/epistemic-guardian.ttl')
    legacy = Graph()
    legacy.add((EX.revision, E.industrialEpistemicRevisionPrevious, EX.old_assessment))
    legacy.add((EX.revision, E.industrialEpistemicRevisionUpdated, EX.new_assessment))
    data += migrate_vocabulary_removal_graph(legacy)
    data.add((EX.guardian_revision, E.guardianRevisionEarlier, EX.prior_disposition))
    data.add((EX.guardian_revision, E.guardianRevisionLater, EX.later_disposition))
    data.add((EX.guardian_revision, E.revisionNewEvidence, EX.reappraised_evidence))
    DeductiveClosure(RDFS_Semantics).expand(data)

    assert (EX.revision, RDF.type, E.EpistemicRevisionRecord) in data
    assert (EX.guardian_revision, RDF.type, E.EpistemicRevisionRecord) in data
    assert (EX.revision, E.revisionEarlierAssessment, EX.old_assessment) in data
    assert (EX.revision, E.revisionLaterAssessment, EX.new_assessment) in data
    assert (EX.new_assessment, RDF.type, E.IndustrialHypothesisAssessment) in data
    assert (EX.later_disposition, RDF.type, E.GuardianEpistemicDisposition) in data
    assert (EX.later_disposition, RDF.type, E.EvidenceAssessment) not in data
    assert (EX.reappraised_evidence, RDF.type, E.EvidenceItem) in data


def test_shapes_when_pyshacl_available():
    pyshacl = pytest.importorskip('pyshacl')
    s = graph('constraints/extensions/epistemology/epistemic-evaluation.ttl')
    for fixture, expected in [('positive.ttl', True), ('negative.ttl', False)]:
        data = graph('tests/fixtures/epistemology/' + fixture)
        conforms, _, _ = pyshacl.validate(data_graph=data, shacl_graph=s, inference='none')
        assert conforms is expected
