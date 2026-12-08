from pathlib import Path
import sys
import itertools
import pytest
from rdflib import Namespace, RDF, Literal, XSD
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_temporal import E, DATE, INSTANT, Endpoint, Extent, TemporalError, value, membership, cutoff, read_extent, availability, local_snapshot
from validate_expressions import parse
F=Namespace('https://w3id.org/effo/fixture/temporal/')

def exact(x): return Endpoint('Exact',x)
def interval(a,b,d=DATE): return Extent('Specified',d,'Interval',a,b)
def instant(a,d=DATE): return Extent('Specified',d,'Instant',a)
def graph(): return parse(ROOT/'tests/fixtures/temporal_positive.ttl')
@pytest.mark.parametrize('day,expected',[('2023-12-31','DefiniteOutside'),('2024-01-01','DefiniteInside'),('2024-12-31','DefiniteInside'),('2025-01-01','DefiniteOutside')])
def test_half_open(day,expected): assert membership(read_extent(graph(),F.year),day,DATE)==expected

def test_offsets_and_precision():
    a='2025-01-01T00:00:00.123456789012Z'; b='2025-01-01T01:00:00.123456789012+01:00'; c='2025-01-01T00:00:00.123456789013Z'
    assert value(a,INSTANT)==value(b,INSTANT)<value(c,INSTANT)
    assert membership(instant(exact(a),INSTANT),b,INSTANT)=='DefiniteInside'
    assert membership(instant(exact(a),INSTANT),c,INSTANT)=='DefiniteOutside'
@pytest.mark.parametrize('s,d',[('2025-02-29',DATE),('2025-01-01Z',DATE),('0000-01-01',DATE),('2025-01-01T00:00:00',INSTANT),('2025-01-01T00:00:60Z',INSTANT),('2025-01-01T00:00:00+14:01',INSTANT),('0001-01-01T00:00:00+01:00',INSTANT),('9999-12-31T23:59:59-01:00',INSTANT)])
def test_rejected_lexical(s,d):
    with pytest.raises(TemporalError): value(s,d)

def test_unknown_and_unbounded():
    a=exact('2025-01-02')
    assert membership(interval(a,Endpoint('Unknown')),'2025-01-01',DATE)=='DefiniteOutside'
    assert membership(interval(a,Endpoint('Unknown')),'2025-01-02',DATE)=='Indeterminate'
    assert membership(interval(a,Endpoint('Unbounded')),'2025-01-02',DATE)=='DefiniteInside'
    assert membership(interval(Endpoint('Unbounded'),a),'2025-01-01',DATE)=='DefiniteInside'
    assert membership(Extent('Unknown'),'2025-01-01',DATE)=='Indeterminate'
    assert membership(Extent('NotApplicable'),'2025-01-01',DATE)=='NotApplicable'
    assert membership(interval(exact('2025-01-02'),a),'2025-01-02',DATE)=='Invalid'
    assert membership(instant(a),'2025-01-02T00:00:00Z',INSTANT)=='Indeterminate'

def test_imprecise_cutoff():
    a=instant(Endpoint('Imprecise','2025-01-02','2025-01-04'))
    assert [cutoff(a,t,DATE) for t in ('2025-01-01','2025-01-03','2025-01-04')]==['DefiniteUnavailable','PossibleAvailable','DefiniteAvailable']

def test_exhaustive_small_date_intervals():
    days=[f'2025-01-0{i}' for i in range(1,6)]
    ranges=[(a,b) for a in range(5) for b in range(a,5)]
    for (a,b),(c,d),t in itertools.product(ranges,ranges,range(5)):
        pairs=[(x,y) for x in range(a,b+1) for y in range(c,d+1) if x<y]
        results=[x<=t<y for x,y in pairs]
        expected='Invalid' if not results else 'DefiniteInside' if all(results) else 'PossibleInside' if any(results) else 'DefiniteOutside'
        assert membership(interval(Endpoint('Imprecise',days[a],days[b]),Endpoint('Imprecise',days[c],days[d])),days[t],DATE)==expected

def test_audience():
    g=graph(); assert availability(g,F.report,F.regulator,'2025-01-03',DATE)=='DefiniteAvailable'
    assert availability(g,F.report,F.public,'2025-01-03',DATE)=='DefiniteUnavailable'
    assert availability(g,F.report,F.other,'2025-01-03',DATE)=='Indeterminate'
    g.remove((F.pubAvail,E.availabilityEvidence,None))
    assert availability(g,F.report,F.public,'2025-01-06',DATE)=='Indeterminate'

