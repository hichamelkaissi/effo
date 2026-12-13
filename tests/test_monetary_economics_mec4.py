"""MEC4: bounded RDFS and graph competency checks; economic causation is not asserted."""
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[1]
E=Namespace('https://w3id.org/effo/')
X=Namespace('urn:effo:mec4:finance:')
U=Namespace('urn:effo:mec4:unseen:')
IRI=URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/monetary-transmission-assessments')
ONT='ontology/domains/monetary-economics/monetary-transmission-assessments.ttl'
REV='constraints/domains/monetary-economics/monetary-transmission-review.ttl'
FIN='tests/fixtures/domains/monetary-economics/mec4_transmission.ttl'
UN='tests/fixtures/domains/monetary-economics/mec4_unseen.ttl'
REG='docs/specifications/domains/monetary-economics-mec4-competencies.json'
PROPS={'transmissionOperation': 'CentralBankOperationAssessmentSpecification', 'transmissionMechanism': 'MacroMonetaryTransmissionSpecification', 'transmissionRateAccount': 'InformationContent', 'transmissionExpectation': 'EconomicExpectationRecord', 'transmissionCreditAccount': 'InformationContent', 'transmissionBehaviourAccount': 'InformationContent', 'transmissionOutcomeAccount': 'InformationContent', 'transmissionPolicyDecision': 'DecisionSituation', 'transmissionComparisonAccount': 'InformationContent', 'transmissionContext': 'Context', 'transmissionHorizon': 'TemporalContext', 'transmissionSource': 'SourceVersion', 'transmissionModel': 'ModelSpecification', 'transmissionProposition': 'Proposition', 'transmissionEvidenceAssessment': 'EvidenceAssessment'}
QUERY='PREFIX e: <https://w3id.org/effo/>\nSELECT DISTINCT ?case ?mechanism ?expectation ?source WHERE {\n VALUES (?case ?context ?source) {\n  (<urn:effo:mec4:finance:uk_case> <urn:effo:mec4:finance:uk_2026> <urn:effo:mec4:finance:boe_2024>)\n }\n ?case a e:MonetaryTransmissionAssessmentSpecification ;\n   e:transmissionOperation ?operation ; e:transmissionMechanism ?mechanism ;\n   e:transmissionRateAccount ?rate ; e:transmissionExpectation ?expectation ;\n   e:transmissionCreditAccount ?credit ; e:transmissionBehaviourAccount ?behaviour ;\n   e:transmissionOutcomeAccount ?outcome ; e:transmissionPolicyDecision ?decision ;\n   e:transmissionComparisonAccount ?comparison ; e:transmissionContext ?context ;\n   e:transmissionHorizon ?horizon ; e:transmissionSource ?source ;\n   e:transmissionModel ?model ; e:transmissionProposition ?claim ;\n   e:transmissionEvidenceAssessment ?evidence .\n ?operation a e:CentralBankOperationAssessmentSpecification ;\n   e:centralOperationContext ?context ; e:centralOperationPolicyDecision ?decision .\n ?decision a e:DecisionSituation ; e:decisionScope ?context .\n ?model a e:MacroeconomicModelCase ; e:mmTransmission ?mechanism .\n ?rate a e:TermStructureSpecification ; e:termStructureContext ?context ; e:termStructureModel ?model .\n ?credit a e:InformationContent .\n ?behaviour a e:InformationContent .\n ?outcome a e:InformationContent .\n ?comparison a e:InformationContent .\n ?horizon a e:TemporalContext .\n ?claim a e:Proposition .\n ?evidence a e:EvidenceAssessment .\n ?expectation a e:EconomicExpectationRecord ; e:expectationContext ?context ;\n   e:expectationSource ?source .\n}'
def read(p): return Graph().parse(ROOT/p, format='turtle')
@pytest.fixture(scope='module')
def schema(): return read(ONT)
@pytest.fixture(scope='module')
def financial(): return read(FIN)
@pytest.fixture(scope='module')
def unseen(): return read(UN)
def rdfs_closure(schema,data):
 g=schema+data
 for _ in range(12):
  before=len(g)
  for p,_,c in list(g.triples((None,RDFS.domain,None))):
   for s in list(g.subjects(p,None)): g.add((s,RDF.type,c))
  for p,_,c in list(g.triples((None,RDFS.range,None))):
   for o in list(g.objects(None,p)):
    if isinstance(o,URIRef): g.add((o,RDF.type,c))
  for c,_,parent in list(g.triples((None,RDFS.subClassOf,None))):
   for s in list(g.subjects(RDF.type,c)): g.add((s,RDF.type,parent))
  if len(g)==before:break
 return g

