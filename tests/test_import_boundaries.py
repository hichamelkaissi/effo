from rdflib import Graph, Namespace, OWL, RDF, RDFS


EFFO = Namespace("https://w3id.org/effo/")


def test_every_ontology_import_resolves_offline(ontology_modules, schema_for):
    # A single multi-entry plan visits every component, including isolated heads.
    all_ontologies = schema_for(*ontology_modules)
    all_identifiers = set(all_ontologies.subjects(RDF.type, OWL.Ontology))
    assert len(all_identifiers) == len(ontology_modules)
    assert set(all_ontologies.objects(None, OWL.imports)) <= all_identifiers


def test_core_keeps_specialist_mappings_opt_in(schema_for):
    default = schema_for("ontology/effo.ttl")
    accounting = schema_for("ontology/extensions/epistemology/accounting-framework-query-mappings.ttl")
    scope = schema_for("ontology/extensions/epistemology/core-scope-proposition-mappings.ttl")

    accounting_link = (EFFO.accountingJournalEntryFramework, RDFS.subPropertyOf, EFFO.hasAccountingFramework)
    scope_link = (EFFO.resourceUseContext, RDFS.subPropertyOf, EFFO.hasScopeContext)
    assert accounting_link in accounting
    assert scope_link in scope
    assert accounting_link not in default
    assert scope_link not in default
    assert accounting_link not in scope
    assert scope_link not in accounting


def test_validation_documents_parse_as_rdf(repository_root):
    files = sorted((repository_root / "constraints").rglob("*.ttl"))
    assert files, "No SHACL or benchmark modules were found"
    for path in files:
        assert len(Graph().parse(path, format="turtle")), f"Empty validation document: {path}"
