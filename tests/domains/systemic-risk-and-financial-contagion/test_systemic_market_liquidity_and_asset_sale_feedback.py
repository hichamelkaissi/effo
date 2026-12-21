from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/systemic-risk-and-financial-contagion/systemic-market-liquidity-and-asset-sale-feedback.ttl'
FIXTURE=ROOT/'tests/fixtures/systemic-risk-and-financial-contagion/market-liquidity-and-asset-sale-feedback-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/market-liquidity-feedback/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class SystemicMarketLiquidityTests(unittest.TestCase):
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
  for term in (E.SystemicLiquidityStressAssessment,E.SystemicStressTransmissionHypothesis,E.MarketLiquidityEvaluation,E.MarketTradingSpecification,E.ExecutionEvaluationRecord,E.StressAmplificationAssessment,E.EconomicMeasurementRecord,E.FinancialDistressAssessment,E.Proposition,E.Context,E.SourceVersion):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
  for prop in (E.liquidityTarget,E.systemicLiquidityStressAssessmentSubject,E.systemicStressTransmissionProposition):self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure,str(prop))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_selected_rdfs_generalisation(self):
  g=self.inferred(self.fixture)
  for typ in (E.SystemicMarketLiquidityAssessment,E.SystemicLiquidityStressAssessment,E.SystemicRiskAssessment,E.MarketLiquidityEvaluation,E.InformationContent):self.assertIn((X.liquidityReview,RDF.type,typ),g)
  for node,typ in ((X.sale,E.AssetSaleAccount),(X.sale,E.MarketTradingSpecification),(X.feedback,E.AssetSalePriceFeedbackHypothesis),(X.feedback,E.SystemicStressTransmissionHypothesis),(X.execution,E.ExecutionEvaluationRecord),(X.measurement,E.EconomicMeasurementRecord),(X.distress,E.FinancialDistressAssessment),(X.amplification,E.StressAmplificationAssessment)):self.assertIn((node,RDF.type,typ),g)
  for triple in ((X.liquidityReview,E.liquidityTarget,X.market),(X.liquidityReview,E.systemicLiquidityStressAssessmentSubject,X.market),(X.liquidityReview,E.systemicRiskAssessmentProposition,X.liquidityClaim),(X.feedback,E.systemicStressTransmissionProposition,X.feedbackClaim)):self.assertIn(triple,g)
 def test_descriptions_do_not_assert_sale_loss_or_causation(self):
  g=self.inferred(self.fixture)
  for node in (X.sale,X.feedback,X.liquidityReview,X.execution,X.feedbackClaim,X.saleClaim):
   for typ in (E.Event,E.MarketTransaction,E.PaymentActivity,E.FinancialLossEvent):self.assertNotIn((node,RDF.type,typ),g)
  self.assertNotIn((X.asset,RDF.type,E.FinancialInstrument),g)
  self.assertFalse(list(g.objects(X.execution,E.executionObservedTransaction)))
 def test_fresh_nonfinancial_sale_account_generalises(self):
  f=Graph();f.add((X.freshSale,E.assetSaleAccountAsset,X.crops));f.add((X.freshSale,E.assetSaleAccountSubject,X.cooperative));g=self.inferred(f)
  self.assertIn((X.freshSale,RDF.type,E.AssetSaleAccount),g);self.assertIn((X.freshSale,RDF.type,E.MarketTradingSpecification),g)
  self.assertNotIn((X.crops,RDF.type,E.FinancialInstrument),g);self.assertNotIn((X.freshSale,RDF.type,E.MarketTransaction),g)
  self.assertFalse(list(g.objects(X.freshSale,E.assetSaleAccountFinancialDistressAssessment)))
 def test_liquidity_account_alone_does_not_imply_feedback(self):
  f=Graph();f.add((X.newReview,E.systemicMarketLiquiditySubject,X.newMarket));g=self.inferred(f)
  self.assertIn((X.newReview,RDF.type,E.MarketLiquidityEvaluation),g)
  self.assertFalse(list(g.objects(X.newReview,E.systemicMarketLiquidityFeedbackHypothesis)))
  self.assertFalse(list(g.objects(X.newReview,E.systemicMarketLiquidityAssetSaleAccount)))
  self.assertNotIn((X.newReview,RDF.type,E.Event),g)
 def test_open_schema_and_no_required_evidence(self):
  for typ in (E.SystemicMarketLiquidityAssessment,E.AssetSaleAccount,E.AssetSalePriceFeedbackHypothesis):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
   self.assertTrue(all(isinstance(v,URIRef) for v in self.module.objects(typ,RDFS.subClassOf)))
  for p in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((p,RDF.type,OWL.FunctionalProperty),self.module)
  self.assertIn((E.assetSalePriceFeedbackLiquidityEvaluation,RDFS.range,E.MarketLiquidityEvaluation),self.module)
if __name__=='__main__':unittest.main()
