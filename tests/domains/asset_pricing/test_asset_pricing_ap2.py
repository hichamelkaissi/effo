"""AP2: open payoff and valuation semantics; synthetic data only."""
from hashlib import sha1
from pathlib import Path
import json
from scripts.ontology_consolidation_v1 import migrated_owl_pass_entries

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
IRI = E['ontology/domains/asset-pricing-payoffs']
CORE = E['ontology/core/financial-instruments']
MODULE = ROOT/'ontology/domains/asset-pricing/asset-pricing-payoffs.ttl'
SHAPES = ROOT/'constraints/domains/asset-pricing/asset-pricing-payoffs-structural.ttl'
PROPS = {
    E.payoffSubject: (E.PayoffSpecification, E.Entity),
    E.payoffRepresentation: (E.PayoffSpecification, E.InformationContent),
    E.payoffCondition: (E.PayoffSpecification, E.Proposition),
    E.payoffContractualFlow: (E.PayoffSpecification, E.ContractualCashFlow),
    E.valuationSpecification: (E.ValuationRecord, E.ModelSpecification),
    E.valuationPayoff: (E.ValuationRecord, E.PayoffSpecification),
}


def parse(path):
    return Graph().parse(path, format='turtle')


def terms(g):
    return {t for k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
                        OWL.AnnotationProperty, OWL.NamedIndividual) for t in g.subjects(RDF.type, k)}


def test_minimal_open_vocabulary():
    g = parse(MODULE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {IRI}
    assert set(g.objects(IRI, OWL.imports)) == {CORE}
    assert set(g.objects(IRI, OWL.versionIRI)) == {E['ontology/domains/asset-pricing-payoffs/0.1.0-alpha.1']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.PayoffSpecification}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPS)
    assert set(g.objects(E.PayoffSpecification, RDFS.subClassOf)) == {E.InformationContent}
    assert (E.PayoffSpecification, OWL.disjointWith, E.Occurrence) in g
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


def test_structural_profile_is_optional_and_open():
    s = parse(SHAPES)
    for p in (SH.minCount, SH.maxCount, SH.closed, SH['in'], SH.rule, SH.select, SH.construct):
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
    assert len(select(CORE)) == 11
    assert select(IRI) == select(CORE) | {str(IRI)}
    new = terms(parse(MODULE))
    for iri, entry in modules.items():
        if iri != str(IRI):
            assert not new & terms(parse(ROOT/entry['path'])), iri
    for other in (E['ontology/domains/statistical-evaluation'],
                  E['ontology/domains/statistical-estimation'],
                  E['ontology/epistemic-evaluation'],
                  E['ontology/profiles/effo-financial-networks'],
                  E['ontology/profiles/effo-accounting'],
                  E['ontology/domains/microeconomics-welfare-social-choice']):
        assert str(other) not in select(IRI) and str(IRI) not in select(other)
        assert select(IRI, other) == select(IRI) | select(other)
    _, schema = selected_schema(IRI)
    for d, r in PROPS.values():
        assert (d, RDF.type, OWL.Class) in schema and (r, RDF.type, OWL.Class) in schema


def test_previous_adapters_and_evidence_are_preserved():
    expected = {
        'tests/test_specialised_reasoning_closure.py':'c9847640e23b4a74b1abda1ccbe7bfade912a0ff',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java':'0892f39901002d49714e96c1f59f511aa0e4cd6b',
        'docs/validation/owl-pass-contract.json':'3b88359984ade5deb274907430a7820011cec784',
        'tests/test_unified_evidence.py':'bce3d77bc10d1eb672d2d0955f80674c03808467',
    }
    archive = ROOT/'docs/validation/archive/asset-pricing-ap2/pre-integration'
    for rel, h in expected.items():
        raw = (archive/(rel+'.txt')).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == h, rel
    old = json.loads((archive/'docs/validation/owl-pass-contract.json.txt').read_text())
    new = json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
    assert new['expected_pass_entries'][:227] == migrated_owl_pass_entries(ROOT, old['expected_pass_entries'])
    assert len(new['expected_pass_entries']) == len(set(new['expected_pass_entries'])) >= 234
    assert sum(label.startswith('AP2: ') for label in new['expected_pass_entries']) == 7
    assert new['question_controls'] == old['question_controls']
    assert new['requirement_controls'] == old['requirement_controls']
    # Every additional evidence entry is implemented by the formal adapter.
    java = (ROOT/'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java').read_text()
    for label in new['expected_pass_entries'][227:234]:
        assert label.startswith('AP2: ') and java.count('"'+label+'"') == 1


