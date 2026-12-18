"""FM3 regression and open-world competency tests; synthetic KG examples are not real data."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[3]
DIR=ROOT/'ontology/domains/financial-mathematics'
PATHS={n: DIR/('financial-mathematics-'+slug+'.ttl') for n,slug in {'FM1':'foundations','FM2':'interest-cash-flows','FM3':'probability-processes-information'}.items()}
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
SHAPES=ROOT/'constraints/domains/financial-mathematics/fm3-probability-processes.shacl.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-probability-processes-information')
@pytest.fixture(scope='module')
def graphs(): return {n:Graph().parse(path,format='turtle') for n,path in PATHS.items()}
@pytest.fixture(scope='module')
def g(graphs): return graphs['FM3']
@pytest.fixture(scope='module')
def reg(): return json.loads(REG.read_text())

def test_metadata_and_import(g,graphs):
 assert set(g.subjects(RDF.type,OWL.Ontology))=={I}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in g
 assert set(g.objects(I,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-interest-cash-flows')}

def test_registry_all_three_phases(graphs,reg):
 assert set(PATHS).issubset(reg['phase_history'])
 cs=set();ps=set()
 for n,gg in graphs.items():
  current_c={str(x).removeprefix(str(E)) for x in gg.subjects(RDF.type,OWL.Class)}
  current_p={str(x).removeprefix(str(E)) for x in gg.subjects(RDF.type,OWL.ObjectProperty)}
  assert current_c==set(reg['phase_history'][n]['new_classes'])
  assert current_p==set(reg['phase_history'][n]['new_object_properties'])
  assert not cs.intersection(current_c)
  assert not ps.intersection(current_p)
  cs |=current_c;ps |=current_p
 assert len(cs)==46 and len(ps)==178
 assert cs==set().union(*(set(reg['phase_history'][n]['new_classes']) for n in PATHS))
 assert ps==set().union(*(set(reg['phase_history'][n]['new_object_properties']) for n in PATHS))

def test_term_metadata_and_no_punning(g,graphs):
 allc={x for gg in graphs.values() for x in gg.subjects(RDF.type,OWL.Class)}
 allp={x for gg in graphs.values() for x in gg.subjects(RDF.type,OWL.ObjectProperty)}
 assert allc.isdisjoint(allp)
 for t in g.subjects(RDF.type,OWL.Class):
  assert (t,RDFS.subClassOf,None) in g
  assert (t,RDFS.comment,None) in g and (t,RDFS.label,None) in g
 for t in g.subjects(RDF.type,OWL.ObjectProperty):
  assert (t,RDFS.domain,None) in g and (t,RDFS.range,None) in g
  assert (t,RDFS.comment,None) in g and (t,RDFS.label,None) in g
  for target in list(g.objects(t,RDFS.domain))+list(g.objects(t,RDFS.range)):
   assert target not in allp
   assert target in allc or str(target).startswith(str(E))
 assert not list(g.subjects(RDF.type,OWL.DatatypeProperty))

def test_no_unconditional_inference_axioms(g):
 for pred in (OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,OWL.propertyChainAxiom,OWL.hasKey,OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.inverseOf):
  assert not list(g.triples((None,pred,None))),str(pred)
 for kind in (OWL.NamedIndividual,OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty):
  assert not list(g.subjects(RDF.type,kind))

def test_uncertainty_generalisation_without_mandatory_measure(g):
 assert (E.FinancialUncertaintyModelAccount,RDFS.subClassOf,E.FinancialMathematicalModelAccount) in g
 assert not list(g.triples((E.FinancialUncertaintyModelAccount,RDFS.subClassOf,None)))[1:]
 assert not list(g.triples((None,OWL.cardinality,None)))

def test_non_markovian_and_unfamiliar_process_kg(g):
 x=Namespace('https://example.org/fm3/nonmarkov/')
 data=Graph()
 data.add((x.process,RDF.type,E.FinancialStochasticProcessAccount))
 data.add((x.process,E.financialStochasticProcessAccountIndex,x.non_linear_partial_order))
 data.add((x.process,E.financialStochasticProcessAccountDependence,x.long_memory_dependence))
 data.add((x.process,E.financialStochasticProcessAccountAssumption,x.unverified_regularisation))
 assert (x.process,E.financialStochasticProcessAccountIndex,x.non_linear_partial_order) in data
 assert (x.process,RDF.type,E.MarkovProcess) not in data
 assert (x.process,RDF.type,E.BrownianMotion) not in data

def test_imprecise_uncertainty_without_complete_distribution(g):
 x=Namespace('https://example.org/fm3/imprecise/')
 data=Graph()
 data.add((x.family,RDF.type,E.FinancialDistributionAccount))
 data.add((x.family,E.financialDistributionAccountRepresentation,x.credal_set))
 data.add((x.framework,E.financialProbabilityFrameworkAccountMeasure,x.lower_probability_capacity))
 assert len(list(data.objects(x.family,E.financialDistributionAccountRepresentation)))==1
 assert not list(g.triples((E.financialProbabilityFrameworkAccountMeasure,RDF.type,OWL.FunctionalProperty)))

def test_dependence_is_not_independence_or_causality(g):
 x=Namespace('https://example.org/fm3/dependence/')
 data=Graph()
 data.add((x.dependence,E.financialDependenceAccountMember,x.q1))
 data.add((x.dependence,E.financialDependenceAccountMember,x.q2))
 data.add((x.dependence,E.financialDependenceAccountClaim,x.unverified_claim))
 assert len(list(data.objects(x.dependence,E.financialDependenceAccountMember)))==2
 assert (x.q1,E.causes,x.q2) not in data
 assert not list(g.triples((E.financialDependenceAccountMember,OWL.propertyChainAxiom,None)))

def test_observed_path_distinct_from_simulation(g):
 x=Namespace('https://example.org/fm3/paths/')
 data=Graph()
 data.add((x.observation,RDF.type,E.FinancialPathObservationAccount))
 data.add((x.simulation,RDF.type,E.FinancialProcessSimulationAccount))
 data.add((x.simulation,E.financialProcessSimulationAccountResult,x.synthetic_path))
 assert (x.synthetic_path,RDF.type,E.RealisedOutcomeRecord) not in data
 assert (x.simulation,RDF.type,E.Occurrence) not in data

def test_measure_change_not_automatic_risk_neutral(g):
 x=Namespace('https://example.org/fm3/change/')
 data=Graph()
 data.add((x.map,RDF.type,E.FinancialMeasureTransformationAccount))
 data.add((x.map,E.financialMeasureTransformationAccountTransformSource,x.uncertainty_a))
 data.add((x.map,E.financialMeasureTransformationAccountTransformTarget,x.uncertainty_b))
 assert (x.uncertainty_a,OWL.sameAs,x.uncertainty_b) not in data
 assert (x.map,RDF.type,E.ArbitrageFreeMarket) not in data

def test_information_assessment_not_agent_knowledge(g):
 x=Namespace('https://example.org/fm3/conditioning/')
 data=Graph()
 data.add((x.assessment,RDF.type,E.FinancialConditionalAssessment))
 data.add((x.assessment,E.financialConditionalAssessmentInformation,x.partial_data))
 data.add((x.assessment,E.financialConditionalAssessmentResult,x.candidate_expectation))
 assert (x.partial_data,RDF.type,E.Knowledge) not in data
 assert (x.candidate_expectation,RDF.type,E.ObservedChoiceRecord) not in data

def test_stopping_rule_not_performed_action(g):
 x=Namespace('https://example.org/fm3/stopping/')
 data=Graph()
 data.add((x.rule,E.financialStoppingRuleAccountCondition,x.threshold_proposition))
 assert (x.rule,RDF.type,E.PaymentActivity) not in data
 assert not list(g.triples((E.financialStoppingRuleAccountCondition,OWL.someValuesFrom,None)))

def test_competing_models_and_model_risk(g):
 x=Namespace('https://example.org/fm3/novel/')
 data=Graph()
 for model in (x.model_a,x.model_b,x.new_paper_model):
  data.add((x.comparison,E.financialUncertaintyComparisonAccountCandidate,model))
 data.add((x.assessment,E.financialStochasticModelAssessmentAssessmentChallenge,x.non_stationarity_challenge))
 assert len(list(data.objects(x.comparison,E.financialUncertaintyComparisonAccountCandidate)))==3
 assert not list(g.triples((E.financialUncertaintyComparisonAccountCandidate,RDF.type,OWL.FunctionalProperty)))

def test_shacl_advisory_only():
 sg=Graph().parse(SHAPES,format='turtle')
 shapes=set(sg.subjects(RDF.type,SH.NodeShape))
 assert len(shapes)==4
 for shape in shapes:
  assert (shape,SH.severity,SH.Warning) in sg
  for p in sg.objects(shape,SH.property): assert (p,SH.severity,SH.Warning) in sg

def test_all_imports_internal_acyclic(graphs):
 prefix='https://w3id.org/effo/ontology/domains/financial-mathematics-'
 files={str(next(g.subjects(RDF.type,OWL.Ontology))):g for g in graphs.values()}
 seen=set();stack=set()
 def walk(iri):
  if iri in seen:return
  assert iri not in stack
  stack.add(iri)
  for o in files[iri].objects(URIRef(iri),OWL.imports):
   if str(o).startswith(prefix):
    assert str(o) in files
    walk(str(o))
  stack.remove(iri);seen.add(iri)
 for iri in files:walk(iri)
 assert len(seen)==3

def test_regulatory_scope_is_not_compliance(g):
 assert (I,RDFS.seeAlso,URIRef('https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm')) in g
 assert not list(g.triples((E.FinancialStochasticModelAssessment,OWL.equivalentClass,None)))

def test_no_guidance_docs_in_technical_tree():
 # Release-file checks apply to the Financial Mathematics domain, not the
 # repository root (which legitimately contains .gitignore, workflows, etc.).
 technical_dirs = (
  (DIR, {'.ttl'}),
  (ROOT/'constraints/domains/financial-mathematics', {'.ttl'}),
  (ROOT/'tests/domains/financial_mathematics', {'.py'}),
  (REG.parent, {'.json'}),
 )
 for folder, allowed in technical_dirs:
  assert folder.is_dir(), f'Missing Financial Mathematics directory: {folder}'
  for p in folder.rglob('*'):
   if p.is_file() and not any(x in p.relative_to(folder).parts for x in ('__pycache__','.pytest_cache')):
    assert p.suffix in allowed, f'Unexpected Financial Mathematics file: {p}'
