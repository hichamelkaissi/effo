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
    assert validate(g,shacl_graph=shapes, advanced=True)[0] == expected

@pytest.mark.parametrize('missing',[None,E.questionText,E.assessmentMethod,E.hasEvidence,E.epistemicContext])
def test_question_shapes(missing):
    g=Graph()
    for n,t in [(Q,E.QuestionRecord),(C,E.EpistemicEvaluationContext),(R,E.QuestionAssessment),(M,E.AssessmentMethod),(V,E.EvidenceItem)]: g.add((n,RDF.type,t))
    for triple in [(Q,E.questionText,Literal('Does leverage affect risk?')),(R,E.assessmentTarget,Q),(R,E.epistemicContext,C),(R,E.assessmentMethod,M),(R,E.hasEvidence,V)]: g.add(triple)
    if missing: g.remove((None,missing,None))
    shapes=Graph().parse(ROOT/'constraints/epistemology/question-xray.ttl')
    assert validate(g,shacl_graph=shapes, advanced=True)[0] == (missing is None)
