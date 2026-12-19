"""FM8 structural and epistemic competency tests; not proofs of optimisation theorems."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[3]
D=ROOT/'ontology/domains/financial-mathematics'
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
SHAPE=ROOT/'constraints/domains/financial-mathematics/fm8-portfolio-risk-stochastic-control.shacl.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-portfolio-risk-stochastic-control')
@pytest.fixture(scope='module')
def r():return json.loads(REG.read_text())
@pytest.fixture(scope='module')
def graphs(r):return [(k,Graph().parse(ROOT/r['phase_history'][k]['ontology_file'],format='turtle')) for k in sorted(r['phase_history'],key=lambda x:int(x[2:])) if int(k[2:])<=8]
@pytest.fixture(scope='module')
def g(graphs):return graphs[-1][1]
def test_ontology_and_version(g):
 assert set(g.subjects(RDF.type,OWL.Ontology))=={I}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.2')) in g
 assert set(g.objects(I,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-fixed-income-term-structures')}
def test_cumulative_registry_histories(graphs,r):
 cls=set();pr=set()
 for k,graph in graphs:
  cs={str(x).removeprefix(str(E)) for x in graph.subjects(RDF.type,OWL.Class)}
  ps={str(x).removeprefix(str(E)) for x in graph.subjects(RDF.type,OWL.ObjectProperty)}
  assert cs==set(r['phase_history'][k]['new_classes'])
  assert ps==set(r['phase_history'][k]['new_object_properties'])
  assert not cls&cs and not pr&ps
  cls|=cs;pr|=ps
 assert cls==set().union(*(set(r['phase_history'][f'FM{i}']['new_classes']) for i in range(1,9))) and pr==set().union(*(set(r['phase_history'][f'FM{i}']['new_object_properties']) for i in range(1,9)))
 assert len(cls)==122 and len(pr)==598
def test_annotated_and_unrestricted_declarations(g):
 for typ in (OWL.Class,OWL.ObjectProperty):
  for s in g.subjects(RDF.type,typ):
   assert (s,RDFS.comment,None) in g and (s,RDFS.label,None) in g
   assert (s,RDFS.subClassOf,None) in g if typ==OWL.Class else (s,RDFS.domain,None) in g and (s,RDFS.range,None) in g
 for pred in (OWL.sameAs,OWL.equivalentClass,OWL.hasKey,OWL.hasValue,OWL.someValuesFrom,OWL.allValuesFrom,OWL.propertyChainAxiom,OWL.disjointWith):assert not list(g.triples((None,pred,None)))
 assert not list(g.subjects(RDF.type,OWL.NamedIndividual))
def test_reuse_of_prior_and_foundational_terms(g):
 assert (E.financialRiskFunctionalAccountModel,RDFS.range,E.FinancialUncertaintyModelAccount) in g
 assert (E.financialStochasticControlModelAccountDynamics,RDFS.range,E.FinancialDynamicEquationSpecification) in g
 assert (E.financialDecisionFeasibleSetAccountAdmissibility,RDFS.range,E.FinancialAdmissibleStrategyAccount) in g
 assert (E.financialDecisionObjectiveAccountPreference,RDFS.range,E.PreferenceRelationRecord) in g
 assert (E.financialStoppingDecisionAccountPayoff,RDFS.range,E.PayoffSpecification) in g
def test_unfamiliar_distributionally_ambiguous_decision():
 x=Namespace('https://example.org/fm8/new/');v=Graph()
 v.add((x.model,RDF.type,E.OptimisationProblem));v.add((x.robust,E.financialDecisionRobustnessAssessmentAmbiguity,x.unseen_ambiguity_set))
 v.add((x.model,E.financialOptimisationProblemAccountObjective,x.non_expected_utility));v.add((x.robust,E.financialDecisionRobustnessAssessmentScenario,x.distribution_shift))
 assert (x.model,RDF.type,E.RealisedOutcomeRecord) not in v
 assert (x.robust,RDF.type,E.RegulatoryCompliance) not in v
def test_multiple_non_equivalent_objectives():
 x=Namespace('https://example.org/fm8/objectives/');v=Graph()
 for obj in (x.expected_utility,x.downside_risk,x.ethical_safeguard):v.add((x.problem,E.financialOptimisationProblemAccountObjective,obj))
 assert len(set(v.objects(x.problem,E.financialOptimisationProblemAccountObjective)))==3
 assert not list(v.triples((None,OWL.sameAs,None)))
def test_candidate_optimum_not_feasibility_or_execution():
 x=Namespace('https://example.org/fm8/optimum/');v=Graph()
 v.add((x.candidate,E.financialCandidateOptimalityAssessmentCandidate,x.policy));v.add((x.candidate,E.financialCandidateOptimalityAssessmentGap,x.gap));v.add((x.candidate,E.financialCandidateOptimalityAssessmentChallenge,x.counterexample))
 assert (x.policy,RDF.type,E.PaymentActivity) not in v
 assert (x.policy,RDF.type,E.ObservedChoiceRecord) not in v
 assert (x.candidate,RDF.type,E.SuccessfulInvestment) not in v
def test_stochastic_control_not_brownian_or_markov():
 x=Namespace('https://example.org/fm8/control/');v=Graph()
 v.add((x.control,E.financialStochasticControlModelAccountNoise,x.long_memory_driver));v.add((x.control,E.financialStochasticControlModelAccountPolicy,x.path_dependent_rule))
 assert (x.control,RDF.type,E.MarkovProcess) not in v
 assert (x.control,RDF.type,E.BrownianMotion) not in v
def test_stopping_rule_not_exercise_event():
 x=Namespace('https://example.org/fm8/stopping/');v=Graph()
 v.add((x.stop,E.financialStoppingDecisionAccountCondition,x.barrier_condition));v.add((x.stop,E.financialStoppingDecisionAccountPayoff,x.conditional_payoff))
 assert (x.stop,RDF.type,E.PaymentActivity) not in v
 assert (x.stop,RDF.type,E.ObservedChoiceRecord) not in v
def test_cross_domain_transfer_not_model_identity():
 x=Namespace('https://example.org/fm8/analogy/');v=Graph()
 v.add((x.assessment,E.financialDecisionGeneralisationAssessmentSource,x.portfolio_policy));v.add((x.assessment,E.financialDecisionGeneralisationAssessmentTarget,x.hospital_capacity))
 v.add((x.assessment,E.transferBridgePremise,x.conditional_bridge))
 assert not list(v.triples((None,OWL.sameAs,None)))
def test_regulation_assessment_not_compliance():
 x=Namespace('https://example.org/fm8/rule/');v=Graph()
 v.add((x.review,E.financialMathematicalRegulatoryAssessmentSource,x.sr_26_2));v.add((x.review,E.financialMathematicalRegulatoryAssessmentContext,x.us_fed_supervision))
 assert (x.review,RDF.type,E.RegulatoryCompliance) not in v
def test_advisory_shapes():
 s=Graph().parse(SHAPE,format='turtle'); nodes=set(s.subjects(RDF.type,SH.NodeShape));assert len(nodes)==6
 for n in nodes:
  assert (n,SH.severity,SH.Warning) in s
  for prop in s.objects(n,SH.property):assert (prop,SH.severity,SH.Warning) in s
 target = s.value(E.FM8ProblemDescriptionPrompt, SH.target)
 assert (target, RDF.type, SH.SPARQLTarget) in s
 assert str(E.FM8ProblemAssumptionsPrompt) in str(s.value(target, SH.select))
 paths = {
  s.value(prop, SH.path): s.value(prop, SH['class'])
  for prop in s.objects(E.FM8ProblemDescriptionPrompt, SH.property)
 }
 assert paths == {
  E.optimisationModel: E.ModelSpecification,
  E.financialOptimisationProblemAccountObjective: E.FinancialDecisionObjectiveAccount,
  E.financialOptimisationProblemAccountDecisionVariable: E.InformationContent,
  E.financialOptimisationProblemAccountFeasibleSet: E.FinancialDecisionFeasibleSetAccount,
 }
def test_internal_import_acyclic(graphs):
 index={next(g.subjects(RDF.type,OWL.Ontology)):g for _,g in graphs};visited=set();active=set()
 def visit(i):
  if i in visited:return
  assert i not in active
  active.add(i)
  for imp in index[i].objects(i,OWL.imports):
   if imp in index:visit(imp)
  active.remove(i);visited.add(i)
 for i in index:visit(i)
 assert len(visited)==8
def test_no_hidden_ontology_named_individuals(g):
 assert not list(g.subjects(RDF.type,OWL.NamedIndividual))