def fixture(topic):
    """Two different scopes, no claim of correctness or execution.

    The non-security scenario uses a new application-local payoff subclass.
    All instance identifiers and quantities are synthetic, not financial advice.
    """
    g = Graph(); n = Namespace('urn:effo:ap2:'+topic+':')
    def typ(name, cls): g.add((n[name], RDF.type, E[cls]))
    def link(s, p, o): g.add((n[s], E[p], n[o]))
    typ('subject', 'FinancialInstrument' if topic == 'contingent-security' else 'EconomicResource')
    for name, cls in [('horizon','TemporalContext'), ('date','TemporalContext'),
                      ('condition','Proposition'), ('quote','QuotedPriceRecord'),
                      ('incomplete','PayoffSpecification')]:
        typ(name, cls)
    link('quote','valueSubject','subject'); link('quote','valueTime','date')
    for suffix, value in [('a','85'),('b','115')]:
        for name, cls in [('model','ModelSpecification'), ('payoff','PayoffSpecification'),
                          ('valuation','ValuationRecord'), ('amount','QuantityValue'),
                          ('symbol','MathematicalSymbol'), ('record','AssertionRecord'),
                          ('provenance','ProvenanceRecord'), ('source','SourceVersion')]:
            typ(name+'-'+suffix, cls)
        for s,p,o in [('model','specificationComponent','payoff'),
                      ('payoff','payoffRepresentation','symbol'),
                      ('symbol','symbolScope','model'),
                      ('valuation','valuationSpecification','model'),
                      ('valuation','valuationPayoff','payoff'),
                      ('valuation','monetaryValue','amount'),
                      ('record','hasProvenance','provenance'),
                      ('provenance','sourceVersion','source')]:
            link(s+'-'+suffix,p,o+'-'+suffix)
        for s,p,o in [('payoff','payoffSubject','subject'), ('payoff','referencePeriod','horizon'),
                      ('payoff','payoffCondition','condition'), ('valuation','valueSubject','subject'),
                      ('valuation','valueTime','date'), ('record','assertsContent','condition')]:
            link(s+'-'+suffix,p,o)
        g.add((n['record-'+suffix],E.stance,E.Affirmed if suffix=='a' else E.Denied))
        g.add((n['amount-'+suffix],E.quantityNumber,Literal(value,datatype=XSD.decimal)))
        g.add((n['amount-'+suffix],E.quantityKind,E.MonetaryAmount))
        g.add((n['amount-'+suffix],E.quantityUnit,E.GBP))
    if topic == 'contingent-security':
        typ('flow','ContingentCashFlow')
        link('flow','cashFlowCondition','condition')
        link('payoff-a','payoffContractualFlow','flow')
    else:
        g.add((n.NovelPayoff,RDF.type,OWL.Class))
        g.add((n.NovelPayoff,RDFS.subClassOf,E.PayoffSpecification))
        g.add((n['payoff-b'],RDF.type,n.NovelPayoff))
        # A non-traded project can have an outcome specification without a contract.
    return g,n


