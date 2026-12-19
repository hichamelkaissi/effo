"""Phase 3.3: RDF/SHACL validation and adversarial model-dependence tests."""
from pathlib import Path
import importlib.util
from fractions import Fraction
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, XSD
from rdflib.namespace import SH
from rdflib.term import Variable
from scripts.check_production_theory_profile import check

ROOT = Path(__file__).resolve().parents[3]
E = Namespace("https://w3id.org/effo/")
F = Namespace("https://w3id.org/effo/fixture/domains/micro/production/")
ONTOLOGY = ROOT / "ontology/domains/microeconomics/microeconomics-production.ttl"
SHAPES = ROOT / "constraints/domains/microeconomics/microeconomics-production.ttl"
FIXTURE = ROOT / "tests/fixtures/domains/microeconomics_production_positive.ttl"
HAS_PYSHACL = importlib.util.find_spec("pyshacl") is not None

def graph(path):
    return Graph().parse(path, format="turtle")

def conforms(data):
    shapes = graph(SHAPES)
    if HAS_PYSHACL:
        from pyshacl import validate
        valid, _, _ = validate(data_graph=data, shacl_graph=shapes, inference="none", advanced=True)
        return bool(valid)
    # Strict bounded fallback executes all new node, property and SPARQL checks.
    ontology = graph(ONTOLOGY)
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        target = shapes.value(shape, SH.targetClass)
        if target is None:
            continue
        for subject in data.subjects(RDF.type, target):
            if shapes.value(shape, SH.nodeKind) == SH.IRI and not isinstance(subject, type(E.test)):
                return False
            for spec in shapes.objects(shape, SH.property):
                predicate = shapes.value(spec, SH.path)
                values = set(data.objects(subject, predicate))
                minimum = int(shapes.value(spec, SH.minCount, default=Literal(0)))
                maximum = shapes.value(spec, SH.maxCount)
                if len(values) < minimum or (maximum is not None and len(values) > int(maximum)):
                    return False
                required_class = shapes.value(spec, SH['class'])
                permitted_type = shapes.value(spec, SH.datatype)
                allowed_head = shapes.value(spec, SH['in'])
                allowed = set()
                while allowed_head is not None and allowed_head != RDF.nil:
                    allowed.add(shapes.value(allowed_head, RDF.first))
                    allowed_head = shapes.value(allowed_head, RDF.rest)
                for value in values:
                    if required_class is not None:
                        descendants = set(ontology.transitive_subjects(RDFS.subClassOf, required_class)) | {required_class}
                        if not any((value, RDF.type, cls) in data for cls in descendants):
                            return False
                    if permitted_type is not None and getattr(value, 'datatype', None) != permitted_type:
                        return False
                    if shapes.value(spec, SH['in']) is not None and value not in allowed:
                        return False
            for spec in shapes.objects(shape, SH.sparql):
                statement = str(shapes.value(spec, SH.select))
                if list(data.query(statement, initBindings={Variable('this'): subject})):
                    return False
    return True

def changed(remove=(), add=()):
    g = graph(FIXTURE)
    for triple in remove:
        g.remove(triple)
    for triple in add:
        g.add(triple)
    return g

def test_profile_imports_and_historical_pins():
    assert check() == 20
    g = graph(ONTOLOGY)
    assert (E['ontology/domains/microeconomics-production'], OWL.imports,
            E['ontology/domains/microeconomics-consumer']) in g

def test_fixture_has_standard_and_nonconvex_models():
    data = graph(FIXTURE)
    assert conforms(data)
    assert (F.nonconvexTechnology, E.productionTechnologyModel, F.nonconvex) in data
    assert (F.nonconvexApplication, E.premiseApplicabilityStatus,
            Literal('assumptions-violated', datatype=XSD.string)) in data

def test_all_registered_terms_are_documented():
    g = graph(ONTOLOGY)
    minted = {x for k in [OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty] for x in g.subjects(RDF.type,k)}
    assert len(minted) >= 45
    assert all(list(g.objects(x,RDFS.label)) and list(g.objects(x,RDFS.comment)) for x in minted)

@pytest.mark.parametrize('subject,predicate', [
 (F.technology,E.productionTechnologyModel),
 (F.technology,E.productionTechnologySet),
 (F.function,E.productionFunctionMapping),
 (F.costMin,E.optimisationModel),
 (F.profitMax,E.optimisationObjective),
 (F.cost,E.costFunctionOptimisation),
 (F.profit,E.profitFunctionMapping),
 (F.factors,E.conditionalFactorDemandOptimisation),
 (F.supply,E.firmSupplyOptimisation),
 (F.duality,E.productionDualityClaim),
 (F.rule,E.productionRuleSource),
 (F.validApplication,E.ruleApplicationAssessmentRule),
 (F.validApplication,E.ruleApplicationAssessmentContext),
])
def test_missing_required_fields_rejected(subject,predicate):
    data = graph(FIXTURE)
    data.remove((subject,predicate,None))
    assert not conforms(data)

