from scripts.release_inventory import foundation_paths
"""Integrated scientific, provenance and epistemic acceptance, explicit RDF only."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, OWL, Literal, XSD
from scripts.validate_expressions import parse, validate as expressions
from scripts.validate_provenance import E, validate as provenance, ProvenanceError
from scripts.validate_science import validate as science, contextual_roles
from scripts.validate_temporal import validate_temporal_graph
ROOT=Path(__file__).resolve().parents[1]
B=Namespace(str(E)+'fixture/b3/')
P=Namespace(str(E)+'fixture/provenance/')
F=Namespace(str(E)+'fixture/')

def graph():
    g=Graph()
    for n in ('context_positive','temporal_positive','provenance_positive','foundation_b3'):
        g+=parse(ROOT/f'tests/fixtures/{n}.ttl')
    g.set((P.eval2,E.assessmentMethod,B.method2))
    return g

def test_b3_integrated():
    g=graph(); before=set(g); schema=Graph()
    for p in foundation_paths(ROOT): schema+=parse(p)
    expressions(parse(ROOT/'tests/fixtures/predicate_registry.ttl'),g,schema)
    validate_temporal_graph(g); science(g); provenance(g)
    assert set(g)==before
    assert (F.BankA,F.hasRating,F.AAA) not in g
    assert not list(g.triples((None,OWL.sameAs,None)))

def test_b3_model_identity():
    g=graph(); science(g)
    assert len({B.theory,B.family,B.model,B.spec1,B.spec2,B.application})==6
    assert set(g.subjects(E.specifiesModel,B.model))=={B.spec1,B.spec2}
    assert g.value(B.application,E.usesSpecification)==B.spec2
    assert set(g.objects(B.spec1,E.specificationComponent))=={F.prop,P.method}

def test_b3_contextual_roles():
    g=graph(); assert contextual_roles(g,B.spec1,E.AssumptionRole)=={(B.assumption,F.prop)}
    assert contextual_roles(g,B.study,E.HypothesisRole)=={(B.hypothesis,F.prop)}
    assert not contextual_roles(g,B.spec2,E.AssumptionRole)
    assert g.value(F.prop,E.hasExpression)==F.atom

@pytest.mark.parametrize('field',[E.sourceLocator,E.sourceVersion])
def test_b3_approval_anchor(field):
    g=graph(); g.remove((P.p1,field,None))
    with pytest.raises(ProvenanceError): provenance(g)
    g.set((P.a1,E.reviewStatus,E.Candidate)); provenance(g)

def test_b3_source_versions():
    g=graph(); provenance(g); validate_temporal_graph(g)
    assert set(g.subjects(E.sourceWork,P.work))=={P.s1,P.s2}
    assert set(g.objects(P.s1,E.hasContributor))=={P.credit1,P.credit2}
    assert {g.value(c,E.contributor) for c in g.objects(P.s1,E.hasContributor)}=={P.author1,P.author2}
    assert g.value(P.s1,E.sourceIdentifier)!=g.value(P.s2,E.sourceIdentifier)
    assert g.value(P.s1,E.publicationTime)!=g.value(P.s2,E.publicationTime)

def test_b3_disagreement():
    g=graph(); provenance(g)
    assert g.value(P.a1,E.assertsContent)==g.value(P.a2,E.assertsContent)==F.prop
    assert {g.value(a,E.stance) for a in (P.a1,P.a2)}=={E.Affirmed,E.Denied}
    assert {g.value(a,E.assessmentConclusion) for a in (P.eval1,P.eval2)}=={E.Supports,E.Challenges}
    assert (F.BankA,F.hasRating,F.AAA) not in g

def test_b3_extractions_and_derivation():
    g=graph(); provenance(g)
    assert g.value(P.p1,E.originalAct)==g.value(P.p4,E.originalAct)==P.act
    assert g.value(P.p1,E.extractionActivity)!=g.value(P.p4,E.extractionActivity)
    assert g.value(P.act,E.assertingAgent)==P.author1
    assert set(g.objects(P.derive,E.inputAssertion))=={P.a1,P.a2}
    assert g.value(P.derive,E.activityMethod)==P.method

def test_b3_independent_assessments():
    g=graph(); provenance(g)
    assert set(g.subjects(E.assessmentTarget,P.a1))=={P.eval1,P.eval2}
    for field in (E.assessor,E.assessmentMethod,E.assessmentConclusion,E.hasEvidence):
        assert g.value(P.eval1,field)!=g.value(P.eval2,field)
    assert g.value(P.eval3,E.assessmentTarget)==P.extract
    assert g.value(B.reliability,E.assessmentTarget)==P.s1
    assert g.value(B.uncertainty,E.assessmentTarget)==F.prop
    assert g.value(B.reliability,E.assessmentScale)!=g.value(P.eval3,E.assessmentScale)
    assert g.value(B.reliability,E.assessmentKind)==E.SourceReliability
    assert g.value(B.uncertainty,E.assessmentKind)==E.StatisticalUncertainty
    assert g.value(P.eval3,E.assessmentKind)==E.ExtractionConfidence

@pytest.mark.parametrize('node,field,value',[(B.reliability,E.assessmentTarget,F.prop),(B.uncertainty,E.assessmentTarget,P.s1),(B.reliability,E.assessmentValue,Literal('101',datatype=XSD.decimal)),(B.uncertainty,E.assessmentScale,None),(P.eval2,E.assessmentMethod,None)])
def test_b3_invalid_assessments(node,field,value):
    g=graph(); g.remove((node,field,None))
    if value is not None: g.add((node,field,value))
    with pytest.raises(ProvenanceError): provenance(g)

def chain(n):
    g=Graph(); g.add((B.method,RDF.type,E.AssessmentMethod)); g.add((B.method,E.methodVersion,Literal('1')))
    for i in range(n):
        a=B[f'a{i}']; g.add((a,RDF.type,E.AssertionRecord))
        if i:
            p=B[f'p{i}']; d=B[f'd{i}']
            for triple in [(a,E.hasProvenance,p),(p,RDF.type,E.ProvenanceRecord),(p,E.derivationActivity,d),(d,RDF.type,E.DerivationActivity),(d,E.activityMethod,B.method),(d,E.inputAssertion,B[f'a{i-1}'])]: g.add(triple)
    return g

def test_b3_long_derivation():
    g=chain(1101); before=set(g); provenance(g); assert set(g)==before

def test_b3_long_cycle():
    g=chain(1101); g.add((B.d1,E.inputAssertion,B.a1100))
    with pytest.raises(ProvenanceError,match='Cyclic'): provenance(g)

@pytest.mark.parametrize('negative',[False,True])
def test_b3_shacl(negative):
    pyshacl=pytest.importorskip('pyshacl'); g=graph()
    if negative: g.remove((P.p1,E.sourceLocator,None))
    ok,_,_=pyshacl.validate(g,shacl_graph=parse(ROOT/'constraints/provenance.ttl'))
    assert ok is not negative

def test_b3_anchor_retrieval():
    g=graph(); provenance(g)
    rows=set(map(tuple,g.query('''PREFIX e: <https://w3id.org/effo/>
      PREFIX p: <https://w3id.org/effo/fixture/provenance/>
      SELECT ?a ?source ?locator WHERE {
        ?a e:assertsContent <https://w3id.org/effo/fixture/prop> ; e:hasProvenance ?pr .
        ?pr e:sourceVersion ?source ; e:sourceLocator ?locator .
      }''')))
    assert rows=={(P.a1,P.s1,Literal('p. 4')),(P.a2,P.s2,Literal('p. 7')),(P.a4,P.s1,Literal('p. 4'))}

def test_b3_assessment_retrieval():
    g=graph(); provenance(g)
    rows=set(map(tuple,g.query('''PREFIX e: <https://w3id.org/effo/>
      SELECT ?assessment ?kind ?target ?assessor ?method ?scale ?value WHERE {
        ?assessment a e:EvidenceAssessment ; e:assessmentKind ?kind ; e:assessmentTarget ?target ;
         e:assessor ?assessor ; e:assessmentMethod ?method ; e:assessmentScale ?scale ; e:assessmentValue ?value .
      }''')))
    assert rows=={tuple([a]+[g.value(a,p) for p in (E.assessmentKind,E.assessmentTarget,E.assessor,E.assessmentMethod,E.assessmentScale,E.assessmentValue)]) for a in (P.eval3,B.reliability,B.uncertainty)}

def test_b3_diamond_lineage():
    g=chain(4); g.set((B.d2,E.inputAssertion,B.a0)); g.add((B.d3,E.inputAssertion,B.a1))
    before=set(g); provenance(g); assert set(g)==before
