from pathlib import Path
import sys
import pytest
from rdflib import Graph, RDF, RDFS, Namespace, Literal, BNode
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_science import E, validate, contextual_roles, ProvenanceError
from validate_provenance import validate as provenance
F=Namespace(str(E)+'fixture/science/')
B=Namespace('urn:effo:e4b:')

def graph(): return Graph().parse(ROOT/'tests/fixtures/science_positive.ttl')

@pytest.mark.parametrize('kind',[E.InformationContent,E.MathematicalExpressionRecord,E.Proposition,E.AssessmentMethod])
def test_component_content_subclasses(kind):
    g=graph(); g.add((B.component,RDF.type,kind)); g.add((F.spec1,E.specificationComponent,B.component))
    before=set(g); validate(g); assert set(g)==before
    assert not list(g.objects(F.spec2,E.specificationComponent))

@pytest.mark.parametrize('kind',[None,E.Event,E.ModelApplication,B.forgedClass])
def test_component_invalid_type(kind):
    g=graph(); g.add((F.spec1,E.specificationComponent,B.component))
    if kind: g.add((B.component,RDF.type,kind))
    g.add((B.forgedClass,RDFS.subClassOf,E.InformationContent))
    with pytest.raises(ProvenanceError): validate(g)

@pytest.mark.parametrize('component',[Literal('component'),BNode()],ids=['literal','blank-node'])
def test_component_named_identity(component):
    g=graph(); g.add((component,RDF.type,E.InformationContent)); g.add((F.spec1,E.specificationComponent,component))
    with pytest.raises(ProvenanceError): validate(g)

def test_contextual_role_retrieval():
    g=graph(); before=set(g)
    assert contextual_roles(g,F.spec1,E.AssumptionRole)=={(F.role1,F.p)}
    assert contextual_roles(g,F.spec2,E.AssumptionRole)==set()
    assert contextual_roles(g,F.study,E.HypothesisRole)=={(F.role2,F.p)}
    assert contextual_roles(g,F.study,E.AssumptionRole)==set()
    assert set(g)==before

def test_result_specific_conditions():
    g=graph()
    for node,role in [(B.necessary,E.NecessaryConditionRole),(B.sufficient,E.SufficientConditionRole)]:
        for p,o in [(RDF.type,E.ScientificRoleAssignment),(E.roleContent,F.p),(E.scientificRole,role),(E.roleContext,F.result)]:
            g.add((node,p,o))
    before=set(g)
    assert contextual_roles(g,F.result,E.NecessaryConditionRole)=={(B.necessary,F.p)}
    assert contextual_roles(g,F.result,E.SufficientConditionRole)=={(B.sufficient,F.p)}
    assert contextual_roles(g,F.spec1,E.NecessaryConditionRole)==set()
    assert set(g)==before

@pytest.mark.parametrize('context,role',[(F.model,E.AssumptionRole),(F.spec1,B.unknown)])
def test_retrieval_invalid_request(context,role):
    with pytest.raises(ProvenanceError): contextual_roles(graph(),context,role)

def qualification():
    g=Graph(); g.add((B.p,RDF.type,E.Proposition)); g.add((B.p,E.hasApplicability,B.scope)); g.add((B.scope,RDF.type,E.ApplicabilityContext)); g.add((B.scope,E.qualificationState,E.Unknown)); return g

@pytest.mark.parametrize('state',[E.Specified,E.Unknown,E.NotApplicable])
def test_supplied_applicability_valid(state):
    g=qualification(); g.set((B.scope,E.qualificationState,state)); before=set(g); provenance(g); assert set(g)==before

@pytest.mark.parametrize('defect',['missing-state','invalid-state','multiple-states','untyped-context','untyped-proposition','multiple-contexts','detached-invalid'])
def test_supplied_applicability_invalid(defect):
    g=qualification()
    if defect=='missing-state': g.remove((B.scope,E.qualificationState,None))
    elif defect=='invalid-state': g.set((B.scope,E.qualificationState,B.other))
    elif defect=='multiple-states': g.add((B.scope,E.qualificationState,E.Specified))
    elif defect=='untyped-context': g.remove((B.scope,RDF.type,None))
    elif defect=='untyped-proposition': g.remove((B.p,RDF.type,None))
    elif defect=='multiple-contexts': g.add((B.p,E.hasApplicability,B.other))
    elif defect=='detached-invalid': g.remove((B.p,E.hasApplicability,None)); g.remove((B.scope,E.qualificationState,None))
    with pytest.raises(ProvenanceError): provenance(g)