def result(g):return {tuple(row) for row in g.query(QUERY)}
def test_mec4_identity(schema):
 assert set(schema.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert (IRI,OWL.versionIRI,URIRef(str(IRI)+'/0.1.0-alpha.1')) in schema
 assert set(schema.objects(IRI,OWL.imports))=={
 URIRef('https://w3id.org/effo/ontology/domains/monetary-economics/central-bank-operations'),
 URIRef('https://w3id.org/effo/ontology/domains/macroeconomic-models'),
 URIRef('https://w3id.org/effo/ontology/domains/fixed-income-credit/interest-rate-term-structures')}
def test_mec4_vocabulary(schema):
 assert set(schema.subjects(RDF.type,OWL.Class))=={E.MonetaryTransmissionAssessmentSpecification}
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[p] for p in PROPS}
 assert not list(schema.subjects(RDF.type,OWL.DatatypeProperty))
 assert (E.MonetaryTransmissionAssessmentSpecification,RDFS.subClassOf,E.InformationContent) in schema
@pytest.mark.parametrize('p,rng',sorted(PROPS.items()))
def test_mec4_property_contract(schema,p,rng):
 assert (E[p],RDFS.domain,E.MonetaryTransmissionAssessmentSpecification) in schema
 assert (E[p],RDFS.range,E[rng]) in schema
 assert list(schema.objects(E[p],RDFS.comment))
 assert list(schema.objects(E[p],RDFS.label))
def test_mec4_open_world(schema):
 forbidden={OWL.equivalentClass,OWL.disjointWith,OWL.propertyChainAxiom,OWL.cardinality,
  OWL.minCardinality,OWL.maxCardinality,OWL.someValuesFrom,OWL.allValuesFrom,OWL.oneOf}
 assert not any(p in forbidden for _,p,_ in schema)
 assert not list(schema.subjects(RDF.type,OWL.Restriction))
 assert not list(schema.subjects(RDF.type,OWL.FunctionalProperty))
def test_mec4_no_kg(schema):
 assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))
 assert all(not str(s).startswith('urn:effo:') for s in schema.subjects())
def test_mec4_rdfs_inference(schema):
 g=Graph();g.add((URIRef('urn:example:assessment'),E.transmissionExpectation,URIRef('urn:example:expectation')))
 closure=rdfs_closure(schema,g)
 assert (URIRef('urn:example:assessment'),RDF.type,E.MonetaryTransmissionAssessmentSpecification) in closure
 assert (URIRef('urn:example:expectation'),RDF.type,E.EconomicExpectationRecord) in closure
 assert (URIRef('urn:example:assessment'),RDF.type,E.InformationContent) in closure
def test_mec4_complete_cross_domain_join(financial):
 assert result(financial)=={(X.uk_case,X.interest_channel,X.household_expectation,X.boe_2024)}
MUTATION_PROPERTIES=['transmissionOperation','transmissionMechanism','transmissionRateAccount',
 'transmissionExpectation','transmissionCreditAccount','transmissionBehaviourAccount',
 'transmissionOutcomeAccount','transmissionPolicyDecision','transmissionComparisonAccount',
 'transmissionContext','transmissionHorizon','transmissionSource','transmissionModel',
 'transmissionProposition','transmissionEvidenceAssessment']
@pytest.mark.parametrize('prop',MUTATION_PROPERTIES)
def test_mec4_drop_critical_link(financial,prop):
 g=financial+Graph()
 for o in list(g.objects(X.uk_case,E[prop])):g.remove((X.uk_case,E[prop],o))
 assert not result(g)
@pytest.mark.parametrize('prop',MUTATION_PROPERTIES)
def test_mec4_redirect_critical_link(financial,prop):
 g=financial+Graph()
 values=list(g.objects(X.uk_case,E[prop]))
 for o in values:g.remove((X.uk_case,E[prop],o))
 g.add((X.uk_case,E[prop],URIRef('urn:effo:mec4:finance:unrelated_'+prop)))
 assert not result(g)
