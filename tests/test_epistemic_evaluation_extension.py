from pathlib import Path
import pytest
from rdflib import Graph, Namespace
from rdflib.namespace import OWL, RDF, RDFS, SH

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


def test_shapes_when_pyshacl_available():
    pyshacl = pytest.importorskip('pyshacl')
    s = graph('constraints/extensions/epistemology/epistemic-evaluation.ttl')
    for fixture, expected in [('positive.ttl', True), ('negative.ttl', False)]:
        data = graph('tests/fixtures/epistemology/' + fixture)
        conforms, _, _ = pyshacl.validate(data_graph=data, shacl_graph=s, inference='none')
        assert conforms is expected
