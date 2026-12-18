"""AP5: intertemporal semantics, information timing and reusable graph fixtures."""
from hashlib import sha1
from pathlib import Path
import json
from scripts.ontology_consolidation_v1 import migrated_owl_pass_entries

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
IRI = E['ontology/domains/asset-pricing-intertemporal']
FOUNDATION = E['ontology/effo']
MODULE = ROOT/'ontology/domains/asset-pricing/asset-pricing-intertemporal.ttl'
SHAPES = ROOT/'constraints/domains/asset-pricing/asset-pricing-intertemporal-structural.ttl'
PROPS = {
    E.intertemporalSubject: E.Entity,
    E.intertemporalOrigin: E.Entity,
    E.intertemporalTarget: E.Entity,
    E.intertemporalRepresentation: E.InformationContent,
    E.intertemporalInformationBasis: E.Entity,
}


def parse(path):
    return Graph().parse(path, format='turtle')


def terms(g):
    return {t for k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
                        OWL.AnnotationProperty, OWL.NamedIndividual) for t in g.subjects(RDF.type, k)}


def test_minimal_open_schema():
    g = parse(MODULE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {IRI}
    assert set(g.objects(IRI, OWL.imports)) == {FOUNDATION}
    assert set(g.objects(IRI, OWL.versionIRI)) == {E['ontology/domains/asset-pricing-intertemporal/0.1.0-alpha.1']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.IntertemporalRelationSpecification}
    assert set(g.objects(E.IntertemporalRelationSpecification, RDFS.subClassOf)) == {E.InformationContent}
    assert set(g.objects(E.IntertemporalRelationSpecification, OWL.disjointWith)) == {E.Occurrence}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPS)
    for p, r in PROPS.items():
        assert set(g.objects(p, RDFS.domain)) == {E.IntertemporalRelationSpecification}
        assert set(g.objects(p, RDFS.range)) == {r}
    for t in terms(g):
        assert (t, RDFS.label, None) in g and (t, RDFS.comment, None) in g
    for k in (OWL.NamedIndividual, OWL.DatatypeProperty, OWL.FunctionalProperty,
              OWL.InverseFunctionalProperty, OWL.TransitiveProperty, OWL.Restriction):
        assert not list(g.subjects(RDF.type, k))
    for p in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
              OWL.propertyChainAxiom, OWL.hasKey, OWL.oneOf, OWL.unionOf):
        assert not list(g.triples((None, p, None)))


def test_optional_structural_shapes():
    s = parse(SHAPES)
    for p in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.minInclusive,
              SH.maxInclusive, SH.rule, SH.select, SH.construct):
        assert not list(s.triples((None, p, None)))
    for p, r in PROPS.items():
        assert any((shape, SH.targetClass, E.IntertemporalRelationSpecification) in s and
                   (prop, SH.path, p) in s and (prop, SH['class'], r) in s and
                   (prop, SH.nodeKind, SH.BlankNodeOrIRI) in s
                   for shape, prop in s.subject_objects(SH.property)), p


def selected_schema(*roots):
    from scripts.inspect_ontology_modules import inventory, plan
    entries = plan(inventory(ROOT), tuple(map(str, roots)))
    g = Graph()
    for entry in entries:
        g.parse(ROOT/entry['path'], format='turtle')
    return entries, g


def test_live_imports_and_no_duplicate_terms():
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    def select(*roots):
        return {x['iri'] for x in plan(modules, tuple(map(str, roots)))}
    assert len(select(FOUNDATION)) == 5
    assert select(IRI) == select(FOUNDATION) | {str(IRI)}
    new = terms(parse(MODULE))
    for iri, entry in modules.items():
        if iri != str(IRI):
            assert not new & terms(parse(ROOT/entry['path'])), iri
    for other in (E['ontology/domains/asset-pricing-payoffs'], E['ontology/domains/asset-pricing-portfolio'],
                  E['ontology/domains/asset-pricing-mechanisms'], E['ontology/domains/statistical-inference'],
                  E['ontology/epistemic-evaluation'], E['ontology/profiles/effo-financial-networks'],
                  E['ontology/profiles/effo-accounting']):
        assert str(other) not in select(IRI) and str(IRI) not in select(other)
        assert select(IRI, other) == select(IRI) | select(other)
    _, schema = selected_schema(IRI)
    for c in set(PROPS.values()) | {E.Occurrence, E.TemporalContext, E.MathematicalSymbol}:
        assert (c, RDF.type, OWL.Class) in schema


