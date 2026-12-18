"""Build a reproducible, opt-in, smaller Epistemic Guardian OWL distribution.

The historical Guardian module and all repository ontology/ files remain immutable.
The materialised file is a *derived export*, not a new canonical vocabulary
owner, change to owl:imports, prior-run evidence, or a release certification.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes

from rdflib import Graph, OWL, RDF, RDFS, URIRef
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'docs/validation/epistemic-guardian-profile-lock.json'
SOURCE = 'ontology/extensions/epistemology/epistemic-guardian.ttl'
ORIGINAL_IRI = 'https://w3id.org/effo/ontology/epistemic-guardian'
ORIGINAL_IMPORT = 'https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning'
EXPORT_IRI = 'https://w3id.org/effo/ontology/distributions/epistemic-guardian-focused'
EXPORT_VERSION = EXPORT_IRI + '/0.1.0-alpha.1'
REQUIRED_IMPORTS = (
    'https://w3id.org/effo/ontology/core/agents',
    'https://w3id.org/effo/ontology/epistemic-evaluation',
)
# Exact reviewed dependency boundary. Imports cannot silently expand the export.
REQUIRED_PATHS = frozenset({
    'ontology/core/agents.ttl',
    'ontology/effo.ttl',
    'ontology/extensions/epistemology/epistemic-evaluation.ttl',
    'ontology/foundations/context.ttl',
    'ontology/foundations/entity.ttl',
    'ontology/foundations/epistemology.ttl',
    'ontology/foundations/relation.ttl',
})
OUTPUT_NAME = 'epistemic-guardian-focused.ttl'
MANIFEST_NAME = 'epistemic-guardian-focused-manifest.json'


def _sha(data):
    return sha256(data).hexdigest()


def _read_document(root, entry):
    path = root / entry['path']
    if not path.is_file():
        raise ValueError(f'Missing locked Guardian dependency: {entry["path"]}')
    data = historical_bytes(root, entry['path'])
    if _sha(data) != entry['sha256']:
        raise ValueError(f'Guardian dependency fingerprint mismatch: {entry["path"]}')
    g = Graph().parse(data=data.decode('utf-8'), format='turtle')
    ontology = URIRef(entry['iri'])
    if set(g.subjects(RDF.type, OWL.Ontology)) != {ontology}:
        raise ValueError(f'Guardian dependency ontology IRI mismatch: {entry["path"]}')
    if set(g.objects(ontology, OWL.versionIRI)) != {URIRef(entry['version'])}:
        raise ValueError(f'Guardian dependency version mismatch: {entry["path"]}')
    if {str(x) for x in g.objects(ontology, OWL.imports)} != set(entry['imports']):
        raise ValueError(f'Guardian dependency imports mismatch: {entry["path"]}')
    return g, data


def _closure(root):
    lock = json.loads((root / LOCK).read_text(encoding='utf-8'))
    entries = lock['modules']
    if ORIGINAL_IRI not in entries:
        raise ValueError('Historical Guardian lock does not include canonical Guardian')
    resolved = {}
    visiting = set()

    def visit(iri):
        if iri in visiting:
            raise ValueError('Guardian focused dependency cycle')
        if iri in resolved:
            return
        if iri not in entries or iri == ORIGINAL_IRI:
            raise ValueError(f'Unreviewed Guardian focused dependency: {iri}')
        visiting.add(iri)
        info = dict(entries[iri], iri=iri)
        graph, data = _read_document(root, info)
        for imported in sorted(info['imports']):
            visit(imported)
        resolved[iri] = {'path': info['path'], 'version': info['version'],
                         'sha256': _sha(data), 'imports': info['imports']}
        visiting.remove(iri)

    for iri in REQUIRED_IMPORTS:
        visit(iri)
    paths = {item['path'] for item in resolved.values()}
    if paths != REQUIRED_PATHS:
        raise ValueError(f'Guardian focused dependencies changed: {sorted(paths ^ REQUIRED_PATHS)}')
    historical = dict(entries[ORIGINAL_IRI], iri=ORIGINAL_IRI)
    source_graph, source_bytes = _read_document(root, historical)
    if historical['path'] != SOURCE or historical['imports'] != [ORIGINAL_IMPORT]:
        raise ValueError('Historical Guardian ownership or import lock changed')
    # Guard against implicit references to undeclared EFFO classes. Imports
    # alone do not demonstrate that a stripped-down distribution is complete.
    types = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
    declared = {subject for graph in [source_graph] for kind in types
                for subject in graph.subjects(RDF.type, kind)}
    for info in resolved.values():
        graph = Graph().parse(root / info['path'], format='turtle')
        for kind in types:
            declared.update(graph.subjects(RDF.type, kind))
    for predicate in (RDFS.subClassOf, RDFS.domain, RDFS.range):
        for _, target in source_graph.subject_objects(predicate):
            if (str(target).startswith('https://w3id.org/effo/') and
                    target not in declared):
                raise ValueError(f'Focused Guardian lacks a required declaration: {target}')
    return source_graph, source_bytes, resolved


def _ontology_metadata(graph, subject):
    # Only remove the canonical ontology's own metadata. Vocabulary axioms,
    # their labels/comments, properties and inferential commitments are retained.
    metadata = Graph()
    for predicate, obj in graph.predicate_objects(subject):
        metadata.add((subject, predicate, obj))
    if any(p not in {RDF.type, OWL.versionIRI, OWL.imports, RDFS.label, RDFS.comment}
           for _, p, _ in metadata):
        raise ValueError('Unexpected ontology-level axiom: review before deriving an export')
    return metadata


def _render_export(source_graph, source_bytes):
    text = source_bytes.decode('utf-8')
    # Preserve the original vocabulary block byte for byte. The source format is
    # intentionally verified rather than rewritten through a graph serializer.
    parts = text.split('\n\n', 2)
    if len(parts) != 3:
        raise ValueError('Unexpected Guardian source layout')
    prefixes, header, vocabulary = parts
    if f'<{ORIGINAL_IRI}> a owl:Ontology ;' not in header:
        raise ValueError('Unexpected Guardian source ontology header')
    header_graph = Graph().parse(data=prefixes + '\n\n' + header + '\n', format='turtle')
    old = URIRef(ORIGINAL_IRI)
    if not isomorphic(header_graph, _ontology_metadata(source_graph, old)):
        raise ValueError('Guardian ontology metadata cannot be safely isolated')
    revised_header = (
        f'<{EXPORT_IRI}> a owl:Ontology ;\n'
        f'  owl:versionIRI <{EXPORT_VERSION}> ;\n'
        + ''.join(f'  owl:imports <{imp}> ;\n' for imp in REQUIRED_IMPORTS)
        + '  rdfs:label "EFFO Epistemic Guardian focused derived distribution"@en ;\n'
        + '  rdfs:comment "Reproducible, opt-in materialisation of the historical Guardian vocabulary and its minimal reviewed prerequisites; not the canonical Guardian ontology, a semantic endorsement, a proof of truth or a certified release."@en .'
    )
    new_text = prefixes + '\n\n' + revised_header + '\n\n' + vocabulary
    new_graph = Graph().parse(data=new_text, format='turtle')
    new = URIRef(EXPORT_IRI)
    if set(new_graph.subjects(RDF.type, OWL.Ontology)) != {new}:
        raise ValueError('Derived Guardian ontology identity invalid')
    if set(new_graph.objects(new, OWL.imports)) != set(map(URIRef, REQUIRED_IMPORTS)):
        raise ValueError('Derived Guardian imports invalid')
    if set(new_graph.objects(new, OWL.versionIRI)) != {URIRef(EXPORT_VERSION)}:
        raise ValueError('Derived Guardian version invalid')
    source_axioms = source_graph - _ontology_metadata(source_graph, old)
    output_axioms = new_graph - _ontology_metadata(new_graph, new)
    if not isomorphic(source_axioms, output_axioms):
        raise ValueError('Guardian derived distribution changed the source vocabulary')
    for forbidden in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty):
        if any(output_axioms.triples((None, forbidden, None))):
            raise ValueError('Unreviewed Guardian equivalence could project claims into facts')
    return new_text.encode('utf-8'), len(output_axioms)


def plan(root=ROOT):
    """Validate historical inputs and compute the derived export without writing."""
    root = Path(root).resolve()
    source_graph, source_bytes, dependencies = _closure(root)
    output, vocabulary_triples = _render_export(source_graph, source_bytes)
    manifest = {
        'distribution': 'effo-epistemic-guardian-focused-derived',
        'status': 'derived_candidate_not_canonical_release',
        'ontology_iri': EXPORT_IRI,
        'version_iri': EXPORT_VERSION,
        'source_ontology_iri': ORIGINAL_IRI,
        'historical_source': SOURCE,
        'historical_source_sha256': _sha(source_bytes),
        'historical_lock': LOCK,
        'direct_imports': list(REQUIRED_IMPORTS),
        'import_closure': {iri: dependencies[iri] for iri in sorted(dependencies)},
        'closure_document_count_including_export': len(dependencies) + 1,
        'vocabulary_triples_preserved': vocabulary_triples,
        'export_sha256': _sha(output),
        'release_ready': False,
        'assertions_accepted_as_true': False,
        'previous_test_results_reused': False,
    }
    return output, manifest


def build(output_dir, root=ROOT):
    """Create derived files outside ontology/ and never touch locked sources."""
    root = Path(root).resolve()
    folder = Path(output_dir).resolve()
    if folder == root or folder == root / 'ontology' or (root / 'ontology') in folder.parents:
        raise ValueError('Derived Guardian distribution cannot overwrite canonical ontology')
    export, manifest = plan(root)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / OUTPUT_NAME).write_bytes(export)
    (folder / MANIFEST_NAME).write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return manifest


def verify(output_dir, root=ROOT):
    """Reject stale, modified or partially materialised exports."""
    folder = Path(output_dir)
    expected_export, expected_manifest = plan(root)
    actual_export = (folder / OUTPUT_NAME).read_bytes()
    actual_manifest = json.loads((folder / MANIFEST_NAME).read_text(encoding='utf-8'))
    if actual_export != expected_export or actual_manifest != expected_manifest:
        raise ValueError('Guardian derived distribution does not match locked current sources')
    return actual_manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path,
                        default=ROOT / 'validation-results' / 'guardian-focused-distribution')
    parser.add_argument('--verify', action='store_true')
    options = parser.parse_args()
    manifest = verify(options.output) if options.verify else build(options.output)
    print(json.dumps({'output': str(options.output),
                      'closure_documents': manifest['closure_document_count_including_export'],
                      'release_ready': manifest['release_ready']}, sort_keys=True))


if __name__ == '__main__':
    main()
