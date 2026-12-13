"""MEC5 regression: policy frameworks, context-aware joins and epistemic boundaries."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
X=Namespace('urn:effo:mec5:finance:')
U=Namespace('urn:effo:mec5:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-policy-frameworks')
ONT='ontology/domains/monetary-economics/monetary-policy-frameworks.ttl'
REV='constraints/domains/monetary-economics/monetary-policy-framework-review.ttl'
FIN='tests/fixtures/domains/monetary-economics/mec5_policy_frameworks.ttl'
UN='tests/fixtures/domains/monetary-economics/mec5_unseen.ttl'
REG='docs/specifications/domains/monetary-economics-mec5-competencies.json'
PROPS={'policyFrameworkTransmission': 'MonetaryTransmissionAssessmentSpecification', 'policyFrameworkOperation': 'CentralBankOperationAssessmentSpecification', 'policyFrameworkMandate': 'InstitutionalRule', 'policyFrameworkDecision': 'DecisionSituation', 'policyFrameworkRuleAccount': 'InformationContent', 'policyFrameworkExpectation': 'EconomicExpectationRecord', 'policyFrameworkCredibilityAccount': 'InformationContent', 'policyFrameworkAlternative': 'DecisionAlternative', 'policyFrameworkEvaluation': 'InformationContent', 'policyFrameworkContext': 'Context', 'policyFrameworkSource': 'SourceVersion', 'policyFrameworkModel': 'ModelSpecification', 'policyFrameworkProposition': 'Proposition', 'policyFrameworkEvidenceAssessment': 'EvidenceAssessment'}
QUERY="""PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?case ?decision ?transmission ?source WHERE {
 VALUES (?case ?context ?source) { (<urn:effo:mec5:finance:boe_2026> <urn:effo:mec5:finance:uk_2026> <urn:effo:mec5:finance:boe_remit_2026>) }
 ?case a e:MonetaryPolicyFrameworkAssessmentSpecification ;
  e:policyFrameworkTransmission ?transmission ; e:policyFrameworkOperation ?operation ;
  e:policyFrameworkMandate ?mandate ; e:policyFrameworkDecision ?decision ;
  e:policyFrameworkRuleAccount ?rule ; e:policyFrameworkExpectation ?expectation ;
  e:policyFrameworkCredibilityAccount ?credibility ; e:policyFrameworkAlternative ?alternative ;
  e:policyFrameworkEvaluation ?evaluation ; e:policyFrameworkContext ?context ;
  e:policyFrameworkSource ?source ; e:policyFrameworkModel ?model ;
  e:policyFrameworkProposition ?claim ; e:policyFrameworkEvidenceAssessment ?evidence .
 ?transmission a e:MonetaryTransmissionAssessmentSpecification ;
   e:transmissionOperation ?operation ; e:transmissionContext ?context ; e:transmissionModel ?model .
 ?operation a e:CentralBankOperationAssessmentSpecification ; e:centralOperationContext ?context ; e:centralOperationPolicyDecision ?decision .
 ?decision a e:DecisionSituation ; e:decisionScope ?context ; e:feasibleAlternative ?alternative .
 ?mandate a e:InstitutionalRule . ?rule a e:InformationContent .
 ?credibility a e:InformationContent . ?alternative a e:DecisionAlternative .
 ?evaluation a e:InformationContent . ?model a e:ModelSpecification .
 ?expectation a e:EconomicExpectationRecord ; e:expectationContext ?context ; e:expectationSource ?source .
 ?claim a e:Proposition . ?evidence a e:EvidenceAssessment .
}"""
def read(path):return Graph().parse(ROOT/path,format='turtle')
@pytest.fixture(scope='module')
def schema():return read(ONT)
@pytest.fixture(scope='module')
def financial():return read(FIN)
@pytest.fixture(scope='module')
def unseen():return read(UN)
def result(g):return {tuple(row) for row in g.query(QUERY)}
def bounded_rdfs(schema,data):
 g=schema+data
 for _ in range(12):
  n=len(g)
  for p,_,c in list(g.triples((None,RDFS.domain,None))):
   for s in list(g.subjects(p,None)):g.add((s,RDF.type,c))
  for p,_,c in list(g.triples((None,RDFS.range,None))):
   for o in list(g.objects(None,p)):
    if isinstance(o,URIRef):g.add((o,RDF.type,c))
  for c,_,parent in list(g.triples((None,RDFS.subClassOf,None))):
   for s in list(g.subjects(RDF.type,c)):g.add((s,RDF.type,parent))
  if n==len(g):break
 return g

def test_mec5_identity(schema):
 assert set(schema.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema
 assert set(schema.objects(IRI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-transmission-assessments')}
def test_mec5_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E.MonetaryPolicyFrameworkAssessmentSpecification}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
 assert (E.MonetaryPolicyFrameworkAssessmentSpecification,RDFS.subClassOf,E.InformationContent) in schema
@pytest.mark.parametrize('p,rng',sorted(PROPS.items()))
def test_mec5_property_contract(schema,p,rng):
 assert (E[p],RDFS.domain,E.MonetaryPolicyFrameworkAssessmentSpecification) in schema
 assert (E[p],RDFS.range,E[rng]) in schema
 assert list(schema.objects(E[p],RDFS.label))
 assert list(schema.objects(E[p],RDFS.comment))
def test_mec5_avoids_universal_axioms(schema):
 forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.someValuesFrom,OWL.allValuesFrom,OWL.oneOf}
 assert not any(p in forbidden for _,p,_ in schema)
 assert not list(schema.subjects(RDF.type,OWL.FunctionalProperty))
 assert not list(schema.subjects(RDF.type,OWL.Restriction))
def test_mec5_no_canonical_kg(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert not any(str(s).startswith('urn:effo:') for s in schema.subjects())
def test_mec5_rdfs_domain_range(schema):
 g=Graph();g.add((URIRef('urn:test:framework'),E.policyFrameworkExpectation,URIRef('urn:test:expectation')))
 closure=bounded_rdfs(schema,g)
 assert (URIRef('urn:test:framework'),RDF.type,E.MonetaryPolicyFrameworkAssessmentSpecification) in closure
 assert (URIRef('urn:test:framework'),RDF.type,E.InformationContent) in closure
 assert (URIRef('urn:test:expectation'),RDF.type,E.EconomicExpectationRecord) in closure
def test_mec5_full_contextual_join(financial):
 assert result(financial)=={(X.boe_2026,X.uk_decision,X.uk_transmission,X.boe_remit_2026)}
@pytest.mark.parametrize('prop',sorted(PROPS))
def test_mec5_missing_link_rejected(financial,prop):
 g=financial+Graph()
 for o in list(g.objects(X.boe_2026,E[prop])):g.remove((X.boe_2026,E[prop],o))
 assert not result(g)
@pytest.mark.parametrize('prop',sorted(PROPS))
def test_mec5_redirect_link_rejected(financial,prop):
 g=financial+Graph()
 for o in list(g.objects(X.boe_2026,E[prop])):g.remove((X.boe_2026,E[prop],o))
 g.add((X.boe_2026,E[prop],URIRef('urn:effo:mec5:finance:orphan_'+prop)))
 assert not result(g)
def test_mec5_wrong_decision_context(financial):
 g=financial+Graph();g.set((X.uk_decision,E.decisionScope,X.us_2026))
 assert not result(g)
def test_mec5_wrong_transmission_model(financial):
 g=financial+Graph();g.set((X.uk_transmission,E.transmissionModel,X.other_model))
 assert not result(g)
def test_mec5_wrong_transmission_context(financial):
 g=financial+Graph();g.set((X.uk_transmission,E.transmissionContext,X.us_2026))
 assert not result(g)
def test_mec5_wrong_operation_context(financial):
 g=financial+Graph();g.set((X.uk_operation,E.centralOperationContext,X.us_2026))
 assert not result(g)
def test_mec5_wrong_expected_source(financial):
 g=financial+Graph();g.set((X.uk_expectation,E.expectationSource,X.fed_2026_source))
 assert not result(g)
def test_mec5_cross_jurisdiction_not_equated(financial):
 assert (X.fed_2026,E.policyFrameworkContext,X.us_2026) in financial
 assert (X.fed_2026,E.policyFrameworkSource,X.fed_2026_source) in financial
 assert (X.boe_2026,OWL.sameAs,X.fed_2026) not in financial
 assert result(financial)=={(X.boe_2026,X.uk_decision,X.uk_transmission,X.boe_remit_2026)}
def test_mec5_claims_compete_without_truth(financial,schema):
 assert set(financial.objects(X.boe_2026,E.policyFrameworkProposition))=={X.stabilisation_claim,X.tradeoff_claim}
 closure=bounded_rdfs(schema,financial)
 for c in (X.stabilisation_claim,X.tradeoff_claim):
  assert (c,RDF.type,E.Proposition) in closure
  assert (c,RDF.type,E.RealisedOutcomeRecord) not in closure
def test_mec5_expectation_not_outcome(financial,schema):
 closure=bounded_rdfs(schema,financial)
 assert (X.uk_expectation,RDF.type,E.EconomicExpectationRecord) in closure
 assert (X.uk_expectation,RDF.type,E.RealisedOutcomeRecord) not in closure
 assert (X.uk_policy_rule,RDF.type,E.EconomicActivity) not in closure
def test_mec5_mandate_not_automatically_lawful(financial,schema):
 closure=bounded_rdfs(schema,financial)
 assert (X.uk_mandate,RDF.type,E.InstitutionalRule) in closure
 assert (X.uk_mandate,RDF.type,E.LegalApplicabilityRecord) not in closure
def test_mec5_unseen_domain_reuse(unseen,schema):
 closure=bounded_rdfs(schema,unseen)
 assert (U.energy_council,RDF.type,E.InformationContent) in closure
 assert (U.energy_protocol,RDF.type,E.InstitutionalRule) in closure
 assert set(unseen.objects(U.energy_council,E.policyFrameworkProposition))=={U.storage_benefit,U.fairness_cost}
 assert (U.energy_council,RDF.type,E.EconomicActivity) not in closure
def test_mec5_shapes_warning_only():
 g=read(REV);shapes=list(g.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==4
 assert all((s,SH.severity,SH.Warning) in g for s in shapes)
 for p in (SH.minCount,SH.maxCount,SH.closed):assert not list(g.triples((None,p,None)))
def test_mec5_source_traceability():
 r=json.loads((ROOT/REG).read_text())
 assert r['phase']=='MEC5' and len(r['competency_questions'])>=20
 assert len({q['id'] for q in r['competency_questions']})==len(r['competency_questions'])
 assert all(q['test'] in globals() and q['sources'] and set(q['sources'])<=set(r['sources']) for q in r['competency_questions'])
 assert all(s['location'] and s['supports'] for s in r['sources'].values())
def test_mec5_full_import_planner_if_available():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full-repository import planner unavailable locally')
 closure=plan(inventory(ROOT),[str(IRI)])
 assert closure[-1]['iri']==str(IRI)
def test_mec5_pyshacl_if_available(financial,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL not installed locally')
 for d in (financial,unseen):
  conforms,_,_=validate(d,shacl_graph=read(REV),advanced=True,allow_warnings=True)
  assert conforms
