"""Phase 3.8d: source-grounded epistemic and mathematical refinement checks."""
from pathlib import Path
from rdflib import Graph, RDF, Namespace, Literal, XSD, OWL, RDFS
from rdflib.namespace import SH
from scripts.check_equilibrium_refinements_profile import check
import pytest, importlib.util
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('https://w3id.org/effo/fixture/domains/equilibrium-refinements/')
G=Namespace('https://w3id.org/effo/fixture/domains/game-theory/')
HAS_PYSHACL=importlib.util.find_spec('pyshacl') is not None

def fixture():
 g=Graph()
 for p in ('game_theory_positive.ttl','epistemic_game_information_positive.ttl','signalling_screening_positive.ttl','equilibrium_refinements_positive.ttl'):
  g.parse(ROOT/'tests/fixtures/domains'/p,format='turtle')
 return g

def conforms(g):
 shapes=Graph().parse(ROOT/'constraints/domains/game-theory/equilibrium-refinements.ttl',format='turtle')
 if HAS_PYSHACL:
  from pyshacl import validate
  return bool(validate(data_graph=g,shacl_graph=shapes,inference='none',advanced=True)[0])
 from rdflib.term import Variable
 for shape in shapes.subjects(RDF.type,SH.NodeShape):
  cl=shapes.value(shape,SH.targetClass)
  if cl is None:continue
  for node in g.subjects(RDF.type,cl):
   for prop in shapes.objects(shape,SH.property):
    pred=shapes.value(prop,SH.path);vals=set(g.objects(node,pred))
    mn=int(shapes.value(prop,SH.minCount,default=Literal(0)))
    mx=shapes.value(prop,SH.maxCount)
    if len(vals)<mn or mx is not None and len(vals)>int(mx):return False
    for val in vals:
     klass=shapes.value(prop,SH['class']);dt=shapes.value(prop,SH.datatype)
     if klass is not None and (val,RDF.type,klass) not in g:return False
     if dt is not None and getattr(val,'datatype',None)!=dt:return False
     allowed=shapes.value(prop,SH['in'])
     if allowed is not None:
      permitted=set()
      while allowed!=RDF.nil:
       permitted.add(shapes.value(allowed,RDF.first));allowed=shapes.value(allowed,RDF.rest)
      if val not in permitted:return False
   for s in shapes.objects(shape,SH.sparql):
    query=str(shapes.value(s,SH.select))
    if list(g.query('PREFIX e: <https://w3id.org/effo/>\nPREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n'+query,initBindings={Variable('this'):node})):return False
 return True

def test_profile():assert check()[0]==28

def test_positive():assert conforms(fixture())

def test_labels():
 g=Graph().parse(ROOT/'ontology/domains/game-theory/equilibrium-refinements.ttl',format='turtle')
 for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
  for t in g.subjects(RDF.type,typ):assert g.value(t,RDFS.label) and g.value(t,RDFS.comment)

def test_no_unjustified_universal_subclass():
 g=Graph().parse(ROOT/'ontology/domains/game-theory/equilibrium-refinements.ttl',format='turtle')
 assert (E.RefinementCandidate,RDFS.subClassOf,E.GameEquilibrium) not in g
 assert (E.SequentialEquilibriumAssessment,RDFS.subClassOf,E.GameEquilibrium) not in g

@pytest.mark.parametrize('node,predicate',[
 (F.candidate,E.refinementCandidateGame),(F.infoOn,E.informationSetAssessmentParticipant),(F.sequentialOn,E.sequentialRationalityAssessmentInformation),
 (F.consistency,E.beliefConsistencyAssessmentClaim),(F.perturb,E.completelyMixedPerturbationClaim),(F.onPath,E.bayesianOnPathAssessmentInformation),
 (F.subgame,E.subgamePerfectionAssessmentClaim),(F.pbe,E.perfectBayesianAssessmentPBEDefinition),(F.seqEq,E.sequentialEquilibriumAssessmentSEConsistency),
 (F.tremble,E.tremblingHandPerfectionAssessmentTHPerturbation),(F.proper,E.properEquilibriumAssessmentClaim),(F.offPath,E.offPathInformationAssessmentBelief),
 (F.rule,E.refinementConditionalRuleSource),(F.application,E.refinementConditionalApplicationAssessment)])
def test_required(node,predicate):
 g=fixture();g.remove((node,predicate,None));assert not conforms(g)

@pytest.mark.parametrize('node,predicate',[
 (F.infoOn,E.informationSetAssessmentParticipant),(F.sequentialOn,E.sequentialRationalityAssessmentCandidate),
 (F.sequentialOn,E.sequentialRationalityAssessmentInformation),(F.consistency,E.beliefConsistencyAssessmentCandidate),
 (F.onPath,E.bayesianOnPathAssessmentInformation),(F.pbe,E.perfectBayesianAssessmentPBESequential),(F.seqEq,E.sequentialEquilibriumAssessmentSEConsistency),
 (F.tremble,E.tremblingHandPerfectionAssessmentTHPerturbation),(F.offPath,E.offPathInformationAssessmentRationality)])
def test_wrong_model_or_identity(node,predicate):
 g=fixture();target=next(g.objects(node,predicate));g.remove((target,None,None));assert not conforms(g)

def test_offpath_not_onpath():
 g=fixture();g.set((F.infoOff,E.informationSetAssessmentReachability,Literal('on-path',datatype=XSD.string)));assert not conforms(g)

def test_bayes_requires_reached_information():
 g=fixture();g.set((F.infoOn,E.informationSetAssessmentReachability,Literal('off-path',datatype=XSD.string)));assert not conforms(g)

def test_consistency_not_checked():
 g=fixture();g.set((F.consistency,E.beliefConsistencyAssessmentStatus,Literal('unresolved',datatype=XSD.string)));assert not conforms(g)

def test_sequential_rationality_not_checked():
 g=fixture();g.set((F.sequentialOff,E.sequentialRationalityAssessmentStatus,Literal('rejected',datatype=XSD.string)));assert not conforms(g)

def test_cross_candidate():
 g=fixture();g.set((F.consistency,E.beliefConsistencyAssessmentCandidate,F.anotherCandidate));assert not conforms(g)

def test_unadopted_premise():
 g=fixture();g.set((F.assessment,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)));assert not conforms(g)

def test_extra_unassessed_premise():
 g=fixture();g.add((F.rule,E.refinementConditionalRulePremise,F.otherPremise));assert not conforms(g)

@pytest.mark.skipif(not HAS_PYSHACL,reason='Full pySHACL unavailable locally')
def test_pyshacl():assert conforms(fixture())
