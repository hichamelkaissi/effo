"""Exact, versioned migration of approved release assets; no broad hash exemption."""
import hashlib
from functools import lru_cache
import json
import re
from pathlib import Path
from rdflib import BNode, Graph, RDF, URIRef

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "registry/governance/ontology-consolidation-v1.json"

def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

@lru_cache(maxsize=16)
def _read_manifest(path, signature):
    # Cache by file identity and metadata, not just by pathname. The mutation
    # controls use temporary manifests and must never see stale results.
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data


def _manifest(path):
    path = Path(path).resolve()
    st = path.stat()
    return _read_manifest(str(path), (st.st_dev, st.st_ino, st.st_size,
                                     st.st_mtime_ns, st.st_ctime_ns))


@lru_cache(maxsize=16)
def _indexed_entries(path, signature):
    data = _read_manifest(path, signature)
    entries = {}
    for row in data["entries"]:
        if row["path"] in entries:
            raise ValueError("Ambiguous approved migration: " + row["path"])
        entries[row["path"]] = row
    return entries


def _entries(path):
    path = Path(path).resolve()
    st = path.stat()
    return _indexed_entries(str(path), (st.st_dev, st.st_ino, st.st_size,
                                       st.st_mtime_ns, st.st_ctime_ns))


def historical_bytes(root, relative):
    """Resolve a historical lock only from the exact migrated live bytes.
    Unchanged or independently staged files are still checked by the caller.
    """
    root = Path(root).resolve()
    relative = Path(relative).as_posix()
    live = (root / relative).read_bytes()
    archive_root = root if (root / REGISTRY).is_file() else ROOT
    manifest = archive_root / REGISTRY
    if not manifest.is_file():
        return live
    row = _entries(manifest).get(relative)
    if row is None:
        return live
    if git_blob(live) != row["new_git_blob"]:
        return live
    historical = (archive_root / row["historical"]).read_bytes()
    if git_blob(historical) != row["old_git_blob"]:
        raise ValueError("Corrupt historical migration archive: " + relative)
    return historical

def historical_graph(root, relative):
    return Graph().parse(data=historical_bytes(root, relative).decode("utf-8"),
                         publicID=(Path(root) / relative).resolve().as_uri(),
                         format="turtle")

def verify_migration(root=ROOT):
    root = Path(root)
    entries = json.loads((root / REGISTRY).read_text(encoding="utf-8"))["entries"]
    if len({row["path"] for row in entries}) != len(entries):
        raise ValueError("Duplicate migration entries")
    for row in entries:
        for path, key in ((row["path"], "new_git_blob"), (row["historical"], "old_git_blob")):
            if git_blob((root / path).read_bytes()) != row[key]:
                raise ValueError("Unapproved migration bytes: " + path)
    return entries


def canonical_iri(root, iri):
    """Translate a historical vocabulary reference to its reviewed live IRI.

    Only exact recorded identifiers are migrated; an unknown IRI is unchanged.
    A graph is never rewritten to make an assertion pass.
    """
    root = Path(root).resolve()
    manifest = root / REGISTRY
    if not manifest.is_file():
        manifest = ROOT / REGISTRY
    data = _manifest(manifest)
    mappings = {}
    for key in ("retired_properties", "retired_classes", "renamed_properties", "renamed_datatype_properties"):
        for row in data.get(key, []):
            old, new = row["iri"], row["replacement"]
            if old in mappings and mappings[old] != new:
                raise ValueError("Conflicting canonical migration: " + old)
            mappings[old] = new
    return URIRef(mappings.get(str(iri), str(iri)))


def migrate_annotated_inventory_graph(graph, root=ROOT):
    """Translate a data graph encoded against the annotated inventory's baseline.

    Preserve named types formerly entailed by the legacy predicate signatures.
    The input data graph contains pre-migration assertions, without OWL schema.
    """
    manifest = _manifest(Path(root) / REGISTRY)
    review = manifest["annotated_inventory_review"]
    replacements = {URIRef(iri): URIRef(target)
                    for iri, target in review["retired_predicates"].items()}
    signatures = {URIRef(row["iri"]): row
                  for key in ("retired_properties", "renamed_datatype_properties")
                  for row in manifest[key] if URIRef(row["iri"]) in replacements}
    signatures.update({URIRef(iri): row
                       for iri, row in review["broadened_relocated_predicates"].items()})

    result = Graph()
    for prefix, namespace in graph.namespaces():
        result.bind(prefix, namespace)
    for subject, predicate, value in graph:
        result.add((subject, replacements.get(predicate, predicate), value))
        signature = signatures.get(predicate, {})
        for domain in signature.get("legacy_domains", ()):
            result.add((subject, RDF.type, URIRef(domain)))
        if isinstance(value, (URIRef, BNode)):
            for range_iri in signature.get("legacy_ranges", ()):
                result.add((value, RDF.type, URIRef(range_iri)))
    return result


def migrated_version(root, version):
    """Translate only an exact reviewed pre-migration version identifier."""
    root = Path(root).resolve()
    relative = "registry/governance/semantic-naming-v2.json"
    manifest = root / relative
    if not manifest.is_file():
        manifest = ROOT / relative
    if not manifest.is_file():
        return URIRef(str(version))
    versions = _manifest(manifest)["versions"]
    return URIRef(versions.get(str(version), str(version)))


def migrated_owl_pass_entries(root, entries):
    """Translate only registered ontology version IRIs in archived evidence labels.

    Preserve the identity, order and wording of all competency checks. Unknown
    version IRIs are unchanged and will still fail an exact comparison if stale.
    """
    return [re.sub(r"VersionIRI\(<([^>]+)>\)",
                   lambda match: f"VersionIRI(<{migrated_version(root, match.group(1))}>)",
                   entry) for entry in entries]


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description="Migrate a baseline EFFO Turtle data graph to the reviewed vocabulary.")
    parser.add_argument("input", type=Path, help="Turtle data using the annotated inventory's baseline vocabulary")
    parser.add_argument("output", type=Path, help="New Turtle file for the migrated data")
    args = parser.parse_args()
    graph = Graph().parse(args.input, format="turtle")
    with args.output.open("xb") as output:
        output.write(migrate_annotated_inventory_graph(graph).serialize(format="turtle", encoding="utf-8"))
