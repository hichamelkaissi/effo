from pathlib import Path
import pytest
from rdflib import Graph, RDF, Literal
from pyshacl import validate
from test_epistemic_extensions_contracts import E,F,Q,C,R,M,V,S,add_review

ROOT=Path(__file__).resolve().parents[1]

@pytest.mark.parametrize('verdict,mode,expected',[(F.faithful,None,True),(F.unfaithful,F.distortion,True),(F.unfaithful,None,False),(F.faithful,F.omission,False)])
def test_faithfulness_shapes(verdict,mode,expected):
    g=Graph(); add_review(g,R,verdict,mode)
    shapes=Graph().parse(ROOT/'constraints/epistemology/faithfulness.ttl')
    assert validate(g,shacl_graph=shapes)[0] == expected

@pytest.mark.parametrize('missing',[None,E.questionText,E.assessmentMethod,E.hasEvidence,E.epistemicContext])
def test_question_shapes(missing):
    g=Graph()
    for n,t in [(Q,E.QuestionRecord),(C,E.EpistemicEvaluationContext),(R,E.QuestionAssessment),(M,E.AssessmentMethod),(V,E.EvidenceItem)]: g.add((n,RDF.type,t))
    for triple in [(Q,E.questionText,Literal('Does leverage affect risk?')),(R,E.assessmentTarget,Q),(R,E.epistemicContext,C),(R,E.assessmentMethod,M),(R,E.hasEvidence,V)]: g.add(triple)
    if missing: g.remove((None,missing,None))
    shapes=Graph().parse(ROOT/'constraints/epistemology/question-xray.ttl')
    assert validate(g,shacl_graph=shapes)[0] == (missing is None)


# Combined validation uses the ontology hierarchy, not isolated shape files.
def combined_shapes():
    shapes = Graph()
    for name in ('provenance.ttl', 'epistemology/faithfulness.ttl',
                 'epistemology/question-xray.ttl'):
        shapes.parse(ROOT / 'constraints' / name)
    return shapes


def complete_assessment(g, conclusion):
    from rdflib import URIRef
    g.add((R, E.assessor, URIRef('urn:reviewer')))
    g.add((R, E.assessmentKind, E.EpistemicEvaluation))
    g.add((R, E.assessmentConclusion, conclusion))
    g.add((M, RDF.type, E.AssessmentMethod))
    g.add((V, RDF.type, E.EvidenceItem))


def combined_validate(g):
    schema = Graph().parse(ROOT / 'effo-complete.ttl')
    return validate(g, shacl_graph=combined_shapes(),
                    ont_graph=schema, inference='rdfs')[0]


@pytest.mark.parametrize('verdict,mode,expected', [
    (F.faithful, None, True),
    (F.unfaithful, F.distortion, True),
    (F.unresolved, None, True),
    (F.unfaithful, None, False),
    (F.faithful, F.omission, False),
    (E.Supports, None, False),
])
def test_combined_faithfulness(verdict, mode, expected):
    g = Graph()
    add_review(g, R, verdict, mode)
    complete_assessment(g, verdict)
    assert combined_validate(g) == expected


@pytest.mark.parametrize('conclusion,missing,expected', [
    (E.Supports, None, True),
    (E.Inconclusive, None, True),
    (F.faithful, None, False),
    (E.Supports, E.assessor, False),
    (E.Supports, E.assessmentKind, False),
    (E.Supports, E.assessmentConclusion, False),
])
def test_combined_question(conclusion, missing, expected):
    g = Graph()
    for n, t in [(Q,E.QuestionRecord),(C,E.EpistemicEvaluationContext),
                 (R,E.QuestionAssessment)]:
        g.add((n,RDF.type,t))
    for triple in [(Q,E.questionText,Literal('Does leverage affect risk?')),
                   (R,E.assessmentTarget,Q),(R,E.epistemicContext,C),
                   (R,E.assessmentMethod,M),(R,E.hasEvidence,V)]:
        g.add(triple)
    complete_assessment(g, conclusion)
    if missing:
        g.remove((R, missing, None))
    assert combined_validate(g) == expected
