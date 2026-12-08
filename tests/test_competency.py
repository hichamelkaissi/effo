"""Explicit retrieval contracts; these do not certify full competency questions."""
from collections import Counter
from pathlib import Path
import json
import pytest
from rdflib import Graph, URIRef, Literal
ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/'tests/competency/contracts.json').read_text())

def term(value):
    if value is None: return None
    if 'iri' in value: return URIRef(value['iri'])
    return Literal(value['literal'],lang=value.get('language'),datatype=URIRef(value['datatype']) if value.get('datatype') else None)

@pytest.mark.parametrize('case',CASES,ids=[c['case_id'] for c in CASES])
def test_retrieval_contract(case):
    g=Graph()
    for file in case['fixtures']: g.parse(ROOT/file,format='turtle')
    result=[tuple(row) for row in g.query(case['query'])]
    expected=[tuple(term(v) for v in row) for row in case['expected']]
    compare={'set':set,'bag':Counter,'ordered':list}[case['comparison']]
    assert compare(result)==compare(expected)

def test_ledger_tracks_original_scope_and_contracts():
    original=json.loads((ROOT/'docs/specifications/competency_manifest.json').read_text())['questions']
    ledger=json.loads((ROOT/'docs/validation/competency-ledger.json').read_text())['questions']
    assert len(ledger)==len(original)==83
    assert [(q['id'],q['profile'],q['requirements']) for q in ledger]==[(q['id'],q['profile'],q['requirements']) for q in original]
    assert len({c['case_id'] for c in CASES})==len(CASES)
    for q in ledger:
        assert q['executable_cases']==[c['case_id'] for c in CASES if c['id']==q['id']]
        assert q['status']!='PASSED'
    assert all(c['id'] in {q['id'] for q in ledger} for c in CASES)

# Separate algorithm contracts: explicit fixture selection, no logical entailment.
from scripts.validate_temporal import DATE, read_extent, membership, availability, local_snapshot
from scripts.validate_expressions import parse
from rdflib import Namespace
T=Namespace('https://w3id.org/effo/fixture/temporal/')

def temporal():
    return parse(ROOT/'tests/fixtures/temporal_positive.ttl')

@pytest.mark.parametrize('day,expected',[('2024-12-31','DefiniteInside'),('2025-01-01','DefiniteOutside')],ids=['CQ-02-boundary-before','CQ-02-boundary-at-end'])
def test_cq02_boundary(day,expected):
    assert membership(read_extent(temporal(),T.year),day,DATE)==expected

@pytest.mark.parametrize('audience,expected',[(T.regulator,'DefiniteAvailable'),(T.public,'DefiniteUnavailable'),(T.other,'Indeterminate')],ids=['CQ-75-regulator','CQ-75-public','CQ-75-unknown'])
def test_cq75_audience(audience,expected):
    assert availability(temporal(),T.report,audience,'2025-01-03',DATE)==expected

@pytest.mark.parametrize('record_cutoff,expected',[('2025-03-15',T.original),('2025-04-02',T.correction)],ids=['CQ-77-before-recording','CQ-77-after-recording'])
def test_cq77_snapshot(record_cutoff,expected):
    g=temporal(); before=set(g)
    assert local_snapshot(g,[T.original,T.correction],record_cutoff,'2025-03-15',DATE)['selected']=={expected}
    assert set(g)==before
