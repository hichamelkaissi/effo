"""FM9 ontology contracts and evidence/epistemic competency tests, not numerical theorem proofs."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
ROOT=Path(__file__).resolve().parents[3]
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
SHAPE=ROOT/'constraints/domains/financial-mathematics/fm9-numerical-calibration-simulation.shacl.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-numerical-calibration-simulation')
@pytest.fixture(scope='module')
def r():return json.loads(REG.read_text())
@pytest.fixture(scope='module')
def graphs(r):return [(k,Graph().parse(ROOT/r['phase_history'][k]['ontology_file'],format='turtle')) for k in sorted(r['phase_history'],key=lambda x:int(x[2:])) if int(k[2:])<=9]
@pytest.fixture(scope='module')
def g(graphs):return graphs[-1][1]
def test_ontology_identity_and_import(g):
 assert set(g.subjects(RDF.type,OWL.Ontology))=={I}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in g
 assert set(g.objects(I,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-portfolio-risk-stochastic-control')}
def test_cumulative_vocabulary_ownership(graphs,r):
 seen_c=set();seen_p=set()
 for k,graph in graphs:
  c={str(x).removeprefix(str(E)) for x in graph.subjects(RDF.type,OWL.Class)}
  p={str(x).removeprefix(str(E)) for x in graph.subjects(RDF.type,OWL.ObjectProperty)}
  assert c==set(r['phase_history'][k]['new_classes']) and p==set(r['phase_history'][k]['new_object_properties'])
  assert not seen_c&c and not seen_p&p
  seen_c|=c;seen_p|=p
 assert seen_c==set().union(*(set(r['phase_history'][f'FM{i}']['new_classes']) for i in range(1,10))) and seen_p==set().union(*(set(r['phase_history'][f'FM{i}']['new_object_properties']) for i in range(1,10)))
 assert len(seen_c)==153
 assert len(seen_p)==733
 assert all(f'FM{i}' in r['phase_history'] for i in range(1,10))
def test_annotated_owl_conservative(g):
 for ty in (OWL.Class,OWL.ObjectProperty):
  for item in g.subjects(RDF.type,ty):
   assert (item,RDFS.label,None) in g and (item,RDFS.comment,None) in g
   if ty==OWL.Class:assert (item,RDFS.subClassOf,None) in g
   else:assert (item,RDFS.domain,None) in g and (item,RDFS.range,None) in g
 for p in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.disjointWith,OWL.hasKey,OWL.someValuesFrom,OWL.allValuesFrom,OWL.hasValue):assert not list(g.triples((None,p,None)))
 assert not list(g.subjects(RDF.type,OWL.NamedIndividual))
def test_prior_domains_reused(g):
 assert (E.financialDiscretisationAccountTarget,RDFS.range,E.FinancialDynamicEquationSpecification) in g
 assert (E.financialSimulationDesignAccountDriver,RDFS.range,E.FinancialStochasticProcessAccount) in g
 assert (E.financialNumericalMethodAccountAssumption,RDFS.range,E.FinancialModelAssumptionAccount) in g
 assert (E.financialCalibrationProblemAccountTarget,RDFS.range,E.FinancialCalibrationTargetAccount) in g
 assert (E.financialSimulationOutputAccountDesign,RDFS.range,E.FinancialSimulationDesignAccount) in g
def test_calibration_target_is_not_ground_truth():
 x=Namespace('https://example.org/fm9/calibration/');v=Graph()
 v.add((x.fit,E.financialCalibrationProblemAccountTarget,x.synthetic_target));v.add((x.fit,E.financialCalibrationProblemAccountObjective,x.nonstandard_distance));v.add((x.calibrated,E.financialCalibratedParameterAccountProblem,x.fit))
 assert (x.synthetic_target,RDF.type,E.RealisedOutcomeRecord) not in v
 assert (x.calibrated,RDF.type,E.TrueParameter) not in v
def test_computed_path_not_observation():
 x=Namespace('https://example.org/fm9/simulation/');v=Graph()
 v.add((x.sim,E.financialSimulationOutputAccountTrajectory,x.synthetic_path));v.add((x.sim,E.financialSimulationOutputAccountDesign,x.nonmarkov_driver))
 assert (x.synthetic_path,RDF.type,E.FinancialPathObservationAccount) not in v
 assert (x.synthetic_path,RDF.type,E.PaymentActivity) not in v
def test_convergence_claim_not_convergence_proof():
 x=Namespace('https://example.org/fm9/convergence/');v=Graph()
 v.add((x.review,E.financialConvergenceEvidenceAssessmentCriterion,x.proposed_rate));v.add((x.review,E.financialConvergenceEvidenceAssessmentCounterexample,x.adversarial_case))
 assert (x.review,RDF.type,E.ProvenTheorem) not in v
def test_multiple_error_sources_and_ambiguity():
 x=Namespace('https://example.org/fm9/error/');v=Graph()
 for item in (x.rounding,x.discretisation,x.stochastic_sampling,x.misspecification):v.add((x.report,E.financialNumericalErrorAssessmentSource,item))
 assert len(set(v.objects(x.report,E.financialNumericalErrorAssessmentSource)))==4
 assert (x.report,RDF.type,E.CompleteErrorBound) not in v
def test_novel_multidomain_method_without_hardcoding():
 x=Namespace('https://example.org/fm9/novel/');v=Graph()
 v.add((x.method,RDF.type,E.FinancialNumericalMethodAccount))
 v.add((x.transfer,E.financialComputationalGeneralisationAssessmentSource,x.finance_mechanism));v.add((x.transfer,E.financialComputationalGeneralisationAssessmentTarget,x.ecology_phenomenon));v.add((x.transfer,E.financialComputationalGeneralisationAssessmentBridge,x.conditional_analogy))
 assert not list(v.triples((None,OWL.sameAs,None)))
 assert (x.ecology_phenomenon,RDF.type,E.FinancialInstrument) not in v
def test_multi_algorithm_compare_not_global_ranking():
 x=Namespace('https://example.org/fm9/comparison/');v=Graph()
 v.add((x.cmp,E.financialAlgorithmComparisonAccountMethod,x.path_dependent_monte_carlo));v.add((x.cmp,E.financialAlgorithmComparisonAccountAlternative,x.adaptive_solver))
 v.add((x.cmp,E.financialAlgorithmComparisonAccountCriterion,x.computational_budget))
 assert (x.path_dependent_monte_carlo,OWL.equivalentClass,x.adaptive_solver) not in v
 assert (x.cmp,RDF.type,E.UniversallyBestMethod) not in v
def test_out_of_sample_evidence_not_automatically_fit():
 x=Namespace('https://example.org/fm9/fit/');v=Graph()
 v.add((x.fit,E.financialCalibrationQualityAssessmentFitOutOfSample,x.holdout_challenge));v.add((x.fit,E.financialCalibrationQualityAssessmentFitIdentification,x.unverified_identifiability))
 assert (x.fit,RDF.type,E.ValidatedModel) not in v
def test_reproducibility_claim_distinct_from_success():
 x=Namespace('https://example.org/fm9/reproduce/');v=Graph()
 v.add((x.audit,E.financialComputationalReproducibilityAssessmentImplementation,x.versioned_code));v.add((x.audit,E.financialComputationalReproducibilityAssessmentEvidence,x.failed_replication))
 assert (x.audit,RDF.type,E.ReplicatedResult) not in v
def test_regulatory_reference_scoped_not_compliance():
 x=Namespace('https://example.org/fm9/regulatory/');v=Graph()
 v.add((x.review,E.financialComputationalRegulatoryAssessmentSource,x.sr26_2));v.add((x.review,E.financialMathematicalRegulatoryAssessmentContext,x.us_banking_context))
 assert (x.review,RDF.type,E.RegulatoryCompliance) not in v
def test_shapes_advisory_nonmandatory():
 g=Graph().parse(SHAPE,format='turtle');nodes=set(g.subjects(RDF.type,SH.NodeShape));assert len(nodes)==6
 for n in nodes:
  assert (n,SH.severity,SH.Warning) in g
  for p in g.objects(n,SH.property):assert (p,SH.severity,SH.Warning) in g
 assert not list(g.triples((None,SH.severity,SH.Violation)))
def test_import_chain_acyclic_and_reaches_all_phases(graphs):
 index={next(g.subjects(RDF.type,OWL.Ontology)):g for _,g in graphs};seen=set();active=set()
 def visit(iri):
  if iri in seen:return
  assert iri not in active
  active.add(iri)
  for imp in index[iri].objects(iri,OWL.imports):
   if imp in index:visit(imp)
  active.remove(iri);seen.add(iri)
 visit(I)
 assert len(seen)==9
def test_no_claimed_world_facts(g):
 for typ in (E.PaymentActivity,E.RealisedOutcomeRecord,E.FinancialInstrument,E.FinancialPathObservationAccount):assert not list(g.subjects(RDF.type,typ))
