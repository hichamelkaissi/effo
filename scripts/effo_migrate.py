"""Migrate legacy EFFO graphs using the implemented 498-predicate workbook."""
import argparse
import csv
from collections import Counter, defaultdict
from functools import cache, lru_cache
import gzip
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import NamedTemporaryFile

from rdflib import BNode, Dataset, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD

from scripts.general_consolidation_source import git_source, source_commit
from scripts.inspect_ontology_modules import inventory, plan
from scripts.validate_expressions import iri

ROOT = Path(__file__).resolve().parents[1]
EFFO = Namespace("https://w3id.org/effo/")
META = Namespace("urn:effo:migration-metadata:")
METADATA_GRAPH = META.dataset
AUTHORING_LEDGER = URIRef("urn:effo:authoring-generalisation:dataset")
TRANSFER_PROFILE = URIRef("urn:effo:authoring-generalisation:context-transfer")
TRANSFER_TYPES = {
    EFFO.InformationEconomicsContextTransferAssessment: EFFO.InformationEconomicsAssessment,
    EFFO.LawAndEconomicsContextTransferAssessment: EFFO.LawAndEconomicsAssessment,
    EFFO.PoliticalEconomyContextTransferAssessment: EFFO.PoliticalEconomyAssessment,
    EFFO.SpatialEconomicsContextTransferAssessment: EFFO.SpatialEconomicsAssessment,
    EFFO.SystemicRiskContextTransferAssessment: EFFO.SystemicRiskAssessment,
}
DEFAULT = URIRef("urn:x-rdflib:default")
FIELDS = (EFFO.qualifiedRelationSubject, EFFO.qualifiedRelationObject, EFFO.qualifiedRelationDesignator)
DATA_FORMATS = {"ttl": "turtle", "trig": "trig", "nt": "nt", "nq": "nquads"}


@cache
def workbook_release():
    with gzip.open(ROOT / "registry/general-consolidation/workbook-mappings.json.gz", "rt", encoding="utf-8") as handle:
        return json.load(handle)


@cache
def mappings():
    registry = workbook_release()["registry"]
    return {URIRef(row["iri"]): row for row in registry["properties"]}


@cache
def target_signatures():
    return workbook_release()["registry"]["target_signatures"]


@cache
def catalog():
    release = workbook_release()
    return {
        "legacy": release["legacy_catalogue"],
        "lean": inventory(ROOT),
        "entries_by_legacy_iri": release["entries_by_legacy_iri"],
        "entry_points": release["entry_points"],
    }


def graph_at(dataset, identifier):
    if identifier is None or identifier == DEFAULT:
        return dataset.default_graph
    return dataset.graph(identifier)


def quads(dataset, pattern=None):
    for subject, predicate, value, graph_id in dataset.quads(pattern):
        yield subject, predicate, value, graph_id if graph_id is not None else DEFAULT


def read_data(path):
    extension = path.suffix.lower().removeprefix(".")
    if extension not in DATA_FORMATS:
        raise ValueError("Input must be Turtle (.ttl), TriG (.trig), N-Triples (.nt) or N-Quads (.nq)")
    # RDFLib's Turtle and TriG parsers use a process-wide normalisation flag.
    # Limit that setting to a fresh interpreter and return ordinary RDF terms.
    result = subprocess.run(
        [sys.executable, "-m", "scripts.migration_input", str(path.resolve()), DATA_FORMATS[extension]],
        cwd=ROOT, capture_output=True, check=False,
    )
    if result.returncode:
        raise ValueError(f"Cannot parse {path}: {result.stderr.decode(errors='replace').strip()}")
    from scripts.migration_input import decode_term
    dataset = Dataset()
    for line in result.stdout.splitlines():
        terms = tuple(map(decode_term, json.loads(line)))
        if len(terms) == 1:
            graph_at(dataset, terms[0])
        else:
            s, p, o, graph_id = terms
            graph_at(dataset, graph_id).add((s, p, o))
    return dataset


