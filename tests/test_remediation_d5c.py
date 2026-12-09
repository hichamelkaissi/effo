"""D5c explicit-record regression controls; no OWL entailment claims."""
from pathlib import Path
import sys
import pytest
from rdflib import RDF, Namespace, Literal, XSD
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_expressions import parse
from validate_temporal import E, DATE, TemporalError, validate_temporal_graph, availability
from validate_science import validate, ProvenanceError
T=Namespace(str(E)+'fixture/temporal/')
S=Namespace(str(E)+'fixture/science/')
def temporal(): return parse(ROOT/'tests/fixtures/temporal_positive.ttl')
def science(): return parse(ROOT/'tests/fixtures/science_positive.ttl')

@pytest.mark.parametrize('triples',[
    [(T.detached,RDF.type,E.TemporalEndpoint)],
    [(T.detached,E.endpointMode,E.Unknown)],
    [(T.detached,RDF.type,E.TemporalEndpoint),(T.detached,E.endpointMode,E.Exact),(T.detached,E.endpointValue,Literal('2025-02-30',datatype=XSD.date,normalize=False))],
    [(T.detached,E.temporalKind,E.Instant)],
    [(T.detached,RDF.type,E.AvailabilityRecord)],
    [(T.detached,E.audience,T.public)],
    [(T.detached,E.hasAvailability,T.pubAvail)],
])
def test_temporal_detached_invalid(triples):
    g=temporal()
    for t in triples: g.add(t)
    with pytest.raises(TemporalError): validate_temporal_graph(g)

@pytest.mark.parametrize('prop,val',[(E.availabilityEvidence,Literal('not an IRI')),(E.availabilityTime,T.year)])
def test_availability_bad_fields(prop,val):
    g=temporal(); g.set((T.pubAvail,prop,val))
    with pytest.raises(TemporalError): availability(g,T.report,T.public,'2025-01-06',DATE)
    with pytest.raises(TemporalError): validate_temporal_graph(g)

def test_invalid_empty_cutoff():
    with pytest.raises(TemporalError): availability(temporal(),T.absent,T.public,'invalid',DATE)

def test_missing_evidence_query_vs_validation():
    g=temporal(); g.remove((T.pubAvail,E.availabilityEvidence,None))
    assert availability(g,T.report,T.public,'2025-01-06',DATE)=='Indeterminate'
    with pytest.raises(TemporalError): validate_temporal_graph(g)

def test_valid_detached_endpoint_preserved():
    g=temporal(); g.add((T.detached,RDF.type,E.TemporalEndpoint)); g.add((T.detached,E.endpointMode,E.Unknown))
    before=set(g); assert T.year in validate_temporal_graph(g); assert set(g)==before

@pytest.mark.parametrize('prop',[E.scientificRole,E.roleContent,E.roleContext])
def test_untyped_scientific_role(prop):
    g=science(); g.add((S.detached,prop,S.unclassified))
    with pytest.raises(ProvenanceError): validate(g)

def test_typed_incomplete_scientific_role():
    g=science(); g.add((S.detached,RDF.type,E.ScientificRoleAssignment))
    with pytest.raises(ProvenanceError): validate(g)

def test_contextual_role_not_propagated():
    g=science(); before=set(g); validate(g)
    assert set(g.subjects(E.roleContent,S.p))=={S.role1,S.role2}
    assert g.value(S.role1,E.roleContext)==S.spec1
    assert g.value(S.role2,E.roleContext)==S.study
    assert set(g)==before
