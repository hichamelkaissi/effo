"""Phase 4.1: edition-scoped national accounts, SHACL constraints and adversarial data."""
from pathlib import Path
import pytest
from rdflib import Graph, RDF, URIRef, Namespace, Literal, XSD, OWL, RDFS
from scripts.check_macroeconomics_national_accounts_profile import check
ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
T=Namespace('https://w3id.org/effo/fixture/macroeconomics-national-accounts/')
ONTO=ROOT/'ontology/domains/macroeconomics/national-accounts-foundations.ttl'
SHAPES=ROOT/'constraints/domains/macroeconomics/national-accounts-foundations.ttl'
FIXTURE=ROOT/'tests/fixtures/domains/macroeconomics_national_accounts_positive.ttl'

def fixture():return Graph().parse(FIXTURE,format='turtle')
def shapes():return Graph().parse(SHAPES,format='turtle')

def basic_check(g):
    """Conservative subset of authored SHACL used when pySHACL is unavailable."""
    from rdflib import SH
    s=shapes();o=Graph().parse(ONTO,format='turtle')
    def is_a(node,klass):
        types=list(g.objects(node,RDF.type))
        for typ in types:
            if typ==klass:return True
            visited=set();todo=[typ]
            while todo:
                t=todo.pop()
                if t in visited:continue
                visited.add(t)
                for parent in o.objects(t,RDFS.subClassOf):
                    if parent==klass:return True
                    todo.append(parent)
        return False
    def instances(klass):
        return [node for node in set(g.subjects(RDF.type,None)) if is_a(node,klass)]
    for shape in s.subjects(RDF.type,SH.NodeShape):
        target=s.value(shape,SH.targetClass)
        if target is None:continue
        for node in instances(target):
            for b in s.objects(shape,SH.property):
                p=s.value(b,SH.path)
                if p is None:continue
                vals=list(g.objects(node,p))
                mn=s.value(b,SH.minCount);mx=s.value(b,SH.maxCount)
                if mn is not None and len(vals)<int(mn):return False
                if mx is not None and len(vals)>int(mx):return False
                dt=s.value(b,SH.datatype)
                if dt and any(v.datatype!=dt for v in vals):return False
                klass=s.value(b,SH['class'])
                if klass and any(not is_a(v,klass) for v in vals):return False
                allowed=s.value(b,SH['in'])
                if allowed and any(v not in list(__import__('rdflib').collection.Collection(s,allowed)) for v in vals):return False
    # Model-edition, assessment and stock coherence rules authored as SHACL-SPARQL.
    for a in instances(E.NationalAccount):
        for f in g.objects(a,E.nationalAccountFramework):
            if not any((s,E.institutionalAccountingSectorFramework,f) in g for s in g.objects(a,E.nationalAccountSector)):return False
    for a in instances(E.ProductionAccount):
        for f in g.objects(a,E.nationalAccountFramework):
            if not any((s,E.institutionalAccountingSectorFramework,f) in g for s in g.objects(a,E.nationalAccountSector)):return False
    for a in g.subjects(RDF.type,E.InstitutionalAccountingUnit):
        for f in g.objects(a,E.institutionalAccountingUnitFramework):
            if not any((s,E.institutionalAccountingSectorFramework,f) in g for s in g.objects(a,E.institutionalAccountingUnitSector)):return False
    for a in g.subjects(RDF.type,E.NationalAccountingStock):
        f=g.value(a,E.nationalAccountingStockFramework);t=g.value(a,E.nationalAccountingStockInstant)
        for m in g.objects(a,E.nationalAccountingStockMeasure):
            if (m,E.statisticalMeasureFramework,f) not in g or (m,E.statisticalMeasureInstant,t) not in g:return False
        for s in g.objects(a,E.nationalAccountingStockHolder):
            if (s,E.institutionalAccountingSectorFramework,f) not in g:return False
    for a in instances(E.AccountingIdentityAssessment):
        for i in g.objects(a,E.accountingIdentityAssessmentIdentity):
            if (i,E.accountingIdentitySpecificationFramework,g.value(a,E.accountingIdentityAssessmentFramework)) not in g:return False
    for a in g.subjects(RDF.type,E.AccountingStandardCorrespondence):
        if g.value(a,E.accountingStandardCorrespondenceSource)==g.value(a,E.accountingStandardCorrespondenceTarget):return False
    for a in instances(E.StatisticalMeasure):
        if bool(list(g.objects(a,E.statisticalMeasurePeriod)))==bool(list(g.objects(a,E.statisticalMeasureInstant))):return False
    return True

