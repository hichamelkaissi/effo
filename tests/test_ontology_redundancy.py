"""Redundancy screen regression with positive and negative controls."""
from scripts.audit_ontology_redundancy import audit, ROOT


def test_redundancy_inventory_covers_repository():
    report = audit(ROOT)
    from scripts.check_ontology_coherence import audit as coherence
    existing = coherence(ROOT)
    assert report["ontology_files"] == existing["ontology_files"]
    assert sum(report["counts"].values()) == existing["unique_declared_terms"]
    assert len(report["inventory"]) == sum(report["counts"].values())


def test_redundancy_screen_respects_imports_and_entity_kinds(tmp_path):
    folder = tmp_path / "ontology"
    folder.mkdir()
    prefix = """@prefix e: <https://w3id.org/effo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""
    (folder / "base.ttl").write_text(prefix + """
e:Base a owl:Ontology .
e:A a owl:Class ; rdfs:subClassOf e:B, e:C ; rdfs:label "shared" .
e:B a owl:Class ; rdfs:subClassOf e:C .
e:C a owl:Class .
e:p a owl:ObjectProperty ; rdfs:label "shared" ; rdfs:domain e:A ; rdfs:range e:C .
e:q a owl:ObjectProperty ; rdfs:domain e:A ; rdfs:range e:C .
e:d a owl:DatatypeProperty .
e:i a owl:NamedIndividual .
""", encoding="utf-8")
    (folder / "other.ttl").write_text(prefix + """
e:Other a owl:Ontology .
e:D a owl:Class ; rdfs:subClassOf e:E, e:F .
e:E a owl:Class .
e:F a owl:Class .
""", encoding="utf-8")
    (folder / "bridge.ttl").write_text(prefix + """
e:Bridge a owl:Ontology ; owl:imports e:Other .
e:E rdfs:subClassOf e:F .
""", encoding="utf-8")
    r = audit(tmp_path)
    assert len(r["inventory"]) == 9 + 1
    assert {(x["subject"],x["object"]) for x in r["redundant_named_hierarchy_edges"]} == {
        ("https://w3id.org/effo/A","https://w3id.org/effo/C")}
    assert not r["same_kind_label_candidates"]
    assert any(set(g["iris"]) == {"https://w3id.org/effo/p","https://w3id.org/effo/q"}
               for g in r["same_named_signature_candidates"])
    assert not r["mutual_named_subsumption"]


def test_live_consolidation_removes_audited_redundancy():
    from rdflib import Graph, Namespace, RDF, RDFS, OWL
    from scripts.ontology_consolidation_v1 import verify_migration
    from scripts.check_ontology_coherence import audit as coherence
    verify_migration(ROOT)
    report = audit(ROOT)
    assert report["same_kind_label_candidates"] == []
    assert report["same_kind_definition_candidates"] == []
    assert report["redundant_named_hierarchy_edges"] == []
    assert coherence(ROOT)["shared_labels_review"] == []
    E = Namespace("https://w3id.org/effo/")
    g = Graph()
    for path in sorted((ROOT / "ontology").rglob("*.ttl")):
        g.parse(path, format="turtle")
    import json
    from rdflib import URIRef
    migration = json.loads((ROOT / 'registry/governance/ontology-consolidation-v1.json').read_text())
    for row in migration['retired_properties'] + migration.get('renamed_properties', []):
        retired, canonical = URIRef(row['iri']), URIRef(row['replacement'])
        assert not list(g.triples((retired, None, None)))
        assert not list(g.triples((None, retired, None)))
        assert not list(g.triples((None, None, retired)))
        assert (canonical, RDF.type, OWL.ObjectProperty) in g
    for row in migration.get('renamed_datatype_properties', []):
        retired, canonical = URIRef(row['iri']), URIRef(row['replacement'])
        assert not any(g.triples((retired, None, None)))
        assert not any(g.triples((None, retired, None)))
        assert not any(g.triples((None, None, retired)))
        assert (canonical, RDF.type, OWL.DatatypeProperty) in g
    for row in migration.get('retired_classes', []):
        retired, canonical = URIRef(row['iri']), URIRef(row['replacement'])
        assert not list(g.triples((retired, None, None)))
        assert not list(g.triples((None, retired, None)))
        assert not list(g.triples((None, None, retired)))
        assert (canonical, RDF.type, OWL.Class) in g
    for c in (E.SubjectiveProbabilitySpecification, E.SubjectiveExpectedUtilitySpecification):
        assert (c, RDFS.subClassOf, E.InformationContent) not in g
        assert E.InformationContent in set(g.transitive_objects(c, RDFS.subClassOf))