def test_axes_separate():
    g=graph(); assert g.value(F.observation,E.referencePeriod)==F.year
    assert g.value(F.observation,E.observationTime)==F.tFeb1
    assert g.value(F.observationSource,E.publicationTime)==F.tMar1
    assert g.value(F.observationRecord,E.recordingTime)==F.tApr1
    assert membership(read_extent(g,F.atemporal),'2025-01-01',DATE)=='NotApplicable'

def test_revision():
    g=graph(); family=[F.original,F.correction]
    assert local_snapshot(g,family,'2025-03-15','2025-03-15',DATE)['selected']=={F.original}
    assert local_snapshot(g,family,'2025-04-02','2025-03-15',DATE)['selected']=={F.correction}
    assert local_snapshot(g,family,'2025-04-02','2025-02-15',DATE)['selected']=={F.original}
    assert (F.original,RDF.type,E.AssertionRecord) in g
    g.remove((F.revision,E.revisionEffectiveTime,None))
    r=local_snapshot(g,family,'2025-04-02','2025-03-15',DATE)
    assert r['selected']=={F.original} and r['uncertain']=={F.correction}

def test_branches_and_cycle():
    g=graph(); g.add((F.alternative,RDF.type,E.AssertionRecord)); g.add((F.alternative,E.recordingTime,F.tApr1)); g.add((F.alternative,E.supersedes,F.original)); g.add((F.alternative,E.revisionActivity,F.revision))
    family=[F.original,F.correction,F.alternative]
    r=local_snapshot(g,family,'2025-04-02','2025-03-15',DATE)
    assert r['contested']=={F.correction,F.alternative}
    g.add((F.original,E.supersedes,F.correction))
    with pytest.raises(TemporalError): local_snapshot(g,family,'2025-04-02','2025-03-15',DATE)

def test_malformed_graph():
    g=graph(); g.add((F.jan24,E.latestValue,Literal('2024-02-01',datatype=XSD.date)))
    with pytest.raises(TemporalError): read_extent(g,F.year)

def test_audience_snapshot():
    g=graph(); g.add((F.original,E.hasProvenance,F.prov1)); g.add((F.prov1,E.sourceVersion,F.report)); g.add((F.correction,E.hasProvenance,F.prov2)); g.add((F.prov2,E.sourceVersion,F.revisedReport)); g.add((F.revisedReport,E.hasAvailability,F.revisedAvail)); g.add((F.revisedAvail,RDF.type,E.AvailabilityRecord)); g.add((F.revisedAvail,E.audience,F.public)); g.add((F.revisedAvail,E.availabilityEvidence,F.publicationLog)); g.add((F.revisedAvail,E.availabilityTime,F.tApr1))
    family=[F.original,F.correction]
    assert local_snapshot(g,family,'2025-03-15','2025-03-15',DATE,audience=F.public)['selected']=={F.original}
    assert local_snapshot(g,family,'2025-04-02','2025-03-15',DATE,audience=F.public)['selected']=={F.correction}

@pytest.mark.parametrize('negative',[False,True])
def test_temporal_shacl(negative):
    pyshacl=pytest.importorskip('pyshacl')
    g=graph()
    if negative: g.add((F.jan24,E.latestValue,Literal('2024-02-01',datatype=XSD.date)))
    conforms,_,_=pyshacl.validate(g,shacl_graph=parse(ROOT/'constraints/temporal.ttl'))
    assert conforms is (not negative)

def test_fractional_graph_lexical():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as d:
        p=Path(d)/'precision.ttl'
        p.write_text('@prefix e: <https://w3id.org/effo/> . @prefix xsd: <http://www.w3.org/2001/XMLSchema#> . <urn:extent> a e:TemporalContext ; e:qualificationState e:Specified ; e:temporalDomain e:OffsetInstant ; e:temporalKind e:Instant ; e:startEndpoint <urn:point> . <urn:point> a e:TemporalEndpoint ; e:endpointMode e:Exact ; e:endpointValue "2025-01-01T00:00:00.123456789012Z"^^xsd:dateTime .')
        from rdflib import URIRef
        assert read_extent(parse(p),URIRef('urn:extent')).start.lower=='2025-01-01T00:00:00.123456789012Z'

def test_graph_validation_and_ongoing():
    from validate_temporal import validate_temporal_graph
    g=graph(); assert F.year in validate_temporal_graph(g)
    g.add((F.year,E.ongoingAsOf,F.tJan2))
    with pytest.raises(TemporalError): validate_temporal_graph(g)
    g.remove((F.year,E.ongoingAsOf,None))
    g.add((F.observation,E.observationTime,F.untyped))
    with pytest.raises(TemporalError): validate_temporal_graph(g)
