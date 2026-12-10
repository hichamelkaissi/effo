"""Phase 4.2 model-indexed claims, evidence guardrails and version-locked profile."""
from pathlib import Path
import pytest
from rdflib import Graph,RDF,RDFS,OWL,SH,XSD,Literal,Namespace
from rdflib.collection import Collection
from scripts.check_macroeconomic_models_profile import check
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
T=Namespace('https://w3id.org/effo/fixture/macroeconomic-models/')
ONTO=ROOT/'ontology/domains/macroeconomics/macroeconomic-models.ttl'
SHAPES=ROOT/'constraints/domains/macroeconomics/macroeconomic-models.ttl'
FIXTURE=ROOT/'tests/fixtures/domains/macroeconomic_models_positive.ttl'
def fixture():return Graph().parse(FIXTURE,format='turtle')
def macro_ontology():
    ontology=Graph().parse(ONTO,format='turtle')
    ontology.parse(ROOT/'ontology/domains/macroeconomics/national-accounts-foundations.ttl',format='turtle')
    return ontology
def local_validate(g):
    """Conservative fallback for authored SHACL checks; not a pySHACL substitute."""
    ontology=Graph().parse(ONTO,format='turtle');ontology.parse(ROOT/'ontology/domains/macroeconomics/national-accounts-foundations.ttl',format='turtle');s=Graph().parse(SHAPES,format='turtle')
    def is_a(n,c):
        todo=list(g.objects(n,RDF.type));seen=set()
        while todo:
            cls=todo.pop()
            if cls==c:return True
            if cls in seen:continue
            seen.add(cls);todo.extend(ontology.objects(cls,RDFS.subClassOf))
        return False
    for shape in s.subjects(RDF.type,SH.NodeShape):
        target=s.value(shape,SH.targetClass)
        for node in set(g.subjects(RDF.type,None)):
            if not is_a(node,target):continue
            for prop_shape in s.objects(shape,SH.property):
                p=s.value(prop_shape,SH.path);vals=list(g.objects(node,p))
                mn=s.value(prop_shape,SH.minCount);mx=s.value(prop_shape,SH.maxCount)
                if mn is not None and len(vals)<int(mn):return False
                if mx is not None and len(vals)>int(mx):return False
                dt=s.value(prop_shape,SH.datatype)
                if dt is not None and any(v.datatype!=dt for v in vals):return False
                cl=s.value(prop_shape,SH['class'])
                if cl is not None and any(not is_a(v,cl) for v in vals):return False
                allowed=s.value(prop_shape,SH['in'])
                if allowed is not None and any(v not in Collection(s,allowed) for v in vals):return False
    for c in g.subjects(RDF.type,E.MacroTheoreticalClaim):
        if any(str(v).lower()=="universally-true" for v in g.objects(c,E.mmClaimKind)):return False
        m=g.value(c,E.mmClaimModel)
        for a in g.objects(c,E.mmClaimPremise):
            if (a,E.mmAssumptionModel,m) not in g:return False
    for m in g.subjects(RDF.type,E.MacroeconomicModelCase):
        for p,back in [(E.mmAssumption,E.mmAssumptionModel),(E.mmAgent,E.mmModelForParticipant),(E.mmExpectations,E.mmExpectationModel)]:
            for x in g.objects(m,p):
                if (x,back,m) not in g:return False
    for x in g.subjects(RDF.type,E.MacroEvidenceChallenge):
        model=g.value(g.value(x,E.mmChallengeClaim),E.mmClaimModel)
        ctx=g.value(x,E.mmChallengeContext)
        for m in g.objects(ctx,E.evaluationModel):
            if m!=model:return False
    for x in g.subjects(RDF.type,E.MacroClaimSynthesis):
        ctx=g.value(x,E.mmSynthesisContext)
        for item in g.objects(x,E.mmSynthesisEvidence):
            if g.value(item,E.mmChallengeContext)!=ctx or g.value(item,E.mmChallengeClaim) not in list(g.objects(x,E.mmSynthesisClaim)):return False
    for x in g.subjects(RDF.type,E.MacroEpistemicDecision):
        s=g.value(x,E.mmDecisionSynthesis)
        if g.value(x,E.mmDecisionClaim) not in list(g.objects(s,E.mmSynthesisClaim)):return False
        if g.value(x,E.mmDecisionContext)!=g.value(s,E.mmSynthesisContext):return False
    for x in g.subjects(RDF.type,E.MacroAccountingBridge):
        if (g.value(x,E.mmBridgeAggregate),E.naAggregateFramework,g.value(x,E.mmBridgeFramework)) not in g:return False
    return True