def save_data(dataset, output):
    if output.suffix.lower() not in {".trig", ".ttl"}:
        raise ValueError("Use a .trig or .ttl output path")
    identifiers = {g.identifier for g in dataset.graphs()}
    if output.suffix.lower() == ".ttl":
        if identifiers - {DEFAULT}:
            raise ValueError("Use .trig to retain named graphs")
        # N-Triples is a Turtle subset. It writes an explicit datatype and
        # avoids shorthand numeric tokens that RDF parsers may normalise.
        value = dataset.default_graph.serialize(format="nt", encoding="utf-8")
    else:
        blocks = []
        for graph_id in sorted(identifiers, key=str):
            header = b"{" if graph_id == DEFAULT else graph_id.n3().encode("utf-8") + b" {"
            triples = graph_at(dataset, graph_id).serialize(format="nt", encoding="utf-8")
            blocks.append(header + b"\n" + triples + b"}\n")
        value = b"".join(blocks)
    save_file(output, value)


def save_file(output, data):
    if output.exists():
        raise ValueError(f"Output already exists: {output}")
    with NamedTemporaryFile(dir=output.parent, delete=False) as temporary:
        temporary.write(data)
        name = temporary.name
    try:
        # Exclusive final publication avoids replacing another process's output.
        os.link(name, output)
    finally:
        os.unlink(name)


def read_schema(roots, kind):
    catalogues = catalog()
    graph = Graph()
    members = plan(catalogues[kind], roots)
    if kind == "lean":
        for member in members:
            graph.parse(ROOT / member["path"])
    else:
        with tarfile.open(fileobj=BytesIO(git_source("archive", "--format=tar", source_commit())), mode="r:") as tree:
            for member in members:
                if member["iri"] == catalogues["entry_points"]["legacy"]:
                    root = URIRef(member["iri"])
                    graph.add((root, RDF.type, OWL.Ontology))
                    for imported in member["imports"]:
                        graph.add((root, OWL.imports, URIRef(imported)))
                else:
                    path = member["path"].removeprefix("legacy/")
                    content = tree.extractfile(path)
                    if content is None:
                        raise ValueError(f"Missing legacy schema asset {path}")
                    with content:
                        graph.parse(data=content.read(), format="turtle")
    return graph


@lru_cache(maxsize=4)
def projection_schema(roots):
    """Reuse immutable-by-convention graphs from the pinned release."""
    return read_schema(roots, "legacy")


class Projection:
    def __init__(self, roots, accepted):
        self.schema = projection_schema(tuple(sorted(set(roots)))) if roots else None
        self.accepted = accepted
        self.parents = cache(self._parents)
        self.superclasses = cache(self._superclasses)
        self.types = cache(self._types)

    def _parents(self, predicate):
        if self.schema is None:
            return frozenset()
        return frozenset(self.schema.transitive_objects(predicate, RDFS.subPropertyOf))

    def general_edge(self, predicate, row):
        if row["status"] == "reviewed":
            return URIRef(row["replacement"])
        if row["status"] == "broader":
            candidate = URIRef(row["replacement"])
            return candidate if candidate in self.parents(predicate) else None
        if row["status"] == "proposed" and predicate in self.accepted:
            return URIRef(row["replacement"])
        return None

    def _superclasses(self, cls):
        if self.schema is None:
            return frozenset({cls})
        return frozenset(self.schema.transitive_objects(cls, RDFS.subClassOf))

    def respects_signature(self, graph, subject, predicate, value, target):
        signature = target_signatures()[str(target)]
        for node, side, relation in ((subject, "domain", RDFS.domain), (value, "range", RDFS.range)):
            types = (set(graph.objects(node, RDF.type)) | set(self.types(predicate, relation)))
            supported = {str(parent) for cls in types for parent in self.superclasses(cls)}
            if not set(signature[side]) <= supported:
                return False
        return True

    def _types(self, predicate, relation):
        if self.schema is None:
            return frozenset()
        return frozenset(
            cls for parent in self.parents(predicate) for cls in self.schema.objects(parent, relation)
            if isinstance(cls, URIRef)
        )


def record_triple(metadata, entry_type, graph_id, triple):
    row = BNode()
    metadata.add((row, RDF.type, entry_type))
    metadata.add((row, META.graph, graph_id))
    for key, term in zip((RDF.subject, RDF.predicate, RDF.object), triple, strict=True):
        metadata.add((row, key, term))


