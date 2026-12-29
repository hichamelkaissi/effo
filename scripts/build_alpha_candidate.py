"""Build an offline, reproducible EFFO ontology candidate from committed bytes.

This is a packaging utility, not a reasoner or release-approval mechanism.
Only explicitly selected OWL roots and their declared dependencies are included.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import tempfile
from urllib.parse import quote
import xml.etree.ElementTree as ET
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from rdflib import Graph, OWL, URIRef
from scripts.inspect_ontology_modules import inventory, plan

CATALOG_NS = 'urn:oasis:names:tc:entity:xmlns:xml:catalog'
BUILDER = 'scripts/build_alpha_candidate.py'
PLANNER = 'scripts/inspect_ontology_modules.py'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(repo, *args):
    return subprocess.run(['git', '--no-replace-objects', '-C', str(repo), *args],
                          check=True, capture_output=True).stdout


def resolve_commit(repo, ref):
    return git(repo, 'rev-parse', '--verify', '--end-of-options',
               ref + '^{commit}').decode('ascii').strip()


def committed_sources(repo, commit):
    """Read exact Git blobs, not dirty worktree bytes or git-archive substitutions."""
    rows = git(repo, 'ls-tree', '-r', '-z', '--full-tree', commit, '--', 'ontology', 'LICENSE')
    files = {}
    for row in rows.split(b'\0'):
        if not row:
            continue
        metadata, raw_path = row.split(b'\t', 1)
        mode, kind, blob = metadata.decode('ascii').split()
        path = raw_path.decode('utf-8')
        if path != 'LICENSE' and not (path.startswith('ontology/') and path.endswith('.ttl')):
            continue
        parts = PurePosixPath(path).parts
        if (not parts or PurePosixPath(path).is_absolute() or '..' in parts or
                '\\' in path or any(ord(c) < 32 for c in path)):
            raise ValueError('Unsafe committed path: ' + repr(path))
        if kind != 'blob' or mode not in {'100644', '100755'}:
            raise ValueError('Non-regular ontology or licence source: ' + path)
        files[path] = git(repo, 'cat-file', 'blob', blob)
    if not files.get('LICENSE'):
        raise ValueError('Committed LICENSE is missing or empty')
    return files


def catalog_bytes(entries):
    """Local XML catalog; both ontology and version IRIs resolve to source files."""
    mappings = {}
    for entry in entries:
        for iri in (entry['iri'], entry['version_iri']):
            if iri is None:
                continue
            path = entry['path']
            if iri in mappings and mappings[iri] != path:
                raise ValueError('Ambiguous ontology/version IRI: ' + iri)
            mappings[iri] = path
    # Explicit xmlns avoids mutating ElementTree's process-global prefix registry.
    catalog = ET.Element('catalog', {'xmlns': CATALOG_NS})
    for iri, path in sorted(mappings.items()):
        ET.SubElement(catalog, 'uri', {'name': iri, 'uri': quote(path, safe='/')})
    ET.indent(catalog, space='  ')
    return ET.tostring(catalog, encoding='utf-8', xml_declaration=True) + b'\n'


def candidate_files(repo, commit, roots):
    roots = sorted(set(roots))
    if not roots or any(not isinstance(x, str) or not x.strip() for x in roots):
        raise ValueError('Select at least one explicit ontology IRI')
    source = committed_sources(repo, commit)
    with tempfile.TemporaryDirectory(prefix='effo-candidate-') as temp:
        snapshot = Path(temp)
        for name, data in source.items():
            if name == 'LICENSE':
                continue
            path = snapshot / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        modules = inventory(snapshot)
        # Release preparation audits the entire committed local import graph;
        # only the explicitly requested closure is distributed.
        plan(modules, modules)
        entries = plan(modules, roots)
        for entry in entries:
            graph = Graph().parse(snapshot / entry['path'], format='turtle')
            versions = list(graph.objects(URIRef(entry['iri']), OWL.versionIRI))
            if len(versions) > 1 or any(not isinstance(v, URIRef) for v in versions):
                raise ValueError('Ambiguous or invalid version IRI: ' + entry['iri'])
            entry['version_iri'] = str(versions[0]) if versions else None
            if any(x.startswith('file:') for x in (entry['iri'], *map(str, versions))):
                raise ValueError('File-relative ontology/version IRI: ' + entry['iri'])
            entry['sha256'] = digest(source[entry['path']])
    files = {entry['path']: source[entry['path']] for entry in entries}
    files['LICENSE'] = source['LICENSE']
    files['catalog-v001.xml'] = catalog_bytes(entries)
    files['README.txt'] = (
        'EFFO ontology distribution candidate\n'
        'Source commit: ' + commit + '\n\n'
        'Open a selected root listed in manifest.json with catalog-v001.xml\n'
        'configured in an XML-catalog-aware OWL tool. Preserve relative paths.\n'
        'Use a local-only import resolver; public namespace resolution is not guaranteed.\n'
        'Only the selected OWL modules and their declared dependencies are included.\n'
        'SHACL, test fixtures and validation tools are separate in the source repository.\n'
        'This package does not certify release readiness, theorem validity,\n'
        'empirical truth, legal enforceability or actual payment occurrence.\n'
    ).encode('utf-8')
    manifest = {
        'format': 'effo-ontology-candidate-v1',
        'source_commit': commit,
        'release_certified': False,
        'validation_status': 'not_evaluated_by_packager',
        'selected_roots': roots,
        'load_order': entries,
        'file_sha256': {name: digest(data) for name, data in sorted(files.items())},
    }
    files['manifest.json'] = (json.dumps(manifest, indent=2, sort_keys=True,
                                         ensure_ascii=False) + '\n').encode('utf-8')
    return files


def build_candidate(repo, roots, output, ref='HEAD'):
    """Create a deterministic ZIP; never overwrite an existing artifact."""
    repo, output = Path(repo).resolve(), Path(output)
    commit = resolve_commit(repo, ref)
    files = candidate_files(repo, commit, roots)
    # ZIP_STORED and fixed metadata avoid clock, host and compression variability.
    # Exclusive creation prevents silently replacing an existing candidate.
    with output.open('xb') as handle:
        try:
            with ZipFile(handle, 'w', compression=ZIP_STORED) as archive:
                for name, data in sorted(files.items()):
                    info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                    info.create_system = 3
                    info.external_attr = 0o100644 << 16
                    info.compress_type = ZIP_STORED
                    archive.writestr(info, data)
        except BaseException:
            handle.close()
            output.unlink(missing_ok=True)
            raise
    try:
        with ZipFile(output) as archive:
            if (archive.testzip() is not None or archive.namelist() != sorted(files) or
                    any(archive.read(name) != data for name, data in files.items())):
                raise ValueError('Candidate archive verification failed')
    except BaseException:
        output.unlink(missing_ok=True)
        raise
    return {'source_commit': commit, 'sha256': digest(output.read_bytes()),
            'ontology_documents': len(json.loads(files['manifest.json'])['load_order']),
            'release_certified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--commit', default='HEAD', help='Commit containing Phase 10 tools and sources')
    parser.add_argument('--select', action='append', required=True, metavar='ONTOLOGY_IRI')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    commit = resolve_commit(args.repo, args.commit)
    # CLI provenance: execute the exact committed builder and planner, not an
    # edited local version or an unrelated checkout's tool implementation.
    tool_root = Path(__file__).resolve().parents[1]
    for path in (BUILDER, PLANNER):
        if (tool_root / path).read_bytes() != git(args.repo, 'show', commit + ':' + path):
            parser.error('Running tool differs from selected commit: ' + path)
    result = build_candidate(args.repo, args.select, args.output, commit)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
