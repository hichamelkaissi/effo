"""Phase 3.4: uncertainty ontology, conditional decision rules, and adversarial SHACL tests."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, XSD
from rdflib.namespace import SH
from rdflib.term import Variable
from scripts.check_uncertainty_theory_profile import check

ROOT = Path(__file__).resolve().parents[3]
E = Namespace("https://w3id.org/effo/")
F = Namespace("https://w3id.org/effo/fixture/domains/micro/uncertainty/")
ONTOLOGY = ROOT / "ontology/domains/microeconomics/microeconomics-uncertainty.ttl"
SHAPES = ROOT / "constraints/domains/microeconomics/microeconomics-uncertainty.ttl"
FIXTURE = ROOT / "tests/fixtures/domains/microeconomics_uncertainty_positive.ttl"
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

def changed(remove=(), add=()):
    g=graph(FIXTURE)
    for triple in remove:g.remove(triple)
    for triple in add:g.add(triple)
    return g

def test_profile_lock():
    assert check()==21

def test_positive_fixture():
    assert conforms(graph(FIXTURE))

def test_non_eu_alternative_and_distinct_beliefs():
    g=graph(FIXTURE)
    assert (F.alternativePreferences,RDF.type,E.NonExpectedUtilitySpecification) in g
    assert (F.beliefs,RDF.type,E.BeliefRepresentationSpecification) in g
    assert (F.beliefs,RDF.type,E.ObjectiveChanceSpecification) not in g

def test_ontology_excludes_universal_behavioral_axioms():
    g=graph(ONTOLOGY)
    assert not (E.UncertaintyPreferenceSpecification,RDFS.subClassOf,E.ExpectedUtilitySpecification) in g
    assert not (E.BeliefRepresentationSpecification,RDFS.subClassOf,E.ProbabilityMeasureSpecification) in g

@pytest.mark.parametrize('node,pred',[
    (F.problem,E.uncertaintyDecisionModel), (F.problem,E.uncertaintyDecisionStates),
    (F.problem,E.uncertaintyDecisionActions), (F.problem,E.uncertaintyDecisionConsequences),
    (F.problem,E.uncertaintyDecisionBeliefs), (F.problem,E.uncertaintyDecisionPreferences),
    (F.beliefs,E.uncertaintyBeliefAgent), (F.probability,E.uncertaintyProbabilityMapping),
    (F.eu,E.uncertaintyExpectedUtilityProbability), (F.rule,E.uncertaintyRuleSource),
    (F.validApplication,E.ruleApplicationAssessmentRule),
    (F.validApplication,E.ruleApplicationAssessmentContext),
])
def test_missing_required_field(node,pred):
    g=graph(FIXTURE);g.remove((node,pred,None));assert not conforms(g)

def test_wrong_model_for_belief():
    g=changed(remove=[(F.beliefs,E.uncertaintyBeliefModel,F.euModel)],add=[(F.beliefs,E.uncertaintyBeliefModel,F.ambiguousModel)])
    assert not conforms(g)

def test_wrong_model_for_probability():
    g=changed(remove=[(F.probability,E.uncertaintyProbabilityModel,F.euModel)],add=[(F.probability,E.uncertaintyProbabilityModel,F.ambiguousModel)])
    assert not conforms(g)

def test_missing_registered_premise():
    g=graph(FIXTURE);g.remove((F.validApplication,E.ruleApplicationPremiseAssessment,F.adoptCompleteness));assert not conforms(g)

def test_rejected_premise_not_satisfied():
    g=changed(remove=[(F.adoptCompleteness,E.assumptionDisposition,Literal('adopted',datatype=XSD.string))],add=[(F.adoptCompleteness,E.assumptionDisposition,Literal('rejected',datatype=XSD.string))]);assert not conforms(g)

def test_wrong_epistemic_context_model():
    g=changed(remove=[(F.ctxEU,E.evaluationModel,F.euModel)],add=[(F.ctxEU,E.evaluationModel,F.ambiguousModel)]);assert not conforms(g)

def test_wrong_rule_conclusion():
    g=changed(remove=[(F.validApplication,E.ruleApplicationCandidateConclusion,F.euClaim)],add=[(F.validApplication,E.ruleApplicationCandidateConclusion,F.choiceClaim)]);assert not conforms(g)

def test_unrelated_premise_assessment():
    g=changed(add=[(F.validApplication,E.ruleApplicationPremiseAssessment,F.extra),(F.extra,RDF.type,E.AssumptionAssessment),(F.extra,E.modelAssumptionAssessment,F.euModel),(F.extra,E.assessedProposition,F.otherClaim),(F.extra,E.assumptionDisposition,Literal('adopted',datatype=XSD.string))]);assert not conforms(g)

def test_violation_needs_rejection():
    g=changed(remove=[(F.alternativeApplication,E.premiseApplicabilityStatus,Literal('assumptions-violated',datatype=XSD.string))],add=[(F.alternativeApplication,E.premiseApplicabilityStatus,Literal('unresolved',datatype=XSD.string))]);assert not conforms(g)

def test_unresolved_with_missing_premise():
    g=graph(FIXTURE);g.remove((F.alternativeApplication,E.ruleApplicationPremiseAssessment,F.rejectIndependence));g.remove((F.alternativeApplication,E.premiseApplicabilityStatus,Literal('assumptions-violated',datatype=XSD.string)));g.add((F.alternativeApplication,E.premiseApplicabilityStatus,Literal('unresolved',datatype=XSD.string)));assert conforms(g)

def test_registry_documented():
    g=graph(ONTOLOGY)
    assert all(g.value(t,RDFS.label) and g.value(t,RDFS.comment) for kind in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for t in g.subjects(RDF.type,kind))

@pytest.mark.parametrize('node,property_name,bad_model',[
    (F.subjectiveProbability,'uncertaintyProbabilityModel',F.ambiguousModel),
    (F.ambiguity,'uncertaintyAmbiguityModel',F.euModel),
    (F.subjectiveEU,'uncertaintySEUModel',F.ambiguousModel),
    (F.lottery,'uncertaintyLotteryModel',F.ambiguousModel),
])
def test_nested_belief_ambiguity_model_mismatch(node,property_name,bad_model):
    pred=E[property_name]
    g=graph(FIXTURE)
    old=list(g.objects(node,pred))
    assert len(old)==1
    g.remove((node,pred,old[0]))
    g.add((node,pred,bad_model))
    assert not conforms(g)
