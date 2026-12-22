"""Verify the public schema, all migrations, graph locality, role collisions and shape failures."""
from io import BytesIO
import json
import subprocess
import tarfile

from pyshacl import validate
import pytest
from rdflib import BNode, Dataset, Graph, Literal, Namespace, OWL, RDF, URIRef

from scripts import authoring_generalisation as rules
from scripts.effo_migrate import (
    DEFAULT, EFFO as E, METADATA_GRAPH, ROOT, catalog, generalise, graph_at, legacy_view, mappings,
    migrate, migrate_workbook, read_data, read_schema, restore, save_data,
)

EX = Namespace("urn:effo:test:generalisation:")
RELEASE = json.loads((rules.REGISTRY / "release.json").read_text())
SHAPES = ROOT / "constraints/general-consolidation/qualified-relations.ttl"


def public_quads(data):
    return {q for q in data.quads() if q[3] not in {rules.LEDGER, METADATA_GRAPH}}


def test_exact_declaration_changes_from_pinned_release():
    archive = subprocess.run(
        ["git", "-C", str(ROOT), "archive", RELEASE["previous_commit"], "ontology"],
        check=True, capture_output=True).stdout
    before = Graph()
    with tarfile.open(fileobj=BytesIO(archive)) as files:
        for member in files:
            if member.isfile() and member.name.endswith(".ttl"):
                before.parse(data=files.extractfile(member).read(), format="turtle")
    after = read_schema([catalog()["entry_points"]["lean"]], "lean")
    for kind, retired, new in ((OWL.Class, set(rules.class_rules()), RELEASE["new_classes"]),
                               (OWL.ObjectProperty, set(rules.predicate_rules()), RELEASE["new_object_properties"]),
                               (OWL.DatatypeProperty, set(), [])):
        old = {t for t in before.subjects(RDF.type, kind) if isinstance(t, URIRef)}
        new_set = {t for t in after.subjects(RDF.type, kind) if isinstance(t, URIRef)}
        assert old - new_set == retired and new_set - old == {E[n] for n in new}
    for path, target, kind in (
        ("ontology/domains/macroeconomics/diamond-overlapping-generations-growth.ttl", E.ModelOptimalityCondition, OWL.Class),
        ("ontology/domains/financial-mathematics/financial-mathematics-epistemic-generalisation.ttl", E.AssertionRecord, OWL.Class),
        ("ontology/extensions/reasoning/scoped-conditional-inference.ttl", E.statesPremise, OWL.ObjectProperty),
    ):
        entry = next(iri for iri, module in catalog()["lean"].items() if module["path"] == path)
        assert (target, RDF.type, kind) in read_schema([entry], "lean")
    assert len(before) == 14797 and len(after) == RELEASE["active"]["triples"]
    retired = rules.class_rules().keys() | rules.predicate_rules().keys()
    assert not any(retired.intersection(t) for t in after)
    assert len(catalog()["lean"]) == RELEASE["active"]["modules"]
    for old in rules.class_rules():
        canonical, facets = rules.type_recipe(old)
        assert facets and canonical
        assert all((c, RDF.type, OWL.Class) in after for c in canonical)
    for target, domains, ranges, _ in rules.predicate_rules().values():
        assert all((p, RDF.type, OWL.ObjectProperty) in after for p in target)
        assert all((c, RDF.type, OWL.Class) in before for c in domains + ranges)


def test_all_retired_types_and_properties_migrate_together_and_restore():
    data = Dataset()
    for i, term in enumerate(rules.class_rules()):
        graph_at(data, DEFAULT if i % 2 else EX.named).add((EX[str(i)], RDF.type, term))
    for i, predicate in enumerate(rules.predicate_rules()):
        graph_at(data, DEFAULT if i % 2 else EX.named).add((EX[str(i)], predicate, EX.object))
    original = set(data.quads())
    counts = generalise(data)
    assert counts == {"retired_type_assertions": 1389, "retired_relation_assertions": 284}
    realised = public_quads(data)
    assert not any(p in rules.predicate_rules() or (p == RDF.type and o in rules.class_rules())
                   for _, p, o, _ in realised)
    for s, p, o, g in original:
        if p == RDF.type:
            assert all((s, RDF.type, t, g) in realised for t in rules.type_recipe(o)[0])
        else:
            assert all((s, t, o, g) in realised for t in rules.predicate_rules()[p][0])
    snapshot = set(data.quads())
    assert generalise(data) == {"retired_type_assertions": 0, "retired_relation_assertions": 0}
    assert set(data.quads()) == snapshot
    restore(data, authoring_only=True)
    assert set(data.quads()) == original