def conforms(g):
    try:from pyshacl import validate
    except ImportError:return local_validate(g)
    ok,_,report=validate(g,shacl_graph=Graph().parse(SHAPES,format='turtle'),ont_graph=macro_ontology(),advanced=True,inference='rdfs')
    return bool(ok)
def test_lock():assert check()[0]==32
def test_positive():assert conforms(fixture())
def test_classes_separate():
    o=Graph().parse(ONTO,format='turtle')
    assert (E.MacroModelledParticipant,RDFS.subClassOf,E.ModelAgentRepresentation) in o
    assert (E.MacroTheoreticalClaim,RDFS.subClassOf,E.Proposition) in o
    assert (E.MacroeconomicModelCase,RDFS.subClassOf,E.ModelSpecification) in o
@pytest.mark.parametrize('node,prop',[('nk','mmSource'),('claimNK','mmClaimSource'),('claimNK','mmClaimPremise'),('synthesis','mmSynthesisLimitations'),('decision','mmDecisionRationale'),('appraisal','mmAppraisalNotes'),('bridge','mmBridgeQualification'),('evidence','mmChallengeEvidence')])
def test_mandatory_provenance(node,prop):
    g=fixture();g.remove((T[node],E[prop],None));assert not conforms(g)
def test_wrong_claim_model():
    g=fixture();g.set((T.claimNK,E.mmClaimModel,T.rbcCase));assert not conforms(g)
def test_wrong_assumption_model():
    g=fixture();g.set((T.sticky,E.mmAssumptionModel,T.rbcCase));assert not conforms(g)
def test_wrong_participant_model():
    g=fixture();g.set((T.household,E.mmModelForParticipant,T.rbcCase));assert not conforms(g)
def test_wrong_expectation_model():
    g=fixture();g.set((T.rational,E.mmExpectationModel,T.rbcCase));assert not conforms(g)
def test_wrong_evidence_context():
    g=fixture();g.set((T.evidence,E.mmChallengeContext,T.contextRBC));assert not conforms(g)
def test_wrong_synthesis_claim():
    g=fixture();g.set((T.synthesis,E.mmSynthesisClaim,T.claimRBC));assert not conforms(g)
def test_wrong_decision_claim():
    g=fixture();g.set((T.decision,E.mmDecisionClaim,T.claimRBC));assert not conforms(g)
def test_wrong_decision_context():
    g=fixture();g.set((T.decision,E.mmDecisionContext,T.contextRBC));assert not conforms(g)
def test_wrong_accounting_framework():
    g=fixture();g.set((T.bridge,E.mmBridgeFramework,T.gali));assert not conforms(g)
@pytest.mark.parametrize('node,p,bad',[('claimNK','mmClaimKind','universally-true'),('decision','mmDecisionStatus','certain-truth'),('synthesis','mmSynthesisStatus','proven'),('evidence','mmEvidenceStance','true'),('derivation','mmDerivationStatus','automatically-proven')])
def test_reject_truth_claims(node,p,bad):
    g=fixture();g.set((T[node],E[p],Literal(bad,datatype=XSD.string)));assert not conforms(g)
def test_independent_sources_are_not_truth():
    o=Graph().parse(ONTO,format='turtle')
    for term in ('mmCitationTruthScore','mmPublishedIsTrue','mmCitationCountAsTruth'):
        assert (E[term],RDF.type,None) not in o
    assert (E.mmAppraisalDependence,RDF.type,OWL.ObjectProperty) in o
@pytest.mark.skipif(__import__('importlib').util.find_spec('pyshacl') is None,reason='pySHACL not installed locally')
def test_pyshacl_sparql_constraints():
    from pyshacl import validate
    bad=fixture();bad.set((T.decision,E.mmDecisionClaim,T.claimRBC))
    ok,_,_=validate(bad,shacl_graph=Graph().parse(SHAPES,format='turtle'),ont_graph=macro_ontology(),advanced=True,inference='rdfs')
    assert not ok
