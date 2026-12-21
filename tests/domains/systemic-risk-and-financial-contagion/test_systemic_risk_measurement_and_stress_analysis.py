from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/systemic-risk-and-financial-contagion/systemic-risk-measurement-and-stress-analysis.ttl'
FIXTURE=ROOT/'tests/fixtures/systemic-risk-and-financial-contagion/risk-measurement-and-stress-analysis-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/systemic-stress-analysis/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class SystemicRiskMeasurementAndStressAnalysisTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index:raise AssertionError(f'duplicate ontology IRI {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 @classmethod
 def inferred(cls,assertions):
  g=Graph();g+=assertions
  while True:
   size=len(g)
   for s,p,o in list(g):
    for q in cls.all.transitive_objects(p,RDFS.subPropertyOf):
     g.add((s,q,o))
     for d in cls.all.objects(q,RDFS.domain):g.add((s,RDF.type,d))
     for r in cls.all.objects(q,RDFS.range):
      if isinstance(o,URIRef):g.add((o,RDF.type,r))
    if p==RDF.type:
     for t in cls.all.transitive_objects(o,RDFS.subClassOf):g.add((s,RDF.type,t))
   if len(g)==size:return g
 def test_import_closure_and_reused_vocabulary(self):
  heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
  versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
  todo=heads[:];seen=set();closure=Graph()
  while todo:
   h=todo.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved import {h}');seen.add(h);closure+=self.index[h];todo.extend(self.index[h].objects(h,OWL.imports))
  for term in (E.RiskMeasurementSpecification,E.StressAnalysisSpecification,E.SystemicRiskSituationSpecification,E.FinancialNetworkTopologyMeasure,E.FinancialNetworkSnapshot,E.SystemicStressTransmissionHypothesis,E.StressAmplificationAssessment,E.EvidenceAssessment,E.InformationContent,E.ModelSpecification,E.Proposition):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
  for prop in (E.riskMeasurementSituation,E.riskMeasurementTarget,E.riskMeasurementEstimate,E.riskMeasurementCondition,E.riskMeasurementEvaluation,E.stressAnalysisSubject,E.stressAnalysisRisk,E.stressAnalysisScenario,E.stressAnalysisCondition,E.stressAnalysisResult):self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure,str(prop))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_selected_rdfs_generalisation(self):
  g=self.inferred(self.fixture)
  for node,types in ((X.measure,(E.SystemicRiskMeasurementSpecification,E.RiskMeasurementSpecification,E.InformationContent)),(X.analysis,(E.SystemicStressAnalysisSpecification,E.StressAnalysisSpecification,E.InformationContent)),(X.topology,(E.FinancialNetworkTopologyMeasure,)),(X.risk,(E.SystemicRiskSituationSpecification,E.RiskSituationSpecification)),(X.snapshot,(E.FinancialNetworkSnapshot,)),(X.pathway,(E.SystemicStressTransmissionHypothesis,)),(X.scenarioResult,(E.InformationContent,))):
   for typ in types:self.assertIn((node,RDF.type,typ),g)
  for triple in ((X.measure,E.riskMeasurementSituation,X.risk),(X.measure,E.riskMeasurementEstimate,X.indicator),(X.measure,E.riskMeasurementEvaluation,X.evidence),(X.analysis,E.stressAnalysisRisk,X.risk),(X.analysis,E.stressAnalysisScenario,X.scenario),(X.analysis,E.stressAnalysisResult,X.scenarioResult)):self.assertIn(triple,g)
 def test_simulation_results_do_not_assert_actual_outcomes(self):
  g=self.inferred(self.fixture)
  for node in (X.measure,X.analysis,X.indicator,X.scenarioResult,X.scenario,X.pathway):
   for typ in (E.Event,E.PaymentActivity,E.FinancialLossEvent,E.MarketTransaction):self.assertNotIn((node,RDF.type,typ),g)
  self.assertNotIn((X.analysis,E.systemicRiskAssessmentProposition,X.assumption),g)
  self.assertNotIn((X.topology,RDF.type,E.FinancialLossEvent),g)
 def test_unseen_nonfinancial_system_generalises(self):
  f=Graph();f.add((X.newAnalysis,E.systemicStressAnalysisSubject,X.hospitalNetwork));f.add((X.newAnalysis,E.systemicStressAnalysisCondition,X.condition));g=self.inferred(f)
  self.assertIn((X.newAnalysis,RDF.type,E.StressAnalysisSpecification),g);self.assertIn((X.newAnalysis,E.stressAnalysisSubject,X.hospitalNetwork),g)
  self.assertNotIn((X.hospitalNetwork,RDF.type,E.Bank),g);self.assertNotIn((X.newAnalysis,RDF.type,E.Event),g)
  self.assertFalse(list(g.objects(X.newAnalysis,E.systemicStressAnalysisNetworkSnapshot)))
 def test_measurement_specification_does_not_require_result(self):
  f=Graph();f.add((X.newMeasure,E.systemicRiskMeasurementTarget,X.novelSystem));g=self.inferred(f)
  self.assertIn((X.newMeasure,RDF.type,E.RiskMeasurementSpecification),g)
  self.assertFalse(list(g.objects(X.newMeasure,E.systemicRiskMeasurementResult)))
  self.assertFalse(list(g.objects(X.newMeasure,E.systemicRiskMeasurementNetworkTopologyMeasure)))
  self.assertNotIn((X.newMeasure,RDF.type,E.FinancialLossEvent),g)
 def test_open_schema_and_optional_network(self):
  for typ in (E.SystemicRiskMeasurementSpecification,E.SystemicStressAnalysisSpecification):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
   self.assertTrue(all(isinstance(v,URIRef) for v in self.module.objects(typ,RDFS.subClassOf)))
  for p in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((p,RDF.type,OWL.FunctionalProperty),self.module)
  self.assertIn((E.systemicRiskMeasurementResult,RDFS.range,E.InformationContent),self.module)
if __name__=='__main__':unittest.main()
