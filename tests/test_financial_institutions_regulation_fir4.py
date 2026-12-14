"""FIR4 competency tests. Local graph tests are not a full OWL DL consistency proof."""
from pathlib import Path
import json
import pytest
from rdflib import Graph,Namespace,URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
F=Namespace('urn:effo:fir4:financial:')
U=Namespace('urn:effo:fir4:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/supervisory-review')
ONT='ontology/domains/financial-institutions-regulation/supervisory-review.ttl'
REV='constraints/domains/financial-institutions-regulation/supervisory-review.ttl'
FIN='tests/fixtures/domains/financial-institutions-regulation/fir4_financial.ttl'
UN='tests/fixtures/domains/financial-institutions-regulation/fir4_unseen.ttl'
REG='docs/specifications/domains/financial-institutions-regulation-fir4-competencies.json'
PROPS={'supervisionSubject': 'Entity', 'supervisionOversightAccount': 'InstitutionalOversightSpecification', 'supervisionPerimeterAccount': 'RegulatoryPerimeterAssessment', 'supervisionRiskAccount': 'InformationContent', 'supervisionProposition': 'Proposition', 'supervisionDecisionSituation': 'DecisionSituation', 'supervisionContext': 'Context', 'supervisionSource': 'SourceVersion', 'supervisionEvidenceAssessment': 'EvidenceAssessment'}

def graph(p):return Graph().parse(ROOT/p,format='turtle')
@pytest.fixture(scope='module')
def schema():return graph(ONT)
@pytest.fixture(scope='module')
def financial():return graph(FIN)
@pytest.fixture(scope='module')
def unseen():return graph(UN)
@pytest.fixture(scope='module')
def reg():return json.loads((ROOT/REG).read_text(encoding='utf8'))

def closure(schema,data):
 out=schema+data
 for _ in range(5):
  before=len(out)
  for prop,_,cls in list(out.triples((None,RDFS.domain,None))):
   for subj in list(out.subjects(prop,None)):out.add((subj,RDF.type,cls))
  for prop,_,cls in list(out.triples((None,RDFS.range,None))):
   for obj in list(out.objects(None,prop)):
    if isinstance(obj,URIRef):out.add((obj,RDF.type,cls))
  for sub,_,parent in list(out.triples((None,RDFS.subClassOf,None))):
   for subj in list(out.subjects(RDF.type,sub)):out.add((subj,RDF.type,parent))
  if len(out)==before:break
 return out

def test_fir4_ontology_identity(schema):
 assert list(schema.subjects(RDF.type,OWL.Ontology))==[IRI]
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema

def test_fir4_imports(schema):
 assert {str(x) for x in schema.objects(IRI,OWL.imports)}=={
 'https://w3id.org/effo/ontology/domains/financial-institutions-regulation/regulatory-perimeter-assessment',
 'https://w3id.org/effo/ontology/domains/banking-institutional-oversight'}

def test_fir4_class_and_properties(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E.SupervisoryReviewSpecification}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))

def test_fir4_no_rigid_axioms(schema):
 forbidden={OWL.disjointWith,OWL.equivalentClass,OWL.FunctionalProperty,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.allValuesFrom,OWL.someValuesFrom}
 assert not any(p in forbidden for _,p,_ in schema)

def test_fir4_positive_class_inference(schema,financial):
 assert (F.review_bank,RDF.type,E.InformationContent) in closure(schema,financial)

def test_fir4_positive_domain_inference(schema):
 data=Graph();data.add((F.untyped,E.supervisionSource,F.untagged_source))
 assert (F.untyped,RDF.type,E.SupervisoryReviewSpecification) in closure(schema,data)

def test_fir4_positive_range_inference(schema):
 data=Graph();data.add((F.review_bank,E.supervisionSource,F.untagged_source))
 assert (F.untagged_source,RDF.type,E.SourceVersion) in closure(schema,data)

def test_fir4_financial_multiple_rival_claims(financial):
 assert set(financial.objects(F.review_bank,E.supervisionProposition))=={F.claim_high_risk,F.claim_lower_risk}

def test_fir4_financial_multiple_contexts(financial):
 assert (F.review_bank,E.supervisionContext,F.uk_2026) in financial
 assert (F.review_old,E.supervisionContext,F.uk_2024) in financial

