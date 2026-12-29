"""Exercise every workbook row, source import resolution and RDF reversibility."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from rdflib import BNode, Dataset, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD

from scripts.effo_migrate import (
    DEFAULT, EFFO, FIELDS, META, METADATA_GRAPH, ROOT, catalog, graph_at, legacy_view,
    mappings, migrate, read_data, read_schema, restore, save_data, target_signatures,
)


def test_trig_keeps_empty_graphs_shared_blank_nodes_and_typed_lexical_space(tmp_path):
    import rdflib

    original_policy = rdflib.NORMALIZE_LITERALS
    source = tmp_path / "archive.trig"
    source.write_text(
        '@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n'
        '<urn:test:empty> {}\n'
        '<urn:test:g1> { _:shared <urn:test:token> "  alpha  beta  "^^xsd:token . }\n'
        '<urn:test:g2> { _:shared <urn:test:text> "gamma\\tdelta"^^xsd:normalizedString . }\n',
        encoding="utf-8",
    )
    output = tmp_path / "roundtrip.trig"
    dataset = read_data(source)
    save_data(dataset, output)
    reopened = read_data(output)
    assert URIRef("urn:test:empty") in {graph.identifier for graph in reopened.graphs()}
    quads = set(reopened.quads())
    assert {str(obj) for _, _, obj, _ in quads} == {"  alpha  beta  ", "gamma\tdelta"}
    assert {obj.datatype for _, _, obj, _ in quads} == {XSD.token, XSD.normalizedString}
    subjects = {subject for subject, _, _, _ in quads}
    assert len(subjects) == 1 and isinstance(subjects.pop(), BNode)
    assert rdflib.NORMALIZE_LITERALS == original_policy


def test_restore_refuses_contradictory_ledger_without_touching_assertions():
    from scripts.effo_migrate import record_triple

    dataset = Dataset()
    g = URIRef("urn:test:retained")
    triple = (CASE.subject, CASE.predicate, CASE.object)
    graph_at(dataset, g).add(triple)
    ledger = graph_at(dataset, METADATA_GRAPH)
    ledger.add((META.manifest, META.version, Literal(1)))
    record_triple(ledger, META.AddedTriple, g, triple)
    record_triple(ledger, META.RemovedTriple, g, triple)
    before = set(dataset.quads())
    with pytest.raises(ValueError, match="Contradictory entries"):
        restore(dataset)
    assert set(dataset.quads()) == before

CASE = Namespace("urn:effo:implementation-test:")


def normalised_fixture(rows):
    """Normalise the one shared blank node introduced by every_predicate."""
    rows = set(rows)
    blanks = {term for row in rows for term in row if isinstance(term, BNode)}
    assert len(blanks) == 1, "The shared blank node has changed identity across graphs"
    blank = blanks.pop()
    return {tuple(CASE.sharedBlank if term == blank else term for term in row) for row in rows}


def verify_coverage():
    registry = mappings()
    counts = Counter(row["status"] for row in registry.values())
    assert counts == dict(keep=474, reviewed=9, broader=843, proposed=2146, record=2315)
    entries = catalog()["entry_points"]
    schema = read_schema([entries["lean"]], "lean")
    legacy = read_schema([entries["legacy"]], "legacy")
    object_properties = set(schema.subjects(RDF.type, OWL.ObjectProperty))
    assert len(object_properties) == 495
    assert len({str(p).casefold() for p in object_properties}) == 495
    assert set(legacy.subjects(RDF.type, OWL.ObjectProperty)) == registry.keys()
    assert all(p not in object_properties for p, r in registry.items() if r["status"] != "keep")
    assert all(URIRef(r["replacement"]) in object_properties for r in registry.values() if r["replacement"])
    assert len(set(schema.subjects(RDF.type, OWL.DatatypeProperty))) == 252

    # Every approved row aligns to a retained parent in a selected closure.
    old_parents = defaultdict(set)
    for child, p in legacy.subject_objects(RDFS.subPropertyOf):
        old_parents[child].add(p)
    for p, row in registry.items():
        if row["status"] == "broader":
            assert URIRef(row["replacement"]) in set(legacy.transitive_objects(p, RDFS.subPropertyOf))
    return counts


def every_predicate():
    dataset = Dataset()
    registry = mappings()
    targets = {}
    shared = BNode()
    for i, (predicate, row) in enumerate(registry.items()):
        current = CASE[f"graph/{i % 3}"] if i % 4 else DEFAULT
        left = shared if i == 1 else CASE[f"subject/{i}"]
        right = shared if i == 2 else CASE[f"value/{i}"]
        graph_at(dataset, current).add((left, predicate, right))
        targets[predicate] = (left, right, current)
    dataset.default_context.add((shared, CASE.sequence, Literal("0002", datatype=XSD.integer, normalize=False)))
    dataset.graph(CASE["graph/1"]).add((shared, RDFS.label, Literal("example", lang="en-GB")))
    original = normalised_fixture(dataset.quads())
    allowed = frozenset(p for p, row in registry.items() if row["status"] == "proposed")
    result = migrate(dataset, [catalog()["entry_points"]["legacy"]], allowed)
    assert result["replaced"] == 5313 and result["records_only"] == 2315
    assert result["broader_outside_scope"] == result["proposal_not_enabled"] == 0
    for p, row in registry.items():
        s, o, context = targets[p]
        graph = graph_at(dataset, context)
        assert ((s, p, o) in graph) == (row["status"] == "keep")
        if row["status"] in {"broader", "reviewed"}:
            assert (s, URIRef(row["replacement"]), o) in graph, p
        if row["status"] == "record":
            has_record = any((q, FIELDS[0], s) in graph and (q, FIELDS[1], o) in graph
                             for q in graph.subjects(FIELDS[2], URIRef(row["designator"])))
            assert has_record, p
    assert len({(record, g) for record, _, _, g in dataset.quads((None, RDF.type, EFFO.QualifiedRelationRecord, None))}) == result["qualified_records"]
    with TemporaryDirectory() as folder:
        path = Path(folder) / "migrated.trig"
        save_data(dataset, path)
        reopened = read_data(path)
        assert restore(reopened) == 5313
        assert original == normalised_fixture(reopened.quads())
    return result


def scope_and_role_checks():
    registry = mappings()
    s, o = CASE.exampleSubject, CASE.exampleValue
    by_target = defaultdict(list)
    for predicate, row in registry.items():
        if row["status"] == "broader" and row["emission_mode"] == "Direct triple + record on collision":
            by_target[row["replacement"]].append(predicate)
    target, predicates = next((target, terms) for target, terms in by_target.items() if len(terms) > 1)
    a, b = predicates[:2]
    dataset = Dataset()
    dataset.default_context.add((s, a, o))
    dataset.default_context.add((s, b, o))
    dataset.default_context.add((s, URIRef(target), o))
    result = migrate(dataset, [catalog()["entry_points"]["legacy"]])
    assert result["projected"] == 2 and result["collisions"] == 2 and result["qualified_records"] == 2
    assert len(list(dataset.default_context.triples((s, URIRef(target), o)))) == 1
    assert restore(dataset) == 2
    assert set(dataset.default_context) == {(s, a, o), (s, b, o), (s, URIRef(target), o)}

    dataset = Dataset()
    dataset.default_context.add((s, a, o))
    result = migrate(dataset)
    assert result["broader_outside_scope"] == 1 and result["qualified_records"] == 1
    assert (s, URIRef(target), o) not in dataset.default_context
    assert (s, a, o) in legacy_view(dataset).default_context
    assert (s, a, o) not in dataset.default_context
    graph = dataset.default_context
    for record in list(graph.subjects(RDF.type, EFFO.QualifiedRelationRecord)):
        graph.remove((record, None, None))
    assert (s, a, o) not in legacy_view(dataset).default_context

    reviewed = next(p for p, row in registry.items() if row["status"] == "reviewed")
    dataset = Dataset()
    dataset.default_context.add((s, reviewed, o))
    result = migrate(dataset)
    assert result["projected"] == 1 and result["qualified_records"] == 1
    assert (s, reviewed, o) in legacy_view(dataset).default_context
    assert (s, EFFO.hasEvidence, o) in dataset.default_context
    assert all((s, RDF.type, URIRef(c)) in dataset.default_context for c in registry[reviewed]["subject_types"])

    # Version 2's accounting merge must not silently classify a different
    # kind of framework as an AccountingFramework.
    proposal = next(p for p, row in registry.items()
                    if row["status"] == "proposed" and row["replacement"] == str(EFFO.hasAccountingFramework))
    assert target_signatures()[str(EFFO.hasAccountingFramework)]["range"]
    dataset = Dataset()
    dataset.default_context.add((s, proposal, o))
    result = migrate(dataset, accepted=frozenset({proposal}))
    assert result["proposal_signature_blocked"] == 1 and (s, EFFO.hasAccountingFramework, o) not in dataset.default_context

    dataset = Dataset()
    dataset.default_context.add((s, proposal, o))
    signature = target_signatures()[str(EFFO.hasAccountingFramework)]
    for node, side in ((s, "domain"), (o, "range")):
        for type_iri in signature[side]:
            dataset.default_context.add((node, RDF.type, URIRef(type_iri)))
    result = migrate(dataset, accepted=frozenset({proposal}))
    assert result["projected"] == 1 and (s, EFFO.hasAccountingFramework, o) in dataset.default_context


def shape_checks():
    from pyshacl import validate

    legacy = next(p for p, r in mappings().items() if r["status"] == "record")
    dataset = Dataset()
    dataset.default_context.add((CASE.shapeSubject, legacy, CASE.shapeValue))
    migrate(dataset)
    shapes = Graph().parse(ROOT / "constraints/general-consolidation/qualified-relations.ttl")
    graph = dataset.default_context
    success, _, details = validate(graph, shacl_graph=shapes, inference="none", advanced=True)
    assert success, details
    graph.remove((None, FIELDS[1], None))
    success, _, details = validate(graph, shacl_graph=shapes, inference="none", advanced=True)
    assert not success, details


def test_active_inventory_and_duplicate_merges():
    counts = verify_coverage()
    assert sum(counts.values()) == 5787
    from scripts.effo_migrate import workbook_release
    lean = read_schema([catalog()["entry_points"]["lean"]], "lean")
    active = set(lean.subjects(RDF.type, OWL.ObjectProperty))
    all_iris = [str(value).casefold() for value in active]
    assert len(all_iris) == len(set(all_iris)) == 495
    merged = workbook_release()["registry"]["merges"]
    assert len(merged) == 5 and all(URIRef(alias) not in active for alias in merged)
    assert all(URIRef(target) in active for target in merged.values())
    declared = {}
    for member in catalog()["lean"].values():
        for predicate in Graph().parse(ROOT / member["path"]).subjects(RDF.type, OWL.ObjectProperty):
            assert predicate not in declared, (predicate, member["path"], declared[predicate])
            declared[predicate] = member["path"]
    new = {URIRef(row["Predicate IRI"]) for row in workbook_release()["registry"]["predicates"]
           if row["Origin"] == "Proposed"}
    assert len(new) == 19 and new <= declared.keys()
    assert declared.keys() == active
    assert active - {EFFO.assessmentReference, EFFO.assessmentFailureMode} == ({p for p, r in mappings().items() if r['status'] == 'keep'} | new)


def test_all_workbook_rows_round_trip_through_trig():
    result = every_predicate()
    assert result["proposal_signature_blocked"] == 137


def test_scoped_replacements_type_guards_and_collision_handling():
    scope_and_role_checks()


def test_qualified_relation_positive_and_negative_shacl():
    shape_checks()


def test_original_example_graphs_are_recoverable(repository_root):
    examples = repository_root / "validation/examples"
    count = 0
    for path in sorted(examples.rglob("*")):
        if path.suffix not in {".trig", ".ttl"}:
            continue
        dataset = read_data(path)
        before = set(dataset.quads())
        migrate(dataset)
        restore(dataset)
        assert set(dataset.quads()) == before, path.relative_to(examples)
        count += 1
    assert count == 47


def test_read_data_preserves_literal_lexical_form_when_normalisation_enabled(tmp_path, monkeypatch):
    import rdflib

    monkeypatch.setattr(rdflib, "NORMALIZE_LITERALS", True)
    triple = '<urn:test:s> <urn:test:p> "0002"^^<http://www.w3.org/2001/XMLSchema#integer> .\n'
    for extension, content in (("ttl", triple), ("nt", triple),
                               ("trig", "{\n" + triple + "}\n"), ("nq", triple)):
        path = tmp_path / ("input." + extension)
        path.write_text(content, encoding="utf-8")
        dataset = read_data(path)
        values = [str(obj) for _, _, obj, _ in dataset.quads()]
        assert values == ["0002"], extension
    for extension, body in (("ttl", '<urn:test:s> <urn:test:p> +0002, .0250, 02e1 .'),
                            ("trig", '<urn:test:g> { <urn:test:s> <urn:test:p> +0002, .0250, 02e1 . }')):
        path = tmp_path / ("numbers." + extension)
        path.write_text(body, encoding="utf-8")
        dataset = read_data(path)
        assert {str(obj) for _, _, obj, _ in dataset.quads()} == {"+0002", ".0250", "02e1"}
        assert rdflib.NORMALIZE_LITERALS is True
        assert rdflib.NORMALIZE_LITERALS is True
