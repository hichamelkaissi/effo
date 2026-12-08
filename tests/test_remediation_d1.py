"""CQ-35: bounded explicit content classification and negative controls."""
from pathlib import Path
import pytest
from rdflib import Graph, RDF, Namespace, Literal
from scripts.validate_expressions import E, Invalid
from scripts.validate_content_kinds import validate
from scripts.validate_science import validate as science
ROOT=Path(__file__).resolve().parents[1]
F=Namespace('https://w3id.org/effo/fixture/content-kind/')

def fixture():
    g=Graph()
    for p,k in [(F.measured,E.DescriptiveContent),(F.recommendation,E.NormativeContent),(F.theory,E.PositiveTheoreticalContent),(F.method,E.MethodologicalContent),(F.objective,None),(F.unclassified,None)]:
        g.add((p,RDF.type,E.Proposition))
        if k: g.add((p,E.contentKind,k))
    g.add((F.recommendation,E.conditionalObjective,F.objective))
    g.add((F.study,RDF.type,E.ScientificInvestigation))
    for r,p,k in [(F.observation,F.measured,E.ObservationRole),(F.assumption,F.theory,E.AssumptionRole),(F.hypothesis,F.theory,E.HypothesisRole)]:
        for pred,obj in [(RDF.type,E.ScientificRoleAssignment),(E.roleContent,p),(E.scientificRole,k),(E.roleContext,F.study)]: g.add((r,pred,obj))
    g.add((F.report,RDF.type,E.AssertionRecord)); g.add((F.report,E.assertsContent,F.recommendation)); g.add((F.report,E.stance,E.Reported))
    return g

def test_cq35_retrieval_and_roles():
    g=fixture(); before=set(g); validate(g); science(g)
    rows=set(map(tuple,g.query('PREFIX e: <https://w3id.org/effo/> SELECT ?p ?k ?w WHERE {?p e:contentKind ?k . OPTIONAL {?p e:conditionalObjective ?w}}')))
    assert rows=={(F.measured,E.DescriptiveContent,None),(F.recommendation,E.NormativeContent,F.objective),(F.theory,E.PositiveTheoreticalContent,None),(F.method,E.MethodologicalContent,None)}
    assert set(g.subjects(E.roleContent,F.theory))=={F.assumption,F.hypothesis}
    assert g.value(F.report,E.stance)==E.Reported and set(g)==before

def mutate(g,case):
    if case=='duplicate': g.add((F.measured,E.contentKind,E.NormativeContent))
    elif case=='unknown': g.set((F.measured,E.contentKind,F.other))
    elif case=='objective_wrong_kind': g.add((F.measured,E.conditionalObjective,F.objective))
    elif case=='objective_self': g.set((F.recommendation,E.conditionalObjective,F.recommendation))
    elif case=='objective_literal': g.set((F.recommendation,E.conditionalObjective,Literal('welfare')))
    elif case=='observation': g.set((F.observation,E.roleContent,F.recommendation))
    elif case=='untyped': g.remove((F.measured,RDF.type,E.Proposition))
    elif case=='missing': g.remove((F.recommendation,E.contentKind,None))
CASES=['duplicate','unknown','objective_wrong_kind','objective_self','objective_literal','observation','untyped','missing']
@pytest.mark.parametrize('case',CASES)
def test_invalid_classification(case):
    g=fixture(); mutate(g,case)
    with pytest.raises(Invalid): validate(g)

@pytest.mark.parametrize('case',['valid']+CASES)
def test_shacl_content_classification(case):
    pyshacl=pytest.importorskip('pyshacl'); g=fixture(); mutate(g,case)
    ok,_,_=pyshacl.validate(g,shacl_graph=Graph().parse(ROOT/'constraints/content_kinds.ttl'),inference='none')
    assert ok==(case=='valid')
