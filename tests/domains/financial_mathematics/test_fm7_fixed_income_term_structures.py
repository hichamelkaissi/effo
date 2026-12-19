"""FM7: structural/epistemic competency tests, not mathematical theorem verification."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import json
import pytest
from rdflib import Graph,Namespace,URIRef
from rdflib.namespace import RDF,RDFS,OWL,SH
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'ontology/domains/financial-mathematics'
STEMS=('foundations','interest-cash-flows','probability-processes-information','stochastic-calculus-dynamics','arbitrage-martingales-pricing','contingent-claims-replication','fixed-income-term-structures')
FILES=[BASE/('financial-mathematics-'+s+'.ttl') for s in STEMS]
REG=ROOT/'docs/domains/financial-mathematics/fm-vocabulary-register.json'
SHAPE=ROOT/'constraints/domains/financial-mathematics/fm7-fixed-income-term-structures.shacl.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-fixed-income-term-structures')
@pytest.fixture(scope='module')
def graphs():return [Graph().parse(p,format='turtle') for p in FILES]
@pytest.fixture(scope='module')
def graph(graphs):return graphs[-1]
@pytest.fixture(scope='module')
def registry():return json.loads(REG.read_text())
def test_identity_and_import(graph):
 assert set(graph.subjects(RDF.type,OWL.Ontology))=={I}
 assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in graph
 assert set(graph.objects(I,OWL.imports))=={URIRef('https://w3id.org/effo/ontology/domains/financial-mathematics-contingent-claims-replication')}
def test_cumulative_phase_local_ownership(graphs,registry):
 all_c=set();all_p=set()
 for k,g in enumerate(graphs,1):
  cs={str(x).removeprefix(str(E)) for x in g.subjects(RDF.type,OWL.Class)}
  ps={str(x).removeprefix(str(E)) for x in g.subjects(RDF.type,OWL.ObjectProperty)}
  assert cs==set(registry['phase_history'][f'FM{k}']['new_classes'])
  assert ps==set(registry['phase_history'][f'FM{k}']['new_object_properties'])
  assert not cs & all_c and not ps & all_p
  all_c|=cs;all_p|=ps
 assert all_c==set().union(*(set(registry['phase_history'][f'FM{i}']['new_classes']) for i in range(1,8))) and all_p==set().union(*(set(registry['phase_history'][f'FM{i}']['new_object_properties']) for i in range(1,8)))
 assert len(all_c)==107 and len(all_p)==513
def test_declarations_annotated_and_modelled(graph):
 for s in graph.subjects(RDF.type,OWL.Class):
  assert (s,RDFS.subClassOf,None) in graph and (s,RDFS.comment,None) in graph and (s,RDFS.label,None) in graph
 for s in graph.subjects(RDF.type,OWL.ObjectProperty):
  assert (s,RDFS.domain,None) in graph and (s,RDFS.range,None) in graph and (s,RDFS.comment,None) in graph and (s,RDFS.label,None) in graph
 assert not list(graph.subjects(RDF.type,OWL.DatatypeProperty))
def test_guardrails_no_factual_inference_shortcuts(graph):
 for pred in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.someValuesFrom,OWL.allValuesFrom,OWL.hasKey,OWL.hasValue,OWL.inverseOf):
  assert not list(graph.triples((None,pred,None)))
 for typ in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.NamedIndividual):assert not list(graph.subjects(RDF.type,typ))
def test_reuses_prior_terms(graph):
 assert (E.financialRateTermStructureModelAccountCurve,RDFS.range,E.FinancialTermStructureAccount) in graph
 assert (E.financialRateDynamicsModelAccountEquation,RDFS.range,E.FinancialDynamicEquationSpecification) in graph
 assert (E.financialInterestRateContingencyAccountPayoff,RDFS.range,E.PayoffSpecification) in graph
 assert (E.financialFixedIncomeHedgeAssessmentPolicy,RDFS.range,E.FinancialHedgingPolicyAccount) in graph
 assert (E.financialRateBenchmarkReviewReference,RDFS.range,E.FinancialReferenceRateAccount) in graph
def test_novel_nonmarkov_negative_rate_compatible():
 x=Namespace('https://example.org/fm7/new-model/');g=Graph()
 g.add((x.rate,RDF.type,E.FinancialRateDynamicsModelAccount));g.add((x.rate,E.financialRateDynamicsModelAccountFactor,x.memory_dependent_regime));g.add((x.rate,E.financialRateDynamicsModelAccountAssumption,x.negative_rates_admissible))
 assert len(list(g.triples((x.rate,None,None))))==3
 assert (x.rate,RDF.type,E.BrownianMotion) not in g
 assert (x.rate,RDF.type,E.MarkovProcess) not in g
def test_forward_not_future_realised_observation():
 x=Namespace('https://example.org/fm7/forward/');g=Graph()
 g.add((x.relation,E.financialSpotForwardRelationAccountForward,x.forward_curve));g.add((x.relation,E.financialSpotForwardRelationAccountCondition,x.hypothesis))
 assert (x.forward_curve,RDF.type,E.RealisedOutcomeRecord) not in g
 assert (x.forward_curve,RDF.type,E.MarketPriceObservation) not in g
def test_fixed_income_cash_flow_not_payment():
 x=Namespace('https://example.org/fm7/bond/');g=Graph()
 g.add((x.bond,E.financialFixedIncomeCashFlowModelAccountSchedule,x.schedule));g.add((x.bond,E.financialFixedIncomeCashFlowModelAccountPaymentCondition,x.condition))
 assert (x.schedule,RDF.type,E.PaymentActivity) not in g
def test_parallel_shifts_not_mandatory():
 x=Namespace('https://example.org/fm7/risk/');g=Graph()
 g.add((x.risk,E.financialRateRiskSensitivityAssessmentScenario,x.twist));g.add((x.risk,E.financialRateRiskSensitivityAssessmentScenario,x.butterfly));g.add((x.risk,E.financialRateRiskSensitivityAssessmentUncertainty,x.hedge_error))
 assert len(set(g.objects(x.risk,E.financialRateRiskSensitivityAssessmentScenario)))==2
 assert (x.risk,RDF.type,E.SuccessfulHedge) not in g
def test_calibration_and_observation_distinct():
 x=Namespace('https://example.org/fm7/calibration/');g=Graph()
 g.add((x.calibration,E.financialRateCalibrationAssessmentObservation,x.quoted_curve));g.add((x.calibration,E.financialRateCalibrationAssessmentDiscrepancy,x.residual))
 assert (x.calibration,RDF.type,E.EconomicMeasurementRecord) not in g
def test_competing_models_without_equivalence():
 x=Namespace('https://example.org/fm7/contest/');g=Graph()
 for m in (x.short_rate,x.forward_rate,x.unseen_model):g.add((x.comparison,E.financialRateModelComparisonAccountCandidate,m))
 assert len(set(g.objects(x.comparison,E.financialRateModelComparisonAccountCandidate)))==3
 assert not list(g.triples((None,OWL.sameAs,None)))
def test_cross_domain_transfer_is_not_truth():
 x=Namespace('https://example.org/fm7/transfer/');g=Graph()
 g.add((x.claim,E.financialRateGeneralisationAssessmentSource,x.yield_curve));g.add((x.claim,E.financialRateGeneralisationAssessmentTarget,x.climate_discounting));g.add((x.claim,E.financialRateGeneralisationAssessmentChallenge,x.not_tradeable))
 assert (x.yield_curve,OWL.sameAs,x.climate_discounting) not in g
 assert not list(g.triples((x.claim,E.financialRateGeneralisationAssessmentBridge,None)))
def test_regulatory_review_not_compliance():
 x=Namespace('https://example.org/fm7/regulation/');g=Graph()
 g.add((x.review,E.financialMathematicalRegulatoryAssessmentSource,x.sonia_methodology));g.add((x.review,E.financialRateBenchmarkReviewContext,x.uk_overnight))
 assert (x.review,RDF.type,E.RegulatoryCompliance) not in g
def test_shapes_are_editorial_prompts():
 s=Graph().parse(SHAPE,format='turtle');nodes=set(s.subjects(RDF.type,SH.NodeShape));assert len(nodes)==4
 for n in nodes:
  assert (n,SH.severity,SH.Warning) in s
  for p in s.objects(n,SH.property): assert (p,SH.severity,SH.Warning) in s
def test_internal_imports_acyclic(graphs):
 idx={next(g.subjects(RDF.type,OWL.Ontology)):g for g in graphs};seen=set();active=set()
 def visit(iri):
  if iri in seen:return
  assert iri not in active
  active.add(iri)
  for imp in idx[iri].objects(iri,OWL.imports):
   if imp in idx:visit(imp)
  active.remove(iri);seen.add(iri)
 for iri in idx:visit(iri)
 assert len(seen)==7
