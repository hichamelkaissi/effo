"""Mandatory matched controls for the reviewed-input epistemic extensions."""
import pytest
from rdflib import Graph, Literal, RDF, URIRef
from scripts.faithfulness import E, F, assess, reporting, review_gate
from scripts.question_xray import audit

Q,C,R,M,V,P,S = map(URIRef, ['urn:q','urn:c','urn:r','urn:m','urn:v','urn:p','urn:s'])
TEXT = 'What accounts for the inflationary effect of monetary expansion?'

@pytest.fixture
def question():
    g = Graph()
    for n,t in [(Q,E.QuestionRecord),(C,E.EpistemicEvaluationContext),(R,E.QuestionAssessment),(M,E.AssessmentMethod),(V,E.EvidenceItem),(P,E.Proposition)]:
        g.add((n,RDF.type,t))
    for triple in [(Q,E.questionText,Literal(TEXT)),(Q,E.representationProposition,P),(R,E.assessmentTarget,Q),(R,E.epistemicContext,C),(R,E.assessmentMethod,M),(R,E.hasEvidence,V)]:
        g.add(triple)
    for predicate, value in [(E.assessor, M), (E.assessmentKind, E.EpistemicEvaluation),
                             (E.assessmentConclusion, E.Supports)]:
        g.add((R, predicate, value))
    return g, dict(record=str(R),original=TEXT,coverage='reviewed')

def commitment(role, use='empirical-cause'):
    return dict(role=role,origin='inferred',proposition=str(P),gate=dict(use=use,scope=str(C),record=str(R)))

@pytest.mark.parametrize('role,decision,use,expected', [
    ('presupposition','allow-as-reviewed','empirical-cause','well-posed'),
    ('presupposition','unresolved','empirical-cause','hold'),
    ('presupposition','blocked-for-application','model','hold'),
    ('presupposition','allow-as-attributed','attribution','hold'),
    ('presupposition','allow-as-hypothesis','hypothesis','hold'),
    ('presupposition','allow-as-prediction','prediction','hold'),
    ('hypothetical','unresolved','empirical-cause','conditional'),
    ('assumption','unresolved','empirical-cause','conditional'),
])
def test_question_commitment_policy(question,role,decision,use,expected):
    g,r=question; r['commitments']=[commitment(role,use)]
    def gate(*args,**kwargs):
        assert role=='presupposition'
        assert args[1:]==(use,P,C,R)
        return {'decision':decision}
    assert audit(g,Q,C,TEXT,r,gate)['disposition']==expected

@pytest.mark.parametrize('predicate',[E.assessmentMethod,E.hasEvidence,E.epistemicContext,E.assessmentTarget])
def test_missing_review_metadata(question,predicate):
    g,r=question; g.remove((R,predicate,None))
    assert audit(g,Q,C,TEXT,r)['disposition']=='unassessed'

def test_changed_original(question):
    g,r=question
    assert audit(g,Q,C,TEXT+' ',r)['disposition']=='unassessed'

def test_underidentification_requires_grounds(question):
    g,r=question; r['answerability']='underidentified'
    with pytest.raises(ValueError): audit(g,Q,C,TEXT,r)

def test_underidentified_question_can_be_well_posed(question):
    g,r=question; r['answerability']='underidentified'; r['findings']=[dict(kind='underidentified',reason='Two reviewed models fit the observations.',grounds=[str(V)])]
    a=audit(g,Q,C,TEXT,r)
    assert (a['disposition'],a['answerability'])==('well-posed','underidentified')

def test_advisory_does_not_block(question):
    g,r=question; r['findings']=[dict(kind='normative-framing',reason='Review objective.',grounds=[str(V)])]
    a=audit(g,Q,C,TEXT,r); assert a['disposition']=='well-posed' and a['findings'][0]['advisory']

def test_unreviewed_finding_rejected(question):
    g,r=question; r['findings']=[dict(kind='ambiguity',reason='Proposed',grounds=['urn:unknown'])]
    with pytest.raises(ValueError): audit(g,Q,C,TEXT,r)

def add_review(g,node,verdict,mode=None,reference=S,context=C):
    for p,o in [(RDF.type,E.FaithfulnessAssessment),(E.assessmentTarget,Q),(E.assessmentReference,reference),(E.epistemicContext,context),(E.assessmentMethod,M),(E.hasEvidence,V),(E.assessmentConclusion,verdict)]: g.add((node,p,o))
    g.add((M, RDF.type, E.AssessmentMethod))
    g.add((V, RDF.type, E.EvidenceItem))
    g.add((node, E.assessor, M))
    g.add((node, E.assessmentKind, E.EpistemicEvaluation))
    if mode: g.add((node,E.assessmentFailureMode,mode))

@pytest.mark.parametrize('verdict,mode,expected',[(F.faithful,None,'faithful'),(F.unfaithful,F.addition,'unfaithful'),(F.unfaithful,F.omission,'unfaithful'),(F.unfaithful,F.distortion,'unfaithful'),(F.unfaithful,None,'unresolved'),(F.faithful,F.omission,'unresolved'),(F.unresolved,None,'unresolved')])
def test_faithfulness_review_contract(verdict,mode,expected):
    g=Graph(); add_review(g,R,verdict,mode)
    assert assess(g,Q,S,C)['status']==expected
    assert assess(g,Q,S,S)['status']=='unassessed'

def test_conflicting_reviews():
    g=Graph(); add_review(g,R,F.faithful); add_review(g,URIRef('urn:second'),F.unfaithful,F.distortion)
    assert assess(g,Q,S,C)['status']=='conflicting'

@pytest.mark.parametrize('verdict,mode,decision,expected',[(F.faithful,None,'unresolved','unresolved'),(F.faithful,None,'allow-as-attributed','allow-as-attributed'),(F.unfaithful,F.distortion,'allow-as-attributed','unresolved')])
def test_gate_wrapper_keeps_warrant_and_fidelity_distinct(verdict,mode,decision,expected):
    g=Graph(); add_review(g,R,verdict,mode,reference=S,context=S)
    a=review_gate(g,{'decision':decision,'grounds':[]},Q,S)
    assert a['decision']==expected
    assert a['encoding_faithfulness']['status']==str(verdict).split(':')[-1]

@pytest.mark.parametrize('omitted,absent,matched,expected',[(['scope'],[],True,'unfaithful'),([],[],True,'faithful'),([],['scope'],True,'unassessed'),([],[],False,'unassessed')])
def test_reporting_contract(omitted,absent,matched,expected):
    assert reporting(omitted,absent,matched)['status']==expected
