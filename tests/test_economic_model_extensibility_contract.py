"""Cross-domain design contract: new economic models must not need a new textbook family."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:extensibility-contract:')


def parse(path):
    return Graph().parse(ROOT / path, format='turtle')


def test_unclassified_new_model_uses_foundation_only():
    g = Graph()
    g.add((X.unclassified, RDF.type, E.ModelSpecification))
    assert not list(g.objects(X.unclassified, E.macroeconomicModelCaseFamily))
    assert (X.unclassified, RDF.type, E.ModelSpecification) in g
    ontology = parse('ontology/domains/macroeconomics/macroeconomic-model-evolution.ttl')
    assert (E.EconomicNovelModelRegistration, RDFS.subClassOf, E.InformationContent) in ontology
    assert not list(ontology.triples((None, OWL.equivalentClass, None)))


def test_model_revision_is_not_automatic_subclass_or_equivalence():
    g = parse('ontology/domains/macroeconomics/macroeconomic-model-evolution.ttl')
    assert (E.economicModelRevisionParentModel, RDF.type, OWL.ObjectProperty) in g
    assert (E.economicModelRevisionChildModel, RDF.type, OWL.ObjectProperty) in g
    assert not list(g.triples((None, OWL.equivalentClass, None)))
    assert not list(g.triples((None, OWL.equivalentProperty, None)))


def test_open_ended_model_family_is_not_capped():
    shapes = parse('constraints/domains/macroeconomics/macroeconomic-models.ttl')
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        for prop in shapes.objects(shape, SH.property):
            if shapes.value(prop, SH.path) == E.macroeconomicModelCaseFamily:
                assert shapes.value(prop, SH.maxCount) is None
    g = Graph()
    g.add((X.model, RDF.type, E.MacroeconomicModelCase))
    for i in range(5):
        group = X[f'new-family-{i}']
        g.add((X.model, E.macroeconomicModelCaseFamily, group))
        g.add((group, RDF.type, E.MacroeconomicModelFamily))
    assert len(list(g.objects(X.model, E.macroeconomicModelCaseFamily))) == 5


def test_benchmark_requirements_are_not_generic_model_requirements():
    for rel in [
        'constraints/domains/macroeconomics/solow-swan-growth.ttl',
        'constraints/domains/macroeconomics/ramsey-cass-koopmans-growth.ttl',
        'constraints/domains/macroeconomics/diamond-overlapping-generations-growth.ttl',
    ]:
        g = parse(rel)
        # Generic ModelSpecification cannot be targeted by canonical textbook constraints.
        assert not list(g.subjects(SH.targetClass, E.ModelSpecification)), rel
        assert not list(g.subjects(SH.targetClass, E.MacroeconomicModelCase)), rel


def test_reference_data_is_not_represented_as_owl_tbox():
    # Synthetic model versions and paper-specific scenarios belong to fixtures.
    g = parse('tests/fixtures/domains/diamond_olg_positive.ttl')
    assert (X.model, RDF.type, OWL.Class) not in g
    assert any(True for _ in g.subjects(RDF.type, E.EconomicNovelModelRegistration))