def test_fir4_financial_no_spurious_other_institution(financial):
 q="""PREFIX e: <https://w3id.org/effo/> SELECT ?r WHERE { ?r e:supervisionSubject <urn:effo:fir4:financial:institution_alpha>; e:supervisionContext <urn:effo:fir4:financial:uk_2026> . }"""
 assert {x.r for x in financial.query(q)}=={F.review_bank}

def test_fir4_unseen_same_schema(unseen,schema):
 assert (U.assessment_habitat,RDF.type,E.InformationContent) in closure(schema,unseen)

def test_fir4_unseen_context_partition(unseen):
 q="""PREFIX e: <https://w3id.org/effo/> SELECT ?r WHERE { ?r e:supervisionSubject <urn:effo:fir4:unseen:resource_collective>; e:supervisionContext <urn:effo:fir4:unseen:scenario_b> . }"""
 assert {x.r for x in unseen.query(q)}=={U.assessment_habitat}

def test_fir4_unseen_rival_models(unseen):
 assert len(set(unseen.objects(U.assessment_habitat,E.supervisionProposition)))==2

def test_fir4_no_authority_inferred(schema,financial):
 g=closure(schema,financial)
 for cls in (E.Organisation,E.EconomicAgent):assert (F.institution_alpha,RDF.type,cls) not in g

def test_fir4_no_action_inferred(schema,financial):
 g=closure(schema,financial)
 for cls in (E.EconomicActivity,E.PaymentActivity,E.MarketTransaction):assert (F.potential_intervention,RDF.type,cls) not in g

def test_fir4_no_licence_inferred(schema,financial):
 assert (F.institution_alpha,RDF.type,E.InstitutionalApplicability) not in closure(schema,financial)

def test_fir4_no_compliance_inferred(schema,financial):
 assert (F.institution_alpha,RDF.type,E.LegalRule) not in closure(schema,financial)

def test_fir4_no_causation_inferred(schema,financial):
 assert (F.risk_scenario,RDF.type,E.CausalMechanism) not in closure(schema,financial)

def test_fir4_source_not_truth(schema,financial):
 g=closure(schema,financial)
 assert (F.pra_guidance_2023,RDF.type,E.SourceVersion) in g
 assert (F.claim_high_risk,RDF.type,E.EvidenceAssessment) not in g

def test_fir4_advisory_shapes():
 g=graph(REV);ss=set(g.subjects(RDF.type,SH.NodeShape))
 assert len(ss)==3 and all((s,SH.severity,SH.Warning) in g for s in ss)
 assert not list(g.triples((None,SH.closed,None)))
 assert not list(g.triples((None,SH.minCount,None)))

def test_fir4_no_individuals_in_tbox(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(x).startswith('urn:effo:fir4:') for x in schema.subjects())

def test_fir4_no_restrictions(schema):
 assert not list(schema.subjects(RDF.type,OWL.Restriction))

def test_fir4_documented_semantics(schema):
 for name in PROPS:
  assert (E[name],RDFS.domain,E.SupervisoryReviewSpecification) in schema
  assert (E[name],RDFS.range,E[PROPS[name]]) in schema
  assert list(schema.objects(E[name],RDFS.comment))

def test_fir4_fixture_roundtrip(financial,unseen):
 for g in (financial,unseen):
  assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_fir4_register_traceability(reg):
 assert reg['phase']=='FIR4'
 assert len(reg['competency_questions'])==28
 assert len({x['id'] for x in reg['competency_questions']})==28
 for x in reg['competency_questions']:
  assert x['question'] and x['test'] in globals() and all(y in reg['sources'] for y in x['sources'])

def test_fir4_source_traceability(reg):
 assert {'BASEL2024','FCA_SUP','PRA_APPROACH','NAGEL','GODFREYSMITH'} <= set(reg['sources'])
 assert all(v['location'] and v['supports'] for v in reg['sources'].values())

def test_fir4_distinct_from_perimeter(schema):
 assert (E.SupervisoryReviewSpecification,OWL.equivalentClass,E.RegulatoryPerimeterAssessment) not in schema
 assert (E.SupervisoryReviewSpecification,RDFS.subClassOf,E.RegulatoryPerimeterAssessment) not in schema

def test_fir4_optional_pyshacl(financial,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL unavailable')
 for data in (financial,unseen):
  conforms,_,_=validate(data,shacl_graph=graph(REV),advanced=True,allow_warnings=True)
  assert conforms