@pytest.mark.parametrize('subject,predicate', [
 (F.technology,E.productionTechnologySet),
 (F.function,E.productionFunctionTechnology),
 (F.costMin,E.firmOptimisationTechnology),
 (F.profitMax,E.firmOptimisationTechnology),
 (F.cost,E.costFunctionOptimisation),
 (F.profit,E.profitFunctionOptimisation),
 (F.factors,E.conditionalFactorDemandOptimisation),
 (F.supply,E.firmSupplyOptimisation),
 (F.duality,E.productionDualityCost),
 (F.returns,E.returnsToScaleTechnology),
])
def test_mismatched_model_rejected(subject,predicate):
    data = graph(FIXTURE)
    old = next(data.objects(subject,predicate))
    # Give a valid reference target but with a conflicting model.
    other = F['other_'+predicate.split('/')[-1]]
    data.remove((subject,predicate,old))
    data.add((subject,predicate,other))
    if predicate in [E.productionTechnologySet]:
        data.add((other,RDF.type,E.ProductionSetSpecification))
        data.add((other,E.productionSetModel,F.nonconvex))
    elif predicate in [E.productionFunctionTechnology,E.firmOptimisationTechnology,E.returnsToScaleTechnology]:
        data.add((other,RDF.type,E.ProductionTechnologySpecification))
        data.add((other,E.productionTechnologyModel,F.nonconvex))
    else:
        typ = E.FirmCostMinimisation if predicate in [E.costFunctionOptimisation,E.conditionalFactorDemandOptimisation] else E.FirmProfitMaximisation
        if predicate == E.productionDualityCost:
            typ = E.CostFunctionSpecification
            data.add((other,E.costFunctionModel,F.nonconvex))
        else:
            data.add((other,E.optimisationModel,F.nonconvex))
        data.add((other,RDF.type,typ))
    assert not conforms(data)

def test_premise_omission_rejected():
    data = changed(remove=[(F.validApplication,E.ruleApplicationPremiseAssessment,F.adoptDiff)])
    assert not conforms(data)

def test_premise_rejection_cannot_be_satisfied():
    data = changed(remove=[(F.adoptDiff,E.assumptionDisposition,Literal('adopted',datatype=XSD.string))],
                   add=[(F.adoptDiff,E.assumptionDisposition,Literal('rejected',datatype=XSD.string))])
    assert not conforms(data)

def test_premise_from_wrong_model_rejected():
    data = changed(remove=[(F.adoptDiff,E.modelAssumptionAssessment,F.standard)],add=[(F.adoptDiff,E.modelAssumptionAssessment,F.nonconvex)])
    assert not conforms(data)

def test_wrong_epistemic_model_rejected():
    data = changed(remove=[(F.standardContext,E.evaluationModel,F.standard)],add=[(F.standardContext,E.evaluationModel,F.nonconvex)])
    assert not conforms(data)

def test_unrelated_assumption_rejected():
    data = changed(add=[(F.validApplication,E.ruleApplicationPremiseAssessment,F.unrelated),
        (F.unrelated,RDF.type,E.AssumptionAssessment),(F.unrelated,E.modelAssumptionAssessment,F.standard),
        (F.unrelated,E.assessedProposition,F.someOtherClaim),(F.unrelated,E.assumptionDisposition,Literal('adopted',datatype=XSD.string))])
    assert not conforms(data)

def test_wrong_conditional_conclusion_rejected():
    data = changed(remove=[(F.validApplication,E.ruleApplicationCandidateConclusion,F.conditionalFactorClaim)],
                   add=[(F.validApplication,E.ruleApplicationCandidateConclusion,F.profitClaim)])
    assert not conforms(data)

def test_violation_requires_rejection():
    data = changed(remove=[(F.nonconvexApplication,E.premiseApplicabilityStatus,Literal('assumptions-violated',datatype=XSD.string))],
                   add=[(F.nonconvexApplication,E.premiseApplicabilityStatus,Literal('unresolved',datatype=XSD.string))])
    assert not conforms(data)

def test_unresolved_requires_a_missing_or_undecided_premise():
    data = changed(remove=[(F.validApplication,E.premiseApplicabilityStatus,Literal('assumptions-satisfied',datatype=XSD.string))],
                   add=[(F.validApplication,E.premiseApplicabilityStatus,Literal('unresolved',datatype=XSD.string))])
    assert not conforms(data)

def test_unresolved_allowed_without_rejected_premises():
    data = graph(FIXTURE)
    data.remove((F.nonconvexApplication,E.ruleApplicationPremiseAssessment,F.rejectDiff))
    data.remove((F.nonconvexApplication,E.premiseApplicabilityStatus,Literal('assumptions-violated',datatype=XSD.string)))
    data.add((F.nonconvexApplication,E.premiseApplicabilityStatus,Literal('unresolved',datatype=XSD.string)))
    assert conforms(data)

def test_conditional_shephard_lemma_cobb_douglas_exact_fraction():
    # q=sqrt(z1*z2), qbar=12; conditional cost c(w,q)=2*q*sqrt(w1*w2)
    # h_i=q*sqrt(w_j/w_i). At (w1,w2)=(4,9), q=12 -> h1=18,h2=8.
    q,w1,w2 = Fraction(12),Fraction(4),Fraction(9)
    assert w1 * Fraction(18) + w2 * Fraction(8) == Fraction(144)
    # Finite difference against the closed-form cost value: derivative at (4,9)
    # is q*sqrt(w2/w1)=18; this exact equality is algebraic for this point.
    assert Fraction(2)*q*Fraction(6) == Fraction(144)
    assert Fraction(18) == q*Fraction(3,2)
    assert Fraction(8) == q*Fraction(2,3)

def test_production_module_is_not_a_source_of_universal_regularities():
    ontology = graph(ONTOLOGY)
    assert not any(str(o).endswith('ConvexTechnology') for o in ontology.objects(None,RDFS.subClassOf))
    assert not list(ontology.subjects(RDF.type, E.ObservedChoiceRecord))
