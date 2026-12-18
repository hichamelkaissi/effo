"""Phase 3.2a: bounded executable acceptance for model-scoped microeconomics."""
from pathlib import Path
from copy import deepcopy
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, XSD, Literal
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('https://w3id.org/effo/fixture/domains/micro/')
MODULE = ROOT / 'ontology/domains/microeconomics/microeconomics.ttl'
SHAPES = ROOT / 'constraints/domains/microeconomics/microeconomics.ttl'
FIXTURE = ROOT / 'tests/fixtures/domains/microeconomics_positive.ttl'

def load(path):
    return Graph().parse(path, format='turtle')

def profile_validate(g):
    """Independent strict bounded profile; not a replacement for pySHACL Advanced."""
    s=load(SHAPES)
    for shape in s.subjects(RDF.type,SH.NodeShape):
        cls=s.value(shape,SH.targetClass)
        if cls is None: continue
        for n in g.subjects(RDF.type,cls):
            for prop in s.objects(shape,SH.property):
                pred=s.value(prop,SH.path)
                values=set(g.objects(n,pred))
                low=int(s.value(prop,SH.minCount,default=Literal(0)))
                high=s.value(prop,SH.maxCount)
                if len(values)<low or (high is not None and len(values)>int(high)):
                    raise ValueError(f'{n}: cardinality {pred}')
                dtype=s.value(prop,SH.datatype)
                kind=s.value(prop,SH['class'])
                permitted=s.value(prop,SH['in'])
                allowed=[]
                while permitted and permitted!=RDF.nil:
                    allowed.append(s.value(permitted,RDF.first))
                    permitted=s.value(permitted,RDF.rest)
                for v in values:
                    if dtype is not None and (not isinstance(v,Literal) or v.datatype!=dtype):raise ValueError('datatype')
                    if kind is not None and not any(typ==kind or (typ,RDFS.subClassOf,kind) in load(MODULE) for typ in g.objects(v,RDF.type)):raise ValueError('class')
                    if allowed and v not in allowed:raise ValueError('invalid disposition')
    for n in g.subjects(RDF.type,E.DemandCorrespondenceDescription):
        problem=g.value(n,E.demandProblem)
        if g.value(n,E.demandModel)!=g.value(problem,E.microModel):raise ValueError('demand model mismatch')
    for n in g.subjects(RDF.type,E.CostFunctionDescription):
        tech=g.value(n,E.costTechnology)
        if g.value(n,E.costModel)!=g.value(tech,E.technologyModel):raise ValueError('cost model mismatch')
    for n in g.subjects(RDF.type,E.AssumptionAssessment):
        model=g.value(n,E.modelAssumptionAssessment)
        for r in g.objects(n,E.modelAssumptionRecord):
            if g.value(r,E.roleContext) != model:raise ValueError('role model mismatch')
    for a,b in load(MODULE).subject_objects(OWL.disjointWith):
        if set(g.subjects(RDF.type,a))&set(g.subjects(RDF.type,b)):raise ValueError('disjoint')
    return True

def test_owl_and_shacl_parse_and_unique_term_identity():
    ontology,shapes=load(MODULE),load(SHAPES)
    assert (E.ModelSpecification,RDF.type,OWL.Class) in load(ROOT/'ontology/foundations/context.ttl')
    assert (E.ModelSpecification,RDF.type,OWL.Class) not in ontology
    assert len(set(ontology.subjects(RDF.type,OWL.Class)))==9
    assert len(set(ontology.subjects(RDF.type,OWL.ObjectProperty)))==20
    assert (E.preferenceSituation,RDF.type,OWL.ObjectProperty) not in ontology
    assert len(set(shapes.subjects(RDF.type,SH.NodeShape)))>=8
    assert (E.DemandCorrespondenceDescription,OWL.disjointWith,E.ObservedChoiceRecord) in ontology
    assert not set(ontology.subjects(RDF.type,OWL.Class)) & set(load(ROOT/'ontology/core/decisions.ttl').subjects(RDF.type,OWL.Class))

def test_positive_models_can_disagree_about_same_assumption():
    g=load(FIXTURE)
    assert profile_validate(g)
    assert g.value(F.assumption,E.assessedProposition)==g.value(F.relaxedAssumption,E.assessedProposition)
    assert g.value(F.assumption,E.assumptionDisposition)==Literal('adopted',datatype=XSD.string)
    assert g.value(F.relaxedAssumption,E.assumptionDisposition)==Literal('rejected',datatype=XSD.string)
    assert g.value(F.assumption,E.modelAssumptionAssessment)!=g.value(F.relaxedAssumption,E.modelAssumptionAssessment)
    assert (F.demand,RDF.type,E.ObservedChoiceRecord) not in g

def test_unassessed_axiom_is_not_a_violation():
    g=load(FIXTURE)
    for triple in list(g.triples((F.relaxedAssumption,None,None))):g.remove(triple)
    assert profile_validate(g)

def test_demand_does_not_leak_across_models():
    g=load(FIXTURE)
    g.set((F.demand,E.demandModel,F.modelRelaxed))
    with pytest.raises(ValueError,match='demand model'):profile_validate(g)

def test_cost_technology_must_share_model():
    g=load(FIXTURE)
    g.set((F.cost,E.costModel,F.modelRelaxed))
    with pytest.raises(ValueError,match='cost model'):profile_validate(g)

def test_invalid_assumption_disposition_fails():
    g=load(FIXTURE)
    g.set((F.assumption,E.assumptionDisposition,Literal('universally true',datatype=XSD.string)))
    with pytest.raises(ValueError,match='disposition'):profile_validate(g)

def test_missing_model_fails_closed():
    g=load(FIXTURE)
    g.remove((F.problem,E.microModel,F.model))
    with pytest.raises(ValueError,match='cardinality'):profile_validate(g)

def test_scoped_assumption_role_cannot_be_reused_in_other_model():
    g=load(FIXTURE)
    g.add((F.role,RDF.type,E.ScientificRoleAssignment))
    g.add((F.role,E.roleContext,F.modelRelaxed))
    g.add((F.assumption,E.modelAssumptionRecord,F.role))
    with pytest.raises(ValueError,match='role model'):profile_validate(g)

def test_observation_cannot_be_equated_with_model_demand():
    g=load(FIXTURE)
    g.add((F.demand,RDF.type,E.ObservedChoiceRecord))
    with pytest.raises(ValueError,match='disjoint'):profile_validate(g)

def test_no_unconditional_rationality_or_market_equilibrium_axioms():
    ont=load(MODULE)
    assert not list(ont.triples((E.PreferenceRelationRecord,RDFS.subClassOf,None)))
    assert not list(ont.triples((E.MarketEquilibriumDescription,OWL.equivalentClass,None)))
    assert (E.MarketEquilibriumDescription,RDFS.subClassOf,E.InformationContent) in ont
