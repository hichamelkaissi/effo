from scripts.release_inventory import foundation_paths
"""Integrated TMP-01--05 acceptance fixtures; no assertion-to-fact projection."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, Literal, URIRef, RDF, OWL, XSD
from scripts.validate_expressions import parse, validate as expressions
from scripts.validate_provenance import validate as provenance
from scripts.validate_temporal import (E, DATE, INSTANT, TemporalError, validate_temporal_graph,
    read_extent, membership, cutoff, availability, local_snapshot, value)
ROOT=Path(__file__).resolve().parents[1]
B=Namespace(str(E)+'fixture/b2/')
F=Namespace(str(E)+'fixture/')

def graph(): return parse(ROOT/'tests/fixtures/foundation_b2.ttl')

def registry():
    g=parse(ROOT/'tests/fixtures/predicate_registry.ttl')
    g.add((B.integerSignature,RDF.type,E.ArgumentSignature))
    g.add((B.integerSignature,E.signatureKind,E.DatatypeConstraint))
    g.add((B.integerSignature,E.signatureTargetIRI,Literal(str(XSD.integer),datatype=XSD.anyURI)))
    for d,p in [(B.gdpDesignator,B.reportedGDP),(B.identityDesignator,B.syntheticIdentityValue)]:
        for t in [(p,RDF.type,OWL.DatatypeProperty),(d,RDF.type,E.RelationDesignator),(d,E.predicateIRI,Literal(str(p),datatype=XSD.anyURI)),(d,E.predicateMode,E.DataMode),(d,E.direction,E.Forward),(d,E.registryVersion,F.v1),(d,E.subjectSignature,F.resource),(d,E.objectSignature,B.integerSignature)]: g.add(t)
    return g

def schema():
    g=Graph()
    for p in foundation_paths(ROOT): g+=parse(p)
    return g

def test_b2_integrated_profile():
    g=graph(); before=set(g)
    validate_temporal_graph(g); provenance(g); expressions(registry(),g,schema())
    assert set(g)==before
    assert not list(g.triples((B.bank,F.hasRating,None)))
    assert not list(g.triples((B.gdpObservation,B.reportedGDP,None)))

@pytest.mark.parametrize('day,expected',[('2024-12-31',F.AAA),('2025-01-01',F.AA),('2025-12-31',F.AA),('2026-01-01',None)])
def test_b2_rating_boundary(day,expected):
    g=graph()
    rows=g.query('''PREFIX e: <https://w3id.org/effo/> PREFIX b: <https://w3id.org/effo/fixture/b2/> SELECT ?rating ?valid WHERE { ?p e:hasExpression ?atom ; e:hasValidity ?valid . ?atom e:subjectResource b:bank ; e:objectResource ?rating . }''')
    selected={r.rating for r in rows if membership(read_extent(g,r.valid),day,DATE)=='DefiniteInside'}
    assert selected==({expected} if expected else set())
    assert membership(read_extent(g,g.value(B.ratingChange,E.observationTime)),day,DATE)==('DefiniteInside' if day=='2025-01-01' else 'DefiniteOutside')

@pytest.mark.parametrize('audience,day,status',[(B.public,'2025-01-02','DefiniteUnavailable'),(B.regulator,'2025-01-02','DefiniteAvailable'),(B.public,'2025-01-03','DefiniteUnavailable'),(B.public,'2025-01-05','DefiniteAvailable'),(B.other,'2025-01-05','Indeterminate')])
def test_b2_audience_cutoffs(audience,day,status):
    g=graph(); assert availability(g,B.aaSource,audience,day,DATE)==status
    assert membership(read_extent(g,B.newYear),day,DATE)=='DefiniteInside'

def test_b2_six_independent_axes():
    g=graph()
    rows=list(g.query('''PREFIX e: <https://w3id.org/effo/> PREFIX b: <https://w3id.org/effo/fixture/b2/> SELECT ?valid ?observed ?reference ?published ?available ?recorded WHERE { b:axisRecord e:assertsContent ?p ; e:recordingTime ?recorded ; e:hasProvenance/e:sourceVersion ?s . ?p e:hasValidity ?valid ; e:hasExpression/e:subjectResource ?observation . ?observation e:observationTime ?observed ; e:referencePeriod ?reference . ?s e:publicationTime ?published ; e:hasAvailability ?a . ?a e:audience b:public ; e:availabilityTime ?available . }'''))
    assert [tuple(r) for r in rows]==[(B.oldYear,B.feb1,B.oldYear,B.mar1,B.mar5,B.apr1)]
    # Validity and reference period may coincide without conflating the predicates.
    # Publication, public availability and local ingestion are distinct cutoffs.
    assert availability(g,B.axisSource,B.public,'2025-03-02',DATE)=='DefiniteUnavailable'
    assert availability(g,B.axisSource,B.public,'2025-03-05',DATE)=='DefiniteAvailable'
    assert local_snapshot(g,{B.axisRecord},'2025-03-05','2025-03-05',DATE)['selected']==set()
    assert local_snapshot(g,{B.axisRecord},'2025-04-01','2025-03-05',DATE)['selected']=={B.axisRecord}


def test_b2_revision_and_change():
    g=graph(); before=set(g); family={B.gdp100,B.gdp102}
    for rec,eff,expected,n in [('2025-03-15','2025-03-15',B.gdp100,100),('2025-04-02','2025-02-28',B.gdp100,100),('2025-04-02','2025-03-15',B.gdp102,102)]:
        assert local_snapshot(g,family,rec,eff,DATE)['selected']=={expected}
        p=g.value(expected,E.assertsContent); atom=g.value(p,E.hasExpression)
        assert g.value(atom,E.objectLiteral)==Literal(n)
        assert g.value(p,E.hasValidity)==B.oldYear
    assert (B.gdp102,E.supersedes,B.gdp100) in g
    assert (B.aa,E.supersedes,None) not in g
    assert set(g)==before

def test_b2_unknown_ongoing_unbounded_partial():
    g=graph(); validate_temporal_graph(g)
    assert g.value(B.ongoing,E.ongoingAsOf)==B.jan3
    assert g.value(B.unknown,E.ongoingAsOf) is None
    assert membership(read_extent(g,B.unknown),'2025-01-03',DATE)=='Indeterminate'
    assert membership(read_extent(g,B.ongoing),'2025-01-03',DATE)=='Indeterminate'
    assert membership(read_extent(g,B.unbounded),'2025-01-03',DATE)=='DefiniteInside'
    assert cutoff(read_extent(g,B.partial),'2025-01-15',DATE)=='PossibleAvailable'
    assert cutoff(read_extent(g,B.partial),'2025-01-31',DATE)=='DefiniteAvailable'
    assert value('2025-01-01T00:00:00.123456789Z',INSTANT)==value('2025-01-01T01:00:00.123456789+01:00',INSTANT)

def test_b2_atemporal_publication():
    g=graph(); provenance(g); before=set(g)
    assert g.value(B.theoremSource,E.publicationTime)==B.pub2001
    assert membership(read_extent(g,g.value(B.theoremProp,E.hasValidity)),'2001-06-01',DATE)=='NotApplicable'
    assert (B.na,E.startEndpoint,None) not in g
    assert set(g)==before

@pytest.mark.parametrize('bad',['urn:bad:%GG','https://[invalid','urn:bad:\x7f'])
def test_b2_invalid_audience(bad):
    g=graph(); n=URIRef(bad)
    with pytest.raises(TemporalError): availability(g,B.aaSource,n,'2025-01-03',DATE)
    g.set((B.aapublicAvailability,E.audience,n))
    with pytest.raises(TemporalError): validate_temporal_graph(g)

@pytest.mark.parametrize('negative',[False,True])
def test_b2_temporal_shapes(negative):
    pyshacl=pytest.importorskip('pyshacl'); g=graph()
    if negative: g.add((B.na,E.startEndpoint,B.y25Point))
    conforms,_,_=pyshacl.validate(g,shacl_graph=parse(ROOT/'constraints/temporal.ttl'))
    assert conforms is (not negative)