def test_mec4_wrong_typed_rate_context(financial):
 g=financial+Graph()
 g.set((X.yield_curve,E.termStructureContext,X.us_2026))
 assert not result(g)
def test_mec4_wrong_typed_rate_model(financial):
 g=financial+Graph()
 g.set((X.yield_curve,E.termStructureModel,X.us_model))
 assert not result(g)
def test_mec4_wrong_expectation_context(financial):
 g=financial+Graph();g.set((X.household_expectation,E.expectationContext,X.us_2026))
 assert not result(g)
def test_mec4_wrong_model_mechanism(financial):
 g=financial+Graph();g.remove((X.nk_model,E.mmTransmission,X.interest_channel))
 assert not result(g)
def test_mec4_source_mismatch(financial):
 g=financial+Graph();g.set((X.household_expectation,E.expectationSource,X.fed_source))
 assert not result(g)
def test_mec4_us_separated(financial):
 assert (X.us_case,E.transmissionContext,X.us_2026) in financial
 assert X.us_case not in {r[0] for r in result(financial)}
def test_mec4_competing_propositions(financial):
 assert set(financial.objects(X.uk_case,E.transmissionProposition))=={
  X.lower_spending_claim,X.limited_pass_through_claim}
def test_mec4_no_false_event_or_truth(schema,financial):
 g=rdfs_closure(schema,financial)
 for cls in (E.PaymentActivity,E.Occurrence,E.LegalRule,E.EconomicTransaction,E.RealisedOutcomeRecord):
  assert (X.uk_case,RDF.type,cls) not in g
 assert (X.price_level_scenario,RDF.type,E.RealisedOutcomeRecord) not in g
 # Absence under bounded RDFS is not an OWL non-entailment proof.
def test_mec4_unseen_reuse(schema,unseen):
 g=rdfs_closure(schema,unseen)
 assert (U.allocation_transmission,RDF.type,E.InformationContent) in g
 assert set(unseen.objects(U.allocation_transmission,E.transmissionProposition))=={
  U.coordination_benefit,U.displacement_risk}
 assert not list(g.triples((U.allocation_transmission,RDF.type,E.EconomicActivity)))
def test_mec4_shacl_review():
 s=read(REV);shapes=set(s.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==4
 assert all((x,SH.severity,SH.Warning) in s for x in shapes)
 assert not list(s.triples((None,SH.minCount,None)))
 assert not list(s.triples((None,SH.closed,None)))
def test_mec4_registry():
 data=json.loads((ROOT/REG).read_text())
 assert data['phase']=='MEC4'
 assert data['classes_added']==1 and data['object_properties_added']==15
 assert len(data['competency_questions'])>=12
 assert len({q['id'] for q in data['competency_questions']})==len(data['competency_questions'])
 for q in data['competency_questions']:
  assert q['test'] in globals() and q['sources']
  assert set(q['sources'])<=set(data['sources'])
def test_mec4_full_import_planner_if_available():
 try:from scripts.inspect_ontology_modules import inventory,plan
 except ImportError:pytest.skip('Full repository import planner not staged')
 closure=plan(inventory(ROOT),[str(IRI)])
 assert closure[-1]['iri']==str(IRI)
 for phase in ('monetary-arrangements','monetary-creation-accounts','central-bank-operations'):
  assert any(x['iri'].endswith('/'+phase) for x in closure)
def test_mec4_pyshacl_if_available(financial,unseen):
 try:from pyshacl import validate
 except ImportError:pytest.skip('pySHACL not installed locally')
 shapes=read(REV)
 for data in (financial,unseen):
  conforms,report,_=validate(data,shacl_graph=shapes,advanced=True,allow_warnings=True)
  assert conforms
 minimal=Graph();minimal.add((U.partial,RDF.type,E.MonetaryTransmissionAssessmentSpecification))
 conforms,report,_=validate(minimal,shacl_graph=shapes,advanced=True,allow_warnings=True)
 assert conforms and len(list(report.subjects(RDF.type,SH.ValidationResult)))>=4
