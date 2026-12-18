"""FT5: open-world DLT / crypto-asset competency and incremental-integration contracts."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/financial-technology-digital-finance'
E=Namespace('https://w3id.org/effo/')
MOD=D/'financial-technology-digital-finance-distributed-ledgers.ttl'
ENTRY=D/'financial-technology-digital-finance.ttl'
REG=ROOT/'registry/financial-technology-digital-finance-terms.json'
URI=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-distributed-ledgers')
SUFFIX=['foundations','payments','open-banking','alternative-finance','distributed-ledgers','digital-money','defi','financial-ai','regtech-resilience','epistemic-integration']

@pytest.fixture(scope='module')
def graph():
    return Graph().parse(MOD,format='turtle')

@pytest.fixture(scope='module')
def registry():
    return json.loads(REG.read_text())

def test_ft5_module_identity_and_canonical_imports(graph):
    assert (URI,RDF.type,OWL.Ontology) in graph
    assert set(graph.objects(URI,OWL.imports)) == {
        URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-alternative-finance'),
        URIRef('https://w3id.org/effo/ontology/core/rights-obligations')}
    assert (URI,OWL.versionIRI,migrated_version(ROOT, str(URIRef(str(URI)+'/0.1.0-alpha.1')))) in graph

def test_ft5_entry_point_exact_and_local_imports(graph):
    g=Graph().parse(ENTRY,format='turtle')
    root=URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance')
    assert set(g.objects(root,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-technology-digital-finance-'+s) for s in SUFFIX}
    for s in SUFFIX:
        p=D/('financial-technology-digital-finance-'+s+'.ttl')
        assert p.is_file()
        Graph().parse(p,format='turtle')

def test_ft5_strict_term_inventory_and_no_prior_collision(graph,registry):
    cs={URIRef(x['iri']) for x in registry['classes'] if x['introduced_in']=='FT5'}
    ps={URIRef(x['iri']) for x in registry['object_properties'] if x['introduced_in']=='FT5'}
    assert len(cs)==21 and len(ps)==37
    assert cs==set(graph.subjects(RDF.type,OWL.Class))
    assert ps==set(graph.subjects(RDF.type,OWL.ObjectProperty))
    for s in SUFFIX[:SUFFIX.index('distributed-ledgers')]:
        old=Graph().parse(D/('financial-technology-digital-finance-'+s+'.ttl'),format='turtle')
        assert not cs.intersection(old.subjects(RDF.type,OWL.Class))
        assert not ps.intersection(old.subjects(RDF.type,OWL.ObjectProperty))
    for term in cs|ps:
        assert len(list(graph.objects(term,RDFS.label)))==1
        assert len(list(graph.objects(term,RDFS.comment)))==1

def test_ft5_cumulative_registry_integrity(registry):
    expected={'FT1':(20,15),'FT2':(26,23),'FT3':(20,25),'FT4':(21,32),'FT5':(21,37)}
    assert registry['stage'] in {'FT5','FT6','FT7','FT8','FT9','FT10'}
    assert all(registry['stage_counts'][s]=={'classes':c,'properties':p} for s,(c,p) in expected.items())
    assert sum(x['introduced_in'] in expected for x in registry['classes'])==108 and sum(x['introduced_in'] in expected for x in registry['object_properties'])==132
    for kind in ('classes','object_properties'):
        iris=[x['iri'] for x in registry[kind]]
        assert len(iris)==len(set(iris))
    for stage,(c,p) in expected.items():
        assert sum(x['introduced_in']==stage for x in registry['classes'])==c
        assert sum(x['introduced_in']==stage for x in registry['object_properties'])==p

def test_ft5_property_domains_ranges_exist_without_external_undeclared_terms(graph):
    g=Graph()
    for s in SUFFIX:
        g+=Graph().parse(D/('financial-technology-digital-finance-'+s+'.ttl'),format='turtle')
    external={E.Entity,E.Context,E.SourceVersion,E.InformationContent,E.EvidenceAssessment,E.Occurrence,E.Proposition,E.Jurisdiction,E.ContextTransferAssessment}
    for prop in graph.subjects(RDF.type,OWL.ObjectProperty):
        dom=list(graph.objects(prop,RDFS.domain));ran=list(graph.objects(prop,RDFS.range))
        assert len(dom)==len(ran)==1
        assert all((x,RDF.type,OWL.Class) in g or x in external for x in dom+ran)

def test_ft5_true_occurrence_and_description_remain_distinct(graph):
    assert (E.LedgerValidationOccurrence,RDFS.subClassOf,E.Occurrence) in graph
    for term in [E.LedgerValidationAccount,E.LedgerTransactionProposal,E.CryptoAssetTransferAccount,E.LedgerStateAssertionAccount]:
        assert (term,RDFS.subClassOf,E.InformationContent) in graph
        assert (term,RDFS.subClassOf,E.PaymentActivity) not in graph
    assert (E.LedgerFinalityAssessment,RDFS.subClassOf,E.EvidenceAssessment) in graph
    assert (E.cryptoRegulatoryJurisdiction,RDFS.range,E.Jurisdiction) in graph

def test_ft5_ledger_claim_and_technical_finality_not_payment_or_title(graph):
    facts=Graph();facts+=graph
    state=URIRef('urn:ft5:state');record=URIRef('urn:ft5:record')
    claim=URIRef('urn:ft5:claim');final=URIRef('urn:ft5:finality')
    facts.add((state,RDF.type,E.LedgerStateAssertionAccount))
    facts.add((state,E.ledgerStateRecord,record))
    facts.add((state,E.ledgerStateProposition,claim))
    facts.add((final,RDF.type,E.LedgerFinalityAssessment))
    facts.add((final,E.ledgerFinalitySubject,state))
    for cls in (E.PaymentActivity,E.SettlementActivity,E.EconomicRight,E.OwnershipRight,E.EconomicObligation):
        assert (state,RDF.type,cls) not in facts
        assert (record,RDF.type,cls) not in facts
        assert (final,RDF.type,cls) not in facts

def test_ft5_source_qualified_new_mechanism_knowledge_graph(graph):
    facts=Graph();facts+=graph
    novel=URIRef('urn:ft5:new-ledger-design')
    arrangement=URIRef('urn:ft5:architecture')
    consensus=URIRef('urn:ft5:unfamiliar-rule')
    source=URIRef('urn:ft5:source-version')
    facts.add((arrangement,RDF.type,E.DistributedLedgerArrangementAccount))
    facts.add((arrangement,E.ledgerArchitectureSubject,novel))
    facts.add((arrangement,E.ledgerArchitectureSource,source))
    facts.add((arrangement,E.ledgerArrangementConsensus,consensus))
    assert (E.DistributedLedgerArrangementAccount,RDFS.subClassOf,E.LedgerArchitectureAccount) in graph
    assert (arrangement,E.ledgerArrangementConsensus,consensus) in facts
    assert (arrangement,RDF.type,E.PaymentActivity) not in facts
    assert (consensus,RDF.type,E.LedgerValidationOccurrence) not in facts

def test_ft5_no_overstrong_owl_global_axioms(graph):
    forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.sameAs,OWL.hasKey,OWL.propertyChainAxiom,OWL.equivalentProperty,OWL.inverseOf}
    assert not any(p in forbidden for _,p,_ in graph)
    assert not list(graph.triples((None,RDF.type,OWL.NamedIndividual)))
    assert not list(graph.triples((None,RDF.type,OWL.FunctionalProperty)))
    assert not list(graph.triples((None,RDF.type,OWL.InverseFunctionalProperty)))
