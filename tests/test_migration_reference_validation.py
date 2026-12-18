"""Historical and live reference controls for the semantic naming migration."""
import json
from pathlib import Path
import pytest
from rdflib import URIRef
from scripts.ontology_consolidation_v1 import (
    REGISTRY, canonical_iri, git_blob, historical_bytes, migrated_version,
    verify_migration,
)

NS = 'https://w3id.org/effo/'
ROOT = Path(__file__).resolve().parents[1]


def test_only_reviewed_reference_is_translated():
    assert canonical_iri(ROOT, NS + 'iefFlowOrigin') == URIRef(NS + 'describedFlowOrigin')
    assert canonical_iri(ROOT, NS + 'unknownFuturePredicate') == URIRef(NS + 'unknownFuturePredicate')
    v = NS + 'ontology/context/0.1.0-alpha.12'
    current = URIRef(NS + 'ontology/context/0.1.0-alpha.16')
    assert migrated_version(ROOT, v) == current
    assert migrated_version(ROOT, NS + 'ontology/context/0.1.0-alpha.15') == current
    assert migrated_version(ROOT, v + '-unreviewed') == URIRef(v + '-unreviewed')


def test_exact_historical_and_live_bytes_remain_independently_checked(tmp_path):
    live, archive = b'new\n', b'old\n'
    (tmp_path / 'live.ttl').write_bytes(live)
    (tmp_path / 'old.ttl.txt').write_bytes(archive)
    manifest = tmp_path / REGISTRY
    manifest.parent.mkdir(parents=True)
    row = {'path': 'live.ttl', 'historical': 'old.ttl.txt',
           'new_git_blob': git_blob(live), 'old_git_blob': git_blob(archive)}
    manifest.write_text(json.dumps({'entries': [row]}))
    assert historical_bytes(tmp_path, 'live.ttl') == archive
    assert len(verify_migration(tmp_path)) == 1
    (tmp_path / 'live.ttl').write_bytes(b'unauthorised live change')
    assert historical_bytes(tmp_path, 'live.ttl') == b'unauthorised live change'
    with pytest.raises(ValueError, match='Unapproved migration bytes'):
        verify_migration(tmp_path)
    (tmp_path / 'live.ttl').write_bytes(live)
    (tmp_path / 'old.ttl.txt').write_bytes(b'unauthorised archive change')
    with pytest.raises(ValueError, match='Corrupt historical migration archive'):
        historical_bytes(tmp_path, 'live.ttl')
    (tmp_path / 'old.ttl.txt').write_bytes(archive)
    manifest.write_text(json.dumps({'entries': [row, row]}))
    with pytest.raises(ValueError, match='Ambiguous approved migration'):
        historical_bytes(tmp_path, 'live.ttl')


def test_conflicting_canonical_mapping_is_rejected(tmp_path):
    manifest = tmp_path / REGISTRY
    manifest.parent.mkdir(parents=True)
    manifest.write_text(json.dumps({'renamed_properties': [
        {'iri': NS + 'legacy', 'replacement': NS + 'first'},
        {'iri': NS + 'legacy', 'replacement': NS + 'second'},
    ]}))
    with pytest.raises(ValueError, match='Conflicting canonical migration'):
        canonical_iri(tmp_path, NS + 'legacy')
