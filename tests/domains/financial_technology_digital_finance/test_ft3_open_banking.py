"""FT3 open-finance and embedded-finance ontology competency checks (repository-relative)."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

ROOT=Path(__file__).resolve().parents[3]
E=Namespace('https://w3id.org/effo/')
DIR=ROOT/'ontology/domains/financial-technology-digital-finance'
MODULE=DIR/'financial-technology-digital-finance-open-banking.ttl'
ENTRY=DIR/'financial-technology-digital-finance.ttl'
FT1=DIR/'financial-technology-digital-finance-foundations.ttl'
FT2=DIR/'financial-technology-digital-finance-payments.ttl'
REG=ROOT/'registry/financial-technology-digital-finance-terms.json'
I=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-open-banking')

@pytest.fixture(scope='module')
def documents():
    graphs=[]
    for p in (MODULE,ENTRY,FT1,FT2):
        g=Graph();g.parse(p,format='turtle');graphs.append(g)
    return graphs

def test_ft3_integration_and_local_import_chains(documents):
    m,entry,f,p=documents
    root=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance')
    assert (I,RDF.type,OWL.Ontology) in m
    assert (I,OWL.imports,URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-payments')) in m
    assert set(entry.objects(root,OWL.imports))=={
        URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-foundations'),
        URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-payments'), I, URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-alternative-finance'), URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-distributed-ledgers'), URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-digital-money'), URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-defi'), URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-financial-ai'), URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-regtech-resilience'), URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-epistemic-integration')}

def test_ft3_exact_new_term_inventory_and_ancestry(documents):
    m,entry,f,p=documents
    reg=json.loads(REG.read_text())
    old= f+p
    ft3c={URIRef(x['iri']) for x in reg['classes'] if x.get('introduced_in')=='FT3'}
    ft3p={URIRef(x['iri']) for x in reg['object_properties'] if x.get('introduced_in')=='FT3'}
    assert reg['stage'] in {'FT3','FT4','FT5','FT6','FT7','FT8','FT9','FT10'} and reg['stage_counts']['FT3']=={'classes':len(ft3c),'properties':len(ft3p)}
    assert ft3c==set(m.subjects(RDF.type,OWL.Class))
    assert ft3p==set(m.subjects(RDF.type,OWL.ObjectProperty))
    assert len(ft3c)==20 and len(ft3p)==25
    assert not any((x,RDF.type,OWL.Class) in old for x in ft3c)
    assert not any((x,RDF.type,OWL.ObjectProperty) in old for x in ft3p)
    assert len({x['iri'] for x in reg['classes']})==len(reg['classes'])
    assert len({x['iri'] for x in reg['object_properties']})==len(reg['object_properties'])
    for cls in ft3c:
        parents=set(m.objects(cls,RDFS.subClassOf))
        assert len(parents)==1
        assert all((x,RDF.type,OWL.Class) in (m+old) or x in {E.InformationContent,E.EvidenceAssessment,E.Occurrence,E.Proposition,E.ContextTransferAssessment} for x in parents)

def test_ft3_properties_resolve_and_are_non_ambiguous(documents):
    m,_,f,p=documents
    all_graph=m+f+p
    for term in list(m.subjects(RDF.type,OWL.Class))+list(m.subjects(RDF.type,OWL.ObjectProperty)):
        assert list(m.objects(term,RDFS.comment)) and list(m.objects(term,RDFS.label))
    for prop in m.subjects(RDF.type,OWL.ObjectProperty):
        domains=list(m.objects(prop,RDFS.domain));ranges=list(m.objects(prop,RDFS.range))
        assert len(domains)==1 and len(ranges)==1
        for term in domains+ranges:
            assert (term,RDF.type,OWL.Class) in all_graph or term in {E.InformationContent,E.EvidenceAssessment,E.Occurrence,E.Proposition,E.ContextTransferAssessment}

def test_ft3_epistemic_non_entailment_guards(documents):
    m,_,_,_=documents
    forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.hasKey,OWL.sameAs}
    assert not any(pred in forbidden for _,pred,_ in m)
    assert not list(m.triples((None,RDF.type,OWL.NamedIndividual)))
    prohibited={E.PaymentActivity,E.SettlementActivity,E.DigitalPaymentActivity,E.FinancialInformationExchangeOccurrence}
    for prop in [E.sharingPermissionAccount,E.openFinanceAPIContract,E.paymentInitiationServiceSpec,E.sharingRecipientAccount]:
        assert (prop,RDF.type,OWL.ObjectProperty) in m
        assert not any(o in prohibited for o in m.objects(prop,RDFS.range))

def test_ft3_integration_to_existing_but_not_duplicate_payment_classes(documents):
    m,_,f,p=documents
    assert (E.PaymentInitiationServiceAccount,RDFS.subClassOf,E.InformationContent) in m
    assert (E.AccountInformationServiceAccount,RDFS.subClassOf,E.InformationContent) in m
    assert (E.FinancialInformationExchangeOccurrence,RDFS.subClassOf,E.Occurrence) in m
    assert (E.embeddedFinanceServiceComposition,RDFS.range,E.FinancialServiceCompositionAccount) in m
    assert (E.compositionParticipantAccount,RDFS.range,E.FinancialPlatformParticipationAccount) in m
    assert (E.compositionFinancialUtility,RDFS.range,E.DigitalFinancialServiceSpecification) in m
    assert not set(m.subjects(RDF.type,OWL.Class)) & set(p.subjects(RDF.type,OWL.Class))

def test_ft3_kg_safe_inference_with_unknown_technology(documents):
    m,_,_,_=documents
    facts=Graph()
    facts.add((E.prototype,RDF.type,E.EmbeddedFinancialServiceArrangementAccount))
    facts.add((E.prototype,E.embeddedFinanceServiceComposition,E.composition))
    facts.add((E.composition,E.compositionFinancialUtility,E.utility))
    facts.add((E.api,E.apiInteroperabilityMapping,E.hypotheticalMapping))
    facts.add((E.dataSharing,E.sharingPermissionAccount,E.proposedPermission))
    # One-step RDFS typing for property endpoints; don't fabricate occurrences.
    for prop in list(m.subjects(RDF.type,OWL.ObjectProperty)):
        for s,o in list(facts.subject_objects(prop)):
            for d in m.objects(prop,RDFS.domain): facts.add((s,RDF.type,d))
            for r in m.objects(prop,RDFS.range): facts.add((o,RDF.type,r))
    assert (E.composition,RDF.type,E.FinancialServiceCompositionAccount) in facts
    assert (E.utility,RDF.type,E.DigitalFinancialServiceSpecification) in facts
    assert (E.hypotheticalMapping,RDF.type,E.FinancialInteroperabilityMappingAccount) in facts
    assert (E.proposedPermission,RDF.type,E.FinancialAccessPermissionAccount) in facts
    for disallowed in [E.PaymentActivity,E.FinancialInformationExchangeOccurrence,E.FinancialInterfaceInteractionOccurrence,E.DigitalPaymentActivity]:
        assert not list(facts.subjects(RDF.type,disallowed))
    assert not list(facts.triples((None,E.recordsInterfaceInteraction,None)))

def test_ft3_explicit_occurrence_bridge_only(documents):
    m,_,_,_=documents
    assert (E.recordsInterfaceInteraction,RDFS.range,E.FinancialInterfaceInteractionOccurrence) in m
    assert (E.exchangeOccurrenceSpecification,RDFS.domain,E.FinancialInformationExchangeOccurrence) in m
    assert (E.accessGeneralisationCondition,RDFS.range,E.Proposition) in m

def test_ft3_regulatory_primary_sources():
    g=Graph().parse(MODULE,format='turtle')
    urls={str(u) for u in g.objects(I,RDFS.seeAlso)}
    assert 'https://www.fca.org.uk/firms/account-information-services-payment-initiation-services' in urls
    assert 'https://standards.openbanking.org.uk/api-specifications/latest/' in urls
    assert 'https://www.bis.org/publications/promoting-harmonisation-application-programming-interfaces-enhance-cross-border-payments-recommendations-and-toolkit' in urls
