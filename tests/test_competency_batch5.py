"""Bounded explicit-graph contracts; absence tests are not OWL non-entailment."""
from pathlib import Path
import json
import sys
import pytest
import rdflib
from rdflib import Graph, Namespace, RDF, RDFS, OWL, XSD, Literal, BNode
from rdflib.compare import isomorphic
from scripts.lossless_rdf import export_turtle
from scripts.validate_expressions import E, parse
from scripts.validate_temporal import local_snapshot, DATE
from scripts.validate_mathematics import expression_key
from scripts.validate_inference import validate as inference
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from validate_science import validate as science
from validate_provenance import validate as provenance, ProvenanceError
S = Namespace(str(E)+'fixture/science/')
P = Namespace(str(E)+'fixture/provenance/')
T = Namespace(str(E)+'fixture/temporal/')
I = Namespace(str(E)+'fixture/inference/')
C = Namespace(str(E)+'fixture/')
B = Namespace(str(E)+'fixture/batch5/')


def fixture(*names):
    g=Graph()
    for n in names: g += parse(ROOT/'tests/fixtures'/f'{n}_positive.ttl')
    return g


def test_cq04_revision_values():
    g=fixture('temporal','context')
    for r,p,a,n in [(T.original,B.p1,B.atom1,100),(T.correction,B.p2,B.atom2,102)]:
        g.add((r,E.assertsContent,p)); g.add((p,RDF.type,E.Proposition)); g.add((p,E.hasExpression,a)); g.add((a,RDF.type,E.AtomicContent)); g.add((a,E.objectLiteral,Literal(n))); g.add((p,E.hasValidity,T.year))
    def selected(date):
        result=local_snapshot(g,{T.original,T.correction},date,date,DATE)
        return {g.value(g.value(g.value(r,E.assertsContent),E.hasExpression),E.objectLiteral).toPython() for r in result['selected']}
    before=set(g)
    assert selected('2025-03-15')=={100}
    assert selected('2025-04-01')=={102}
    assert g.value(T.correction,E.supersedes)==T.original
    assert set(g)==before


def test_cq09_result_specific_conditions():
    g=fixture('science')
    for role,content,ctx,kind in [(B.a1,B.p1,S.result,E.NecessaryConditionRole),(B.a2,B.p2,S.result,E.NecessaryConditionRole),(B.a3,B.p3,S.spec1,E.AssumptionRole)]:
        g.add((content,RDF.type,E.Proposition)); g.add((role,RDF.type,E.ScientificRoleAssignment)); g.add((role,E.roleContent,content)); g.add((role,E.roleContext,ctx)); g.add((role,E.scientificRole,kind))
    science(g)
    assert {g.value(r,E.roleContent) for r in g.subjects(E.roleContext,S.result)}=={B.p1,B.p2}
    g.set((B.a1,E.roleContext,S.spec1))
    with pytest.raises(ProvenanceError): science(g)


def test_cq10_contribution_not_coauthorship():
    g=fixture('science','provenance','context','temporal')
    g.set((S.contribution,E.contributionAgent,P.author1)); g.set((S.contribution,E.contributionSource,P.s1)); g.add((P.s1,E.publicationTime,T.tJan2))
    science(g); provenance(g)
    authors={g.value(a,E.contributor) for a in g.objects(P.s1,E.hasContributor)}
    introducers={g.value(c,E.contributionAgent) for c in g.subjects(E.contributionKind,E.IntroductionContribution)}
    assert authors=={P.author1,P.author2} and introducers=={P.author1}
    assert g.value(P.s1,E.publicationTime)==T.tJan2


def test_cq18_publication_does_not_change_role():
    g=fixture('science','temporal')
    g.add((S.source,E.publicationTime,T.tJan2)); g.add((S.assertion,E.hasProvenance,B.prov)); g.add((B.prov,E.sourceVersion,S.source))
    science(g)
    assert g.value(S.role1,E.scientificRole)==E.AssumptionRole
    assert g.value(S.role1,E.roleContent)==S.p
    assert g.value(S.p,E.hasValidity) is None
    assert g.value(S.p,E.observationTime) is None


