"""E7: bounded generality, modular imports, and shared KG/OWL fixtures."""
from pathlib import Path

import pytest
from rdflib import Graph, Literal, OWL, RDF, RDFS, URIRef
from rdflib.namespace import SH
from scripts.inspect_ontology_modules import inventory, plan
from scripts.statistical_e7_competencies import (
    CASES, E, EPISTEMIC, FOUNDATION, NETWORK, STATISTICS, fixture, selected, write_cases,
)

ROOT = Path(__file__).resolve().parents[3]
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)


def parse(path):
    return Graph().parse(path, format='turtle')


def declared(g):
    return set().union(*(set(g.subjects(RDF.type, k)) for k in KINDS))


def test_statistical_branch_generality():
    modules = inventory(ROOT)
    terms = set()
    forbidden = (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom,
                 OWL.hasKey, OWL.someValuesFrom, OWL.allValuesFrom, OWL.hasValue,
                 OWL.cardinality, OWL.minCardinality, OWL.maxCardinality,
                 OWL.qualifiedCardinality, OWL.minQualifiedCardinality, OWL.maxQualifiedCardinality,
                 OWL.oneOf)
    for iri in STATISTICS:
        g = parse(ROOT/modules[iri]['path'])
        expected = {STATISTICS[0]} if iri == STATISTICS[1] else {FOUNDATION}
        assert set(modules[iri]['imports']) == expected, iri
        new = declared(g)
        assert not new & terms, iri
        terms |= new
        for t in new:
            assert (t,RDFS.label,None) in g and (t,RDFS.comment,None) in g, t
        for p in forbidden:
            assert not list(g.triples((None,p,None))), (iri,p)
        for k in (OWL.NamedIndividual, OWL.FunctionalProperty, OWL.InverseFunctionalProperty,
                  OWL.TransitiveProperty, OWL.SymmetricProperty):
            assert not list(g.subjects(RDF.type,k)), (iri,k)
    for iri, row in modules.items():
        if iri not in STATISTICS:
            assert not terms & declared(parse(ROOT/row['path'])), iri
    # These opt-in structural shapes validate present links, not completeness.
    for iri in STATISTICS:
        name = iri.rsplit('/',1)[1]
        s = parse(ROOT/'constraints/domains/statistics'/(name+'-structural.ttl'))
        for p in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.rule, SH.construct, SH.select):
            assert not list(s.triples((None,p,None))), (name,p)


@pytest.mark.parametrize('case', CASES)
def test_selected_imports(case):
    modules = inventory(ROOT)
    rows = selected(ROOT,case,modules)
    actual = {r['iri'] for r in rows}
    base = {r['iri'] for r in plan(modules,[FOUNDATION])}
    assert set(STATISTICS) <= actual
    assert base <= actual
    if case == 'equipment-reliability':
        assert actual == base | set(STATISTICS)
    assert (EPISTEMIC in actual) == (EPISTEMIC in CASES[case])
    assert (NETWORK in actual) == (NETWORK in CASES[case])
    for iri in STATISTICS:
        assert iri not in {r['iri'] for r in plan(modules,[NETWORK])}
    seen = set()
    for row in rows:
        assert set(row['imports']) <= seen
        assert row['iri'] not in seen
        seen.add(row['iri'])


