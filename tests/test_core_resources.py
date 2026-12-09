import json
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, Literal
from scripts.validate_core_resources import E, ROOT, MODULE, resources_closure, schema_graph, validate
from scripts.validate_core_agents import agents_closure
from scripts.validate_expressions import parse
from scripts.dependency_lock import verify
F=Namespace(str(E)+'fixture/core/resources/')
def data(): return parse(ROOT/'tests/fixtures/core_resources_positive.ttl')

def test_resources_closure():
    base=verify(ROOT); core=resources_closure(); agents=agents_closure()
    assert len(core['modules'])==6
    assert set(core['modules'])-set(base['modules'])=={str(E['ontology/core/resources'])}
    assert set(core['modules']) & set(agents['modules'])==set(base['modules'])

def test_resources_registry():
    g=parse(ROOT/MODULE); rows=json.loads((ROOT/'registry/core/resources-terms.json').read_text())['terms']
    ids={URIRef(x['iri']) for x in rows}; assert len(ids)==len(rows)==19
    assert ids=={s for k in (OWL.Class,OWL.ObjectProperty,OWL.NamedIndividual) for s in g.subjects(RDF.type,k)}
    for x in agents_closure()['modules'].values(): assert not ids & set(parse(ROOT/x['path']).subjects())
    for row in rows:
        n=URIRef(row['iri']); assert str(g.value(n,RDFS.comment))==row['definition']; assert str(g.value(n,RDFS.label))==row['label']

def test_ecq009_machine_licence_service():
    g=data();validate(g)
    rows=g.query('PREFIX e: <https://w3id.org/effo/> SELECT ?machine ?licence ?service WHERE { ?licence e:entitlementResource ?machine . ?use e:usedResource ?machine ; e:resourceUseOccurrence ?service . ?service a e:ServiceProvision . }')
    assert set(map(tuple,rows))=={(F.machine,F.licence,F.service)}
    assert len({F.machine,F.licence,F.service})==3

def test_resource_multiple_uses():
    g=data();validate(g)
    assert set(g.subjects(E.usedResource,F.machine))=={F.use,F.otherUse}
    assert g.value(F.use,E.resourceUseKind)!=g.value(F.otherUse,E.resourceUseKind)

@pytest.mark.parametrize('defect',['missing','duplicate','literal','untyped','wrong_kind','collision','self','bad_time','fake_subclass','wrong_resource','service_description','material_quantity'])
def test_resource_rejects(defect):
    g=data()
    if defect=='missing':g.remove((F.use,E.usedResource,None))
    elif defect=='duplicate':g.add((F.use,E.usedResource,F.other))
    elif defect=='literal':g.set((F.use,E.usedResource,Literal('machine')))
    elif defect=='untyped':g.remove((F.use,RDF.type,None))
    elif defect=='wrong_kind':g.set((F.use,E.resourceUseKind,F.unknown))
    elif defect=='collision':g.add((F.machine,RDF.type,E.ResourceEntitlement))
    elif defect=='self':g.set((F.licence,E.entitlementResource,F.licence));g.add((F.licence,RDF.type,E.EconomicResource))
    elif defect=='bad_time':g.set((F.unknown,E.qualificationState,E.NotApplicable))
    elif defect=='fake_subclass':g.set((F.machine,RDF.type,F.fake));g.add((F.fake,RDFS.subClassOf,E.EconomicResource))
    elif defect=='wrong_resource':g.set((F.use,E.usedResource,F.description))
    elif defect=='service_description':g.add((F.service,RDF.type,E.CommoditySpecification))
    elif defect=='material_quantity':g.add((F.machine,RDF.type,E.QuantityValue))
    with pytest.raises(ValueError):validate(g)

@pytest.mark.parametrize('defect',['none','missing','untyped','wrong_kind','collision'])
def test_resource_shacl(defect):
    pyshacl=pytest.importorskip('pyshacl');g=data()
    if defect=='missing':g.remove((F.use,E.usedResource,None))
    elif defect=='untyped':g.remove((F.use,RDF.type,None))
    elif defect=='wrong_kind':g.set((F.use,E.resourceUseKind,F.unknown))
    elif defect=='collision':g.add((F.machine,RDF.type,E.ResourceEntitlement))
    conforms,_,_=pyshacl.validate(g+schema_graph(),shacl_graph=parse(ROOT/'constraints/core/resources.ttl'),inference='none')
    assert conforms==(defect=='none')
