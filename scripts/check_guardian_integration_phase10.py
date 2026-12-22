"""Audit the opt-in Guardian Phase 5-10 integration and immutable source boundary.

A passing audit means file identity and declarative review-policy integrity, NOT
that any source, financial proposition, causal mechanism or release is trusted.
"""
from hashlib import sha256
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_asset_path, historical_bytes

from rdflib import Graph, OWL, RDF, SH, URIRef

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = 'registry/governance/guardian-final-integration-phase10.json'
HISTORICAL_LOCK = 'docs/validation/epistemic-guardian-profile-lock.json'
HISTORICAL_GUARDIAN = 'ontology/extensions/epistemology/epistemic-guardian.ttl'
GUARDIAN_IRI = 'https://w3id.org/effo/ontology/epistemic-guardian'
PREDECESSOR_REGISTRIES = {
    '5': 'guardian-evidence-review-policy-phase5.json',
    '6': 'guardian-reassessment-accountability-phase6.json',
    '7': 'guardian-decision-consequences-phase7.json',
    '8': 'guardian-causal-identification-phase8.json',
    '9': 'guardian-network-transmission-phase9.json',
}
FORBIDDEN = (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass,
             OWL.equivalentProperty, OWL.propertyChainAxiom)


def require(condition, message):
    if not condition:
        raise ValueError('Guardian Phase 10: ' + message)


def checked_file(root, relative, expected_sha):
    """Only repository-local, non-symlink paths may satisfy a locked input."""
    path = Path(relative)
    require(bool(relative) and not path.is_absolute() and '..' not in path.parts,
            'invalid relative path: ' + relative)
    file = historical_asset_path(root, path)
    require(file.is_file() and not file.is_symlink(), 'missing or symbolic-link input: ' + relative)
    require(file.resolve().is_relative_to(root), 'file escapes repository: ' + relative)
    raw = historical_bytes(root, relative)
    require(sha256(raw).hexdigest() == expected_sha, 'source fingerprint mismatch: ' + relative)
    return raw


def audit_profile(root, phase, record):
    shape = Graph().parse(root / record['shapes'], format='turtle')
    require(not any(any(shape.triples((None, p, None))) for p in FORBIDDEN),
            f'phase {phase} contains generative or equivalence axiom')
    require(not list(shape.triples((None, RDF.type, OWL.Class))),
            f'phase {phase} declares a global OWL class')
    targets = list(shape.objects(None, SH.targetClass))
    require(targets and all(str(t).startswith('urn:effo:guardian-')
                            for t in targets), f'phase {phase} has non-local SHACL targets')
    queries = [str(q) for q in shape.objects(None, SH.select)]
    require(len(queries) == record['select_controls'], f'phase {phase} control count changed')
    for query in queries:
        upper = query.upper()
        require('$this' in query and 'SELECT ' in upper and
                not any(word in upper for word in ('CONSTRUCT ', 'INSERT ', 'DELETE ',
                                                     'DROP ', 'CREATE ')),
                f'phase {phase} contains a non-select or unbound focus query')
    return len(queries)


def check(root=ROOT):
    root = Path(root).resolve()
    manifest = json.loads((root / MANIFEST).read_text(encoding='utf-8'))
    require(manifest['profile'] == 'EFFO-GUARDIAN-FINAL-INTEGRATION-PHASE10' and
            manifest['status'] == 'opt-in-documentary-acceptance-not-release-certification',
            'unexpected governance policy identity')
    for key in ('release_ready', 'institutional_truth_certified',
                'causal_effect_certified', 'contagion_certified',
                'source_authority_grants_truth', 'shacl_triple_generation',
                'historical_ontology_modified'):
        require(manifest[key] is False, 'unsafe governance setting: ' + key)
    require(manifest['documentary_statuses'] ==
            ['incomplete', 'documented-for-human-review'], 'unexpected workflow status')
    require(sorted(map(int, manifest['phases'])) == list(range(5, 11)),
            'missing or extra phase in integration inventory')
    require(set(manifest['sha256']) == {
        item[key] for item in manifest['phases'].values() for key in ('shapes', 'fixture')
    }, 'missing or extra profile/fixture byte lock')

    for path, digest in manifest['sha256'].items():
        checked_file(root, path, digest)

    # Do not permit a consolidated registry to disagree with any existing
    # independently reviewed Phase 5-9 contract or undo a non-endorsement flag.
    for phase, basename in PREDECESSOR_REGISTRIES.items():
        old = json.loads((root / 'registry/governance' / basename).read_text(encoding='utf-8'))
        row = manifest['phases'][phase]
        require(old['shapes'] == row['shapes'] and old['fixture'] == row['fixture'],
                f'phase {phase} predecessor registry points elsewhere')
        for key in ('automatic_truth_promotion', 'causal_effect_certified',
                    'contagion_certified', 'release_ready', 'releases_certified',
                    'shacl_triple_generation', 'shacl_rules_enabled'):
            if key in old:
                require(old[key] is False, f'phase {phase} weakened {key}')
        for path, digest in old['sha256'].items():
            name = row[path] if path in ('shapes', 'fixture') else path
            if name in manifest['sha256']:
                require(digest == manifest['sha256'][name],
                        f'phase {phase} registry fingerprint conflict: {name}')

    counts = {}
    for phase, record in sorted(manifest['phases'].items()):
        require(record['select_controls'] in (7, 9, 10, 11), 'unexpected control count')
        counts[phase] = audit_profile(root, phase, record)

    expected_counts = {'5': 7, '6': 10, '7': 11, '8': 11, '9': 11, '10': 9}
    require(counts == expected_counts, 'phase control inventory changed')

    # Historical Guardian byte identity is required. The new integration never
    # modifies its import or historical OWL evidence locks.
    historical = json.loads((root / HISTORICAL_LOCK).read_text(encoding='utf-8'))
    row = historical['modules'][GUARDIAN_IRI]
    require(row['path'] == HISTORICAL_GUARDIAN, 'historical Guardian ownership changed')
    checked_file(root, HISTORICAL_GUARDIAN, row['sha256'])
    require(row['imports'] == ['https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning'],
            'historical Guardian import chain changed')

    data = Graph()
    for phase in sorted(manifest['phases'], key=int):
        fixture = historical_asset_path(root, manifest['phases'][phase]['fixture'])
        data.parse(fixture, format='turtle')
    require(not list(data.triples((None, OWL.sameAs, None))),
            'synthetic fixture incorrectly equates records with facts')
    require(not list(data.triples((None, URIRef('https://w3id.org/effo/causes'), None))),
            'synthetic fixture asserts realised causation')
    return {'phase_control_counts': counts, 'total_select_controls': sum(counts.values()),
            'synthetic_fixture_triples': len(data), 'historical_guardian_preserved': True,
            'release_certified': False, 'institutional_claims_accepted_as_true': False}


if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