@pytest.mark.parametrize('case', CASES)
def test_kg_retains_source_attribution_and_missingness(case):
    g,n = fixture(case)
    rows = g.query('''PREFIX e: <https://w3id.org/effo/>
      SELECT ?record ?stance ?source ?evidence WHERE {
        ?result e:statisticalInferenceResultAssertion ?record .
        ?record e:assertsContent ?claim ; e:stance ?stance ;
                e:hasProvenance/e:sourceVersion ?source .
        ?evaluation e:statisticalEvaluationConclusionRecord ?record ; e:hasEvidence ?evidence .
      }''', initBindings={'result':n.result,'claim':n.claim})
    assert set(map(tuple,rows)) == {
        (n['record-a'],E.Affirmed,n['source-a'],n['shared-evidence']),
        (n['record-b'],E.Denied,n['source-b'],n['shared-evidence']),
    }
    assert (n['record-a'],OWL.differentFrom,n['record-b']) in g
    assert (n.result,E.statisticalInferenceResultApplication,n['reported-run']) not in g
    assert (n.atomic,E.objectResource,n['reported-run']) in g
    assert (n.designator,E.predicateIRI,None) in g
    assert list(g.objects(n.datum,E.statisticalDatumLiteral)) == [Literal(0)]
    assert not list(g.objects(n.missing,E.statisticalDatumLiteral))
    # Explicit RDF retrieval, not logical non-entailment; HermiT checks that separately.
    if case == 'financial-exposure':
        assert (n['liability-entry'],E.financialNetworkLiabilityEntryDebtor,n.unit) in g
        assert (n['observed-result'],E.statisticalInferenceResultApplication,n['observed-run']) in g
    elif case == 'equipment-reliability':
        assert (n.NovelReliabilityEstimator,RDFS.subClassOf,E.StatisticalEstimator) in g
        assert not list(g.objects(n.dataset,E.statisticalDatasetSample))
        assert not list(g.objects(n.procedure,E.statisticalInferenceSpecification))
    else:
        assert set(g.subjects(E.identificationTarget,n.target)) == {n.identification,n['alternative-identification']}


def test_roundtrip_owl_fixture_and_manifest(tmp_path,monkeypatch):
    import socket
    import urllib.request
    def deny(*args,**kwargs):
        raise AssertionError('Unexpected network access during local planning')
    monkeypatch.setattr(socket.socket,'connect',deny)
    monkeypatch.setattr(socket.socket,'connect_ex',deny)
    monkeypatch.setattr(urllib.request,'urlopen',deny)
    out = tmp_path/'cases'
    write_cases(ROOT,out)
    assert {p.name for p in out.iterdir()} == set(CASES)
    for case in CASES:
        g,n = fixture(case)
        assert set(Graph().parse(out/case/'fixture.rdf',format='xml')) == set(g)
        assert (n.ontology,RDF.type,OWL.Ontology) in g
        rows = [line.split('\t') for line in (out/case/'modules.tsv').read_text().splitlines()]
        assert rows == [[r['iri'],r['path']] for r in selected(ROOT,case)]
    with pytest.raises(FileExistsError):
        write_cases(ROOT,out)


def test_unresolved_import_fails_closed():
    modules = inventory(ROOT)
    modules[STATISTICS[0]] = {**modules[STATISTICS[0]],
        'imports': [*modules[STATISTICS[0]]['imports'], 'https://example.invalid/unknown-ontology']}
    with pytest.raises(ValueError,match='Unresolved ontology IRI'):
        selected(ROOT,'equipment-reliability',modules)


@pytest.mark.parametrize('case', CASES)
@pytest.mark.parametrize('invalid', [False,True], ids=['valid','wrong-target'])
def test_combined_optional_structural_profiles(case,invalid):
    from pyshacl import validate
    g,n = fixture(case)
    # This is the explicitly typed structural-validation view. The OWL fixture
    # leaves the estimator type to inference (or an application-local subclass).
    g.add((n.estimator,RDF.type,E.StatisticalEstimator))
    for row in selected(ROOT,case):
        for a,p,b in parse(ROOT/row['path']).triples((None,RDFS.subClassOf,None)):
            if isinstance(a,URIRef) and isinstance(b,URIRef):
                g.add((a,p,b))
    if invalid:
        g.add((n.event,RDF.type,E.Occurrence))
        g.set((n.identification,E.identificationTarget,n.event))
    shapes = Graph()
    for iri in STATISTICS:
        shapes += parse(ROOT/'constraints/domains/statistics'/(iri.rsplit('/',1)[1]+'-structural.ttl'))
    before = set(g)
    ok,_,report = validate(g,shacl_graph=shapes,inference='none',advanced=False)
    assert bool(ok) == (not invalid), str(report)
    assert set(g) == before
