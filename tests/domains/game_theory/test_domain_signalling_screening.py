"""Phase 3.8c signalling and screening constraints and profile tests."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph,Namespace,RDF,OWL,RDFS,Literal,XSD
from rdflib.namespace import SH
from rdflib.term import Variable
from scripts.check_signalling_screening_profile import check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
F=Namespace('https://w3id.org/effo/fixture/domains/signalling-screening/')
G=Namespace('https://w3id.org/effo/fixture/domains/game-theory/')
HAS_PYSHACL=importlib.util.find_spec('pyshacl') is not None

def fixture():
    g=Graph()
    for p in ('game_theory_positive.ttl','epistemic_game_information_positive.ttl','signalling_screening_positive.ttl'):
        g.parse(ROOT/'tests/fixtures/domains'/p,format='turtle')
    return g

def conforms(g):
    s=Graph().parse(ROOT/'constraints/domains/game-theory/signalling-screening.ttl',format='turtle')
    if HAS_PYSHACL:
        from pyshacl import validate
        return bool(validate(data_graph=g,shacl_graph=s,inference='none',advanced=True)[0])
    for shape in s.subjects(RDF.type,SH.NodeShape):
        klass=s.value(shape,SH.targetClass)
        if klass is None:continue
        for node in g.subjects(RDF.type,klass):
            for prop in s.objects(shape,SH.property):
                predicate=s.value(prop,SH.path);values=set(g.objects(node,predicate))
                lo=int(s.value(prop,SH.minCount,default=Literal(0))); hi=s.value(prop,SH.maxCount)
                if len(values)<lo or hi is not None and len(values)>int(hi):return False
                for value in values:
                    need=s.value(prop,SH['class']);datatype=s.value(prop,SH.datatype)
                    if need is not None and (value,RDF.type,need) not in g:return False
                    if datatype is not None and getattr(value,'datatype',None)!=datatype:return False
                    permitted=s.value(prop,SH['in'])
                    if permitted is not None:
                        allowed=set()
                        while permitted!=RDF.nil:
                            allowed.add(s.value(permitted,RDF.first));permitted=s.value(permitted,RDF.rest)
                        if value not in allowed:return False
            for rule in s.objects(shape,SH.sparql):
                query=str(s.value(rule,SH.select))
                if list(g.query('PREFIX e: <https://w3id.org/effo/>\n'+query,initBindings={Variable('this'):node})):return False
    return True

def test_closure():assert check()[0]==27

def test_valid_fixture():assert conforms(fixture())

def test_terms_have_definitions():
    g=Graph().parse(ROOT/'ontology/domains/game-theory/signalling-screening.ttl',format='turtle')
    for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
        for term in g.subjects(RDF.type,typ):
            assert g.value(term,RDFS.label) and g.value(term,RDFS.comment)

def test_no_shortcut():
    g=Graph().parse(ROOT/'ontology/domains/game-theory/signalling-screening.ttl',format='turtle')
    assert (E.SignallingCandidateOutcome,RDFS.subClassOf,E.GameEquilibrium) not in g
    assert (E.PrivateTypeSpecification,RDFS.subClassOf,E.EconomicAgent) not in g

@pytest.mark.parametrize('node,predicate',[ (F.typeA,E.privateTypeSpecificationHolder),(F.sender,E.senderRoleAttributionParticipant),(F.receiver,E.receiverRoleAttributionParticipant),(F.signal,E.signalChoiceModel),(F.cost,E.signalCostSpecificationType),(F.senderStrategy,E.senderTypeContingentStrategyType),(F.receiverResponse,E.receiverResponseRuleSignal),(F.menu,E.screeningMenuContract),(F.ic,E.incentiveCompatibilityConditionICClaim),(F.participation,E.participationConditionClaim),(F.outcome,E.signallingCandidateOutcomeBelief),(F.rule,E.signallingConditionalRulePremise),(F.application,E.signallingConditionalApplicationAssessment)])
def test_required_property(node,predicate):
    g=fixture();g.remove((node,predicate,None));assert not conforms(g)

@pytest.mark.parametrize('node,predicate',[ (F.typeA,E.privateTypeSpecificationHolder),(F.sender,E.senderRoleAttributionParticipant),(F.receiver,E.receiverRoleAttributionParticipant),(F.cost,E.signalCostSpecificationSignal),(F.senderStrategy,E.senderTypeContingentStrategyType),(F.receiverResponse,E.receiverResponseRuleSignal),(F.menu,E.screeningMenuContract),(F.outcome,E.signallingCandidateOutcomeSenderStrategy),(F.outcome,E.signallingCandidateOutcomeBelief)])
def test_cross_model_rejected(node,predicate):
    g=fixture();target=next(g.objects(node,predicate));g.remove((target,None,None)); g.add((target,RDF.type, next(g.objects(target,RDF.type), E.InformationContent))); assert not conforms(g)

def test_assumptions_not_satisfied_without_adoption():
    g=fixture();g.set((F.assessment,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)));assert not conforms(g)

def test_assumptions_not_satisfied_with_missing_premise():
    g=fixture(); g.add((F.rule,E.signallingConditionalRulePremise,F.extraPremise));assert not conforms(g)

def test_bad_outcome_status():
    g=fixture();g.set((F.outcome,E.signallingCandidateOutcomeStatus,Literal('equilibrium-proved',datatype=XSD.string)));assert not conforms(g)

@pytest.mark.skipif(not HAS_PYSHACL,reason='Full pySHACL not installed locally')
def test_pyshacl_positive():assert conforms(fixture())
