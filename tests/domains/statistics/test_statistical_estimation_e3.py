"""E3: reusable statistical semantics; fixtures are synthetic, not empirical evidence."""
from hashlib import sha1, sha256
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal
from rdflib.namespace import SH, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
N = Namespace('urn:effo:e3:synthetic:')
MODULE = ROOT/'ontology/domains/statistics/statistical-estimation.ttl'
SHAPES = ROOT/'constraints/domains/statistics/statistical-estimation-structural.ttl'
IRI = E['ontology/domains/statistical-estimation']
DATA = E['ontology/domains/statistical-data']
FOUNDATION = E['ontology/effo']
CLASSES = {E.StatisticalModelSpecification, E.StatisticalEstimand, E.StatisticalEstimator}
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)


def parse(path):
    return Graph().parse(path, format='turtle')


def terms(g):
    return set().union(*(set(g.subjects(RDF.type, kind)) for kind in KINDS))


def test_minimal_module_and_no_truth_or_execution_rules():
    g = parse(MODULE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {IRI}
    assert set(g.objects(IRI, OWL.imports)) == {DATA}
    assert set(g.objects(IRI, OWL.versionIRI)) == {E['ontology/domains/statistical-estimation/0.1.0-alpha.1']}
    assert set(g.subjects(RDF.type, OWL.Class)) == CLASSES
    assert len(set(g.subjects(RDF.type, OWL.ObjectProperty))) == 13
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))
    assert (E.StatisticalModelSpecification, RDFS.subClassOf, E.ModelSpecification) in g
    for cls in CLASSES:
        assert (cls, OWL.disjointWith, E.Occurrence) in g
    for term in terms(g):
        assert (term, RDFS.label, None) in g and (term, RDFS.comment, None) in g
    for predicate in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
                      OWL.propertyChainAxiom, OWL.hasKey, OWL.someValuesFrom,
                      OWL.allValuesFrom, OWL.cardinality, OWL.minCardinality,
                      OWL.maxCardinality, OWL.qualifiedCardinality):
        assert not list(g.triples((None,predicate,None)))
    assert not list(g.subjects(RDF.type, OWL.FunctionalProperty))
    assert not list(g.subjects(RDF.type, OWL.InverseFunctionalProperty))


def test_structural_profile_checks_only_present_links():
    g, s = parse(MODULE), parse(SHAPES)
    for pred in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.rule, SH.construct, SH.select):
        assert not list(s.triples((None,pred,None)))
    for p in g.subjects(RDF.type, OWL.ObjectProperty):
        domain, range_ = g.value(p,RDFS.domain), g.value(p,RDFS.range)
        assert any((shape,SH.targetClass,domain) in s and
                   (prop,SH.path,p) in s and (prop,SH['class'],range_) in s
                   for shape,prop in s.subject_objects(SH.property)), p


def test_live_imports_and_no_duplicate_vocabulary():
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    def select(*roots):
        return {x['iri'] for x in plan(modules, tuple(map(str, roots)))}
    base = select(FOUNDATION)
    assert len(base) == 5
    assert select(DATA) == base | {str(DATA)}
    assert select(IRI) == select(DATA) | {str(IRI)}
    assert modules[str(IRI)]['imports'] == [str(DATA)]
    new = terms(parse(MODULE))
    for iri, entry in modules.items():
        if iri != str(IRI):
            assert not new & terms(parse(ROOT/entry['path'])), iri
    for other in (E['ontology/profiles/effo-financial-networks'], E['ontology/epistemic-evaluation']):
        assert str(other) not in select(IRI)
        assert str(IRI) not in select(other)
        assert select(IRI, other) == select(IRI) | select(other)


