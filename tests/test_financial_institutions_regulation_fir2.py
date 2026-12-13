"""FIR2 cross-domain intermediation bridges: positive inferences and epistemic non-entailments."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fir2:financial:')
U = Namespace('urn:effo:fir2:unseen:')
ONTO = 'ontology/domains/financial-institutions-regulation/institutional-intermediation-functions.ttl'
REVIEW = 'constraints/domains/financial-institutions-regulation/institutional-intermediation-review.ttl'
FIN = 'tests/fixtures/domains/financial-institutions-regulation/fir2_financial.ttl'
UNSEEN = 'tests/fixtures/domains/financial-institutions-regulation/fir2_unseen.ttl'
REGISTER = 'docs/specifications/domains/financial-institutions-regulation-fir2-competencies.json'
IRI = URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/institutional-intermediation-functions')
BRIDGES = {
 'functionIntermediationAccount': ('functionArrangement', 'IntermediationArrangementSpecification'),
 'functionOversightAccount': ('functionArrangement', 'InstitutionalOversightSpecification'),
 'functionRiskAccount': ('functionArrangement', 'InformationContent'),
 'functionMechanismModel': ('functionModel', 'ModelSpecification'),
}

def load(p):
 return Graph().parse(ROOT / p, format='turtle')

@pytest.fixture(scope='module')
def schema(): return load(ONTO)

@pytest.fixture(scope='module')
def fin(): return load(FIN)

@pytest.fixture(scope='module')
def unseen(): return load(UNSEEN)

def closure(schema, data):
 """Positive RDFS subproperty/domain/range closure only, with no closed-world negation."""
 g = schema + data
 for _ in range(8):
  before = len(g)
  for sub, _, parent in list(g.triples((None, RDFS.subPropertyOf, None))):
   for s, _, o in list(g.triples((None, sub, None))): g.add((s, parent, o))
  for p, _, cls in list(g.triples((None, RDFS.domain, None))):
   for s in list(g.subjects(p,None)): g.add((s,RDF.type,cls))
  for p, _, cls in list(g.triples((None, RDFS.range, None))):
   for o in list(g.objects(None,p)):
    if isinstance(o,URIRef):g.add((o,RDF.type,cls))
  if len(g)==before:break
 return g

def test_fir2_identity_and_import(schema):
 assert (IRI,RDF.type,OWL.Ontology) in schema
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema
 assert set(schema.objects(IRI,OWL.imports)) == {URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/institutional-functions')}

def test_fir2_zero_new_classes(schema):
 assert not list(schema.subjects(RDF.type, OWL.Class))
 assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))

def test_fir2_exactly_reuse_bridges(schema):
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty)) == {E[x] for x in BRIDGES}

@pytest.mark.parametrize('name,expected',BRIDGES.items())
def test_fir2_safe_types_and_subproperty(schema,name,expected):
 parent,rng=expected
 assert (E[name],RDFS.subPropertyOf,E[parent]) in schema
 assert (E[name],RDFS.domain,E.InstitutionalFunctionSpecification) in schema
 assert (E[name],RDFS.range,E[rng]) in schema
 assert list(schema.objects(E[name],RDFS.comment))

def test_fir2_positive_intermediation_inference(schema,fin):
 g=closure(schema,fin)
 assert (F.allocation,E.functionArrangement,F.intermediation) in g
 assert (F.allocation,RDF.type,E.InstitutionalFunctionSpecification) in g
 assert (F.intermediation,RDF.type,E.IntermediationArrangementSpecification) in g

def test_fir2_positive_oversight_and_risk_inference(schema,fin):
 g=closure(schema,fin)
 for obj in (F.uk_oversight,F.risk_description):
  assert (F.allocation,E.functionArrangement,obj) in g
 assert (F.uk_oversight,RDF.type,E.InstitutionalOversightSpecification) in g

def test_fir2_positive_model_inference(schema,fin):
 g=closure(schema,fin)
 for model in (F.information_model,F.liquidity_model):
  assert (F.allocation,E.functionModel,model) in g
  assert (model,RDF.type,E.ModelSpecification) in g

def test_fir2_contextual_join_financial(fin):
 q='''PREFIX e: <https://w3id.org/effo/>
 SELECT ?review WHERE {
 ?f e:functionIntermediationAccount ?a; e:functionSubject ?entity; e:functionContext ?ctx .
 ?a e:intermediationIntermediary ?entity; e:intermediationContext ?ctx .
 ?review e:oversightSubject ?entity; e:oversightContext ?ctx .
 }'''
 assert {r.review for r in fin.query(q)} == {F.uk_oversight}

def test_fir2_no_regulatory_classification_from_description(schema,fin):
 g=closure(schema,fin)
 for cls in (E.Organisation,E.InstitutionalApplicability,E.LegalRule,E.PaymentActivity,E.EconomicActivity):
  assert (F.institution,RDF.type,cls) not in g
 assert (F.alleged_applicability,RDF.type,E.InstitutionalApplicability) not in g

def test_fir2_no_performed_funding_or_deployment(schema,fin):
 g=closure(schema,fin)
 for obj in (F.funding,F.deployment):
  assert (obj,RDF.type,E.PaymentActivity) not in g
  assert (obj,RDF.type,E.MarketTransaction) not in g

def test_fir2_models_coexist_without_truth_promotion(schema,fin):
 g=closure(schema,fin)
 assert len(set(g.objects(F.allocation,E.functionModel))) == 2
 assert (F.allegation,RDF.type,E.EvidenceAssessment) not in g

def test_fir2_unseen_same_bridges(schema,unseen):
 g=closure(schema,unseen)
 assert (U.habitat_distribution,E.functionArrangement,U.reserve_arrangement) in g
 assert (U.habitat_distribution,E.functionArrangement,U.allocation_review) in g
 assert (U.habitat_distribution,E.functionModel,U.scenario_model) in g
 assert (U.novel_collective,RDF.type,E.Organisation) not in g
 assert (U.competing_rule_claim,RDF.type,E.InstitutionalApplicability) not in g

def test_fir2_unseen_context_join(unseen):
 q='''PREFIX e: <https://w3id.org/effo/>
 SELECT ?review WHERE {
 ?f e:functionSubject ?entity; e:functionIntermediationAccount ?a; e:functionContext ?ctx .
 ?a e:intermediationIntermediary ?entity; e:intermediationContext ?ctx .
 ?review e:oversightSubject ?entity; e:oversightContext ?ctx .
 }'''
 assert {r.review for r in unseen.query(q)} == {U.allocation_review}

def test_fir2_untagged_input_positive_inference(schema):
 g=Graph(); s=URIRef('urn:fir2:test:account');o=URIRef('urn:fir2:test:arrangement')
 g.add((s,E.functionIntermediationAccount,o))
 result=closure(schema,g)
 assert (s,RDF.type,E.InstitutionalFunctionSpecification) in result
 assert (o,RDF.type,E.IntermediationArrangementSpecification) in result
 assert (s,E.functionArrangement,o) in result

def test_fir2_no_rigid_owl_closure(schema):
 forbidden={OWL.disjointWith,OWL.equivalentClass,OWL.inverseOf,OWL.cardinality,
            OWL.minCardinality,OWL.maxCardinality,OWL.someValuesFrom,OWL.allValuesFrom}
 assert not any(p in forbidden for _,p,_ in schema)
 assert not list(schema.subjects(RDF.type,OWL.Restriction))
 assert not list(schema.subjects(RDF.type,OWL.FunctionalProperty))

def test_fir2_no_populated_ontology(schema):
 assert not any(str(s).startswith('urn:effo:fir2:') for s in schema.subjects())

def test_fir2_review_is_optional_and_advisory():
 shapes=load(REVIEW)
 nodes=list(shapes.subjects(RDF.type,SH.NodeShape))
 assert len(nodes)==3
 assert all((s,SH.severity,SH.Warning) in shapes for s in nodes)
 assert all(list(shapes.objects(s,SH.sparql)) for s in nodes)
 assert not list(shapes.triples((None,SH.closed,None)))
 assert not list(shapes.triples((None,SH.minCount,None)))

def test_fir2_roundtrip(fin,unseen):
 for g in (fin,unseen):
  assert len(Graph().parse(data=g.serialize(format='turtle'),format='turtle'))==len(g)

def test_fir2_source_traceability():
 r=json.loads((ROOT/REGISTER).read_text(encoding='utf-8'))
 assert r['phase']=='FIR2' and len(r['competency_questions'])>=20
 ids=set()
 for q in r['competency_questions']:
  assert q['id'] not in ids;ids.add(q['id'])
  assert q['question'] and q['test'] in globals() and q['sources']
  assert all(k in r['sources'] for k in q['sources'])
 assert all(s['location'] and s['supports'] for s in r['sources'].values())

def test_fir2_import_planner_if_available():
 try: from scripts.inspect_ontology_modules import inventory,plan
 except ImportError: pytest.skip('Full EFFO repo not present in isolated ZIP stage')
 ordered=plan(inventory(ROOT),[str(IRI)])
 assert ordered[-1]['iri']==str(IRI)

def test_fir2_pyshacl_if_available(fin,unseen):
 try: from pyshacl import validate
 except ImportError: pytest.skip('pySHACL not installed in isolated ZIP stage')
 for g in (fin,unseen):
  conforms,_,_=validate(g,shacl_graph=load(REVIEW),advanced=True,allow_warnings=True)
  assert conforms