def test_archived_adapters_and_previous_evidence():
    expected = {
        'tests/test_specialised_reasoning_closure.py':'3b736d88257d958cf88d04afd74f5bc367ecb6db',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java':'2f5d77173021a437fc9d44a11120836a58558c61',
        'docs/validation/owl-pass-contract.json':'912c9268172efc945a5ee92ce89a96a71e81ece2',
        'tests/test_unified_evidence.py':'02de9df42386cad3be9514068b946c6077b0b5f1',
    }
    archive = ROOT/'docs/validation/archive/asset-pricing-ap5/pre-integration'
    for rel, h in expected.items():
        raw = (archive/(rel+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == h, rel
    old = json.loads((archive/'docs/validation/owl-pass-contract.json.txt').read_text())
    new = json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
    entries = new['expected_pass_entries']
    assert entries[:250] == migrated_owl_pass_entries(ROOT, old['expected_pass_entries'])
    assert len(entries) == len(set(entries)) >= 258
    assert sum(label.startswith('AP5: ') for label in entries) == 8
    assert new['question_controls'] == old['question_controls']
    assert new['requirement_controls'] == old['requirement_controls']
    java = (ROOT/'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java').read_text()
    for label in entries[250:258]:
        assert label.startswith('AP5: ') and java.count('"'+label+'"') == 1


def fixture(topic):
    g = Graph(); n = Namespace('urn:effo:ap5:'+topic+':')
    def t(node, cls): g.add((node, RDF.type, cls))
    def l(a,p,b): g.add((a,p,b))
    t(n.relation,E.IntertemporalRelationSpecification);t(n.model,E.ModelSpecification)
    t(n.subject,E.Entity);t(n.expression,E.MathematicalSymbol)
    l(n.model,E.specificationComponent,n.relation);l(n.relation,E.intertemporalSubject,n.subject)
    l(n.relation,E.intertemporalRepresentation,n.expression);l(n.expression,E.symbolScope,n.model)
    if topic=='pricing':
        # Model-local symbolic arguments, no imposed calendar or time grid.
        for v in (n.t,n.s,n.u):
            t(v,E.MathematicalSymbol);l(v,E.symbolScope,n.model)
        l(n.relation,E.intertemporalOrigin,n.t);l(n.relation,E.intertemporalTarget,n.s)
        l(n.relation,E.intertemporalTarget,n.u)
        t(n.information,E.MathematicalObject);l(n.relation,E.intertemporalInformationBasis,n.information)
    elif topic=='retrospective':
        # Distinct publication, decision and availability dates.
        for node, endpoint, date in [(n.origin,n.o,'2025-01-02T12:00:00+00:00'),
                                      (n.target,n.t,'2025-02-02T12:00:00+00:00'),
                                      (n.published,n.p,'2025-01-01T12:00:00+00:00'),
                                      (n.available,n.a,'2025-01-05T12:00:00+00:00')]:
            t(node,E.TemporalContext);t(endpoint,E.TemporalEndpoint)
            l(node,E.temporalDomain,E.OffsetInstant);l(node,E.temporalKind,E.Instant)
            l(node,E.startEndpoint,endpoint);l(endpoint,E.endpointMode,E.Exact)
            l(endpoint,E.endpointValue,Literal(date,datatype=XSD.dateTime))
        l(n.relation,E.intertemporalOrigin,n.origin);l(n.relation,E.intertemporalTarget,n.target)
        t(n.source,E.SourceVersion);t(n.unknownSource,E.SourceVersion)
        t(n.availability,E.AvailabilityRecord);t(n.audience,E.Entity)
        l(n.source,E.publicationTime,n.published);l(n.source,E.hasAvailability,n.availability)
        l(n.availability,E.availabilityTime,n.available);l(n.availability,E.audience,n.audience)
        l(n.relation,E.intertemporalInformationBasis,n.source)
        l(n.relation,E.intertemporalInformationBasis,n.unknownSource)
    elif topic=='engineering':
        # A novel non-financial transition with an unknown horizon.
        t(n.NovelTransition,OWL.Class);l(n.NovelTransition,RDFS.subClassOf,E.IntertemporalRelationSpecification)
        t(n.relation,n.NovelTransition);t(n.origin,E.MathematicalSymbol)
        l(n.origin,E.symbolScope,n.model);l(n.relation,E.intertemporalOrigin,n.origin)
        t(n.otherModel,E.ModelSpecification);t(n.otherRelation,E.IntertemporalRelationSpecification)
        l(n.otherModel,E.specificationComponent,n.otherRelation)
        l(n.otherRelation,E.intertemporalSubject,n.subject)
        l(n.otherRelation,E.intertemporalOrigin,n.origin);l(n.otherRelation,E.intertemporalTarget,n.origin)
    else: raise ValueError(topic)
    return g,n


def test_symbolic_multiperiod_pricing_retrieval():
    g,n=fixture('pricing')
    rows=g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?origin ?target ?basis WHERE {
          ?model e:specificationComponent ?relation .
          ?relation e:intertemporalOrigin ?origin ; e:intertemporalTarget ?target ;
                    e:intertemporalInformationBasis ?basis .
          ?origin e:symbolScope ?model . ?target e:symbolScope ?model .
        }''')
    assert set(map(tuple,rows))=={(n.t,n.s,n.information),(n.t,n.u,n.information)}
    assert not list(g.subjects(RDF.type,E.TemporalContext))


def test_availability_and_publication_are_separate():
    g,n=fixture('retrospective')
    rows=g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?source ?audience WHERE {
          ?relation e:intertemporalOrigin/e:startEndpoint/e:endpointValue ?origin ;
                    e:intertemporalInformationBasis ?source .
          ?source e:publicationTime/e:startEndpoint/e:endpointValue ?published ;
                  e:hasAvailability ?record .
          ?record e:availabilityTime/e:startEndpoint/e:endpointValue ?available ; e:audience ?audience .
          FILTER (?published < ?origin && ?available > ?origin)
        }''')
    assert set(map(tuple,rows))=={(n.source,n.audience)}
    assert set(g.objects(n.relation,E.intertemporalInformationBasis))=={n.source,n.unknownSource}
    assert not list(g.objects(n.unknownSource,E.hasAvailability))  # absent evidence, not a negative fact


def test_novel_nonfinancial_transition_and_incomplete_horizon():
    g,n=fixture('engineering')
    rows=g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?model ?relation ?target WHERE {
          ?model e:specificationComponent ?relation .
          ?relation a e:IntertemporalRelationSpecification .
          OPTIONAL { ?relation e:intertemporalTarget ?target }
        }''')
    assert set(map(tuple,rows))=={(n.model,n.relation,None),(n.otherModel,n.otherRelation,n.origin)}
    assert (n.NovelTransition,RDFS.subClassOf,E.IntertemporalRelationSpecification) in g
    assert not list(g.subjects(RDF.type,E.FinancialInstrument))


def shape_case(case):
    if case=='incomplete':
        g=Graph();g.add((E['test-ap5-incomplete'],RDF.type,E.IntertemporalRelationSpecification));return g
    g,n=fixture(case if case in ('pricing','retrospective','engineering') else 'pricing')
    if case=='literal-origin': g.add((n.relation,E.intertemporalOrigin,Literal('t')))
    if case=='literal-target': g.add((n.relation,E.intertemporalTarget,Literal('s')))
    if case=='literal-basis': g.add((n.relation,E.intertemporalInformationBasis,Literal('source')))
    if case=='wrong-representation': g.add((n.relation,E.intertemporalRepresentation,n.information))
    if case=='actual-occurrence': g.add((n.relation,RDF.type,E.Occurrence))
    return g


SHAPE_CASES=[('pricing',True),('retrospective',True),('engineering',True),('incomplete',True),
             ('literal-origin',False),('literal-target',False),('literal-basis',False),
             ('wrong-representation',False),('actual-occurrence',False)]


@pytest.mark.parametrize('case,expected',SHAPE_CASES)
def test_pyshacl(case,expected):
    from pyshacl import validate
    _,schema=selected_schema(IRI)
    conforms,_,report=validate(shape_case(case),shacl_graph=parse(SHAPES),ont_graph=schema,inference='none')
    assert conforms is expected, report
