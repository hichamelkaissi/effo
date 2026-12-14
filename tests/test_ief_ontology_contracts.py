"""Shared ontology structural contracts for IEF modules.

This file consolidates repeated header, documentation, and unsafe-axiom tests.
It does not test empirical truth, absent OWL entailments or scientific generality.
Domain-specific positive/negative competencies remain in the original IEF suites.
"""
from functools import lru_cache
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
BASE = "https://w3id.org/effo/ontology/domains/international-economics-finance/"
MODULES = (
    ("relations", "international-relations-foundations", "https://w3id.org/effo/ontology/context"),
    ("production", "trade-production-networks", BASE + "international-relations-foundations"),
    ("accounts", "external-accounts-positions-valuation", BASE + "international-relations-foundations"),
    ("exchange", "exchange-rates-parity-arbitrage", BASE + "external-accounts-positions-valuation"),
    ("markets", "international-financial-markets-exposures", BASE + "exchange-rates-parity-arbitrage"),
    ("crises", "international-crises-integration", BASE + "international-financial-markets-exposures"),
)


@lru_cache(maxsize=len(MODULES))
def _read_module(filename):
    # Tests only inspect these graphs; no mutable application fixtures are cached.
    return Graph().parse(ROOT / "ontology/domains/international-economics-finance" / (filename + ".ttl"), format="turtle")


@pytest.mark.parametrize("topic,filename,import_iri", MODULES, ids=[m[0] for m in MODULES])
def test_module_ontology_identity_and_imports(topic, filename, import_iri):
    g = _read_module(filename)
    ontology = set(g.subjects(RDF.type, OWL.Ontology))
    assert ontology == {URIRef(BASE + filename)}
    document = next(iter(ontology))
    assert set(g.objects(document, OWL.imports)) == {URIRef(import_iri)}
    # IEF1,2,5,6 asserted a single version in their original phase tests;
    # require the same stronger contract consistently across all six.
    assert len(set(g.objects(document, OWL.versionIRI))) == 1


@pytest.mark.parametrize("topic,filename,import_iri", MODULES, ids=[m[0] for m in MODULES])
def test_module_vocabulary_documented(topic, filename, import_iri):
    g = _read_module(filename)
    kinds = (OWL.Class, OWL.ObjectProperty) + ((OWL.DatatypeProperty,) if topic == "exchange" else ())
    for kind in kinds:
        terms = set(g.subjects(RDF.type, kind))
        if topic in {"relations", "production", "crises"}:
            assert terms, (topic, kind)
        for term in terms:
            if topic != "exchange":
                assert str(term).startswith(str(E)), (topic, term)
            assert g.value(term, RDFS.label), (topic, term)
            assert g.value(term, RDFS.comment), (topic, term)
    if topic == "crises":
        assert len(set(g.subjects(RDF.type, OWL.Class))) == 8
        assert len(set(g.subjects(RDF.type, OWL.ObjectProperty))) == 25


@pytest.mark.parametrize(
    "topic,filename,forbidden",
    [
        ("relations", "international-relations-foundations", (OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs, OWL.propertyChainAxiom, OWL.inverseOf)),
        ("accounts", "external-accounts-positions-valuation", (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom, OWL.hasKey)),
        ("crises", "international-crises-integration", (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom, OWL.inverseOf)),
    ],
    ids=["relations", "accounts", "crises"],
)
def test_schema_excludes_unauthorised_global_axioms(topic, filename, forbidden):
    g = _read_module(filename)
    for predicate in forbidden:
        assert not any(g.triples((None, predicate, None))), (topic, predicate)


@pytest.mark.parametrize("topic,filename", [
    ("relations", "international-relations-foundations"),
    ("exchange", "exchange-rates-parity-arbitrage"),
    ("crises", "international-crises-integration"),
], ids=["relations", "exchange", "crises"])
def test_schema_does_not_assert_application_individuals(topic, filename):
    g = _read_module(filename)
    assert not any(g.triples((None, RDF.type, OWL.NamedIndividual)))
    if topic == "relations":
        assert not any(g.triples((None, RDF.type, E.SourceVersion)))
        assert not any(g.triples((None, RDF.type, E.ScientificResult)))


# These equivalent identity/version checks previously lived in individual
# FIR/PET development-phase files. Each row still evaluates its own *real*
# ontology source, so a stage-specific regression cannot hide in another row.
SPECIALIST_IDENTITY_CASES = (
    ("institutional-functions", "financial-institutions-regulation/institutional-functions", "test_financial_institutions_regulation_fir1.py::test_fir1_ontology_identity"),
    ("supervisory-review", "financial-institutions-regulation/supervisory-review", "test_financial_institutions_regulation_fir4.py::test_fir4_ontology_identity"),
    ("prudential-assessment", "financial-institutions-regulation/prudential-assessment", "test_financial_institutions_regulation_fir5.py::test_fir5_identity"),
    ("institutional-information-exchange", "financial-institutions-regulation/institutional-information-exchange", "test_financial_institutions_regulation_fir6.py::test_fir6_identity"),
    ("public-finance", "public-economics/public-finance-arrangements", "test_public_economics_pet1.py::test_pet1_ontology_identity"),
    ("collective-provision", "public-economics/collective-provision-assessments", "test_public_economics_pet2.py::test_pet2_identity"),
    ("tax-incidence", "public-economics/tax-incidence-assessments", "test_public_economics_pet3.py::test_pet3_identity"),
    ("expenditure-distribution", "public-economics/expenditure-distribution-assessments", "test_public_economics_pet4.py::test_pet4_identity"),
)


@pytest.mark.parametrize("case,relative,legacy_test", SPECIALIST_IDENTITY_CASES, ids=[row[0] for row in SPECIALIST_IDENTITY_CASES])
def test_specialist_module_identity_and_exact_version(case, relative, legacy_test):
    g = Graph().parse(ROOT / "ontology/domains" / (relative + ".ttl"), format="turtle")
    iri = URIRef("https://w3id.org/effo/ontology/domains/" + relative)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {iri}, (case, legacy_test)
    assert (iri, OWL.versionIRI, URIRef(str(iri) + "/0.1.0-alpha.1")) in g, (case, legacy_test)
