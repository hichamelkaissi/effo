from rdflib import Graph, URIRef, RDF, Literal
from scripts.question_xray import E, audit

Q,C,R,M,V,P=map(URIRef,['urn:q','urn:c','urn:r','urn:m','urn:v','urn:p'])
TEXT='What accounts for the inflationary effect of monetary expansion?'

def fixture():
    g=Graph()
    for n,t in [(Q,E.QuestionRecord),(C,E.EpistemicEvaluationContext),(R,E.QuestionAssessment),(M,E.AssessmentMethod),(V,E.EvidenceItem),(P,E.Proposition)]:g.add((n,RDF.type,t))
    for triple in [(Q,E.questionText,Literal(TEXT)),(Q,E.representationProposition,P),(R,E.assessmentTarget,Q),(R,E.epistemicContext,C),(R,E.assessmentMethod,M),(R,E.hasEvidence,V)]:g.add(triple)
    for predicate, value in [(E.assessor, M), (E.assessmentKind, E.EpistemicEvaluation),
                             (E.assessmentConclusion, E.Supports)]:
        g.add((R, predicate, value))
    return g,dict(record=str(R),original=TEXT,coverage='reviewed')

def test_unreviewed():
    g,r=fixture(); assert audit(g,Q,C,TEXT)['disposition']=='unassessed'

def test_neutral_and_unanswerable():
    g,r=fixture(); r['answerability']='unresolved'; a=audit(g,Q,C,TEXT,r); assert a['disposition']=='well-posed' and a['answerability']=='unresolved'

def test_presupposition_vs_hypothesis():
    g,r=fixture(); r['commitments']=[dict(role='presupposition',origin='inferred',proposition=str(P))]; assert audit(g,Q,C,TEXT,r)['disposition']=='hold'
    r['commitments'][0]['role']='hypothetical'; assert audit(g,Q,C,TEXT,r)['disposition']=='conditional'

def test_supported_presupposition():
    g,r=fixture(); r['commitments']=[dict(role='presupposition',origin='inferred',proposition=str(P),gate=dict(use='empirical-cause',scope=str(C),record=str(R)))]; assert audit(g,Q,C,TEXT,r,lambda *a,**k:dict(decision='allow-as-reviewed'))['disposition']=='well-posed'

def test_multiple_findings_and_original():
    g,r=fixture(); r['findings']=[dict(kind=k,reason='reviewed reason',grounds=[str(V)]) for k in ('ambiguity','normative-framing')]; r['reformulation']=dict(text='Does monetary expansion affect inflation?',reason='Separate existence from explanation',intent='Study inflation'); a=audit(g,Q,C,TEXT,r); assert a['disposition']=='hold' and len(a['findings'])==2 and a['original']==TEXT and a['reformulation']['status']=='proposed'
