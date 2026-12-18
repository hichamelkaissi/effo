"""Phase 3.7 model-dependent game theory integrity and adversarial fixtures."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph,Namespace,RDF,OWL,RDFS,Literal,XSD
from rdflib.namespace import SH
from rdflib.term import Variable
from scripts.check_game_theory_profile import check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/');F=Namespace('https://w3id.org/effo/fixture/domains/game-theory/')
ONT=ROOT/'ontology/domains/game-theory/game-theory.ttl'
SHAPES=ROOT/'constraints/domains/game-theory/game-theory.ttl'
FIXTURE=ROOT/'tests/fixtures/domains/game_theory_positive.ttl'
HAS_PYSHACL=importlib.util.find_spec('pyshacl') is not None

def graph(path):return Graph().parse(path,format='turtle')
def conforms(data):
 shapes=graph(SHAPES)
 if HAS_PYSHACL:
  from pyshacl import validate
  valid,_,_=validate(data_graph=data,shacl_graph=shapes,inference='none',advanced=True)
  return bool(valid)
 for shape in shapes.subjects(RDF.type,SH.NodeShape):
  target=shapes.value(shape,SH.targetClass)
  if target is None:continue
  for subject in data.subjects(RDF.type,target):
   for spec in shapes.objects(shape,SH.property):
    path=shapes.value(spec,SH.path);values=set(data.objects(subject,path))
    low=int(shapes.value(spec,SH.minCount,default=Literal(0)));hi=shapes.value(spec,SH.maxCount)
    if len(values)<low or (hi is not None and len(values)>int(hi)):return False
    klass=shapes.value(spec,SH['class']);dtype=shapes.value(spec,SH.datatype)
    permitted=set();lst=shapes.value(spec,SH['in'])
    while lst is not None and lst!=RDF.nil:
     permitted.add(shapes.value(lst,RDF.first));lst=shapes.value(lst,RDF.rest)
    for v in values:
     if klass is not None and (v,RDF.type,klass) not in data:return False
     if dtype is not None and getattr(v,'datatype',None)!=dtype:return False
     if shapes.value(spec,SH['in']) is not None and v not in permitted:return False
   for rule in shapes.objects(shape,SH.sparql):
    if list(data.query(str(shapes.value(rule,SH.select)),initBindings={Variable('this'):subject})):return False
 return True

def test_closure():assert check()==24
def test_positive():assert conforms(graph(FIXTURE))
def test_terms_documented():
 g=graph(ONT)
 assert all(g.value(t,RDFS.label) and g.value(t,RDFS.comment) for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for t in g.subjects(RDF.type,k))
def test_no_universal_game_axioms():
 g=graph(ONT)
 for a,b in [(E.GameEquilibriumCandidate,E.GameEquilibriumAssessment),(E.GameBeliefAttribution,E.CommonKnowledgeCondition),(E.GameFinancialCoordinationOutcome,E.GameEquilibriumAssessment)]:assert (a,RDFS.subClassOf,b) not in g
@pytest.mark.parametrize('node,predicate',[
 (F.game,E.gameSpecificationParticipant),(F.game,E.gameSpecificationModel),(F.profile,E.gameStrategyProfileStrategy),
 (F.strategy,E.gameStrategySpecificationAgent),(F.belief,E.gameBeliefAttributionAgent),(F.belief,E.gameBeliefAttributionSource),
 (F.higherBelief,E.higherOrderBeliefSpecificationBeliefAbout),(F.candidate,E.gameEquilibriumCandidateProfile),
 (F.bestResponse,E.gameBestResponseAssessmentFeasible),(F.application,E.gameConditionalApplicationAssessment),
 (F.application,E.gameConditionalApplicationContext),(F.rule,E.gameConditionalRulePremise),(F.equilibrium,E.gameEquilibriumAssessmentStatus),
 (F.outcome,E.gameFinancialCoordinationOutcomeGame),(F.financial,E.gameFinancialInteractionSpecificationGame)])
def test_required(node,predicate):
 d=graph(FIXTURE);d.remove((node,predicate,None));assert not conforms(d)
@pytest.mark.parametrize('node,predicate',[
 (F.modelParticipant,E.gameParticipantAttributionModel),(F.strategy,E.gameStrategySpecificationModel),
 (F.belief,E.gameBeliefAttributionModel),(F.candidate,E.gameEquilibriumCandidateModel),
 (F.application,E.gameConditionalApplicationModel),(F.outcome,E.gameFinancialCoordinationOutcomeModel),
 (F.context,E.evaluationModel),(F.assessOptimisation,E.modelAssumptionAssessment)])
def test_model_alignment(node,predicate):
 d=graph(FIXTURE);d.remove((node,predicate,None));d.add((node,predicate,F.alternativeModel));assert not conforms(d)
def test_mixed_real_and_model_agent():
 d=graph(FIXTURE);d.add((F.modelParticipant,E.gameParticipantAttributionActualAgent,F.actualBank));assert not conforms(d)
def test_missing_agent_identity():
 d=graph(FIXTURE);d.remove((F.modelParticipant,E.gameParticipantAttributionModelAgent,F.modelBank));assert not conforms(d)
def test_agent_model_membership():
 d=graph(FIXTURE);d.remove((F.modelBank,E.representedInSpecification,F.model));assert not conforms(d)
def test_missing_required_premise():
 d=graph(FIXTURE);d.remove((F.application,E.gameConditionalApplicationAssessment,F.assessFeasibility));assert not conforms(d)
def test_unregistered_premise():
 d=graph(FIXTURE);d.add((F.rogue,RDF.type,E.AssumptionAssessment));d.add((F.rogue,E.modelAssumptionAssessment,F.model));d.add((F.rogue,E.assessedProposition,F.beliefClaim));d.add((F.rogue,E.assumptionDisposition,Literal('adopted',datatype=XSD.string)));d.add((F.application,E.gameConditionalApplicationAssessment,F.rogue));assert not conforms(d)
def test_premise_rejection():
 d=graph(FIXTURE);d.remove((F.assessFeasibility,E.assumptionDisposition,None));d.add((F.assessFeasibility,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)));assert not conforms(d)
def test_rejected_premise_supports_violated():
 d=graph(FIXTURE);d.remove((F.assessFeasibility,E.assumptionDisposition,None));d.add((F.assessFeasibility,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)));d.remove((F.application,E.gameConditionalApplicationStatus,None));d.add((F.application,E.gameConditionalApplicationStatus,Literal('assumptions-violated',datatype=XSD.string)));assert conforms(d)
def test_missing_premise_supports_unresolved():
 d=graph(FIXTURE);d.remove((F.application,E.gameConditionalApplicationAssessment,F.assessFeasibility));d.remove((F.application,E.gameConditionalApplicationStatus,None));d.add((F.application,E.gameConditionalApplicationStatus,Literal('unresolved',datatype=XSD.string)));assert conforms(d)
def test_candidate_does_not_prove_equilibrium():
 d=graph(FIXTURE);d.remove((F.equilibrium,E.gameEquilibriumAssessmentStatus,None));d.add((F.equilibrium,E.gameEquilibriumAssessmentStatus,Literal('verified-in-model',datatype=XSD.string)));assert not conforms(d)
def test_verified_requires_best_response():
 d=graph(FIXTURE);d.add((F.equilibrium,E.gameEquilibriumAssessmentBestResponse,F.bestResponse));d.remove((F.equilibrium,E.gameEquilibriumAssessmentStatus,None));d.add((F.equilibrium,E.gameEquilibriumAssessmentStatus,Literal('verified-in-model',datatype=XSD.string)));assert conforms(d)
def test_wrong_conclusion():
 d=graph(FIXTURE);d.remove((F.application,E.gameConditionalApplicationConclusion,None));d.add((F.application,E.gameConditionalApplicationConclusion,F.outcomeClaim));assert not conforms(d)