def migrate_workbook(dataset, roots=(), accepted=frozenset()):
    """Rewrite every retired edge and report projections withheld by policy."""
    rules = mappings()
    scope = Projection(tuple(roots), accepted)
    if any(graph.identifier == METADATA_GRAPH for graph in dataset.graphs()):
        raise ValueError("The dataset already uses the migration metadata graph")
    source = list(quads(dataset))
    # Reject malformed object-property assertions before making any changes.
    for s, p, o, g in source:
        row = rules.get(p)
        if row and row["status"] != "keep":
            if not isinstance(s, (BNode, URIRef)):
                raise ValueError(f"Object property {p} has a literal subject in graph {g}")
            if not isinstance(o, (BNode, URIRef)):
                raise ValueError(f"Object property {p} has a literal object in graph {g}")
            node = URIRef(row["designator"])
            legacy_values = set(graph_at(dataset, g).objects(node, EFFO.predicateIRI))
            if legacy_values and legacy_values != {Literal(str(p), datatype=XSD.anyURI)}:
                raise ValueError(f"Conflicting legacy identifier for {node} in graph {g}")
    metadata = graph_at(dataset, METADATA_GRAPH)
    metadata.add((META.manifest, RDF.type, META.Migration))
    metadata.add((META.manifest, META.version, Literal(1)))
    for root in roots:
        metadata.add((META.manifest, META.legacyScope, URIRef(root)))

    def add(graph_id, triple):
        graph = graph_at(dataset, graph_id)
        if triple not in graph:
            graph.add(triple)
            record_triple(metadata, META.AddedTriple, graph_id, triple)

    counts = Counter({"replaced": 0, "projected": 0, "qualified_records": 0, "collisions": 0,
                      "broader_outside_scope": 0, "proposal_not_enabled": 0,
                      "proposal_signature_blocked": 0, "records_only": 0})
    pending = []
    roles_by_subject = defaultdict(set)
    for s, p, o, g in source:
        row = rules.get(p)
        if not row or row["status"] == "keep":
            # A direct canonical assertion can collide with a migrated role.
            roles_by_subject[(g, s, p)].add(p)
            continue
        replacement = scope.general_edge(p, row)
        if replacement is None:
            if row["status"] == "broader":
                counts["broader_outside_scope"] += 1
            elif row["status"] == "proposed":
                counts["proposal_not_enabled"] += 1
            else:
                counts["records_only"] += 1
        elif row["status"] == "proposed" and not scope.respects_signature(
            graph_at(dataset, g), s, p, o, replacement
        ):
            replacement = None
            counts["proposal_signature_blocked"] += 1
        if replacement is not None:
            roles_by_subject[(g, s, replacement)].add(p)
        pending.append((s, p, o, g, row, replacement))

    for s, p, o, g, row, replacement in pending:
        graph_at(dataset, g).remove((s, p, o))
        record_triple(metadata, META.RemovedTriple, g, (s, p, o))
        counts["replaced"] += 1
        collision = replacement is not None and len(roles_by_subject[(g, s, replacement)]) > 1
        # Any broader or reviewed projection may lose the original role.
        # Always retain the current exact relation independently of the ledger.
        record = BNode()
        designator = URIRef(row["designator"])
        for triple in (
            (record, RDF.type, EFFO.QualifiedRelationRecord),
            (record, FIELDS[0], s),
            (record, FIELDS[1], o),
            (record, FIELDS[2], designator),
            (designator, RDF.type, EFFO.RelationDesignator),
            (designator, EFFO.predicateIRI, Literal(str(p), datatype=XSD.anyURI)),
        ):
            add(g, triple)
        counts["qualified_records"] += 1
        counts["collisions"] += collision
        for node, relation in ((s, RDFS.domain), (o, RDFS.range)):
            for cls in scope.types(p, relation):
                add(g, (node, RDF.type, cls))
        if replacement is not None:
            add(g, (s, replacement, o))
            counts["projected"] += 1
            if row["status"] == "reviewed":
                for node, classes in ((s, row["subject_types"]), (o, row["value_types"])):
                    for cls in classes:
                        add(g, (node, RDF.type, URIRef(cls)))
    return dict(counts)



def one(graph, subject, predicate):
    values = set(graph.objects(subject, predicate))
    if len(values) != 1:
        raise ValueError(f"Expected one value for {predicate} on {subject}")
    return values.pop()