def test_live_archive_preserves_accepted_validation_sources():
    lock = json.loads((ROOT/'docs/validation/financial-support-phase6-lock.json').read_text())
    arch = ROOT/'docs/validation/archive/statistics-e3/pre-integration'
    expected = {
        'tests/test_specialised_reasoning_closure.py': '576ee2d81fea88fd6ed4115269fc964fb755d90a',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java': '2186e558a74939efed4559148e72c8c4ee8f225d',
        'scripts/plan_modular_competencies.py': '03d0b6a702a03da1b2f65e9304518e8bab36e0ce',
    }
    for rel, gitsha in expected.items():
        raw = (arch/(rel+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == gitsha
        if rel in lock['phase6_validation_adapter_sha256']:
            assert sha256(raw).hexdigest() == lock['phase6_validation_adapter_sha256'][rel]
        assert raw != (ROOT/rel).read_bytes()


def test_new_formal_competencies_keep_legacy_selections_independent():
    from scripts.plan_modular_competencies import E3_CASES as CASES, LEGACY_CASES, STAT_DATA, STAT_ESTIMATION
    assert len(LEGACY_CASES) == 12
    assert len(CASES) == 16
    assert len({c.name for c in CASES}) == len(CASES)
    for old, current in zip(LEGACY_CASES, CASES):
        assert (old.name,old.roots,old.links) == (current.name,current.roots,current.links)
        assert set(current.excluded) == set(old.excluded) | {STAT_DATA,STAT_ESTIMATION}
    assert {c.name for c in CASES[12:]} == {'statistical-data','statistical-estimation',
                                           'estimation-financial-networks','estimation-epistemic-evaluation'}


def fixture(topic):
    g = Graph(); n = lambda name: N[f'{topic}:{name}']
    def typ(name, cls): g.add((n(name),RDF.type,E[cls]))
    def link(s,p,o): g.add((n(s),E[p],n(o)))
    for name, cls in [('population','StatisticalPopulation'),('variable','StatisticalVariable'),
                      ('dataset','StatisticalDataset'),('source','SourceVersion'),
                      ('target','StatisticalEstimand'),('symbol','MathematicalSymbol'),
                      ('rule','MathematicalFunction'),('estimator','StatisticalEstimator'),
                      ('run','ModelApplication'),('distribution-record','InformationContent')]:
        typ(name,cls)
    link('target','statisticalEstimandPopulation','population')
    link('target','statisticalEstimandDefinition','symbol')
    # Structural SHACL uses explicit types (no OWL inference).
    typ('symbol','InformationContent')
    link('estimator','statisticalEstimatorRule','rule')
    for suffix, value in [('a','0.2'),('b','0.3')]:
        model, proc, estimate, qty = [f'{name}-{suffix}' for name in ('model','proc','estimate','qty')]
        for name, cls in [(model,'StatisticalModelSpecification'),(proc,'StatisticalInference'),
                          (estimate,'StatisticalEstimate'),(qty,'QuantityValue')]:
            typ(name,cls)
        typ(model,'ModelSpecification')
        for s,p,o in [(model,'statisticalModelSpecificationVariable','variable'),(proc,'inferenceDataset','dataset'),
                      (proc,'statisticalInferenceEstimand','target'),(proc,'statisticalInferenceEstimator','estimator'),
                      (proc,'statisticalInferenceSpecification',model),(estimate,'estimateProcedure',proc),
                      (estimate,'statisticalEstimateEstimand','target'),(estimate,'estimateQuantity',qty),
                      (estimate,'statisticalEstimateSource','source')]:
            link(s,p,o)
        g.add((n(qty),E.quantityNumber,Literal(value,datatype=XSD.decimal)))
    link('run','modelApplicationInference','proc-a')
    link('estimate-a','statisticalEstimateApplication','run')
    # No run is asserted for b. A separate, non-scalar output needs no scalar value.
    typ('distribution-estimate','StatisticalEstimate')
    link('distribution-estimate','statisticalEstimateRepresentation','distribution-record')
    return g,n


@pytest.mark.parametrize('topic',['credit-default','equipment-failure'])
def test_competing_estimates_and_explicit_execution(topic):
    g,n = fixture(topic); before=set(g)
    rows = list(g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?estimate ?model ?value ?run WHERE {
          ?estimate e:statisticalEstimateEstimand ?target ; e:estimateProcedure ?procedure ;
                    e:estimateQuantity/e:quantityNumber ?value .
          ?procedure e:statisticalInferenceSpecification ?model ; e:statisticalInferenceEstimator ?estimator .
          OPTIONAL { ?estimate e:statisticalEstimateApplication ?run }
        }''',initBindings={'target':n('target'),'estimator':n('estimator')}))
    assert set(map(tuple,rows)) == {
        (n('estimate-a'),n('model-a'),Literal('0.2',datatype=XSD.decimal),n('run')),
        (n('estimate-b'),n('model-b'),Literal('0.3',datatype=XSD.decimal),None)}
    assert not list(g.objects(n('distribution-estimate'),E.estimateQuantity))
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert not list(g.subjects(RDF.type,E.AssertionRecord))
    assert set(g)==before
    # Explicit RDF retrieval only; formal non-entailment is tested in HermiT CI.


@pytest.mark.parametrize('case',['complete','partial','wrong-target','literal-source','estimator-as-occurrence','wrong-run'])
def test_pyshacl_optional_profile(case):
    from pyshacl import validate
    g,n = fixture('shacl')
    if case=='partial':
        g=Graph()
        for name, cls in [('model','StatisticalModelSpecification'),('target','StatisticalEstimand'),
                          ('estimate','StatisticalEstimate'),('estimator','StatisticalEstimator')]:
            g.add((n(name),RDF.type,E[cls]))
    elif case=='wrong-target':
        g.set((n('estimate-a'),E.statisticalEstimateEstimand,n('estimator')))
    elif case=='literal-source':
        g.set((n('estimate-a'),E.statisticalEstimateSource,Literal('published')))
    elif case=='estimator-as-occurrence':
        g.add((n('estimator'),RDF.type,E.Occurrence))
    elif case=='wrong-run':
        g.set((n('estimate-a'),E.statisticalEstimateApplication,n('proc-a')))
    before=set(g)
    ok,_,report=validate(g,shacl_graph=parse(SHAPES),inference='none',advanced=False)
    assert bool(ok)==(case in ('complete','partial')), str(report)
    assert set(g)==before
