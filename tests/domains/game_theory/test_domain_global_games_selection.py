"""Phase 3.8e: source-grounded conditional global games and information selection."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph,RDF,RDFS,OWL,URIRef,Namespace,Literal,XSD
from scripts.check_global_games_selection_profile import check
from tests.domains.game_theory.test_domain_equilibrium_refinements import conforms as previous_conforms
from rdflib.namespace import SH
from rdflib.term import Variable
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('https://w3id.org/effo/fixture/domains/global-games/')
G=Namespace('https://w3id.org/effo/fixture/domains/game-theory/')
HAS_PYSHACL=importlib.util.find_spec('pyshacl') is not None

def fixture():
 g=Graph()
 for name in ('game_theory_positive.ttl','global_games_selection_positive.ttl'):
  g.parse(ROOT/'tests/fixtures/domains'/name,format='turtle')
 return g

def conforms(g):
 shapes=Graph().parse(ROOT/'constraints/domains/game-theory/global-games-selection.ttl',format='turtle')
 if HAS_PYSHACL:
  from pyshacl import validate
  result,report,_=validate(g,shacl_graph=shapes,inference='none',advanced=True)
  return bool(result)
 for shape in shapes.subjects(RDF.type,SH.NodeShape):
  cls=shapes.value(shape,SH.targetClass)
  if cls is None: continue
  for node in g.subjects(RDF.type,cls):
   for prop in shapes.objects(shape,SH.property):
    pred=shapes.value(prop,SH.path); vals=set(g.objects(node,pred))
    mn=int(shapes.value(prop,SH.minCount,default=Literal(0)))
    mx=shapes.value(prop,SH.maxCount)
    if len(vals)<mn or mx is not None and len(vals)>int(mx):return False
    for v in vals:
     klass=shapes.value(prop,SH['class']);dt=shapes.value(prop,SH.datatype)
     if klass is not None and (v,RDF.type,klass) not in g:return False
     if dt is not None and getattr(v,'datatype',None)!=dt:return False
     al=shapes.value(prop,SH['in'])
     if al is not None:
      permitted=set()
      while al!=RDF.nil:
       permitted.add(shapes.value(al,RDF.first));al=shapes.value(al,RDF.rest)
      if v not in permitted:return False
   for spar in shapes.objects(shape,SH.sparql):
    query=str(shapes.value(spar,SH.select))
    if list(g.query('PREFIX e: <https://w3id.org/effo/>\nPREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n'+query,initBindings={Variable('this'):node})):return False
 return True

def test_profile():assert check()[0]==29

def test_positive():assert conforms(fixture())

def test_term_annotations():
 g=Graph().parse(ROOT/'ontology/domains/game-theory/global-games-selection.ttl',format='turtle')
 for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
  for t in g.subjects(RDF.type,typ):assert g.value(t,RDFS.label) and g.value(t,RDFS.comment)

def test_no_universal_uniqueness():
 g=Graph().parse(ROOT/'ontology/domains/game-theory/global-games-selection.ttl',format='turtle')
 assert (E.GlobalGameSpecification,RDFS.subClassOf,E.UniqueEquilibrium) not in g
 assert (E.GlobalGameEquilibriumCandidate,RDFS.subClassOf,E.GameEquilibrium) not in g

@pytest.mark.parametrize('node,pred',[
 (F.game,E.globalGameSpecificationModel),(F.state,E.fundamentalStateSpecificationClaim),(F.noise,E.signalNoiseSpecificationClaim),
 (F.private,E.privateSignalProcessParticipant),(F.private,E.privateSignalProcessFundamental),(F.private,E.privateSignalProcessNoise),
 (F.public,E.publicSignalProcessFundamental),(F.complementarity,E.strategicComplementarityAssessmentGame),
 (F.threshold,E.thresholdStrategyCandidateSignal),(F.payoff,E.payoffDifferenceSpecificationClaim),
 (F.belief,E.higherOrderBeliefMechanismHolder),(F.heuristic,E.laplacianBeliefHeuristicClaim),
 (F.candidate,E.globalGameEquilibriumCandidateStrategy),(F.selection,E.globalGameSelectionAssessmentCriterion),
 (F.rule,E.globalGameConditionalRuleSource),(F.application,E.globalGameConditionalApplicationAssessment),(F.selection,E.globalGameSelectionAssessmentApplication)])
def test_missing_required(node,pred):
 g=fixture();g.remove((node,pred,None));assert not conforms(g)

@pytest.mark.parametrize('node,pred',[
 (F.game,E.globalGameSpecificationParticipant),(F.private,E.privateSignalProcessParticipant),
 (F.private,E.privateSignalProcessFundamental),(F.private,E.privateSignalProcessNoise),
 (F.threshold,E.thresholdStrategyCandidateParticipant),(F.threshold,E.thresholdStrategyCandidateSignal),
 (F.payoff,E.payoffDifferenceSpecificationGame),(F.belief,E.higherOrderBeliefMechanismSignal),
 (F.candidate,E.globalGameEquilibriumCandidateGame),(F.selection,E.globalGameSelectionAssessmentCandidate),
 (F.application,E.globalGameConditionalApplicationContext)])
def test_mismatched_model(node,pred):
 g=fixture();v=next(g.objects(node,pred));g.remove((node,pred,v));g.add((node,pred,F.unknown));assert not conforms(g)

def test_threshold_wrong_recipient():
 g=fixture();g.set((F.threshold,E.thresholdStrategyCandidateParticipant,G.actualParticipant));assert not conforms(g)

def test_unadopted_premise():
 g=fixture();g.set((F.assessDominance,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)));assert not conforms(g)

def test_missing_premise_assessment():
 g=fixture();g.remove((F.application,E.globalGameConditionalApplicationAssessment,F.assessNoise));assert not conforms(g)

def test_extra_premise_not_assessed():
 g=fixture();g.add((F.rule,E.globalGameConditionalRulePremise,F.otherPremise));assert not conforms(g)

def test_cross_model_assessment():
 g=fixture();g.set((F.assessNoise,E.modelAssumptionAssessment,G.alternativeModel));assert not conforms(g)

def test_selection_not_checked_when_unresolved():
 g=fixture();g.set((F.application,E.globalGameConditionalApplicationStatus,Literal('unresolved',datatype=XSD.string)));assert not conforms(g)

def test_wrong_rule_cannot_justify_selection():
 g=fixture();g.set((F.selection,E.globalGameSelectionAssessmentClaim,F.otherConclusion));assert not conforms(g)

def test_unrelated_application_does_not_justify_selection():
 g=fixture();g.set((F.selection,E.globalGameSelectionAssessmentApplication,F.unknown));assert not conforms(g)

def test_status_typing():
 g=fixture();g.set((F.selection,E.globalGameSelectionAssessmentStatus,Literal('certain')));assert not conforms(g)

@pytest.mark.skipif(not HAS_PYSHACL,reason='pySHACL not installed')
def test_pyshacl():assert conforms(fixture())
