"""Phase 3.6 welfare / social choice: epistemic and agent attribution invariants."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, XSD
from rdflib.namespace import SH
from rdflib.term import Variable
from scripts.check_welfare_social_choice_profile import check
ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('https://w3id.org/effo/fixture/domains/micro/welfare/')
ONTOLOGY = ROOT / 'ontology/domains/microeconomics/microeconomics-welfare-social-choice.ttl'
SHAPES = ROOT / 'constraints/domains/microeconomics/microeconomics-welfare-social-choice.ttl'
FIXTURE = ROOT / 'tests/fixtures/domains/microeconomics_welfare_social_choice_positive.ttl'
HAS_PYSHACL = importlib.util.find_spec('pyshacl') is not None

def graph(path): return Graph().parse(path,format='turtle')

def conforms(data):
    shapes=graph(SHAPES)
    if HAS_PYSHACL:
        from pyshacl import validate
        valid, _, _ = validate(data_graph=data,shacl_graph=shapes,inference='none',advanced=True)
        return bool(valid)
    for shape in shapes.subjects(RDF.type,SH.NodeShape):
        target=shapes.value(shape,SH.targetClass)
        if target is None: continue
        for subject in data.subjects(RDF.type,target):
            for spec in shapes.objects(shape,SH.property):
                predicate=shapes.value(spec,SH.path)
                vals=set(data.objects(subject,predicate))
                minimum=int(shapes.value(spec,SH.minCount,default=Literal(0)))
                maximum=shapes.value(spec,SH.maxCount)
                if len(vals)<minimum or (maximum is not None and len(vals)>int(maximum)):return False
                klass=shapes.value(spec,SH['class']);dtype=shapes.value(spec,SH.datatype)
                permitted=set();head=shapes.value(spec,SH['in'])
                while head is not None and head!=RDF.nil:
                    permitted.add(shapes.value(head,RDF.first));head=shapes.value(head,RDF.rest)
                for v in vals:
                    if klass is not None and (v,RDF.type,klass) not in data:return False
                    if dtype is not None and getattr(v,'datatype',None)!=dtype:return False
                    if shapes.value(spec,SH['in']) is not None and v not in permitted:return False
            for spec in shapes.objects(shape,SH.sparql):
                if list(data.query(str(shapes.value(spec,SH.select)),initBindings={Variable('this'):subject})):return False
    return True

def test_profile():assert check()==23

def test_positive():assert conforms(graph(FIXTURE))

def test_no_normative_universalisation():
    g=graph(ONTOLOGY)
    for a,b in [(E.ParetoEfficiencyAssessment,E.WelfareEvaluationSpecification),(E.SocialWelfareOrderingSpecification,E.DistributiveJusticeAssessment),(E.EconomicAgent,E.ModelAgentRepresentation)]:
        assert (a,RDFS.subClassOf,b) not in g

def test_welfare_is_not_empirical_observation():
    g=graph(FIXTURE)
    assert (F.evaluation,RDF.type,E.WelfareEvaluationSpecification) in g
    assert (F.normativeClaim,RDF.type,E.EmpiricalObservation) not in g

@pytest.mark.parametrize('node,predicate',[
    (F.evaluation,E.welfareEvaluationSpecificationCriterion),(F.evaluation,E.welfareEvaluationSpecificationModel),
    (F.problem,E.socialChoiceProblemSpecificationParticipant),(F.problem,E.socialChoiceProblemSpecificationAlternative),
    (F.choice,E.socialChoiceCorrespondenceSpecificationRule),(F.functional,E.socialWelfareFunctionalSpecificationNormativePrinciple),
    (F.justice,E.distributiveJusticeAssessmentPrinciple),(F.impossibility,E.socialChoiceImpossibilityClaimAxiom),
    (F.axiom,E.socialChoiceAxiomSpecificationSource),(F.application,E.welfareRuleApplicationContext),
    (F.application,E.welfareRuleApplicationAssessment),(F.evidence,E.socialChoiceEvidenceAssessmentSource)])
def test_required(node,predicate):
    data=graph(FIXTURE);data.remove((node,predicate,None));assert not conforms(data)

@pytest.mark.parametrize('node,predicate',[
    (F.principle,E.normativePrincipleSpecificationModel),(F.alternative,E.socialAlternativeSpecificationModel),
    (F.actualAgentAttribution,E.socialChoiceAgentAttributionModel),(F.modelAgentAttribution,E.socialChoiceAgentAttributionModel),
    (F.context,E.evaluationModel),(F.assessPareto,E.modelAssumptionAssessment)])
def test_model_mismatch(node,predicate):
    data=graph(FIXTURE);data.remove((node,predicate,None));data.add((node,predicate,F.countermodel));assert not conforms(data)

def test_actual_and_representative_are_distinct():
    data=graph(FIXTURE)
    data.add((F.actualAgentAttribution,E.socialChoiceAgentAttributionModelAgent,F.representative))
    assert not conforms(data)

def test_model_agent_must_belong_to_model():
    data=graph(FIXTURE);data.remove((F.representative,E.representedInSpecification,F.model))
    assert not conforms(data)

def test_missing_registered_premise():
    data=graph(FIXTURE);data.remove((F.application,E.welfareRuleApplicationAssessment,F.assessPareto))
    assert not conforms(data)

def test_unregistered_premise():
    data=graph(FIXTURE)
    data.add((F.rogue,RDF.type,E.AssumptionAssessment));data.add((F.rogue,E.modelAssumptionAssessment,F.model))
    data.add((F.rogue,E.assessedProposition,F.evidenceClaim))
    data.add((F.rogue,E.assumptionDisposition,Literal('adopted',datatype=XSD.string)))
    data.add((F.application,E.welfareRuleApplicationAssessment,F.rogue));assert not conforms(data)

def test_bad_conclusion():
    data=graph(FIXTURE);data.remove((F.application,E.welfareRuleApplicationConclusion,F.ruleConclusion))
    data.add((F.application,E.welfareRuleApplicationConclusion,F.choiceClaim));assert not conforms(data)

def test_rejection_cannot_be_satisfied():
    data=graph(FIXTURE);data.remove((F.assessPareto,E.assumptionDisposition,None))
    data.add((F.assessPareto,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)))
    assert not conforms(data)

def test_rejection_supports_violated():
    data=graph(FIXTURE);data.remove((F.assessPareto,E.assumptionDisposition,None))
    data.add((F.assessPareto,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)))
    data.remove((F.application,E.welfareRuleApplicationStatus,None))
    data.add((F.application,E.welfareRuleApplicationStatus,Literal('assumptions-violated',datatype=XSD.string)))
    assert conforms(data)

def test_undecided_premise_supports_unresolved():
    data=graph(FIXTURE);data.remove((F.application,E.welfareRuleApplicationAssessment,F.assessPareto))
    data.remove((F.application,E.welfareRuleApplicationStatus,None))
    data.add((F.application,E.welfareRuleApplicationStatus,Literal('unresolved',datatype=XSD.string)))
    assert conforms(data)

def test_term_metadata():
    g=graph(ONTOLOGY)
    assert all(g.value(t,RDFS.label) and g.value(t,RDFS.comment) for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for t in g.subjects(RDF.type,k))
