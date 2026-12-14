"""FIR6: RDF/SPARQL reuse checks, not legal compliance or full OWL-DL certification."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:fir6:financial:')
U=Namespace('urn:effo:fir6:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/institutional-information-exchange')
ONT='ontology/domains/financial-institutions-regulation/institutional-information-exchange.ttl'
REV='constraints/domains/financial-institutions-regulation/institutional-information-exchange-review.ttl'
FIN='tests/fixtures/domains/financial-institutions-regulation/fir6_financial.ttl'
UN='tests/fixtures/domains/financial-institutions-regulation/fir6_unseen.ttl'
REG='docs/specifications/domains/financial-institutions-regulation-fir6-competencies.json'
PROPS={'exchangeSender': 'Entity', 'exchangeRecipient': 'Entity', 'exchangeContent': 'InformationContent', 'exchangeOversightAccount': 'InstitutionalOversightSpecification', 'exchangeSupervisoryAccount': 'SupervisoryReviewSpecification', 'exchangeProposition': 'Proposition', 'exchangeContext': 'Context', 'exchangeSource': 'SourceVersion', 'exchangeEvidenceAssessment': 'EvidenceAssessment'}
IMPORTS={'https://w3id.org/effo/ontology/domains/financial-institutions-regulation/prudential-assessment', 'https://w3id.org/effo/ontology/domains/banking-institutional-oversight'}
def graph(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema():return graph(ONT)
@pytest.fixture(scope='module')
def financial():return graph(FIN)
@pytest.fixture(scope='module')
def unseen():return graph(UN)
@pytest.fixture(scope='module')
def register():return json.loads((ROOT/REG).read_text(encoding='utf-8'))
def closure(schema,data):
 out=schema+data
 for _ in range(6):
  before=len(out)
  for p,_,cl in list(out.triples((None,RDFS.domain,None))):
   for s in list(out.subjects(p,None)):out.add((s,RDF.type,cl))
  for p,_,cl in list(out.triples((None,RDFS.range,None))):
   for o in list(out.objects(None,p)):
    if isinstance(o,URIRef):out.add((o,RDF.type,cl))
  for sub,_,sup in list(out.triples((None,RDFS.subClassOf,None))):
   for s in list(out.subjects(RDF.type,sub)):out.add((s,RDF.type,sup))
  if len(out)==before:break
 return out

def test_fir6_identity(schema):
 assert list(schema.subjects(RDF.type,OWL.Ontology))==[IRI]
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_fir6_imports(schema):
 assert {str(o) for o in schema.objects(IRI,OWL.imports)}==IMPORTS

def test_fir6_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E.InstitutionalInformationExchangeSpecification}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_fir6_information_content(schema):
 assert (E.InstitutionalInformationExchangeSpecification,RDFS.subClassOf,E.InformationContent) in schema

def test_fir6_no_restrictions(schema):
 assert not list(schema.subjects(RDF.type,OWL.Restriction))
 assert not any(p in {OWL.disjointWith,OWL.equivalentClass,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.allValuesFrom,OWL.someValuesFrom} for _,p,_ in schema)

def test_fir6_no_individuals_in_tbox(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(s).startswith('urn:effo:fir6:') for s in schema.subjects())

def test_fir6_domain_inference(schema):
 data=Graph();data.add((F.untagged,E.exchangeSource,F.source_untagged))
 assert (F.untagged,RDF.type,E.InstitutionalInformationExchangeSpecification) in closure(schema,data)

def test_fir6_range_inference(schema):
 data=Graph();data.add((F.untagged,E.exchangeSource,F.source_untagged))
 assert (F.source_untagged,RDF.type,E.SourceVersion) in closure(schema,data)

def test_fir6_parent_class_inference(schema,financial):
 assert (F.report_uk,RDF.type,E.InformationContent) in closure(schema,financial)

def test_fir6_two_rival_claims(financial):
 assert set(financial.objects(F.report_uk,E.exchangeProposition))=={F.reported_on_time,F.reported_inaccurate}

def test_fir6_distinct_sender_recipient(financial):
 assert (F.report_uk,E.exchangeSender,F.firm_alpha) in financial
 assert (F.report_uk,E.exchangeRecipient,F.supervisor_alpha) in financial

def test_fir6_cross_border_cooperation(financial):
 assert (F.cooperation_account,E.exchangeSender,F.supervisor_alpha) in financial
 assert (F.cooperation_account,E.exchangeRecipient,F.supervisor_other) in financial

def test_fir6_no_implicit_received_event(schema,financial):
 g=closure(schema,financial)
 for c in (E.EconomicActivity,E.PaymentActivity,E.MarketTransaction):assert (F.cooperation_account,RDF.type,c) not in g

def test_fir6_no_automatic_legal_applicability(schema,financial):
 g=closure(schema,financial)
 assert (F.firm_alpha,RDF.type,E.InstitutionalApplicability) not in g
 assert (F.firm_alpha,RDF.type,E.Organisation) not in g

def test_fir6_source_not_truth(schema,financial):
 g=closure(schema,financial)
 assert (F.report_version_2026,RDF.type,E.SourceVersion) in g
 assert (F.reported_on_time,RDF.type,E.EvidenceAssessment) not in g

def test_fir6_context_year(financial):
 assert (F.report_uk,E.exchangeContext,F.uk_2026) in financial
 assert (F.report_earlier,E.exchangeContext,F.uk_2024) in financial

def test_fir6_scoped_query(financial):
 q='PREFIX e: <https://w3id.org/effo/> SELECT ?r WHERE { ?r e:exchangeSender <urn:effo:fir6:financial:firm_alpha> ; e:exchangeContext <urn:effo:fir6:financial:uk_2026> . }'
 assert {row.r for row in financial.query(q)}=={F.report_uk}

def test_fir6_context_does_not_globalise_rules(schema,financial):
 g=closure(schema,financial)
 assert (F.uk_2026,RDF.type,E.LegalRule) not in g
 assert (F.supervisor_alpha,RDF.type,E.Organisation) not in g

def test_fir6_unseen_inference(schema,unseen):
 assert (U.resource_message,RDF.type,E.InformationContent) in closure(schema,unseen)

def test_fir6_unseen_claims(unseen):
 assert set(unseen.objects(U.resource_message,E.exchangeProposition))=={U.reserve_sufficient,U.reserve_inadequate}

def test_fir6_unseen_scoped_query(unseen):
 q='PREFIX e: <https://w3id.org/effo/> SELECT ?m WHERE { ?m e:exchangeSender <urn:effo:fir6:unseen:habitat_collective> ; e:exchangeContext <urn:effo:fir6:unseen:drought_scenario> . }'
 assert {row.m for row in unseen.query(q)}=={U.resource_message}

def test_fir6_unseen_no_licence(schema,unseen):
 assert (U.habitat_collective,RDF.type,E.InstitutionalApplicability) not in closure(schema,unseen)

def test_fir6_reviews_are_advisory():
 g=graph(REV);ss=set(g.subjects(RDF.type,SH.NodeShape))
 assert len(ss)==3 and all((s,SH.severity,SH.Warning) in g for s in ss)
 assert not list(g.triples((None,SH.closed,None))) and not list(g.triples((None,SH.minCount,None)))

def test_fir6_roundtrip(financial,unseen):
 for data in [financial,unseen]:
  assert len(Graph().parse(data=data.serialize(format='turtle'),format='turtle'))==len(data)

def test_fir6_register(register):
 assert register['phase']=='FIR6'
 assert len(register['competency_questions'])==len(TESTS)+len(PROPS)+2
 assert all(q['test'] in globals() for q in register['competency_questions'])

def test_fir6_source_traceability(register):
 assert {'BASEL2024','FCA_SUP15','PRA_SS3415','NAGEL','GODFREYSMITH'}<=set(register['sources'])
 assert all(v['location'] and v['supports'] for v in register['sources'].values())


@pytest.mark.parametrize('name,expected_range',list(PROPS.items()))
def test_fir6_property_annotations(schema,name,expected_range):
 assert (E[name],RDFS.domain,E.InstitutionalInformationExchangeSpecification) in schema
 assert (E[name],RDFS.range,E[expected_range]) in schema
 assert list(schema.objects(E[name],RDFS.comment))

def test_fir6_optional_pyshacl(financial,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL unavailable in local environment')
 for data in (financial,unseen):
  conforms,_,_=validate(data,shacl_graph=graph(REV),advanced=True,allow_warnings=True)
  assert conforms

def test_fir6_optional_full_repo_import_planner():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full repository import planner not staged')
 modules=inventory(ROOT);resolved=plan(modules,[str(IRI)])
 assert resolved[-1]['iri']==str(IRI)
 assert IMPORTS<={item['iri'] for item in resolved}

TESTS=['test_fir6_identity', 'test_fir6_imports', 'test_fir6_vocabulary', 'test_fir6_information_content', 'test_fir6_no_restrictions', 'test_fir6_no_individuals_in_tbox', 'test_fir6_domain_inference', 'test_fir6_range_inference', 'test_fir6_parent_class_inference', 'test_fir6_two_rival_claims', 'test_fir6_distinct_sender_recipient', 'test_fir6_cross_border_cooperation', 'test_fir6_no_implicit_received_event', 'test_fir6_no_automatic_legal_applicability', 'test_fir6_source_not_truth', 'test_fir6_context_year', 'test_fir6_scoped_query', 'test_fir6_context_does_not_globalise_rules', 'test_fir6_unseen_inference', 'test_fir6_unseen_claims', 'test_fir6_unseen_scoped_query', 'test_fir6_unseen_no_licence', 'test_fir6_reviews_are_advisory', 'test_fir6_roundtrip', 'test_fir6_register', 'test_fir6_source_traceability']
