"""FM4 scoped stochastic-calculus competency tests, not proof of mathematical theorems."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph,Namespace,URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[3]
DIR=ROOT/'ontology/domains/financial-mathematics'
STEMS={'FM1':'foundations','FM2':'interest-cash-flows','FM3':'probability-processes-information','FM4':'stochastic-calculus-dynamics'}
PATHS={p:DIR/('financial-mathematics-'+s+'.ttl') for p,s in STEMS.items()}
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
SHAPES=ROOT/'constraints/domains/financial-mathematics/fm4-stochastic-calculus-dynamics.shacl.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-stochastic-calculus-dynamics')
@pytest.fixture(scope='module')
def graphs():return {n:Graph().parse(path,format='turtle') for n,path in PATHS.items()}
@pytest.fixture(scope='module')
def g(graphs):return graphs['FM4']
@pytest.fixture(scope='module')
def reg():return json.loads(REG.read_text())

def test_fm4_identity(g):
 assert set(g.subjects(RDF.type,OWL.Ontology))=={I}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in g
 assert set(g.objects(I,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-probability-processes-information')}

def test_all_four_vocabularies_match_cumulative_registry(graphs,reg):
 assert set(STEMS).issubset(reg['phase_history'])
 cs=set();ps=set()
 for phase,gg in graphs.items():
  classes={str(t).removeprefix(str(E)) for t in gg.subjects(RDF.type,OWL.Class)}
  props={str(t).removeprefix(str(E)) for t in gg.subjects(RDF.type,OWL.ObjectProperty)}
  assert classes==set(reg['phase_history'][phase]['new_classes'])
  assert props==set(reg['phase_history'][phase]['new_object_properties'])
  assert cs.isdisjoint(classes) and ps.isdisjoint(props)
  cs |= classes;ps |= props
 assert cs.issubset(reg['new_classes']) and ps.issubset(reg['new_object_properties'])
 assert len(cs)==64 and len(ps)==254

def test_local_vocabulary_and_annotations(g,graphs):
 cc={t for gg in graphs.values() for t in gg.subjects(RDF.type,OWL.Class)}
 pp={t for gg in graphs.values() for t in gg.subjects(RDF.type,OWL.ObjectProperty)}
 assert cc.isdisjoint(pp)
 for term in g.subjects(RDF.type,OWL.Class):
  assert (term,RDFS.subClassOf,None) in g
  assert (term,RDFS.comment,None) in g and (term,RDFS.label,None) in g
 for term in g.subjects(RDF.type,OWL.ObjectProperty):
  assert (term,RDFS.domain,None) in g and (term,RDFS.range,None) in g
  assert (term,RDFS.comment,None) in g and (term,RDFS.label,None) in g
  assert set(g.objects(term,RDFS.domain)).isdisjoint(pp)
  assert set(g.objects(term,RDFS.range)).isdisjoint(pp)
 assert not list(g.subjects(RDF.type,OWL.DatatypeProperty))

def test_no_unsupported_entailment_axioms(g):
 for pred in (OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,OWL.propertyChainAxiom,OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.inverseOf,OWL.hasKey,OWL.cardinality):
  assert not list(g.triples((None,pred,None))),str(pred)
 for cls in (OWL.NamedIndividual,OWL.FunctionalProperty,OWL.InverseFunctionalProperty):
  assert not list(g.subjects(RDF.type,cls))

def test_competing_integral_interpretations(g):
 x=Namespace('https://example.org/fm4/integrals/')
 data=Graph()
 for convention in (x.ito,x.stratonovich,x.pathwise_novel):data.add((x.integration,E.financialStochasticIntegralSpecificationConvention,convention))
 assert len(set(data.objects(x.integration,E.financialStochasticIntegralSpecificationConvention)))==3
 assert not list(g.triples((E.financialStochasticIntegralSpecificationConvention,RDF.type,OWL.FunctionalProperty)))
 assert (x.ito,OWL.sameAs,x.stratonovich) not in data

def test_equation_needs_no_brownian_driver(g):
 x=Namespace('https://example.org/fm4/irregular/')
 data=Graph(); data.add((x.dynamic,RDF.type,E.FinancialDynamicModelAccount))
 data.add((x.dynamic,E.financialDynamicModelAccountEquation,x.volterra_fractional_nonlocal))
 data.add((x.dynamic,E.financialDynamicModelAccountAssumption,x.regularity_question))
 assert (x.dynamic,E.financialDynamicModelAccountEquation,x.volterra_fractional_nonlocal) in data
 assert not list(data.triples((x.dynamic,E.financialDynamicModelAccountProcess,None)))
 assert not list(g.triples((E.FinancialDynamicModelAccount,OWL.someValuesFrom,None)))

def test_solution_concept_distinct_from_existence_and_uniqueness(g):
 x=Namespace('https://example.org/fm4/solutions/')
 data=Graph();data.add((x.candidate,RDF.type,E.FinancialDynamicSolutionAccount))
 data.add((x.candidate,E.financialDynamicSolutionAccountConcept,x.weak_distributional))
 data.add((x.candidate,E.financialDynamicSolutionAccountEquation,x.ambiguous_dynamics))
 assert (x.candidate,RDF.type,E.RealisedOutcomeRecord) not in data
 assert not list(g.triples((E.financialDynamicSolutionAccountConcept,OWL.hasValue,None)))

def test_jumps_do_not_force_poisson_or_markov(g):
 x=Namespace('https://example.org/fm4/jumps/')
 data=Graph();data.add((x.mechanism,RDF.type,E.FinancialJumpMechanismAccount))
 data.add((x.mechanism,E.financialJumpMechanismAccountDriver,x.self_exciting_non_stationary))
 assert (x.self_exciting_non_stationary,RDF.type,E.PoissonProcess) not in data
 assert (x.self_exciting_non_stationary,RDF.type,E.MarkovProcess) not in data

def test_transformation_is_not_unconditional_identity(g):
 x=Namespace('https://example.org/fm4/transforms/')
 data=Graph();data.add((x.transform,E.financialDynamicTransformationAccountTransformSource,x.model_a))
 data.add((x.transform,E.financialDynamicTransformationAccountTransformTarget,x.model_b))
 data.add((x.transform,E.financialDynamicTransformationAccountTransformAssumption,x.unverified_smoothness))
 assert (x.model_a,OWL.sameAs,x.model_b) not in data

def test_approximation_not_exact_or_observed(g):
 x=Namespace('https://example.org/fm4/approx/')
 data=Graph();data.add((x.approx,RDF.type,E.FinancialDynamicApproximationAccount))
 data.add((x.approx,E.financialDynamicApproximationAccountResult,x.discrete_approximate_path))
 assert (x.discrete_approximate_path,RDF.type,E.RealisedOutcomeRecord) not in data
 assert (x.approx,RDF.type,E.FinancialDynamicSolutionAccount) not in data

def test_convergence_requires_separate_evidence(g):
 x=Namespace('https://example.org/fm4/convergence/')
 data=Graph();data.add((x.check,RDF.type,E.FinancialDynamicConvergenceAssessment))
 data.add((x.check,E.financialDynamicConvergenceAssessmentChallenge,x.fails_rough_input_case))
 assert not list(data.triples((x.check,E.financialDynamicConvergenceAssessmentEvidence,None)))
 assert (x.check,E.financialDynamicConvergenceAssessmentChallenge,x.fails_rough_input_case) in data

def test_dynamic_mechanism_generalises_without_factual_conclusion(g):
 x=Namespace('https://example.org/fm4/new-paper/')
 data=Graph();data.add((x.bridge,RDF.type,E.FinancialDynamicGeneralisationAssessment))
 data.add((x.bridge,E.financialDynamicGeneralisationAssessmentSource,x.weather_model))
 data.add((x.bridge,E.financialDynamicGeneralisationAssessmentTarget,x.financial_model))
 data.add((x.bridge,E.financialDynamicGeneralisationAssessmentCondition,x.transfer_hypothesis))
 assert (x.bridge,E.financialDynamicGeneralisationAssessmentTarget,x.financial_model) in data
 assert (x.weather_model,OWL.sameAs,x.financial_model) not in data
 assert (x.financial_model,RDF.type,E.EmpiricalFact) not in data

def test_regulatory_assessment_not_applicability_or_compliance(g):
 x=Namespace('https://example.org/fm4/regulation/')
 data=Graph();data.add((x.review,RDF.type,E.FinancialDynamicRegulatoryAssessment))
 data.add((x.review,E.financialDynamicRegulatoryAssessmentSource,x.sr26_2_2026))
 data.add((x.review,E.financialMathematicalRegulatoryAssessmentContext,x.supervisory_scope))
 assert (x.review,RDF.type,E.RegulatoryCompliance) not in data

def test_advisory_shacl_only():
 sg=Graph().parse(SHAPES,format='turtle')
 shapes=set(sg.subjects(RDF.type,SH.NodeShape));assert len(shapes)==4
 for shape in shapes:
  assert (shape,SH.severity,SH.Warning) in sg
  for prop in sg.objects(shape,SH.property):assert (prop,SH.severity,SH.Warning) in sg

def test_internal_imports_form_acyclic_chain(graphs):
 irimap={next(gg.subjects(RDF.type,OWL.Ontology)):gg for gg in graphs.values()}
 seen=set();stack=set()
 def visit(iri):
  if iri in seen:return
  assert iri not in stack
  stack.add(iri)
  for nxt in irimap[iri].objects(iri,OWL.imports):
   if nxt in irimap:visit(nxt)
  stack.remove(iri);seen.add(iri)
 for iri in irimap:visit(iri)
 assert len(seen)==4
