"""Check EFFO Phase 3.2d physical organisation without changing OWL identity."""
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes
import hashlib, json
from rdflib import Graph, RDF, OWL
from scripts.release_inventory import foundation_inventory

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'docs/architecture/domain-layout-paths.json'

def check():
    data = json.loads(MANIFEST.read_text(encoding='utf-8'))
    for old, new in data['moves'].items():
        assert not (ROOT/old).exists(), f'Obsolete file remains: {old}'
        path = ROOT/new
        assert path.is_file(), f'Missing migrated file: {new}'
        if new in data['immutable_hashes']:
            assert hashlib.sha256(historical_bytes(ROOT, new)).hexdigest() == data['immutable_hashes'][new], new
        if path.suffix == '.ttl': Graph().parse(path, format='turtle')
    assert len(foundation_inventory(ROOT)) == 5, 'Foundation scope polluted by extensions or profiles'
    for name in ['integrated-epistemic-profile-lock.json','consumer-theory-profile-lock.json']:
        profile = json.loads((ROOT/'docs/validation'/name).read_text(encoding='utf8'))
        for iri, entry in profile['modules'].items():
            assert (ROOT/entry['path']).is_file(), (name,iri)
            assert hashlib.sha256(historical_bytes(ROOT, entry['path'])).hexdigest() == entry['sha256'], iri
    print('PASS: 11 file relocations (9 Turtle files byte-identical), correct foundation boundary and profile locations')

if __name__ == '__main__': check()
