"""AP3: portfolio composition and return definitions; synthetic fixtures only."""
from hashlib import sha1
from pathlib import Path
import json
from scripts.ontology_consolidation_v1 import migrated_owl_pass_entries

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
IRI = E['ontology/domains/asset-pricing-portfolio']
CORE = E['ontology/core/decisions']
PAYOFF = E['ontology/domains/asset-pricing-payoffs']
MODULE = ROOT/'ontology/domains/asset-pricing/asset-pricing-portfolio.ttl'
SHAPES = ROOT/'constraints/domains/asset-pricing/asset-pricing-portfolio-structural.ttl'
CLASSES = {E.PortfolioSpecification, E.PortfolioComponentSpecification, E.ReturnSpecification}
PROPS = {
    E.portfolioComponent: (E.PortfolioSpecification, E.PortfolioComponentSpecification),
    E.allocationSubject: (E.PortfolioComponentSpecification, E.Entity),
    E.allocationMagnitude: (E.PortfolioComponentSpecification, E.InformationContent),
    E.returnSubject: (E.ReturnSpecification, E.Entity),
    E.returnRepresentation: (E.ReturnSpecification, E.InformationContent),
    E.returnBasis: (E.ReturnSpecification, E.InformationContent),
    E.forecastReturnSpecification: (E.EconomicForecastRecord, E.ReturnSpecification),
    E.outcomeReturnSpecification: (E.RealisedOutcomeRecord, E.ReturnSpecification),
}


def parse(path):
    return Graph().parse(path, format='turtle')


def terms(g):
    return {t for k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
                        OWL.AnnotationProperty, OWL.NamedIndividual) for t in g.subjects(RDF.type, k)}


def test_open_minimal_schema():
    g = parse(MODULE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {IRI}
    assert set(g.objects(IRI, OWL.imports)) == {CORE}
    assert set(g.objects(IRI, OWL.versionIRI)) == {E['ontology/domains/asset-pricing-portfolio/0.1.0-alpha.1']}
    assert set(g.subjects(RDF.type, OWL.Class)) == CLASSES
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPS)
    for c in CLASSES:
        assert set(g.objects(c, RDFS.subClassOf)) == {E.InformationContent}
        assert set(g.objects(c, OWL.disjointWith)) == {E.Occurrence}
    for p, (d, r) in PROPS.items():
        assert set(g.objects(p, RDFS.domain)) == {d}
        assert set(g.objects(p, RDFS.range)) == {r}
    for t in terms(g):
        assert (t, RDFS.label, None) in g and (t, RDFS.comment, None) in g
    for k in (OWL.NamedIndividual, OWL.DatatypeProperty, OWL.FunctionalProperty,
              OWL.InverseFunctionalProperty, OWL.Restriction):
        assert not list(g.subjects(RDF.type, k))
    for p in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
              OWL.propertyChainAxiom, OWL.hasKey, OWL.oneOf, OWL.unionOf):
        assert not list(g.triples((None, p, None)))