def test_all_workbook_rows_reach_current_authoring_and_restore():
    data = Dataset()
    for i, p in enumerate(mappings()):
        graph_at(data, DEFAULT if i % 2 else EX.named).add((EX[str(i)], p, EX.object))
    original = set(data.quads())
    result = migrate(data)
    assert result["replaced"] == 5313
    assert result["retired_relation_assertions"] >= len(set(rules.predicate_rules()) & mappings().keys())
    assert not any(p in rules.predicate_rules() or (p == RDF.type and o in rules.class_rules())
                   for _, p, o, _ in public_quads(data))
    restore(data)
    assert set(data.quads()) == original


def test_completed_493_migration_upgrades_independently_and_round_trips_trig(tmp_path):
    data = Dataset()
    b = BNode()
    graph_at(data, EX.a).add((b, E.applicationPremise, EX.p))
    graph_at(data, EX.b).add((b, E.conditionalCompositionStepPremise, EX.p))
    graph_at(data, EX.b).add((b, E.statesPremise, EX.p))
    graph_at(data, DEFAULT).add((b, RDF.type, E.DigitalFinanceResearchClaimAccount))
    graph_at(data, DEFAULT).add((b, EX.spelling, Literal("0003", datatype=URIRef("http://www.w3.org/2001/XMLSchema#integer"), normalize=False)))
    migrate_workbook(data)
    previous = set(data.quads())
    generalise(data)
    legacy_view(data)
    assert (b, E.applicationPremise, EX.p) in graph_at(data, EX.a)
    assert (b, E.applicationPremise, EX.p) not in graph_at(data, EX.b)
    restore(data, authoring_only=True)
    assert set(data.quads()) == previous
    generalise(data)
    path = tmp_path / "graph.trig"
    save_data(data, path)
    reopened = read_data(path)
    restore(reopened)
    quads = public_quads(reopened)
    assert len(quads) == 5
    assert len({s for s, _, _, _ in quads}) == 1
    assert all(isinstance(s, BNode) for s, _, _, _ in quads)
    assert any(p == EX.spelling and str(o) == "0003" for _, p, o, _ in quads)


def test_classification_shapes_allow_new_topics_and_reject_crossed_scope():
    data = Dataset()
    graph = data.default_context
    graph.add((EX.subject, RDF.type, E.RamseyEulerCondition))
    graph.add((EX.subject, RDF.type, E.DiamondEulerCondition))
    graph.add((EX.subject, E.hasClassification, EX.native))
    graph.add((EX.native, E.classificationTopic, EX.previouslyUnseenTopic))
    graph.add((EX.subject, E.conditionalCompositionStepPremise, EX.p))
    generalise(data)
    shapes = Graph().parse(SHAPES)
    assert validate(graph, shacl_graph=shapes, inference="none")[0]
    cls = next(graph.subjects(E.classificationScope, rules.VOCAB["family/ramsey-cass-koopmans"]))
    graph.add((cls, E.classificationScope, rules.VOCAB["family/solow-swan"]))
    assert not validate(graph, shacl_graph=shapes, inference="none")[0]


def test_invalid_input_or_conflicting_designator_leaves_source_intact():
    data = Dataset()
    graph = data.default_context
    graph.add((EX.x, E.applicationPremise, Literal("not a resource")))
    snapshot = set(data.quads())
    with pytest.raises(ValueError, match="literal"):
        migrate(data)
    assert set(data.quads()) == snapshot
    graph.remove((None, None, None))
    graph.add((EX.x, RDF.type, E.RamseyEulerCondition))
    c = rules.class_rules()[E.RamseyEulerCondition][1]
    graph.add((c.identifier, E.classificationScope, EX.conflict))
    snapshot = set(data.quads())
    with pytest.raises(ValueError, match="Conflicting"):
        migrate(data)
    assert set(data.quads()) == snapshot