def test_cq30_math_component():
    g=fixture('science','inference')
    g.add((S.spec1,E.specificationComponent,I.obj))
    science(g); assert inference(g)==[]
    assert g.value(S.spec1,E.specificationComponent)==I.obj
    assert expression_key(g,I.obj)[0]==E.RealSort
    assert set(g.objects(I.obj,E.mathematicalExpressionRecordFreeSymbol))=={I.x}
    assert g.value(S.spec2,E.specificationComponent) is None


def test_cq33_limitation_and_application():
    g=fixture('science')
    g.add((B.limit,RDF.type,E.ScientificRoleAssignment)); g.add((B.limit,E.roleContent,S.p)); g.add((B.limit,E.scientificRole,E.LimitationRole)); g.add((B.limit,E.roleContext,S.spec2))
    science(g)
    assert g.value(S.application,E.usesSpecification)==S.spec2
    assert B.limit in set(g.subjects(E.roleContext,S.spec2))
    assert B.limit not in set(g.subjects(E.roleContext,S.spec1))


def test_cq37_estimate_context():
    g=fixture('inference'); assert inference(g)==[]
    p=g.value(I.estimate,E.estimateProcedure)
    assert (g.value(p,E.inferenceDataset),g.value(p,E.inferenceTarget),g.value(p,E.inferenceMethod))==(I.data,I.x,E.PointEstimation)
    assert g.value(g.value(I.estimate,E.estimateQuantity),E.quantityNumber)==Literal('0.25',datatype=XSD.decimal)
    g.set((p,E.inferenceMethod,E.IntervalEstimation)); assert inference(g)


def test_cq46_separate_assessments():
    g=fixture('context','temporal','provenance')
    for a,kind,target in [(B.stat,E.StatisticalUncertainty,C.prop),(B.reliability,E.SourceReliability,P.s1)]:
        for pred,obj in [(RDF.type,E.EvidenceAssessment),(E.assessmentKind,kind),(E.assessmentTarget,target),(E.assessor,P.reviewer1),(E.assessmentMethod,P.method),(E.assessmentConclusion,E.Inconclusive),(E.hasEvidence,P.ev1)]: g.add((a,pred,obj))
    g.set((P.eval3,E.assessmentValue,Literal('0.98',datatype=XSD.decimal)))
    provenance(g)
    assert g.value(P.eval3,E.assessmentTarget)==P.extract
    assert g.value(B.stat,E.assessmentTarget)==C.prop
    assert g.value(B.reliability,E.assessmentValue) is None
    g.set((P.eval3,E.assessmentTarget,C.prop))
    with pytest.raises(ProvenanceError): provenance(g)


def test_cq78_equal_labels_do_not_merge():
    g=fixture('science')
    for s in (S.spec1,S.spec2): g.add((s,RDFS.label,Literal('Same model name')))
    g.remove((S.comparison,None,None)); science(g)
    assert set(g.subjects(E.specifiesModel,S.model))=={S.spec1,S.spec2}
    assert S.role1 in set(g.subjects(E.roleContext,S.spec1))
    assert S.role1 not in set(g.subjects(E.roleContext,S.spec2))
    assert (S.spec1,OWL.sameAs,S.spec2) not in g
    assert not list(g.subjects(E.comparisonKind,E.RelaxationComparison))


@pytest.mark.parametrize('lexical,datatype',[('01',XSD.integer),('+01',XSD.integer),('1.00',XSD.decimal),('1E+02',XSD.double),('1',XSD.boolean)])
def test_cq51_lossless_turtle_export(lexical,datatype):
    g=fixture('context'); n=BNode(); g.add((B.record,B.child,n)); g.add((n,B.value,Literal(lexical,datatype=datatype,normalize=False)))
    g.add((n,B.value,Literal('1',datatype=XSD.integer,normalize=False)))
    g.add((n,B.text,Literal('quoted "text"\nline',lang='en')))
    old=rdflib.NORMALIZE_LITERALS
    try:
        out=export_turtle(g)
        assert rdflib.NORMALIZE_LITERALS==old
        rdflib.NORMALIZE_LITERALS=False
        assert isomorphic(g,Graph().parse(data=out,format='turtle'))
    finally: rdflib.NORMALIZE_LITERALS=old


def test_batch5_ledger():
    rows=json.loads((ROOT/'docs/validation/competency-ledger.json').read_text())['questions']
    linked=[q for q in rows if q.get('batch5')]
    assert len(linked)==10
    for q in linked:
        assert q['status']=='PARTIAL_CONTRACT'
        assert callable(globals()[q['batch5']['test']])
