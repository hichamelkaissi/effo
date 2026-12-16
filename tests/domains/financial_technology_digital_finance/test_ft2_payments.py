"""FT2 competency and integration contracts; run with pytest from repository root."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, URIRef, Namespace, RDF, RDFS, OWL

HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
E = Namespace('https://w3id.org/effo/')
ONTO = URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-payments')
MODULE = ROOT / 'ontology/domains/financial-technology-digital-finance/financial-technology-digital-finance-payments.ttl'
FOUNDATION = ROOT / 'ontology/domains/financial-technology-digital-finance/financial-technology-digital-finance-foundations.ttl'
ENTRY = ROOT / 'ontology/domains/financial-technology-digital-finance/financial-technology-digital-finance.ttl'
REGISTRY = ROOT / 'registry/financial-technology-digital-finance-terms.json'

@pytest.fixture(scope='module')
def graphs():
    m, f, entry = Graph(), Graph(), Graph()
    for g, path in [(m, MODULE), (f, FOUNDATION), (entry, ENTRY)]:
        g.parse(path, format='turtle')
    return m, f, entry

def test_ft2_ontology_import_closure(graphs):
    m, f, entry = graphs
    assert (ONTO, RDF.type, OWL.Ontology) in m
    assert (ONTO, OWL.imports, URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-foundations')) in m
    root = URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance')
    assert {URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-foundations'), ONTO}.issubset(set(entry.objects(root, OWL.imports)))
    for node in m.subjects(RDF.type, OWL.Class):
        parents = set(m.objects(node, RDFS.subClassOf))
        assert parents
        for parent in parents:
            assert (parent, RDF.type, OWL.Class) in m or (parent, RDF.type, OWL.Class) in f or parent in {E.InformationContent,E.EvidenceAssessment,E.PaymentActivity,E.SettlementActivity,E.TechnologyMediatedFinancialProcess}

def test_ft2_term_registry_exactly_matches_ontology(graphs):
    m, f, _ = graphs
    reg = json.loads(REGISTRY.read_text())
    assert 'FT2' in reg['stage_counts']
    ft2c = {URIRef(x['iri']) for x in reg['classes'] if x.get('introduced_in') == 'FT2'}
    ft2p = {URIRef(x['iri']) for x in reg['object_properties'] if x.get('introduced_in') == 'FT2'}
    assert ft2c == set(m.subjects(RDF.type, OWL.Class))
    assert ft2p == set(m.subjects(RDF.type, OWL.ObjectProperty))
    assert not ft2c.intersection(set(f.subjects(RDF.type,OWL.Class)))
    assert not ft2p.intersection(set(f.subjects(RDF.type,OWL.ObjectProperty)))
    assert len({x['iri'] for x in reg['classes']}) == len(reg['classes'])
    assert len({x['iri'] for x in reg['object_properties']}) == len(reg['object_properties'])
    assert reg['stage_counts']['FT2']=={'classes':len(ft2c),'properties':len(ft2p)}

def test_ft2_reuse_real_payment_and_settlement_only_for_real_events(graphs):
    m,_,_=graphs
    assert (E.DigitalPaymentActivity,RDFS.subClassOf,E.PaymentActivity) in m
    assert (E.DigitalPaymentSettlementActivity,RDFS.subClassOf,E.SettlementActivity) in m
    assert (E.PaymentInstructionAccount,RDFS.subClassOf,E.InformationContent) in m
    assert (E.PaymentSettlementAccount,RDFS.subClassOf,E.InformationContent) in m
    assert (E.recordsActualDigitalPayment,RDFS.range,E.DigitalPaymentActivity) in m
    assert (E.recordsActualDigitalSettlement,RDFS.range,E.DigitalPaymentSettlementActivity) in m
    assert (E.hasPaymentSettlementAccount,RDFS.range,E.PaymentSettlementAccount) in m

def test_ft2_no_unjustified_normative_or_executed_inferences(graphs):
    m, _, _=graphs
    forbidden={OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom, OWL.hasKey, OWL.equivalentProperty}
    assert not any(p in forbidden for _,p,_ in m)
    assert not any(t in {OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,OWL.SymmetricProperty} for _,_,t in m.triples((None,RDF.type,None)))
    assert not list(m.triples((None,RDF.type,OWL.NamedIndividual)))
    for p in (E.hasDigitalPaymentInstruction,E.hasPaymentAuthorisationAccount,E.hasPaymentSettlementAccount,E.paymentSafeguardingAccount):
        assert (p,RDF.type,OWL.ObjectProperty) in m
        assert not list(m.triples((p, RDFS.range,E.PaymentActivity)))
        assert not list(m.triples((p, RDFS.range,E.SettlementActivity)))

def test_ft2_properties_have_explicit_in_scope_types_and_labels(graphs):
    m, f, _=graphs
    for term in list(m.subjects(RDF.type, OWL.Class))+list(m.subjects(RDF.type,OWL.ObjectProperty)):
        assert list(m.objects(term,RDFS.label))
        assert list(m.objects(term,RDFS.comment))
    for prop in m.subjects(RDF.type,OWL.ObjectProperty):
        assert len(list(m.objects(prop,RDFS.domain)))==1
        assert len(list(m.objects(prop,RDFS.range)))==1
        for target in list(m.objects(prop,RDFS.domain))+list(m.objects(prop,RDFS.range)):
            assert (target,RDF.type,OWL.Class) in m or (target,RDF.type,OWL.Class) in f

def test_ft2_kg_positive_and_non_entailment(graphs):
    m, _, _=graphs
    # RDF schema closure is deliberately limited to domain/range + subclass;
    # a description of payment must not fabricate a real payment occurrence.
    sample=Graph()
    sample.add((E.caseAccount,RDF.type,E.DigitalPaymentArrangementAccount))
    sample.add((E.caseAccount,E.hasDigitalPaymentInstruction,E.caseInstruction))
    sample.add((E.caseAccount,E.hasPaymentSettlementAccount,E.caseSettlementDescription))
    sample.add((E.caseInstruction,E.hasPaymentAuthorisationAccount,E.caseAuthorisationDescription))
    for p in (E.hasDigitalPaymentInstruction,E.hasPaymentSettlementAccount,E.hasPaymentAuthorisationAccount):
        d=list(m.objects(p,RDFS.domain))[0]; r=list(m.objects(p,RDFS.range))[0]
        for s,o in sample.subject_objects(p):
            sample.add((s,RDF.type,d)); sample.add((o,RDF.type,r))
    assert (E.caseInstruction,RDF.type,E.PaymentInstructionAccount) in sample
    assert (E.caseSettlementDescription,RDF.type,E.PaymentSettlementAccount) in sample
    assert not any((x,RDF.type,typ) in sample for x in [E.caseAccount,E.caseInstruction,E.caseSettlementDescription] for typ in [E.DigitalPaymentActivity,E.DigitalPaymentSettlementActivity,E.PaymentActivity,E.SettlementActivity])
    assert not list(sample.subjects(E.recordsActualDigitalPayment,None))
    assert not list(sample.subjects(E.recordsActualDigitalSettlement,None))

def test_ft2_fca_and_cpmi_sources_attached(graphs):
    m,_,_=graphs
    links={str(o) for o in m.objects(ONTO,RDFS.seeAlso)}
    assert 'https://www.fca.org.uk/firms/payment-services-regulations-e-money-regulations' in links
    assert 'https://www.bis.org/committees/cpmi/pfmi/overview' in links
    assert len(links)>=4
