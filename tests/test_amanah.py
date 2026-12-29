from rdflib import Graph, RDF, URIRef
from scripts.faithfulness import E,F,assess,review_gate,reporting

def test_review():
    g=Graph(); t,r,c,m,v=[URIRef('urn:test:'+x) for x in 'trcmv']; a=URIRef('urn:test:a')
    assert assess(g,t,r,c)['status']=='unassessed'
    for p,o in [(RDF.type,E.FaithfulnessAssessment),(E.assessmentTarget,t),(E.assessmentReference,r),(E.epistemicContext,c),(E.assessmentMethod,m),(E.hasEvidence,v),(E.assessmentConclusion,F.unfaithful),(E.assessmentFailureMode,F.distortion)]: g.add((a,p,o))
    for triple in [(m, RDF.type, E.AssessmentMethod), (v, RDF.type, E.EvidenceItem),
                   (a, E.assessor, m), (a, E.assessmentKind, E.EpistemicEvaluation)]:
        g.add(triple)
    assert assess(g,t,r,c)['status']=='unfaithful'
    assert assess(g,t,r,r)['status']=='unassessed'
    g.remove((a,E.assessmentFailureMode,F.distortion)); assert assess(g,t,r,c)['status']=='unresolved'

def test_reporting():
    assert reporting(['scope'],[])['status']=='unfaithful'
    assert reporting([],[])['status']=='faithful'
    assert reporting([],['scope'])['status']=='unassessed'
