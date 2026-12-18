"""Financial Mathematics FM2 competency tests and structural regression checks."""
import json
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph,Namespace,URIRef
from rdflib.namespace import RDF,RDFS,OWL
ROOT=Path(__file__).resolve().parents[3]
DIR=ROOT/'ontology/domains/financial-mathematics'
FM1=DIR/'financial-mathematics-foundations.ttl'
FM2=DIR/'financial-mathematics-interest-cash-flows.ttl'
SHAPES=ROOT/'constraints/domains/financial-mathematics/fm2-interest-cash-flows.shacl.ttl'
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-interest-cash-flows')
@pytest.fixture(scope='module')
def g(): return Graph().parse(FM2,format='turtle')
@pytest.fixture(scope='module')
def g1(): return Graph().parse(FM1,format='turtle')
@pytest.fixture(scope='module')
def reg(): return json.loads(REG.read_text())
def test_ontology_metadata_import(g):
 assert set(g.subjects(RDF.type,OWL.Ontology))=={I}
 assert set(g.objects(I,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-foundations')}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in g

def test_local_signature_and_registry(g,g1,reg):
 cs={str(x).removeprefix(str(E)) for x in g.subjects(RDF.type,OWL.Class)}
 ps={str(x).removeprefix(str(E)) for x in g.subjects(RDF.type,OWL.ObjectProperty)}
 assert len(cs)==15 and len(ps)==57
 assert cs==set(reg['phase_history']['FM2']['new_classes'])
 assert ps==set(reg['phase_history']['FM2']['new_object_properties'])
 assert cs.isdisjoint(set(reg['phase_history']['FM1']['new_classes']))
 assert ps.isdisjoint(set(reg['phase_history']['FM1']['new_object_properties']))
 assert set(reg['phase_history']['FM2']['new_classes'])==cs
 assert set(reg['phase_history']['FM2']['new_object_properties'])==ps
 assert set(g.subjects(RDF.type,OWL.DatatypeProperty))==set()

def test_all_terms_annotated_and_typed(g):
 for kind in (OWL.Class,OWL.ObjectProperty):
  for term in g.subjects(RDF.type,kind):
   assert (term,RDFS.comment,None) in g and (term,RDFS.label,None) in g
   if kind==OWL.Class: assert (term,RDFS.subClassOf,None) in g
   else: assert (term,RDFS.domain,None) in g and (term,RDFS.range,None) in g

def test_no_unsafe_global_axioms(g):
 for pred in (OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,OWL.propertyChainAxiom,OWL.hasKey,OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.inverseOf,OWL.disjointWith):
  assert not list(g.triples((None,pred,None))),str(pred)
 for kind in (OWL.NamedIndividual,OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty):
  assert not list(g.subjects(RDF.type,kind))

def test_ranges_are_known_and_no_punning(g,g1):
 c=set(g.subjects(RDF.type,OWL.Class))|set(g1.subjects(RDF.type,OWL.Class))
 p=set(g.subjects(RDF.type,OWL.ObjectProperty))|set(g1.subjects(RDF.type,OWL.ObjectProperty))
 assert c.isdisjoint(p)
 for term in g.subjects(RDF.type,OWL.ObjectProperty):
  for target in list(g.objects(term,RDFS.domain))+list(g.objects(term,RDFS.range)):
   assert target in c or str(target).startswith(str(E)) and target not in p

def test_time_value_semantic_contracts(g):
 assert (E.FinancialAccrualConventionAccount,RDFS.subClassOf,E.FinancialTimeValueConvention) in g
 assert (E.FinancialDiscountConventionAccount,RDFS.subClassOf,E.FinancialTimeValueConvention) in g
 assert (E.FinancialPresentValueAssessment,RDFS.subClassOf,E.FinancialMathematicalResultAccount) in g
 assert (E.FinancialTimeValueSensitivityAssessment,RDFS.subClassOf,E.EvidenceAssessment) in g
 assert (E.financialTimeValueTransformationAccountConvention,RDFS.range,E.FinancialTimeValueConvention) in g

def test_unfamiliar_negative_rate_and_nonlinear_mapping(g):
 x=Namespace('https://example.org/fm2/nonstandard/')
 data=Graph()
 data.add((x.negative_accumulation,RDF.type,E.FinancialAccrualConventionAccount))
 data.add((x.negative_accumulation,E.financialAccrualConventionAccountBasis,x.nonlinear_piecewise_rule))
 data.add((x.case,RDF.type,E.FinancialTimeValueTransformationAccount))
 data.add((x.case,E.financialTimeValueTransformationAccountConvention,x.negative_accumulation))
 data.add((x.case,E.financialTimeValueTransformationAccountAssumption,x.local_conditions))
 assert set(data.objects(x.case,E.financialTimeValueTransformationAccountConvention))=={x.negative_accumulation}
 assert not list(g.triples((E.FinancialAccrualConventionAccount,OWL.equivalentClass,None)))

def test_irregular_contingent_multiflow_schedule(g):
 x=Namespace('https://example.org/fm2/flows/')
 data=Graph()
 for node in (x.early,x.late,x.contingent):
  data.add((x.schedule,E.financialCashFlowScheduleAccountComponent,node))
 data.add((x.contingent,E.financialCashFlowComponentAccountCondition,x.unknown_trigger))
 assert len(list(data.objects(x.schedule,E.financialCashFlowScheduleAccountComponent)))==3
 assert (x.unknown_trigger,RDF.type,E.Occurrence) not in data
 assert (x.contingent,RDF.type,E.PaymentActivity) not in data

def test_multiple_yield_solutions_or_no_solution_possible(g):
 x=Namespace('https://example.org/fm2/yield/')
 data=Graph()
 data.add((x.analysis,RDF.type,E.FinancialYieldSolutionAssessment))
 data.add((x.analysis,E.financialYieldSolutionAssessmentRepresentation,x.possible_solution_set))
 data.add((x.analysis,E.financialYieldSolutionAssessmentAssumption,x.sign_changes))
 assert (x.analysis,E.financialYieldSolutionAssessmentRepresentation,x.possible_solution_set) in data
 assert not list(g.triples((E.financialYieldSolutionAssessmentRepresentation,RDF.type,OWL.FunctionalProperty)))

def test_no_market_price_or_payment_from_discount(g):
 x=Namespace('https://example.org/fm2/pv/')
 data=Graph()
 data.add((x.projected,RDF.type,E.FinancialPresentValueAssessment))
 data.add((x.projected,E.financialPresentValueAssessmentQuantity,x.estimated_quantity))
 data.add((x.projected,E.financialPresentValueAssessmentTransformation,x.hypothetical_application))
 assert (x.projected,RDF.type,E.ValuationRecord) not in data
 assert (x.projected,RDF.type,E.PaymentActivity) not in data
 assert (x.estimated_quantity,RDF.type,E.MonetaryValueRecord) not in data

def test_reference_rate_is_not_regulatory_authorisation(g):
 x=Namespace('https://example.org/fm2/benchmark/')
 data=Graph()
 data.add((x.benchmark,RDF.type,E.FinancialReferenceRateAccount))
 data.add((x.benchmark,E.financialReferenceRateAccountSource,x.method_version))
 data.add((x.benchmark,E.financialReferenceRateAccountContext,x.jurisdiction_time))
 assert (x.benchmark,RDF.type,E.FinancialInstrument) not in data
 assert (x.benchmark,RDF.type,E.RegulatoryAuthority) not in data

def test_competing_and_unknown_discounting_bases(g):
 x=Namespace('https://example.org/fm2/competing/')
 data=Graph()
 for n in [x.scheme_a,x.scheme_b,x.unseen_scheme]:
  data.add((x.exercise,E.financialTimeValueTransformationAccountConvention,n))
 assert len(list(data.objects(x.exercise,E.financialTimeValueTransformationAccountConvention)))==3
 assert not list(g.triples((E.financialTimeValueTransformationAccountConvention,RDF.type,OWL.FunctionalProperty)))

def test_shacl_warning_only_and_valid(g):
 from rdflib.namespace import SH
 s=Graph().parse(SHAPES,format='turtle')
 assert len(set(s.subjects(RDF.type,SH.NodeShape)))==3
 for shape in s.subjects(RDF.type,SH.NodeShape):
  assert (shape,SH.severity,SH.Warning) in s
  for p in s.objects(shape,SH.property): assert (p,SH.severity,SH.Warning) in s

def test_no_prose_inside_upload_technical_tree():
 folder=ROOT/'docs/domains/financial-mathematics'
 assert not list(folder.glob('*.md')) and not list(folder.glob('*.txt'))
