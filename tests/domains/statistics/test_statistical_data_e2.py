"""E2: general statistical data, optional structural validation and import boundaries."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from rdflib.namespace import SH
import pytest

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:e2:synthetic:')
MODULE = ROOT / 'ontology/domains/statistics/statistical-data.ttl'
SHAPES = ROOT / 'constraints/domains/statistics/statistical-data-structural.ttl'
IRI = E['ontology/domains/statistical-data']
FOUNDATION = E['ontology/effo']
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)


def test_module_contract():
    g = Graph().parse(MODULE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {IRI}
    assert set(g.objects(IRI, OWL.imports)) == {FOUNDATION}
    assert set(g.objects(IRI, OWL.versionIRI)) == {E['ontology/domains/statistical-data/0.1.0-alpha.2']}
    assert len(set(g.subjects(RDF.type, OWL.Class))) == 5
    for k in KINDS:
        for t in g.subjects(RDF.type, k):
            assert (t, RDFS.label, None) in g and (t, RDFS.comment, None) in g
    for pred in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
                 OWL.propertyChainAxiom, OWL.hasKey, OWL.cardinality,
                 OWL.minCardinality, OWL.maxCardinality):
        assert not list(g.triples((None, pred, None)))
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))


def test_structural_shapes_are_optional_and_open():
    g = Graph().parse(SHAPES)
    for pred in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.rule, SH.construct, SH.select):
        assert not list(g.triples((None, pred, None)))


def test_live_import_closure_and_unique_vocabulary():
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    closure = {e['iri'] for e in plan(modules, [str(IRI)])}
    base = {e['iri'] for e in plan(modules, [str(FOUNDATION)])}
    assert len(base) == 5 and closure == base | {str(IRI)}
    new = Graph().parse(MODULE)
    terms = set().union(*(set(new.subjects(RDF.type, k)) for k in KINDS))
    for iri, entry in modules.items():
        if iri == str(IRI):
            continue
        g = Graph().parse(ROOT / entry['path'])
        assert not terms.intersection(set().union(*(set(g.subjects(RDF.type, k)) for k in KINDS))), iri
    # Both finance and epistemic evaluation are optional, never implicit.
    for other in (str(E['ontology/profiles/effo-financial-networks']), str(E['ontology/epistemic-evaluation'])):
        assert other not in closure
        assert {e['iri'] for e in plan(modules, [str(IRI), other])} == closure | {e['iri'] for e in plan(modules, [other])}


def fixture(topic):
    g = Graph()
    n = lambda s: F[f'{topic}:{s}']
    for name, cls in [('population', E.StatisticalPopulation), ('sample', E.StatisticalSample),
                      ('design', E.SamplingDesign), ('dataset', E.StatisticalDataset),
                      ('derived', E.StatisticalDataset), ('variable', E.StatisticalVariable),
                      ('unit', E.Entity), ('source', E.SourceVersion), ('activity', E.Occurrence),
                      ('a', E.StatisticalDatum), ('b', E.StatisticalDatum), ('missing', E.StatisticalDatum)]:
        g.add((n(name), RDF.type, cls))
    for s,p,o in [('sample', E.statisticalSamplePopulation, 'population'), ('sample', E.statisticalSampleDesign, 'design'),
                  ('dataset', E.statisticalDatasetSample, 'sample'), ('dataset', E.statisticalDatasetSource, 'source'),
                  ('derived', E.statisticalDatasetDerivedFrom, 'dataset'), ('derived', E.statisticalDatasetDatum, 'b'),
                  ('dataset', E.statisticalDatasetDatum, 'a'), ('dataset', E.statisticalDatasetDatum, 'missing'),
                  ('b', E.statisticalDatumGeneration, 'activity')]:
        g.add((n(s), p, n(o)))
    for name in ('a','b','missing'):
        g.add((n(name), E.statisticalDatumVariable, n('variable')))
        g.add((n(name), E.statisticalDatumUnit, n('unit')))
    g.add((n('a'), E.statisticalDatumLiteral, Literal(0)))
    g.add((n('b'), E.statisticalDatumLiteral, Literal(1)))
    return g, n


@pytest.mark.parametrize('topic', ['loan-default', 'equipment-failure'])
def test_shared_pattern_repeated_unit_and_missing_value(topic):
    g,n = fixture(topic)
    rows = list(g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?datum ?value WHERE { ?datum e:statisticalDatumUnit ?unit .
        OPTIONAL { ?datum e:statisticalDatumLiteral ?value } }''', initBindings={'unit':n('unit')}))
    assert set(map(tuple,rows)) == {(n('a'),Literal(0)),(n('b'),Literal(1)),(n('missing'),None)}
    assert (n('derived'), E.statisticalDatasetDerivedFrom, n('dataset')) in g
    assert (n('b'), E.statisticalDatumGeneration, n('activity')) in g
    # Explicit RDF checks, not OWL non-entailment.
    assert (n('sample'), RDF.type, E.StatisticalDataset) not in g
    assert (n('a'), RDF.type, E.Occurrence) not in g
    assert (n('variable'), RDF.type, E.RandomVariable) not in g


@pytest.mark.parametrize('case', ['complete', 'incomplete', 'wrong-source', 'wrong-variable', 'literal-as-unit'])
def test_opt_in_shacl(case):
    from pyshacl import validate
    g,n = fixture('shacl')
    if case == 'incomplete':
        g = Graph(); g.add((n('unknown'), RDF.type, E.StatisticalDatum))
    elif case == 'wrong-source':
        g.set((n('dataset'), E.statisticalDatasetSource, n('variable')))
    elif case == 'wrong-variable':
        g.set((n('a'), E.statisticalDatumVariable, n('unit')))
    elif case == 'literal-as-unit':
        g.set((n('a'), E.statisticalDatumUnit, Literal('not an entity')))
    before = set(g)
    ok,_,report = validate(g, shacl_graph=Graph().parse(SHAPES), inference='none', advanced=False)
    assert bool(ok) == (case in ('complete','incomplete')), str(report)
    assert set(g) == before