def test_shapes_only_check_supplied_links():
    s = parse(SHAPES)
    for p in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.minInclusive,
              SH.maxInclusive, SH.rule, SH.select, SH.construct):
        assert not list(s.triples((None, p, None)))
    for p, (d, r) in PROPS.items():
        assert any((shape, SH.targetClass, d) in s and (prop, SH.path, p) in s and
                   (prop, SH['class'], r) in s and (prop, SH.nodeKind, SH.BlankNodeOrIRI) in s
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
    assert len(select(CORE)) == 13
    assert select(IRI) == select(CORE) | {str(IRI)}
    new = terms(parse(MODULE))
    for iri, entry in modules.items():
        if iri != str(IRI):
            assert not new & terms(parse(ROOT/entry['path'])), iri
    for other in (PAYOFF, E['ontology/domains/statistical-evaluation'],
                  E['ontology/domains/statistical-estimation'], E['ontology/epistemic-evaluation'],
                  E['ontology/profiles/effo-financial-networks'], E['ontology/profiles/effo-accounting'],
                  E['ontology/domains/microeconomics-welfare-social-choice']):
        assert str(other) not in select(IRI) and str(IRI) not in select(other)
        assert select(IRI, other) == select(IRI) | select(other)
    _, schema = selected_schema(IRI)
    for d, r in PROPS.values():
        assert (d, RDF.type, OWL.Class) in schema and (r, RDF.type, OWL.Class) in schema


def test_archived_adapters_and_all_previous_evidence():
    expected = {
        'tests/test_specialised_reasoning_closure.py':'ced1181a1c3cfbad57f48b353c96e0b5bc8d583e',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java':'6706a7bde3a05d45f0105e760b7b3e1d362f7471',
        'docs/validation/owl-pass-contract.json':'ecde1718160524e58f58f3f964b0e9fad76faade',
        'tests/test_unified_evidence.py':'4f34ae94342004c9bdb9dbcb82e90c17191e301c',
        'tests/test_asset_pricing_ap2.py':'339bc9bbb25f8e923c4c40b6e1553bba0cd83f61',
    }
    archive = ROOT/'docs/validation/archive/asset-pricing-ap3/pre-integration'
    for rel, h in expected.items():
        raw = (archive/(rel+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == h, rel
    old = json.loads((archive/'docs/validation/owl-pass-contract.json.txt').read_text())
    new = json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
    entries = new['expected_pass_entries']
    assert entries[:234] == migrated_owl_pass_entries(ROOT, old['expected_pass_entries'])
    assert len(entries) == len(set(entries)) >= 242
    assert sum(label.startswith('AP3: ') for label in entries) == 8
    assert new['question_controls'] == old['question_controls']
    assert new['requirement_controls'] == old['requirement_controls']
    java = (ROOT/'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java').read_text()
    for label in entries[234:242]:
        assert label.startswith('AP3: ') and java.count('"'+label+'"') == 1


def fixture(topic):
    g = Graph(); n = Namespace('urn:effo:ap3:'+topic+':')
    def type_(node, cls): g.add((node, RDF.type, cls))
    def link(a,p,b): g.add((a,p,b))
    for node,cls in [(n.portfolio,E.PortfolioSpecification), (n.other,E.PortfolioSpecification),
                     (n.first,E.PortfolioComponentSpecification), (n.second,E.PortfolioComponentSpecification),
                     (n.alternative,E.PortfolioComponentSpecification), (n.model,E.ModelSpecification),
                     (n.decision,E.DecisionSituation), (n.other,E.DecisionAlternative),
                     (n['return'],E.ReturnSpecification), (n['return-other'],E.ReturnSpecification),
                     (n.basis,E.MeasurementBasis), (n['basis-other'],E.InformationContent),
                     (n.horizon,E.TemporalContext), (n.forecast,E.EconomicForecastRecord),
                     (n.outcome,E.RealisedOutcomeRecord), (n.risk,E.UncertaintyDescription),
                     (n.symbol,E.MathematicalSymbol), (n.source,E.SourceVersion),
                     (n.incomplete,E.PortfolioSpecification)]: type_(node,cls)
    subject_type = E.FinancialInstrument if topic=='securities' else E.Entity
    for node in (n.asset,n['asset-other']): type_(node,subject_type)
    for a,p,b in [(n.portfolio,E.portfolioComponent,n.first),(n.portfolio,E.portfolioComponent,n.second),
                  (n.other,E.portfolioComponent,n.alternative),(n.first,E.allocationSubject,n.asset),
                  (n.second,E.allocationSubject,n['asset-other']),(n.alternative,E.allocationSubject,n.asset),
                  (n.alternative,E.allocationMagnitude,n.symbol),(n.symbol,E.symbolScope,n.model),
                  (n.model,E.specificationComponent,n.other),(n.decision,E.feasibleAlternative,n.other),
                  (n['return'],E.returnSubject,n.portfolio),(n['return'],E.returnBasis,n.basis),
                  (n['return-other'],E.returnSubject,n.other),(n['return-other'],E.returnBasis,n['basis-other']),
                  (n['return-other'],E.returnRepresentation,n.symbol),
                  (n.forecast,E.forecastReturnSpecification,n['return']),(n.outcome,E.outcomeReturnSpecification,n['return']),
                  (n.forecast,E.expectationSubject,n.portfolio),(n.outcome,E.outcomeSubject,n.portfolio),
                  (n.forecast,E.expectationPeriod,n.horizon),(n.outcome,E.outcomePeriod,n.horizon),
                  (n.forecast,E.expectationSource,n.source),(n.outcome,E.outcomeSource,n.source),
                  (n.risk,E.uncertaintyTarget,n['return'])]: link(a,p,b)
    # Signed and non-normalised weights are allowed, not asserted feasible.
    for c,v in [(n.first,'1.2'),(n.second,'-0.5')]:
        q=n['magnitude-'+str(c).rsplit(':',1)[-1]]
        type_(q,E.QuantityValue);type_(n.weightKind,E.QuantityKind)
        link(c,E.allocationMagnitude,q);link(q,E.quantityKind,n.weightKind)
        link(q,E.quantityUnit,E.PureRatio);link(q,E.quantityNumber,Literal(v,datatype=XSD.decimal))
    link(n.forecast,E.forecastRateFraction,Literal('0.08',datatype=XSD.decimal))
    link(n.outcome,E.outcomeRateFraction,Literal('-0.02',datatype=XSD.decimal))
    # An application-local subclass is not an EFFO class.
    type_(n.NovelPortfolio,OWL.Class);link(n.NovelPortfolio,RDFS.subClassOf,E.PortfolioSpecification)
    type_(n.other,n.NovelPortfolio)
    return g,n


@pytest.mark.parametrize('topic',['securities','engineering-projects'])
def test_kg_composition_and_return_conventions(topic):
    g,n=fixture(topic); before=set(g)
    rows=g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?component ?subject ?weight WHERE {
          ?portfolio e:portfolioComponent ?component .
          ?component e:allocationSubject ?subject ; e:allocationMagnitude/e:quantityNumber ?weight .
        }''',initBindings={'portfolio':n.portfolio})
    assert set(map(tuple,rows))=={(n.first,n.asset,Literal('1.2',datatype=XSD.decimal)),
                                (n.second,n['asset-other'],Literal('-0.5',datatype=XSD.decimal))}
    rows=g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?definition ?basis ?horizon ?forecast ?realised WHERE {
          ?f e:forecastReturnSpecification ?definition ; e:expectationPeriod ?horizon ; e:forecastRateFraction ?forecast .
          ?o e:outcomeReturnSpecification ?definition ; e:outcomePeriod ?horizon ; e:outcomeRateFraction ?realised .
          ?definition e:returnBasis ?basis .
        }''')
    assert set(map(tuple,rows))=={(n['return'],n.basis,n.horizon,Literal('0.08',datatype=XSD.decimal),Literal('-0.02',datatype=XSD.decimal))}
    assert set(g.objects(n.risk,E.uncertaintyTarget))=={n['return']}
    assert set(g.objects(n.other,E.portfolioComponent))=={n.alternative}
    assert set(g.objects(n.decision,E.feasibleAlternative))=={n.other}
    assert not list(g.subjects(RDF.type,E.ObservedChoiceRecord))
    assert not list(g.subjects(RDF.type,E.FinancialPosition))
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert set(g)==before  # Explicit retrieval, not formal non-entailment.


def test_incomplete_and_symbolic_allocation():
    g,n=fixture('engineering-projects')
    assert set(g.predicate_objects(n.incomplete))=={(RDF.type,E.PortfolioSpecification)}
    g.add((n.incomplete,E.portfolioComponent,n.alternative))
    assert set(g.objects(n.incomplete,E.portfolioComponent))=={n.alternative}
    assert set(g.objects(n.alternative,E.allocationMagnitude))=={n.symbol}
    assert not list(g.subjects(RDF.type,E.FinancialInstrument))
    assert not list(g.objects(n.symbol,E.quantityNumber))


def shape_case(case):
    if case=='incomplete':
        g=Graph();g.add((E['test-ap3-incomplete'],RDF.type,E.PortfolioSpecification));return g
    g,n=fixture('securities' if case=='securities' else 'engineering-projects')
    if case=='wrong-component': g.add((n.portfolio,E.portfolioComponent,n.asset))
    if case=='literal-allocation': g.add((n.first,E.allocationMagnitude,Literal('0.2')))
    if case=='wrong-forecast-definition': g.add((n.forecast,E.forecastReturnSpecification,n.outcome))
    if case=='wrong-basis': g.add((n['return'],E.returnBasis,n.asset))
    if case=='actual-occurrence': g.add((n.portfolio,RDF.type,E.Occurrence))
    if case=='wrong-outcome-definition': g.add((n.outcome,E.outcomeReturnSpecification,n.forecast))
    return g


@pytest.mark.parametrize('case,expected',[
    ('securities',True),('engineering-projects',True),('incomplete',True),
    ('wrong-component',False),('literal-allocation',False),('wrong-forecast-definition',False),
    ('wrong-basis',False),('actual-occurrence',False),('wrong-outcome-definition',False),
])
def test_pyshacl(case,expected):
    from pyshacl import validate
    _,schema=selected_schema(IRI)
    conforms,_,report=validate(shape_case(case),shacl_graph=parse(SHAPES),ont_graph=schema,inference='none')
    assert conforms is expected, report
