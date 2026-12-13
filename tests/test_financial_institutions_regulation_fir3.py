"""FIR3: regulatory perimeter is a contextual knowledge claim, not a legal status.
Test data are fictional, not legal determinations or a regulatory rules engine.
"""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fir3:financial:')
U = Namespace('urn:effo:fir3:unseen:')
MODULE='ontology/domains/financial-institutions-regulation/regulatory-perimeter-assessment.ttl'
REVIEW='constraints/domains/financial-institutions-regulation/regulatory-perimeter-review.ttl'
FIN='tests/fixtures/domains/financial-institutions-regulation/fir3_financial.ttl'
UNSEEN='tests/fixtures/domains/financial-institutions-regulation/fir3_unseen.ttl'
REGISTER='docs/specifications/domains/financial-institutions-regulation-fir3-competencies.json'
IRI=URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/regulatory-perimeter-assessment')
PROPS={'perimeterSubject':E.Entity,'perimeterFunctionAccount':E.InstitutionalFunctionSpecification,
 'perimeterOversightAccount':E.InstitutionalOversightSpecification,'perimeterClaim':E.Proposition,
 'perimeterContext':E.Context,'perimeterSource':E.SourceVersion,
 'perimeterEvidenceAssessment':E.EvidenceAssessment}
def read(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema():return read(MODULE)
@pytest.fixture(scope='module')
def fin():return read(FIN)
@pytest.fixture(scope='module')
def unseen():return read(UNSEEN)
def closure(s,d):
 g=s+d
 for _ in range(5):
  before=len(g)
  for p,_,cl in list(g.triples((None,RDFS.domain,None))):
   for a in list(g.subjects(p,None)):g.add((a,RDF.type,cl))
  for p,_,cl in list(g.triples((None,RDFS.range,None))):
   for obj in list(g.objects(None,p)):
    if isinstance(obj,URIRef):g.add((obj,RDF.type,cl))
  for cl,_,sup in list(g.triples((None,RDFS.subClassOf,None))):
   for a in list(g.subjects(RDF.type,cl)):g.add((a,RDF.type,sup))
  if len(g)==before:break
 return g

def test_fir3_identity_and_version(schema):
 assert (IRI,RDF.type,OWL.Ontology) in schema
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_fir3_imports_existing_models(schema):
 assert set(schema.objects(IRI,OWL.imports))=={
 URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/institutional-intermediation-functions'),
 URIRef('https://w3id.org/effo/ontology/domains/banking-institutional-oversight')}

def test_fir3_exactly_one_new_class(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E.RegulatoryPerimeterAssessment}
 assert (E.RegulatoryPerimeterAssessment,RDFS.subClassOf,E.InformationContent) in schema

def test_fir3_exactly_seven_object_properties(schema):
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[x] for x in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

@pytest.mark.parametrize('name,target',PROPS.items())
def test_fir3_property_domains_ranges_labels(schema,name,target):
 assert (E[name],RDFS.domain,E.RegulatoryPerimeterAssessment) in schema
 assert (E[name],RDFS.range,target) in schema
 assert list(schema.objects(E[name],RDFS.comment))
 assert list(schema.objects(E[name],RDFS.label))

def test_fir3_no_embedded_kg_or_legal_status(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(s).startswith('urn:effo:fir3:') for s in schema.subjects())

def test_fir3_no_closure_or_cardinality(schema):
 forbidden={OWL.disjointWith,OWL.equivalentClass,OWL.FunctionalProperty,OWL.allValuesFrom,OWL.someValuesFrom,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality}
 assert not any(p in forbidden for _,p,_ in schema)
 assert not list(schema.triples((None,RDF.type,OWL.Restriction)))

def test_fir3_positive_description_inference(schema,fin):
 g=closure(schema,fin)
 assert (F.uk_analysis,RDF.type,E.InformationContent) in g
 assert (F.claim_exempt,RDF.type,E.Proposition) in g

def test_fir3_context_scoped_oversight_join(fin):
 q="""PREFIX e: <https://w3id.org/effo/> SELECT ?assessment WHERE {
 ?assessment e:perimeterSubject ?entity; e:perimeterOversightAccount ?oversight; e:perimeterContext ?context .
 ?oversight e:oversightSubject ?entity; e:oversightContext ?context .
 FILTER(?context = <urn:effo:fir3:financial:uk_2026>) }"""
 assert {x.assessment for x in fin.query(q)}=={F.uk_analysis}

def test_fir3_conflicting_claims_can_coexist(fin):
 assert (F.uk_analysis,E.perimeterClaim,F.claim_covered) in fin
 assert (F.uk_analysis,E.perimeterClaim,F.claim_exempt) in fin

def test_fir3_source_versions_and_context_not_conflated(fin):
 assert (F.uk_analysis,E.perimeterSource,F.fca_2026) in fin
 assert (F.old_analysis,E.perimeterSource,F.uk_old_source) in fin
 assert (F.eu_analysis,E.perimeterContext,F.eu_2026) in fin

def test_fir3_perimeter_is_not_legal_authorisation(schema,fin):
 g=closure(schema,fin)
 for kind in (E.LegalRule,E.Organisation,E.InstitutionalApplicability,E.EconomicActivity,E.MarketTransaction):
  assert (F.firm,RDF.type,kind) not in g
 assert (F.claim_covered,RDF.type,E.InstitutionalApplicability) not in g
 assert (F.uk_analysis,RDF.type,E.InstitutionalApplicability) not in g

def test_fir3_unseen_same_semantics(schema,unseen):
 g=closure(schema,unseen)
 assert (U.assessment_a,RDF.type,E.InformationContent) in g
 assert (U.collective,RDF.type,E.Organisation) not in g
 assert (U.claimed_permission,RDF.type,E.InstitutionalApplicability) not in g

def test_fir3_unseen_scenario_selection(unseen):
 q="""PREFIX e: <https://w3id.org/effo/> SELECT ?a WHERE {
 ?a e:perimeterFunctionAccount ?f; e:perimeterContext ?c . ?f e:functionContext ?c . }"""
 assert {x.a for x in unseen.query(q)}=={U.assessment_a}

def test_fir3_unseen_rival_sources(unseen):
 assert (U.assessment_a,E.perimeterSource,U.mission_notes_v3) in unseen
 assert (U.assessment_b,E.perimeterSource,U.mission_notes_v4) in unseen

def test_fir3_regulatory_review_is_advisory():
 g=read(REVIEW)
 shapes=set(g.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==3
 assert all((s,SH.severity,SH.Warning) in g for s in shapes)
 assert not list(g.triples((None,SH.closed,None)))
 assert not list(g.triples((None,SH.minCount,None)))

def test_fir3_sources_and_competencies_are_traceable():
 data=json.loads((ROOT/REGISTER).read_text())
 assert data['phase']=='FIR3'
 assert len(data['competency_questions'])>=20
 assert len({q['id'] for q in data['competency_questions']})==len(data['competency_questions'])
 for q in data['competency_questions']:
  assert q['test'] in globals()
  assert q['sources'] and set(q['sources'])<=set(data['sources'])
 assert data['counts']=={'new_classes':1,'new_object_properties':7,'new_datatype_properties':0}

def test_fir3_fixtures_roundtrip(fin,unseen):
 for graph in (fin,unseen):
  assert len(Graph().parse(data=graph.serialize(format='turtle'),format='turtle'))==len(graph)

def test_fir3_optional_pyshacl_validation(fin,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL not installed in staging')
 for graph in (fin,unseen):
  valid,_,_=validate(graph,shacl_graph=read(REVIEW),advanced=True,allow_warnings=True)
  assert valid

def test_fir3_optional_import_planner():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('full repository planner not in isolated upload package')
 modules=inventory(ROOT)
 deps=plan(modules,[str(IRI)])
 assert deps[-1]['iri']==str(IRI)
