from scripts.release_inventory import foundation_inventory
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import pytest
import rdflib
from rdflib import Graph, Literal, URIRef, XSD
from rdflib.compare import isomorphic
from scripts.strict_rdf import ingest_ntriples
from scripts.lossless_rdf import export_turtle
from scripts.dependency_lock import verify, resolve, LOCK, ENTRY
from scripts.release_inventory import ontology_inventory

ROOT = Path(__file__).resolve().parents[1]

@pytest.mark.parametrize('value,datatype', [('01','integer'),('+01','integer'),('1.00','decimal'),('1E+02','double'),('1','boolean')])
def test_lexical_ingestion(value,datatype):
    raw = f'<urn:s> <urn:p> "{value}"^^<{XSD}{datatype}> .\n'.encode()
    old = rdflib.NORMALIZE_LITERALS
    g = ingest_ntriples(raw)
    assert list(g.objects()) == [Literal(value,datatype=XSD[datatype],normalize=False)]
    assert rdflib.NORMALIZE_LITERALS == old
    assert isomorphic(g,ingest_ntriples(export_turtle(g).encode()))

@pytest.mark.parametrize('raw',[b'@prefix x: <urn:x:> .',b'<urn:s> <urn:p> 01 .',b'<urn:s> <urn:p> <urn:o> <urn:g> .',b'<urn:s> <urn:p> "\xff" .',b'<urn:s> <urn:p> "x" .\ninvalid'])
def test_unsupported_input_rejected(raw):
    with pytest.raises((ValueError,rdflib.exceptions.ParserError,rdflib.plugins.parsers.ntriples.ParseError)):
        ingest_ntriples(raw)


def test_parallel_ingestion_and_export():
    old=rdflib.NORMALIZE_LITERALS
    def job(i):
        lexical=f'00{i}'
        data=f'_:a <urn:p> "{lexical}"^^<{XSD.integer}> .\n_:a <urn:q> "caf\u00e9"@fr .'.encode()
        g=ingest_ntriples(data)
        assert isomorphic(g,ingest_ntriples(export_turtle(g).encode()))
        return str(next(g.objects(predicate=URIRef('urn:p'))))
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert list(pool.map(job,range(20)))==[f'00{i}' for i in range(20)]
    assert rdflib.NORMALIZE_LITERALS==old


def test_dependency_lock_matches_actual_closure():
    actual=verify(ROOT)
    assert len(actual['modules'])==5 and actual['external_imports']==[]
    for entry in actual['modules'].values():
        for dep in entry['resolved_imports']:
            target=actual['modules'][dep['ontology']]
            assert (dep['version'],dep['sha256'])==(target['version'],target['sha256'])

@pytest.mark.parametrize('defect',['external','cycle','unreachable','duplicate_version'])
def test_invalid_dependency_closure(defect):
    entries=foundation_inventory(ROOT)
    if defect=='external': entries[ENTRY]['imports']=['urn:unreviewed']
    elif defect=='cycle': entries[ENTRY]['imports'].append(ENTRY)
    elif defect=='unreachable': entries[ENTRY]['imports']=[]
    else: entries[ENTRY]['version']=next(v['version'] for k,v in entries.items() if k!=ENTRY)
    with pytest.raises(ValueError): resolve(entries)


def test_lock_detects_changed_bytes(tmp_path):
    import shutil
    shutil.copytree(ROOT/'ontology',tmp_path/'ontology')
    target=tmp_path/LOCK; target.parent.mkdir(parents=True)
    shutil.copyfile(ROOT/LOCK,target)
    verify(tmp_path)
    with (tmp_path/'ontology/effo.ttl').open('a') as f: f.write('\n# changed bytes\n')
    with pytest.raises(ValueError,match='lock mismatch'): verify(tmp_path)

@pytest.mark.parametrize('raw',[br'<urn:s> <urn:p> "a\q" .',br'<urn:s> <urn:p> "a\u00G0" .',br'<urn:s> <urn:p> "a\uD800" .',br'<urn:s\q> <urn:p> <urn:o> .'])
def test_invalid_escapes_rejected(raw):
    with pytest.raises(ValueError): ingest_ntriples(raw)


def test_valid_escapes_and_unicode():
    g=ingest_ntriples(br'<urn:s> <urn:p> "a\n\u00e9\\q" .')
    assert str(next(g.objects()))=='a\n\u00e9\\q'
    assert isomorphic(g,ingest_ntriples(export_turtle(g).encode()))
