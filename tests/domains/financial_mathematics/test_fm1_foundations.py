"""FM1 foundation competency and epistemic-guardrail tests."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
FILE=ROOT/'ontology/domains/financial-mathematics/financial-mathematics-foundations.ttl'
SHAPES=ROOT/'constraints/domains/financial-mathematics/fm1-foundations.shacl.ttl'
REGISTER=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
E=Namespace('https://w3id.org/effo/')
IRI=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-foundations')

@pytest.fixture(scope='module')
def g(): return Graph().parse(FILE,format='turtle')

@pytest.fixture(scope='module')
def reg(): return json.loads(REGISTER.read_text())

def test_ontology_identity_and_minimal_import(g):
 assert set(g.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert set(g.objects(IRI,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/core/decisions'), URIRef('https://w3id.org/effo/ontology/epistemic-evaluation')}
 assert (IRI,OWL.versionIRI,migrated_version(ROOT, str(IRI)+'/0.1.0-alpha.1')) in g

def test_registry_matches_declarations_exactly(g,reg):
 cs={str(x).split('/')[-1] for x in g.subjects(RDF.type,OWL.Class)}
 ps={str(x).split('/')[-1] for x in g.subjects(RDF.type,OWL.ObjectProperty)}
 assert cs==set(reg['phase_history']['FM1']['new_classes']) and len(cs)==13
 assert ps==set(reg['phase_history']['FM1']['new_object_properties']) and len(ps)==47
 assert reg['phase_history']['FM1']['new_classes']==reg['phase_history']['FM1']['new_classes']
 assert reg['phase_history']['FM1']['new_object_properties']==reg['phase_history']['FM1']['new_object_properties']
 assert not list(g.subjects(RDF.type,OWL.DatatypeProperty))

def test_terms_have_nonempty_labels_comments_and_types(g):
 for kind in [OWL.Class,OWL.ObjectProperty]:
  for term in g.subjects(RDF.type,kind):
   assert (term,RDFS.label,None) in g and (term,RDFS.comment,None) in g
   if kind==OWL.ObjectProperty:
    assert (term,RDFS.domain,None) in g and (term,RDFS.range,None) in g
   else: assert (term,RDFS.subClassOf,None) in g

def test_no_global_overreach_axioms(g):
 for predicate in [OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,OWL.hasKey,OWL.propertyChainAxiom,OWL.disjointWith,OWL.someValuesFrom,OWL.allValuesFrom,OWL.onProperty]:
  assert not list(g.triples((None,predicate,None)))
 for typ in [OWL.NamedIndividual,OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty]:
  assert not list(g.subjects(RDF.type,typ))

def test_known_structural_inferences(g):
 assert (E.FinancialMathematicalValidationAssessment,RDFS.subClassOf,E.EvidenceAssessment) in g
 assert (E.FinancialMathematicalResultAccount,RDFS.subClassOf,E.InformationContent) in g
 assert (E.financialMathematicalResultAccountProposition,RDFS.range,E.Proposition) in g
 assert (E.financialMathematicalModelAccountAssumption,RDFS.range,E.FinancialModelAssumptionAccount) in g

def test_synthetic_unseen_mechanism_is_representable(g):
 x=Namespace('https://example.org/fm1/unseen/')
 data=Graph()
 data.add((x.novel,e_type:=RDF.type,E.FinancialMathematicalModelAccount))
 data.add((x.novel,E.financialMathematicalModelAccountStructure,x.unfamiliar_structure))
 data.add((x.novel,E.financialMathematicalModelAccountAssumption,x.assumption))
 data.add((x.alternative,RDF.type,E.FinancialMathematicalModelAccount))
 data.add((x.review,RDF.type,E.FinancialMathematicalGeneralisationAssessment))
 data.add((x.review,E.financialMathematicalGeneralisationAssessmentSource,x.novel))
 data.add((x.review,E.financialMathematicalGeneralisationAssessmentTarget,x.alternative))
 data.add((x.review,E.financialMathematicalGeneralisationAssessmentCondition,x.conditional_bridge))
 assert set(data.objects(x.review,E.financialMathematicalGeneralisationAssessmentTarget))=={x.alternative}
 # No property axiom converts a proposed bridge into world-level equivalence.
 assert (x.novel,OWL.sameAs,x.alternative) not in data
 assert (x.novel,OWL.sameAs,x.alternative) not in g

def test_no_predictions_upgraded_to_events_or_prices(g):
 x=Namespace('https://example.org/fm1/forecast/')
 data=Graph()
 data.add((x.output,RDF.type,E.FinancialMathematicalResultAccount))
 data.add((x.output,E.financialMathematicalResultAccountProposition,x.price_hypothesis))
 data.add((x.output,E.financialMathematicalResultAccountApplication,x.application))
 assert (x.output,RDF.type,E.FinancialLossEvent) not in data
 assert (x.output,RDF.type,E.PaymentActivity) not in data
 assert (x.output,RDF.type,E.ValuationRecord) not in data

def test_optional_competing_assumptions_and_nonderivative_models(g):
 x=Namespace('https://example.org/fm1/interest/')
 data=Graph()
 data.add((x.rate_model,RDF.type,E.FinancialMathematicalModelAccount))
 data.add((x.rate_model,E.financialMathematicalModelAccountAssumption,x.assumption_a))
 data.add((x.rate_model,E.financialMathematicalModelAccountAssumption,x.assumption_b))
 data.add((x.rate_model,E.financialMathematicalModelAccountQuantity,x.quantity))
 assert len(list(data.objects(x.rate_model,E.financialMathematicalModelAccountAssumption)))==2
 assert (x.rate_model,RDF.type,E.DerivativeInstrument) not in data

def test_regulatory_assessment_is_not_compliance(g):
 x=Namespace('https://example.org/fm1/governance/')
 data=Graph()
 data.add((x.review,RDF.type,E.FinancialMathematicalRegulatoryAssessment))
 data.add((x.review,E.financialMathematicalRegulatoryAssessmentProposition,x.possible_obligation))
 assert (x.possible_obligation,RDF.type,E.Occurrence) not in data
 assert (x.review,OWL.sameAs,x.possible_obligation) not in data

def test_advisory_shacl_valid_turtle_with_warning_severity():
 sh=Graph().parse(SHAPES,format='turtle')
 SH=Namespace('http://www.w3.org/ns/shacl#')
 shapes=list(sh.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==3
 for s in shapes:
  assert (s,SH.severity,SH.Warning) in sh
  for p in sh.objects(s,SH.property): assert (p,SH.severity,SH.Warning) in sh

def test_philosophical_openness_and_method_neutrality(g):
 # No globally mandated risk-neutral measure, no stochastic representation, or process type.
 restricted={OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.minCardinality,OWL.maxCardinality,OWL.cardinality}
 assert all(p not in restricted for _,p,_ in g)
 assert not list(g.triples((None,OWL.propertyChainAxiom,None)))

def test_registry_has_no_upload_instructions():
 assert not (ROOT/'docs/domains/financial-mathematics/FM1.md').exists()
 assert set(REGISTER.parent.glob('*.txt'))==set()
