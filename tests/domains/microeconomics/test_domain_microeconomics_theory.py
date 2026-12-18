"""Phase 3.2b acceptance checks; bounded integrity profile, NOT full OWL/SHACL certification."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from rdflib.namespace import SH
E=Namespace('https://w3id.org/effo/')
F=Namespace('https://w3id.org/effo/fixture/domains/micro/theory/')
ROOT=Path(__file__).resolve().parents[3]
ONTOLOGY=ROOT/'ontology/domains/microeconomics/microeconomics-theory.ttl'
SHAPES=ROOT/'constraints/domains/microeconomics/microeconomics-theory.ttl'
FIXTURE=ROOT/'tests/fixtures/domains/microeconomics_theory_positive.ttl'
def load(file):return Graph().parse(file,format='turtle')
def check(g):
    s=load(SHAPES)
    # Use the canonical core utility shape rather than duplicating its fields.
    core_shapes=load(ROOT/'constraints/core/decisions.ttl')
    utility_shape=E.CoreUtilityRepresentationShape
    for triple in core_shapes.triples((utility_shape,None,None)):
        s.add(triple)
    for prop in core_shapes.objects(utility_shape,SH.property):
        for triple in core_shapes.triples((prop,None,None)):
            s.add(triple)
    for shape in s.subjects(RDF.type,SH.NodeShape):
        cls=s.value(shape,SH.targetClass)
        targets=set(g.subjects(RDF.type,cls)) if cls is not None else set()
        for pred in s.objects(shape,SH.targetSubjectsOf):
            targets.update(g.subjects(pred,None))
        for instance in targets:
            expected=s.value(shape,SH['class'])
            if expected is not None and (instance,RDF.type,expected) not in g:raise ValueError('class')
            for constraint in s.objects(shape,SH.property):
                path=s.value(constraint,SH.path)
                values=list(g.objects(instance,path))
                mn=int(s.value(constraint,SH.minCount,default=Literal(0)))
                mx=s.value(constraint,SH.maxCount)
                if len(values)<mn or mx is not None and len(values)>int(mx):raise ValueError('cardinality')
                dt=s.value(constraint,SH.datatype)
                kind=s.value(constraint,SH['class'])
                choices=s.value(constraint,SH['in'])
                permitted=[]
                while choices is not None and choices!=RDF.nil:
                    permitted.append(s.value(choices,RDF.first));choices=s.value(choices,RDF.rest)
                for v in values:
                    if dt is not None and (not isinstance(v,Literal) or v.datatype!=dt):raise ValueError('datatype')
                    if kind is not None and not any(t==kind or (t,RDFS.subClassOf,kind) in load(ROOT/'ontology/domains/microeconomics/microeconomics-theory.ttl') or (t,RDFS.subClassOf,kind) in load(ROOT/'ontology/domains/microeconomics/microeconomics.ttl') for t in g.objects(v,RDF.type)):raise ValueError('class')
                    if permitted and v not in permitted:raise ValueError('enumeration')
    links=[(E.PreferenceAxiomProfile,E.axiomProfileModel,E.axiomProfileAssessment,E.modelAssumptionAssessment),
           (E.OptimalityConditionDescription,E.optimalityModel,E.optimalityProblem,E.optimisationModel),
           (E.DemandDualityDescription,E.dualityModel,E.dualityPrimal,E.optimisationModel),
           (E.DemandDualityDescription,E.dualityModel,E.dualityDual,E.optimisationModel),
           (E.ConditionalTheoremApplication,E.theoremApplicationModel,E.theoremApplicationResult,E.resultModel),
           (E.ConditionalTheoremApplication,E.theoremApplicationModel,E.theoremApplicationPremise,E.modelAssumptionAssessment),
           (E.ConditionalTheoremApplication,E.theoremApplicationModel,E.theoremApplicationApplicability,E.applicabilityModel)]
    for cls,local,link,remote in links:
        for subj in g.subjects(RDF.type,cls):
            for linked in g.objects(subj,link):
                if g.value(subj,local)!=g.value(linked,remote):raise ValueError('model mismatch')
    for application in g.subjects(RDF.type,E.ConditionalTheoremApplication):
        a=g.value(application,E.theoremApplicationApplicability)
        if str(g.value(a,E.theoryApplicabilityStatus))=='supported':
            for premise in g.objects(application,E.theoremApplicationPremise):
                if str(g.value(premise,E.assumptionDisposition))!='adopted':raise ValueError('unsupported premise')
    ontology=load(ONTOLOGY)+load(ROOT/'ontology/core/decisions.ttl')
    for a,b in ontology.subject_objects(OWL.disjointWith):
        if set(g.subjects(RDF.type,a)) & set(g.subjects(RDF.type,b)):raise ValueError('disjoint')
    return True

def test_parse_ontology_and_shapes():
    o=load(ONTOLOGY);s=load(SHAPES)
    assert (E.UtilityRepresentationDescription,RDF.type,OWL.Class) not in o
    assert (E.UtilityRepresentation,RDF.type,OWL.Class) in load(ROOT/'ontology/core/decisions.ttl')
    assert len(list(s.subjects(RDF.type,SH.NodeShape)))>=14
    assert (E.PreferenceRelationRecord,RDFS.subClassOf,E.PreferenceAxiomProfile) not in o
    assert not list(o.triples((E.PreferenceRelationRecord,OWL.equivalentClass,None)))
def test_positive_fixtures():assert check(load(FIXTURE))
def test_independent_models_can_disagree():
    g=load(FIXTURE)
    assert g.value(F.axiomStandard,E.assessedProposition)==g.value(F.axiomRelaxed,E.assessedProposition)
    assert g.value(F.axiomStandard,E.assumptionDisposition)!=g.value(F.axiomRelaxed,E.assumptionDisposition)
    assert check(g)
def test_missing_model_rejected():
    g=load(FIXTURE);g.remove((F.duality,E.dualityModel,F.standard))
    with pytest.raises(ValueError,match='cardinality'):check(g)
def test_cross_model_primal_rejected():
    g=load(FIXTURE);g.set((F.primal,E.optimisationModel,F.relaxed))
    with pytest.raises(ValueError,match='model mismatch'):check(g)
def test_cross_model_premise_rejected():
    g=load(FIXTURE);g.set((F.application,E.theoremApplicationPremise,F.axiomRelaxed))
    with pytest.raises(ValueError,match='model mismatch'):check(g)
def test_rejected_premise_cannot_support_theorem():
    g=load(FIXTURE)
    from rdflib import XSD
    g.set((F.axiomStandard,E.assumptionDisposition,Literal('rejected',datatype=XSD.string)))
    with pytest.raises(ValueError,match='unsupported premise'):check(g)
def test_undecided_premise_cannot_support_theorem():
    from rdflib import XSD
    g=load(FIXTURE);g.set((F.axiomStandard,E.assumptionDisposition,Literal('undecided',datatype=XSD.string)))
    with pytest.raises(ValueError,match='unsupported premise'):check(g)
def test_undetermined_theory_does_not_assert_truth():
    from rdflib import XSD
    g=load(FIXTURE);g.set((F.applicability,E.theoryApplicabilityStatus,Literal('undetermined',datatype=XSD.string)))
    assert check(g)
def test_unsupported_optimality_label_rejected():
    from rdflib import XSD
    g=load(FIXTURE);g.set((F.condition,E.optimalityConditionStrength,Literal('universally-sufficient',datatype=XSD.string)))
    with pytest.raises(ValueError,match='enumeration'):check(g)
def test_missing_premise_rejected():
    g=load(FIXTURE);g.remove((F.application,E.theoremApplicationPremise,F.axiomStandard))
    with pytest.raises(ValueError,match='cardinality'):check(g)
def test_model_mismatch_for_applicability_rejected():
    g=load(FIXTURE);g.set((F.applicability,E.applicabilityModel,F.relaxed))
    with pytest.raises(ValueError,match='model mismatch'):check(g)
def test_demand_theory_is_not_observed_choice():
    g=load(FIXTURE);g.add((F.utility,RDF.type,E.ObservedChoiceRecord))
    with pytest.raises(ValueError,match='disjoint'):check(g)


def test_utility_representation_reuses_core_without_mandatory_claim():
    g=load(FIXTURE)
    g.remove((F.utility,E.utilityRepresentationClaim,None))
    assert check(g)
    g.remove((F.utility,E.utilityFunction,None))
    with pytest.raises(ValueError,match='cardinality'):check(g)


def test_utility_claim_is_attributed_not_a_theorem_or_preference_relation():
    g=load(FIXTURE)
    g.add((F.pref,E.utilityRepresentationClaim,F.statement))
    with pytest.raises(ValueError,match='class'):check(g)
