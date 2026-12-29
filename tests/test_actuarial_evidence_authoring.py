import json
import re

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, SH, URIRef


EFFO = Namespace("https://w3id.org/effo/")
EXAMPLE = Namespace("urn:effo:property-retirement:")
REGISTRY = "registry/governance/property-retirements.json"


def retirement_profiles(root):
    registry = json.loads((root / REGISTRY).read_text(encoding="utf-8"))
    assert registry["format_version"] == 1
    assert registry["profiles"]
    return registry["profiles"]


def role_terms(role):
    return tuple(
        URIRef(role[key])
        for key in ("predicate", "replacement_predicate", "required_subject_type", "required_value_type")
    )


def test_retirement_registry_matches_the_authoring_and_compatibility_modules(repository_root, schema_for):
    registered = set()
    for profile in retirement_profiles(repository_root):
        active = schema_for(profile["authoring_profile"])
        published = schema_for(profile["legacy_profile"])
        assert profile["retirements"]
        retired = {URIRef(role["predicate"]) for role in profile["retirements"]}
        assert len(retired) == len(profile["retirements"])
        assert registered.isdisjoint(retired)
        registered.update(retired)

        assert retired <= set(published.subjects(RDF.type, OWL.ObjectProperty))
        for kind in (OWL.Class, OWL.DatatypeProperty, OWL.ObjectProperty):
            exclusions = retired if kind == OWL.ObjectProperty else set()
            assert set(published.subjects(RDF.type, kind)) - exclusions == set(active.subjects(RDF.type, kind))
        for role in profile["retirements"]:
            legacy, replacement, subject_type, value_type = role_terms(role)
            assert (replacement, RDF.type, OWL.ObjectProperty) in active
            for position in ((legacy, None, None), (None, legacy, None), (None, None, legacy)):
                assert not any(active.triples(position))
            compatibility = Graph().parse(repository_root / role["compatibility_module"])
            assert (legacy, RDF.type, OWL.ObjectProperty) in compatibility
            assert (legacy, OWL.deprecated, Literal(True)) in compatibility
            assert set(compatibility.objects(legacy, RDFS.domain)) == {subject_type}
            assert set(compatibility.objects(legacy, RDFS.range)) == {value_type}
            mapping = Graph().parse(repository_root / role["query_mapping_module"])
            assert (legacy, RDFS.subPropertyOf, replacement) in mapping


def test_retirement_registry_tracks_legacy_shacl_references(repository_root):
    roles = [role for profile in retirement_profiles(repository_root) for role in profile["retirements"]]
    declarations = {URIRef(role["predicate"]): set(role["legacy_shacl_references"]) for role in roles}
    by_name = {str(predicate).removeprefix(str(EFFO)): predicate for predicate in declarations}
    found = {predicate: set() for predicate in declarations}
    for path in (repository_root / "constraints").rglob("*.ttl"):
        relative = path.relative_to(repository_root).as_posix()
        shapes = Graph().parse(path)
        for triple in shapes:
            for term in set(triple) & declarations.keys():
                found[term].add(relative)
        for query in (SH.select, SH.ask, SH.construct):
            for text in shapes.objects(None, query):
                for name in set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", str(text))) & by_name.keys():
                    found[by_name[name]].add(relative)
    assert found == declarations


def test_published_imports_preserve_legacy_types_and_shared_queries(
    repository_root, schema_for, materialise_roles,
):
    for profile in retirement_profiles(repository_root):
        query_schema = schema_for(profile["query_profile"])
        for role in profile["retirements"]:
            legacy, replacement, subject_type, value_type = role_terms(role)
            original_schema = schema_for(role["published_module"])
            original_fact = (EXAMPLE.record, legacy, EXAMPLE.evidence)
            shared_fact = (EXAMPLE.record, replacement, EXAMPLE.evidence)
            original = materialise_roles(original_schema, [original_fact])
            queried = materialise_roles(query_schema, [original_fact])
            for result in (original, queried):
                assert original_fact in result
                assert (EXAMPLE.record, RDF.type, subject_type) in result
                assert (EXAMPLE.evidence, RDF.type, value_type) in result
            assert shared_fact in queried
            generic = materialise_roles(query_schema, [shared_fact])
            assert original_fact not in generic


def test_canonical_evidence_preserves_results_and_asserted_validation(
    repository_root, schema_for, materialise_roles,
):
    for profile in retirement_profiles(repository_root):
        active = schema_for(profile["authoring_profile"])
        query_schema = schema_for(profile["query_profile"])
        canonical = Graph()
        for child, parent in active.subject_objects(RDFS.subClassOf):
            if isinstance(child, URIRef) and isinstance(parent, URIRef):
                canonical.add((child, RDFS.subClassOf, parent))

        shapes = Graph()
        assert profile["authoring_shape_paths"]
        for path in profile["authoring_shape_paths"]:
            shapes.parse(repository_root / path)
        legacy_facts = []
        for index, role in enumerate(profile["retirements"]):
            predicate, replacement, subject_type, value_type = role_terms(role)
            record = EXAMPLE[f"record/{index}"]
            evidence = EXAMPLE[f"evidence/{index}"]
            legacy_fact = (record, predicate, evidence)
            shared_fact = (record, replacement, evidence)
            types = ((record, RDF.type, subject_type), (evidence, RDF.type, value_type))
            before = materialise_roles(query_schema, [legacy_fact])
            after = materialise_roles(active, [shared_fact, *types])
            assert set(before.subject_objects(replacement)) == set(after.subject_objects(replacement)) == {
                (record, evidence)
            }
            for node in (record, evidence):
                assert set(before.objects(node, RDF.type)) == set(after.objects(node, RDF.type))
            legacy_facts.append(legacy_fact)
            for fact in (
                shared_fact, *types,
                (record, EFFO.assessmentTarget, EXAMPLE.claim),
                (record, EFFO.assessor, EXAMPLE.reviewer),
                (record, EFFO.assessmentMethod, EXAMPLE.method),
                (EXAMPLE.method, RDF.type, EFFO.AssessmentMethod),
                (record, EFFO.assessmentConclusion, EFFO.Inconclusive),
                (record, EFFO.assessmentKind, EFFO.EpistemicEvaluation),
            ):
                canonical.add(fact)

        legacy = canonical + Graph()
        for fact in legacy_facts:
            legacy.add(fact)
        for graph in (legacy, canonical):
            conforms, _, detail = validate(graph, shacl_graph=shapes, inference="none", advanced=True)
            assert conforms, detail
        canonical.remove((EXAMPLE["record/0"], EFFO.assessmentMethod, EXAMPLE.method))
        conforms, report, detail = validate(canonical, shacl_graph=shapes, inference="none", advanced=True)
        assert not conforms, detail
        assert (None, SH.resultPath, EFFO.assessmentMethod) in report