@pytest.mark.parametrize('topic',['contingent-security','nontraded-project'])
def test_kg_retrieval_keeps_competing_model_payoffs_and_attribution(topic):
    g,n = fixture(topic)
    before=set(g)
    rows = g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?valuation ?model ?payoff ?value ?horizon WHERE {
          ?valuation e:valueSubject ?subject ; e:valuationSpecification ?model ;
                     e:valuationPayoff ?payoff ; e:monetaryValue/e:quantityNumber ?value .
          ?model e:specificationComponent ?payoff .
          ?payoff e:payoffSubject ?subject ; e:referencePeriod ?horizon ;
                  e:payoffRepresentation/e:symbolScope ?model .
        }''',initBindings={'subject':n.subject})
    assert set(map(tuple,rows)) == {(n['valuation-'+k],n['model-'+k],n['payoff-'+k],
            Literal(v,datatype=XSD.decimal),n.horizon) for k,v in [('a','85'),('b','115')]}
    rows = g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?stance ?source WHERE {
          ?record e:assertsContent ?condition ; e:stance ?stance ; e:hasProvenance/e:sourceVersion ?source .
        }''',initBindings={'condition':n.condition})
    assert set(map(tuple,rows)) == {(E.Affirmed,n['source-a']),(E.Denied,n['source-b'])}
    assert not list(g.subjects(RDF.type,E.PaymentActivity))
    assert not list(g.triples((None,E.cashFlowRelatedPayment,None)))
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert (n.quote,RDF.type,E.ValuationRecord) not in g
    assert set(g) == before  # Explicit retrieval, not OWL non-entailment.


def test_open_record_can_be_extended():
    g,n=fixture('nontraded-project')
    assert set(g.predicate_objects(n.incomplete)) == {(RDF.type,E.PayoffSpecification)}
    g.add((n.incomplete,E.payoffSubject,n.subject))
    assert set(g.objects(n.incomplete,E.payoffSubject)) == {n.subject}
    assert not list(g.objects(n.incomplete,E.payoffContractualFlow))
    assert not list(g.subjects(E.valuationPayoff,n.incomplete))


def test_nonmonetary_outcome_needs_no_valuation_or_contract():
    g=Graph(); n=Namespace('urn:effo:ap2:engineering:')
    # A hypothetical equipment performance outcome, not a financial payoff.
    for node,cls in [(n.outcome,E.PayoffSpecification),(n.equipment,E.Entity),
                     (n.description,E.InformationContent),(n.condition,E.Proposition)]:
        g.add((node,RDF.type,cls))
    g.add((n.outcome,E.payoffSubject,n.equipment))
    g.add((n.outcome,E.payoffRepresentation,n.description))
    g.add((n.outcome,E.payoffCondition,n.condition))
    assert set(g.objects(n.outcome,E.payoffRepresentation)) == {n.description}
    assert not list(g.subjects(E.valuationPayoff,n.outcome))
    assert not list(g.objects(n.outcome,E.payoffContractualFlow))
    assert not list(g.subjects(RDF.type,E.FinancialInstrument))


@pytest.mark.parametrize('case,expected',[
    ('contingent-security',True),('nontraded-project',True),('incomplete',True),
    ('wrong-condition',False),('wrong-contract',False),('literal-model',False),
    ('actual-occurrence',False),('wrong-valuation-payoff',False),
])
def test_pyshacl(case,expected):
    from pyshacl import validate
    if case=='incomplete':
        g=Graph();g.add((E['test-ap2-incomplete'],RDF.type,E.PayoffSpecification))
    else:
        g,n=fixture('contingent-security' if case=='contingent-security' else 'nontraded-project')
        if case=='wrong-condition': g.add((n['payoff-a'],E.payoffCondition,n.subject))
        if case=='wrong-contract': g.add((n['payoff-a'],E.payoffContractualFlow,n.subject))
        if case=='literal-model': g.add((n['valuation-a'],E.valuationSpecification,Literal('not a model')))
        if case=='actual-occurrence': g.add((n['payoff-a'],RDF.type,E.Occurrence))
        if case=='wrong-valuation-payoff': g.add((n['valuation-a'],E.valuationPayoff,n.quote))
    # Supply the actual subclass axioms; no RDFS domain/range inference that
    # could turn an invalid target into a valid one by inferring its type.
    _,schema=selected_schema(IRI)
    conforms,_,report=validate(g,shacl_graph=parse(SHAPES),ont_graph=schema,inference='none')
    assert conforms is expected, report