def undo_plan(dataset, ledger):
    metadata = dataset.get_context(ledger)
    if set(metadata.objects(META.manifest, META.version)) != {Literal(1)}:
        raise ValueError(f"No supported migration metadata found in {ledger}")
    changes = {}
    for entry_type in (META.AddedTriple, META.RemovedTriple):
        entries = set()
        for row in metadata.subjects(RDF.type, entry_type):
            g = one(metadata, row, META.graph)
            s, p, o = (one(metadata, row, field) for field in (RDF.subject, RDF.predicate, RDF.object))
            if (g in (METADATA_GRAPH, AUTHORING_LEDGER)
                    or not isinstance(g, (URIRef, BNode))
                    or not isinstance(s, (URIRef, BNode))
                    or not isinstance(o, (URIRef, BNode, Literal))
                    or not iri(p)):
                raise ValueError(f"Invalid migration ledger entry: {row}")
            entry = (g, (s, p, o))
            if entry in entries:
                raise ValueError(f"Duplicate migration ledger entry: {row}")
            entries.add(entry)
        changes[entry_type] = entries
    if changes[META.AddedTriple] & changes[META.RemovedTriple]:
        raise ValueError(f"Contradictory entries in migration ledger {ledger}")
    return changes


def undo(dataset, ledger, changes):
    for graph_id, triple in changes[META.AddedTriple]:
        graph_at(dataset, graph_id).remove(triple)
    for graph_id, triple in changes[META.RemovedTriple]:
        graph_at(dataset, graph_id).add(triple)
    dataset.remove_graph(ledger)
    return len(changes[META.RemovedTriple])


def generalise(dataset):
    """Recover ledger-backed PR 37 data and consolidate only context-transfer types."""
    metadata = graph_at(dataset, AUTHORING_LEDGER)
    marker = (META.manifest, META.profile, TRANSFER_PROFILE)
    if metadata:
        changes = undo_plan(dataset, AUTHORING_LEDGER)
        profiles = set(metadata.objects(META.manifest, META.profile))
        if profiles and profiles != {TRANSFER_PROFILE}:
            raise ValueError("Unknown authoring generalisation profile")
        if not profiles:
            # PR 37 recorded every removed assertion and every addition it owned.
            undo(dataset, AUTHORING_LEDGER, changes)
            metadata = graph_at(dataset, AUTHORING_LEDGER)

    removals = [(s, o, g) for s, _, o, g in quads(dataset, (None, RDF.type, None, None))
                if g not in (AUTHORING_LEDGER, METADATA_GRAPH) and o in TRANSFER_TYPES]
    metadata.add((META.manifest, META.version, Literal(1)))
    metadata.add(marker)
    for subject, old_type, graph_id in removals:
        graph = graph_at(dataset, graph_id)
        original = (subject, RDF.type, old_type)
        graph.remove(original)
        record_triple(metadata, META.RemovedTriple, graph_id, original)
        for parent in (EFFO.ContextTransferAssessment, TRANSFER_TYPES[old_type]):
            triple = (subject, RDF.type, parent)
            if triple not in graph:
                graph.add(triple)
                record_triple(metadata, META.AddedTriple, graph_id, triple)
    return {"retired_type_assertions": len(removals), "retired_relation_assertions": 0}


def migrate(dataset, roots=(), accepted=frozenset()):
    """Apply the original workbook, then normalise the resulting authoring assertions."""
    historic = dataset.get_context(METADATA_GRAPH)
    if historic:
        undo_plan(dataset, METADATA_GRAPH)
    if historic or dataset.get_context(AUTHORING_LEDGER):
        if any(p in retired_predicates() for _, p, _, g in quads(dataset)
               if g not in {METADATA_GRAPH, AUTHORING_LEDGER}):
            raise ValueError("A previously migrated dataset contains new retired predicates; migrate the new input separately")
        return generalise(dataset)
    counts = migrate_workbook(dataset, roots, accepted)
    try:
        counts.update(generalise(dataset))
    except ValueError:
        undo(dataset, METADATA_GRAPH, undo_plan(dataset, METADATA_GRAPH))
        raise
    return counts


def restore(dataset, authoring_only=False):
    """Restore the graph before generalisation, or undo both generations of migration."""
    ledgers = [ledger for ledger in (AUTHORING_LEDGER, METADATA_GRAPH)
               if dataset.get_context(ledger) and (not authoring_only or ledger == AUTHORING_LEDGER)]
    if not ledgers:
        raise ValueError("No supported migration metadata found")
    plans = [(ledger, undo_plan(dataset, ledger)) for ledger in ledgers]
    return sum(undo(dataset, ledger, changes) for ledger, changes in plans)