def conforms(g):
    try:from pyshacl import validate
    except ImportError:return basic_check(g)
    result,_,_=validate(g,shacl_graph=shapes(),ont_graph=Graph().parse(ONTO,format='turtle'),advanced=True,inference='rdfs',abort_on_first=False)
    return bool(result)

def test_profile():
    graph = Graph().parse(ONTO, format='turtle')
    named_terms = {term for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
                   for term in graph.subjects(RDF.type, kind) if isinstance(term, URIRef)}
    assert check() == (31, len(named_terms))
def test_synthetic_positive():assert conforms(fixture())
def test_distinct_standard_versions():
    g=fixture()
    assert (T.sna2025,RDF.type,E.NationalAccountingFramework) in g
    assert (T.uk2026,RDF.type,E.NationalAccountingFramework) in g
    assert T.sna2025!=T.uk2026

def test_bad_measure_status_rejected():
    g=fixture();g.set((T.nominalOutput,E.statisticalMeasureMeasurementStatus,Literal('empirically-proven',datatype=XSD.string)))
    assert not conforms(g)

def test_missing_account_edition_rejected():
    g=fixture();g.remove((T.productAccount,E.nationalAccountFramework,None));assert not conforms(g)

def test_wrong_sector_edition_rejected():
    g=fixture();g.set((T.productAccount,E.nationalAccountFramework,T.sna2025));assert not conforms(g)

def test_wrong_institutional_unit_sector_rejected():
    g=fixture();g.set((T.household,E.institutionalAccountingUnitFramework,T.sna2025));assert not conforms(g)

def test_stock_flow_date_type_rejected():
    g=fixture();g.add((T.assetsMeasure,E.statisticalMeasurePeriod,T.period));assert not conforms(g)

def test_stock_measure_wrong_framework_rejected():
    g=fixture();g.set((T.assetsMeasure,E.statisticalMeasureFramework,T.sna2025));assert not conforms(g)

def test_identity_cross_standard_rejected():
    g=fixture();g.set((T.assessment,E.accountingIdentityAssessmentFramework,T.sna2025));assert not conforms(g)

def test_self_correspondence_rejected():
    g=fixture();g.set((T.correspondence,E.accountingStandardCorrespondenceTarget,T.sna2025));assert not conforms(g)

def test_measure_requires_unit():
    g=fixture();g.remove((T.nominalOutput,E.statisticalMeasureUnit,None));assert not conforms(g)

def test_measure_requires_time():
    g=fixture();g.remove((T.nominalOutput,E.statisticalMeasurePeriod,None));assert not conforms(g)

def test_owl_metadata_no_missing_term_definitions():
    g=Graph().parse(ONTO,format='turtle')
    for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
        for u in g.subjects(RDF.type,typ):
            if isinstance(u, URIRef):
                assert g.value(u,RDFS.label) and g.value(u,RDFS.comment)

    domain = g.value(E.statisticalReferenceLabel, RDFS.domain, any=False)
    members = g.value(domain, OWL.unionOf, any=False)
    assert set(g.items(members)) == {E.StatisticalReferenceInstant, E.StatisticalReferencePeriod}

@pytest.mark.skipif(__import__('importlib').util.find_spec('pyshacl') is None, reason='pySHACL not installed locally')
def test_actual_pyshacl():
    from pyshacl import validate
    passed,_,report=validate(fixture(),shacl_graph=shapes(),ont_graph=Graph().parse(ONTO,format='turtle'),advanced=True,inference='rdfs')
    assert passed, report
    assert passed
