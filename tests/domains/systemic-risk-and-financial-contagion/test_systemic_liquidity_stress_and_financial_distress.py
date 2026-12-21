from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/systemic-risk-and-financial-contagion/systemic-liquidity-stress-and-financial-distress.ttl'
FIXTURE=ROOT/'tests/fixtures/systemic-risk-and-financial-contagion/liquidity-stress-and-financial-distress-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/systemic-liquidity-stress/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class SystemicLiquidityStressTests(unittest.TestCase):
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
  for term in (E.SystemicRiskAssessment,E.SystemicStressTransmissionHypothesis,E.RiskTransmissionSpecification,E.ScopedMechanismHypothesis,E.FundingLiquidityScenarioSpecification,E.FinancialNetworkLiquidityState,E.EvidenceAssessment,E.SourceVersion,E.Proposition,E.Context):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
  for prop in (E.systemicRiskAssessmentProposition,E.systemicStressTransmissionProposition):self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure,str(prop))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_selected_rdfs_generalisation(self):
  g=self.inferred(self.fixture)
  for typ in (E.FundingStressTransmissionHypothesis,E.SystemicStressTransmissionHypothesis,E.RiskTransmissionSpecification,E.ScopedMechanismHypothesis,E.InformationContent):self.assertIn((X.fundingPathway,RDF.type,typ),g)
  for node,typ in ((X.distressReview,E.FinancialDistressAssessment),(X.liquidityReview,E.SystemicLiquidityStressAssessment),(X.liquidityReview,E.SystemicRiskAssessment),(X.scenario,E.FundingLiquidityScenarioSpecification),(X.networkState,E.FinancialNetworkLiquidityState),(X.evidence,E.EvidenceAssessment),(X.source,E.SourceVersion)):self.assertIn((node,RDF.type,typ),g)
  for triple in ((X.fundingPathway,E.riskTransmissionFrom,X.fund),(X.fundingPathway,E.riskTransmissionTo,X.bank),(X.fundingPathway,E.systemicStressTransmissionProposition,X.transmissionClaim),(X.liquidityReview,E.systemicRiskAssessmentProposition,X.liquidityClaim)):self.assertIn(triple,g)
 def test_distress_and_liquidity_descriptions_do_not_assert_events(self):
  g=self.inferred(self.fixture)
  for node in (X.distressReview,X.liquidityReview,X.scenario,X.networkState,X.fundingPathway,X.distressClaim,X.transmissionClaim):
   for typ in (E.Event,E.PaymentActivity,E.FinancialLossEvent,E.EconomicActivity):self.assertNotIn((node,RDF.type,typ),g)
  self.assertNotIn((X.fund,RDF.type,E.Bank),g)
  self.assertNotIn((X.bank,E.riskTransmissionTo,X.fund),g)
 def test_unseen_nonbank_funding_case_generalises(self):
  f=Graph();f.add((X.newPathway,E.fundingStressTransmissionProposition,X.newClaim));f.add((X.newPathway,E.systemicStressTransmissionRecipient,X.publicService));g=self.inferred(f)
  for typ in (E.SystemicStressTransmissionHypothesis,E.RiskTransmissionSpecification,E.ScopedMechanismHypothesis):self.assertIn((X.newPathway,RDF.type,typ),g)
  self.assertIn((X.newPathway,E.riskTransmissionTo,X.publicService),g)
  self.assertNotIn((X.publicService,RDF.type,E.Bank),g);self.assertNotIn((X.newPathway,RDF.type,E.Event),g)
  self.assertFalse(list(g.objects(X.newPathway,E.fundingStressTransmissionLiquidityScenario)))
 def test_distress_alone_does_not_imply_network_or_funding_crisis(self):
  f=Graph();f.add((X.unseenReview,E.financialDistressAssessmentSubject,X.household));g=self.inferred(f)
  self.assertIn((X.unseenReview,RDF.type,E.FinancialDistressAssessment),g)
  self.assertNotIn((X.unseenReview,RDF.type,E.SystemicLiquidityStressAssessment),g)
  self.assertFalse(list(g.objects(X.unseenReview,E.financialDistressAssessmentLiquidityScenario)))
  self.assertNotIn((X.unseenReview,RDF.type,E.PaymentActivity),g)
 def test_open_schema_without_required_scenario(self):
  for typ in (E.FinancialDistressAssessment,E.SystemicLiquidityStressAssessment,E.FundingStressTransmissionHypothesis):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
   self.assertTrue(all(isinstance(v,URIRef) for v in self.module.objects(typ,RDFS.subClassOf)))
  for p in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((p,RDF.type,OWL.FunctionalProperty),self.module)
  self.assertIn((E.systemicLiquidityStressAssessmentNetworkLiquidityState,RDFS.range,E.FinancialNetworkLiquidityState),self.module)
if __name__=='__main__':unittest.main()