@cache
def retired_pr37_predicates():
    """Recognise qualified records written by the 528-class release."""
    path = ROOT / "registry/compatibility/pr37-predicates.tsv"
    with path.open(encoding="utf-8") as stream:
        return frozenset(EFFO[row["predicate"]] for row in csv.DictReader(stream, delimiter="\t"))


@cache
def retired_predicates():
    return frozenset(p for p, row in mappings().items() if row["status"] != "keep")


@cache
def active_properties():
    schema = Graph().parse(ROOT / "effo-complete.ttl", format="turtle")
    return frozenset(schema.subjects(RDF.type, OWL.ObjectProperty))


def require_active_data(dataset):
    for _, predicate, value, graph_id in quads(dataset):
        if graph_id in {METADATA_GRAPH, AUTHORING_LEDGER}:
            continue
        if predicate in retired_predicates():
            raise ValueError(f"Active data contains retired predicate {predicate}")
        if predicate == RDF.type and value in TRANSFER_TYPES:
            raise ValueError(f"Active data contains retired assessment type {value}")


def exact_edges(dataset):
    """Extract current, graph-local legacy roles without consulting restoration ledgers."""
    additions = set()
    meanings = {}
    known = retired_predicates() | retired_pr37_predicates()
    registered_ids = {URIRef(row["designator"]): p for p, row in mappings().items() if p in known and row.get("designator")}
    records = {(s, g) for s, _, _, g in quads(dataset, (None, RDF.type, EFFO.QualifiedRelationRecord, None))}
    for field in FIELDS:
        records.update((s, g) for s, _, _, g in quads(dataset, (None, field, None, None)))
    for record, g in sorted(records, key=lambda entry: (str(entry[1]), str(entry[0]))):
        if g in {METADATA_GRAPH, AUTHORING_LEDGER}:
            continue
        graph = graph_at(dataset, g)
        if (record, RDF.type, EFFO.QualifiedRelationRecord) not in graph:
            raise ValueError(f"Missing QualifiedRelationRecord type for {record} in {g}")
        subject, value, designator = (one(graph, record, field) for field in FIELDS)
        if not isinstance(subject, (URIRef, BNode)) or not isinstance(value, (URIRef, BNode)):
            raise ValueError(f"Invalid endpoints on {record}")
        if (not isinstance(designator, URIRef) or not iri(designator)
                or (designator, RDF.type, EFFO.RelationDesignator) not in graph):
            raise ValueError(f"Invalid relation designator {designator} on {record}")
        identities = set(graph.objects(designator, EFFO.predicateIRI))
        registered = registered_ids.get(designator)
        if not identities and not registered and any(
            isinstance(label, Literal) and str(label).strip()
            for label in graph.objects(designator, RDFS.label)
        ):
            identity = None  # A native role with no historical equivalent.
        else:
            identity = one(graph, designator, EFFO.predicateIRI)
            if not isinstance(identity, Literal) or identity.datatype != XSD.anyURI or not iri(URIRef(str(identity))):
                raise ValueError(f"Expected one absolute xsd:anyURI identity for {designator}")
            identity = URIRef(str(identity))
            if ((identity not in known and identity not in active_properties())
                    or (registered is not None and registered != identity)):
                raise ValueError(f"Unknown or conflicting retired predicate for {designator}: {identity}")
        if designator in meanings and meanings[designator] != identity:
            raise ValueError(f"Designator {designator} has conflicting identities across graphs")
        meanings[designator] = identity
        if identity in known:
            additions.add((g, (subject, identity, value)))
    return additions


