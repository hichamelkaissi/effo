"""FIR5 self-contained RDF competency checks; not a full OWL DL or legal validity proof."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:fir5:financial:')
U=Namespace('urn:effo:fir5:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/prudential-assessment')
ONT='ontology/domains/financial-institutions-regulation/prudential-assessment.ttl'
REV='constraints/domains/financial-institutions-regulation/prudential-assessment-review.ttl'
FIN='tests/fixtures/domains/financial-institutions-regulation/fir5_financial.ttl'
UN='tests/fixtures/domains/financial-institutions-regulation/fir5_unseen.ttl'
REG='docs/specifications/domains/financial-institutions-regulation-fir5-competencies.json'
PROPS={'prudentialSubject': 'Entity', 'prudentialRuleAccount': 'InstitutionalOversightSpecification', 'prudentialPerimeterAccount': 'RegulatoryPerimeterAssessment', 'prudentialSupervisoryAccount': 'SupervisoryReviewSpecification', 'prudentialRiskAccount': 'InformationContent', 'prudentialProposition': 'Proposition', 'prudentialContext': 'Context', 'prudentialSource': 'SourceVersion', 'prudentialEvidenceAssessment': 'EvidenceAssessment'}
def graph(p):return Graph().parse(ROOT/p,format='turtle')
@pytest.fixture(scope='module')
def schema():return graph(ONT)
@pytest.fixture(scope='module')
def financial():return graph(FIN)
@pytest.fixture(scope='module')
def unseen():return graph(UN)
@pytest.fixture(scope='module')
def register():return json.loads((ROOT/REG).read_text(encoding='utf8'))
def closure(schema,data):
 g=schema+data
 for _ in range(5):
  before=len(g)
  for p,_,c in list(g.triples((None,RDFS.domain,None))):
   for x in list(g.subjects(p,None)):g.add((x,RDF.type,c))
  for p,_,c in list(g.triples((None,RDFS.range,None))):
   for x in list(g.objects(None,p)):
    if isinstance(x,URIRef):g.add((x,RDF.type,c))
  for sub,_,sup in list(g.triples((None,RDFS.subClassOf,None))):
   for x in list(g.subjects(RDF.type,sub)):g.add((x,RDF.type,sup))
  if len(g)==before:break
 return g
def test_fir5_identity(schema):
 assert list(schema.subjects(RDF.type,OWL.Ontology))==[IRI]
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema
def test_fir5_imports(schema):
 assert {str(x) for x in schema.objects(IRI,OWL.imports)}=={'https://w3id.org/effo/ontology/domains/financial-institutions-regulation/supervisory-review','https://w3id.org/effo/ontology/domains/financial-institutions-regulation/regulatory-perimeter-assessment'}
def test_fir5_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E.PrudentialAssessmentSpecification}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[x] for x in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
def test_fir5_no_closed_world_axioms(schema):
 bad={OWL.disjointWith,OWL.equivalentClass,OWL.FunctionalProperty,OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,OWL.allValuesFrom,OWL.someValuesFrom}
 assert not any(p in bad for _,p,_ in schema)
 assert not list(schema.subjects(RDF.type,OWL.Restriction))
@pytest.mark.parametrize('name,range_',list(PROPS.items()))
def test_fir5_property_types(schema,name,range_):
 assert (E[name],RDFS.domain,E.PrudentialAssessmentSpecification) in schema
 assert (E[name],RDFS.range,E[range_]) in schema
 assert list(schema.objects(E[name],RDFS.comment))
def test_fir5_class_inference(schema,financial):
 assert (F.review_uk,RDF.type,E.InformationContent) in closure(schema,financial)
def test_fir5_domain_inference(schema):
 g=Graph();g.add((F.untyped,E.prudentialSource,F.source))
 assert (F.untyped,RDF.type,E.PrudentialAssessmentSpecification) in closure(schema,g)
def test_fir5_range_inference(schema):
 g=Graph();g.add((F.untyped,E.prudentialSource,F.source))
 assert (F.source,RDF.type,E.SourceVersion) in closure(schema,g)
def test_fir5_rival_financial_claims(financial):
 assert set(financial.objects(F.review_uk,E.prudentialProposition))=={F.adequacy_claim,F.inadequacy_claim}
def test_fir5_risk_accounts(financial):
 assert set(financial.objects(F.review_uk,E.prudentialRiskAccount))=={F.capital_assessment,F.liquidity_assessment}
def test_fir5_time_contexts(financial):
 assert (F.review_uk,E.prudentialContext,F.uk_2026) in financial
 assert (F.review_earlier,E.prudentialContext,F.uk_2022) in financial
def test_fir5_scoped_query(financial):
 q='PREFIX e: <https://w3id.org/effo/> SELECT ?r WHERE { ?r e:prudentialSubject <urn:effo:fir5:financial:firm_alpha>; e:prudentialContext <urn:effo:fir5:financial:uk_2026> . }'
 assert {r.r for r in financial.query(q)}=={F.review_uk}
def test_fir5_unseen_class_inference(schema,unseen):
 assert (U.assessment_water,RDF.type,E.InformationContent) in closure(schema,unseen)
def test_fir5_unseen_rival_claims(unseen):
 assert set(unseen.objects(U.assessment_water,E.prudentialProposition))=={U.buffer_sufficient,U.buffer_insufficient}
def test_fir5_unseen_context_query(unseen):
 q='PREFIX e: <https://w3id.org/effo/> SELECT ?r WHERE { ?r e:prudentialSubject <urn:effo:fir5:unseen:resource_collective>; e:prudentialContext <urn:effo:fir5:unseen:drought_scenario> . }'
 assert {r.r for r in unseen.query(q)}=={U.assessment_water}
def test_fir5_no_licence(schema,financial):
 assert (F.firm_alpha,RDF.type,E.InstitutionalApplicability) not in closure(schema,financial)
def test_fir5_no_transaction(schema,financial):
 assert (F.firm_alpha,RDF.type,E.MarketTransaction) not in closure(schema,financial)
def test_fir5_no_compliance(schema,financial):
 assert (F.firm_alpha,RDF.type,E.LegalRule) not in closure(schema,financial)
def test_fir5_no_measurement(schema,financial):
 assert (F.capital_assessment,RDF.type,E.Measurement) not in closure(schema,financial)
def test_fir5_no_causation(schema,financial):
 assert (F.liquidity_assessment,RDF.type,E.CausalMechanism) not in closure(schema,financial)
def test_fir5_source_not_truth(schema,financial):
 assert (F.fca_2026,RDF.type,E.SourceVersion) in closure(schema,financial)
 assert (F.adequacy_claim,RDF.type,E.EvidenceAssessment) not in closure(schema,financial)
def test_fir5_non_financial_generalisation(schema,unseen):
 g=closure(schema,unseen)
 assert (U.resource_collective,RDF.type,E.Organisation) not in g
 assert (U.assessment_water,RDF.type,E.PrudentialAssessmentSpecification) in g
def test_fir5_advisory_shapes():
 g=graph(REV);shapes=set(g.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==3
 assert all((s,SH.severity,SH.Warning) in g for s in shapes)
 assert not list(g.triples((None,SH.closed,None)))
 assert not list(g.triples((None,SH.minCount,None)))
def test_fir5_no_kg_in_schema(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(x).startswith('urn:effo:fir5:') for x in schema.subjects())
def test_fir5_fixture_roundtrip(financial,unseen):
 for g in (financial,unseen):
  assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)
def test_fir5_register_traceability(register):
 assert register['phase']=='FIR5' and len(register['competency_questions'])==29
 assert len({q['id'] for q in register['competency_questions']})==29
 for q in register['competency_questions']:
  assert q['test'] in globals() and q['question'] and all(k in register['sources'] for k in q['sources'])
def test_fir5_registered_sources(register):
 assert {'BASEL2024','FCA_IFPR','FCA_MIFIDPRU','NAGEL','GODFREYSMITH'}<=set(register['sources'])
 assert all(s['location'] and s['supports'] for s in register['sources'].values())
def test_fir5_no_duplicate_prior_classes(schema):
 assert not any((cls,RDF.type,OWL.Class) in schema for cls in (E.SupervisoryReviewSpecification,E.RegulatoryPerimeterAssessment,E.InstitutionalFunctionSpecification))
def test_fir5_optional_pyshacl(financial,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL unavailable in local staging')
 for g in (financial,unseen):
  conforms,_,_=validate(g,shacl_graph=graph(REV),advanced=True,allow_warnings=True)
  assert conforms
