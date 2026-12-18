"""Phase 3.5 general equilibrium: model-scoped ontology and adversarial validation."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, XSD
from rdflib.namespace import SH
from rdflib.term import Variable
from scripts.check_general_equilibrium_profile import check
ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('https://w3id.org/effo/fixture/domains/micro/ge/')
ONTOLOGY = ROOT / 'ontology/domains/microeconomics/microeconomics-general-equilibrium.ttl'
SHAPES = ROOT / 'constraints/domains/microeconomics/microeconomics-general-equilibrium.ttl'
FIXTURE = ROOT / 'tests/fixtures/domains/microeconomics_general_equilibrium_positive.ttl'
HAS_PYSHACL = importlib.util.find_spec('pyshacl') is not None
def graph(path):
    return Graph().parse(path, format='turtle')

def conforms(data):
    shapes = graph(SHAPES)
    if HAS_PYSHACL:
        from pyshacl import validate
        valid, _, _ = validate(data_graph=data, shacl_graph=shapes, inference='none', advanced=True)
        return bool(valid)
    # A bounded strict fallback for the declared SHACL Core and SPARQL checks.
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        target = shapes.value(shape, SH.targetClass)
        if target is None: continue
        for subject in data.subjects(RDF.type, target):
            for spec in shapes.objects(shape, SH.property):
                predicate = shapes.value(spec, SH.path)
                values = set(data.objects(subject, predicate))
                minimum = int(shapes.value(spec, SH.minCount, default=Literal(0)))
                maximum = shapes.value(spec, SH.maxCount)
                if len(values)<minimum or (maximum is not None and len(values)>int(maximum)): return False
                rclass = shapes.value(spec, SH['class'])
                dtype = shapes.value(spec, SH.datatype)
                head = shapes.value(spec, SH['in'])
                permitted = set()
                while head is not None and head != RDF.nil:
                    permitted.add(shapes.value(head, RDF.first))
                    head = shapes.value(head, RDF.rest)
                for v in values:
                    if rclass is not None and (v,RDF.type,rclass) not in data: return False
                    if dtype is not None and getattr(v,'datatype',None)!=dtype: return False
                    if shapes.value(spec,SH['in']) is not None and v not in permitted: return False
            for spec in shapes.objects(shape, SH.sparql):
                if list(data.query(str(shapes.value(spec,SH.select)),initBindings={Variable('this'):subject})): return False
    return True


def test_profile(): assert check()==22

def test_positive_fixture(): assert conforms(graph(FIXTURE))

def test_no_universal_equilibrium_or_welfare_axioms():
 g=graph(ONTOLOGY)
 assert (E.ExchangeEconomySpecification,RDFS.subClassOf,E.WalrasianEquilibriumCandidate) not in g
 assert (E.WalrasianEquilibriumCandidate,RDFS.subClassOf,E.ParetoEfficiencyAssessment) not in g
 assert (E.EconomyAgentSpecification,RDFS.subClassOf,E.ExpectedUtilitySpecification) not in g

def test_distinct_candidate_and_truth():
 g=graph(FIXTURE)
 assert (F.candidate,RDF.type,E.WalrasianEquilibriumCandidate) in g
 assert (F.candidateClaim,RDF.type,E.Proposition) in g
 assert (F.candidateClaim,RDF.type,E.EmpiricalObservation) not in g

@pytest.mark.parametrize('node,predicate',[
 (F.economy,E.exchangeEconomySpecificationModel),(F.economy,E.exchangeEconomySpecificationParticipants),
 (F.economy,E.exchangeEconomySpecificationCommoditySpace),(F.candidate,E.walrasianEquilibriumCandidatePrices),
 (F.candidate,E.walrasianEquilibriumCandidateEconomy),(F.candidate,E.walrasianEquilibriumCandidateAllocation),
 (F.rule,E.generalEquilibriumRuleSource),(F.application,E.generalEquilibriumRuleApplicationEpistemicContext),
 (F.application,E.generalEquilibriumRuleApplicationAssessment),(F.condition,E.equilibriumConditionAssessmentSource),
 (F.efficiency,E.paretoEfficiencyAssessmentCriterion)])
def test_required_field(node,predicate):
 g=graph(FIXTURE);g.remove((node,predicate,None));assert not conforms(g)

@pytest.mark.parametrize('node,predicate',[
 (F.prices,E.priceSystemSpecificationModel),(F.allocation,E.allocationSpecificationModel),
 (F.commodities,E.commoditySpaceSpecificationModel),(F.endowments,E.endowmentProfileSpecificationModel),
 (F.participant,E.economyAgentSpecificationModel),(F.context,E.evaluationModel),
 (F.adoptContinuity,E.modelAssumptionAssessment)])
def test_cross_model_rejection(node,predicate):
 g=graph(FIXTURE);g.remove((node,predicate,None));g.add((node,predicate,F.countermodel));assert not conforms(g)

def test_missing_rule_premise():
 g=graph(FIXTURE);g.remove((F.application,E.generalEquilibriumRuleApplicationAssessment,F.adoptConvexity));assert not conforms(g)

def test_wrong_rule_conclusion():
 g=graph(FIXTURE);g.remove((F.application,E.generalEquilibriumRuleApplicationClaim,F.existenceClaim));g.add((F.application,E.generalEquilibriumRuleApplicationClaim,F.allocationClaim));assert not conforms(g)

def test_unrelated_registered_assessment():
 g=graph(FIXTURE)
 g.add((F.otherAssessment,RDF.type,E.AssumptionAssessment))
 g.add((F.otherAssessment,E.modelAssumptionAssessment,F.model))
 g.add((F.otherAssessment,E.assessedProposition,F.otherClaim))
 g.add((F.otherAssessment,E.assumptionDisposition,Literal('adopted',datatype=XSD.string)))
 g.add((F.application,E.generalEquilibriumRuleApplicationAssessment,F.otherAssessment))
 assert not conforms(g)

def test_rejected_assumption_not_satisfied():
 g=graph(FIXTURE);g.remove((F.adoptConvexity,E.assumptionDisposition,Literal('adopted',datatype=XSD.string)))
 g.add((F.adoptConvexity,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)))
 assert not conforms(g)

def test_violation_requires_rejection():
 g=graph(FIXTURE)
 g.remove((F.counterapplication,E.generalEquilibriumRuleApplicationStatus,Literal('assumptions-violated',datatype=XSD.string)))
 g.add((F.counterapplication,E.generalEquilibriumRuleApplicationStatus,Literal('unresolved',datatype=XSD.string)))
 assert not conforms(g)

def test_unresolved_for_missing_premise():
 g=graph(FIXTURE)
 g.remove((F.counterapplication,E.generalEquilibriumRuleApplicationAssessment,F.rejectConvexity))
 g.add((F.counterapplication,E.generalEquilibriumRuleApplicationAssessment,F.counterAdoptContinuity))
 g.remove((F.counterapplication,E.generalEquilibriumRuleApplicationStatus,Literal('assumptions-violated',datatype=XSD.string)))
 g.add((F.counterapplication,E.generalEquilibriumRuleApplicationStatus,Literal('unresolved',datatype=XSD.string)))
 assert conforms(g)

def test_new_terms_documented():
 g=graph(ONTOLOGY)
 assert all(g.value(t,RDFS.label) and g.value(t,RDFS.comment) for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for t in g.subjects(RDF.type,kind))