def legacy_view(dataset):
    """Build a separate historical RDF representation from current assertions."""
    require_active_data(dataset)
    result = Dataset()
    for graph in dataset.graphs():
        if graph.identifier not in {METADATA_GRAPH, AUTHORING_LEDGER}:
            graph_at(result, graph.identifier)
    for s, p, o, graph_id in quads(dataset):
        if graph_id not in {METADATA_GRAPH, AUTHORING_LEDGER}:
            graph_at(result, graph_id).add((s, p, o))
    for graph_id, triple in exact_edges(dataset):
        graph_at(result, graph_id).add(triple)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("migrate", "Rewrite legacy graph edges into the lean data model."),
        ("generalise", "Upgrade data from the 493-property authoring release."),
        ("restore-generalisation", "Undo just the upgrade to the current authoring vocabulary."),
        ("restore", "Recover the original triples from migration metadata."),
        ("legacy-view", "Reconstruct legacy edges from qualified relation records."),
    ):
        sub = commands.add_parser(name, help=description)
        sub.add_argument("input", type=Path)
        sub.add_argument("output", type=Path)
        if name == "migrate":
            sub.add_argument("--scope", action="append", default=[], metavar="LEGACY_ONTOLOGY_IRI",
                             help="Resolve the named original import closure for existing broader projections.")
            modes = sub.add_mutually_exclusive_group()
            modes.add_argument("--accept-proposed", type=Path, metavar="FILE",
                               help="One reviewed legacy predicate IRI per line.")
            modes.add_argument("--include-proposed", action="store_true",
                               help="Enable all 2,146 proposed projections for evaluation.")
    sub = commands.add_parser("schema", help="Resolve the lean or original ontology locally into one RDF graph.")
    sub.add_argument("output", type=Path)
    sub.add_argument("--legacy", action="store_true", help="Use the original compatibility modules.")
    sub.add_argument("--scope", action="append", default=[], metavar="ONTOLOGY_IRI")
    commands.add_parser("scopes", help="List the original ontology IRIs available as import scopes.")
    args = parser.parse_args()
    try:
        if args.command == "scopes":
            print("\n".join(sorted(catalog()["legacy"])))
            return
        if args.command == "schema":
            kind = "legacy" if args.legacy else "lean"
            selected = args.scope or [catalog()["entry_points"][kind]]
            selected = [catalog()["entries_by_legacy_iri"].get(iri, iri) for iri in selected] if not args.legacy else selected
            if not args.legacy:
                # Include each dependency once across all selected roots.
                selected = [*selected, catalog()["entry_points"]["shared"]]
            schema = read_schema(selected, kind)
            entries = catalog()["entry_points"]
            # Only the complete authoring closure has the published download's identity.
            complete = kind == "lean" and set(selected) == {entries["lean"], entries["shared"]}
            selected_id = hashlib.sha256("\n".join(sorted(set(selected))).encode()).hexdigest()
            base = f"urn:effo:general-consolidation:resolved:{kind}"
            resolved = URIRef(base if complete else f"{base}:scope:{selected_id}")
            version = schema.value(URIRef(entries["lean"]), OWL.versionInfo, any=False) if complete else None
            schema.remove((None, OWL.imports, None))
            for ontology in set(schema.subjects(RDF.type, OWL.Ontology)):
                schema.remove((ontology, None, None))
            schema.add((resolved, RDF.type, OWL.Ontology))
            if version is not None:
                schema.add((resolved, OWL.versionInfo, version))
                version_iri = URIRef(f"{resolved}:{version}" if str(version).endswith("-dev") else f"https://raw.githubusercontent.com/hichamelkaissi/effo/v{version}/effo-complete.ttl")
                schema.add((resolved, OWL.versionIRI, version_iri))
            save_file(args.output, schema.serialize(format="turtle", encoding="utf-8"))
            return
        dataset = read_data(args.input)
        if args.command == "migrate":
            if args.output.suffix.lower() != ".trig":
                raise ValueError("Migration output must be .trig so the graph and its round-trip ledger are saved together")
            proposals = {p for p, row in mappings().items() if row["status"] == "proposed"}
            accepted = (
                proposals if args.include_proposed else
                {URIRef(line.strip()) for line in args.accept_proposed.read_text(encoding="utf-8").splitlines()
                 if line.strip() and not line.lstrip().startswith("#")} if args.accept_proposed else set()
            )
            if not accepted <= proposals:
                raise ValueError("The approval list must contain only proposed legacy predicate IRIs")
            result = migrate(dataset, args.scope, frozenset(accepted))
        elif args.command == "generalise":
            if args.output.suffix.lower() != ".trig":
                raise ValueError("Use .trig to save the generalisation ledger")
            result = generalise(dataset)
        elif args.command in {"restore", "restore-generalisation"}:
            result = {"restored": restore(dataset, authoring_only=args.command == "restore-generalisation")}
        else:
            result = {"reconstructed": len(exact_edges(dataset))}
            dataset = legacy_view(dataset)
        save_data(dataset, args.output)
        print(json.dumps(result, sort_keys=True))
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
