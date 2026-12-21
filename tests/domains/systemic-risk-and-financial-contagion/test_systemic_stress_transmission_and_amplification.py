from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/systemic-risk-and-financial-contagion/systemic-stress-transmission-and-amplification.ttl'
FIXTURE=ROOT/'tests/fixtures/systemic-risk-and-financial-contagion/transmission-and-amplification-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/systemic-transmission/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class SystemicTransmissionTests(unittest.TestCase):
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
 def test_import_closure_and_reuse(self):
  heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
  versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
  todo=heads[:];seen=set();closure=Graph()
  while todo:
   h=todo.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved import {h}');seen.add(h);closure+=self.index[h];todo.extend(self.index[h].objects(h,OWL.imports))
  for term in (E.RiskTransmissionSpecification,E.ScopedMechanismHypothesis,E.DisturbanceDescription,E.SystemicRiskAssessment,E.SystemicVulnerabilityAssessment,E.SharedExposureAccount,E.SystemicInterdependenceAccount,E.FinancialNetworkStressTransmissionHypothesis,E.FinancialContagionAssessment,E.Proposition):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
  for prop in (E.riskTransmissionFrom,E.riskTransmissionTo,E.scopedMechanismHypothesisPremise,E.financialContagionAssessmentTransmissionSpecification):self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure,str(prop))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_selected_rdfs_entailments(self):
  g=self.inferred(self.fixture)
  for typ in (E.SystemicStressTransmissionHypothesis,E.RiskTransmissionSpecification,E.ScopedMechanismHypothesis,E.InformationContent):self.assertIn((X.pathway,RDF.type,typ),g)
  for node,typ in ((X.contagionReview,E.FinancialContagionAssessment),(X.amplificationReview,E.StressAmplificationAssessment),(X.amplificationReview,E.SystemicRiskAssessment),(X.initial,E.DisturbanceDescription),(X.result,E.DisturbanceDescription),(X.vulnerability,E.SystemicVulnerabilityAssessment),(X.networkHypothesis,E.FinancialNetworkStressTransmissionHypothesis)):self.assertIn((node,RDF.type,typ),g)
  for triple in ((X.pathway,E.riskTransmissionFrom,X.fund),(X.pathway,E.riskTransmissionTo,X.bank),(X.contagionReview,E.financialContagionAssessmentTransmissionSpecification,X.pathway),(X.amplificationReview,E.systemicRiskAssessmentProposition,X.amplificationClaim)):self.assertIn(triple,g)
 def test_neither_mechanisms_nor_descriptions_are_events(self):
  g=self.inferred(self.fixture)
  for node in (X.pathway,X.initial,X.result,X.premise,X.pathwayClaim,X.amplificationReview,X.amplificationClaim):
   for typ in (E.Event,E.EconomicActivity,E.EconomicAgreement):self.assertNotIn((node,RDF.type,typ),g)
  self.assertNotIn((X.bank,E.riskTransmissionTo,X.fund),g)
  self.assertNotIn((X.fund,OWL.differentFrom,X.bank),g)
  self.assertNotIn((X.pathway,RDF.type,E.ContagionTransmissionHypothesis),g)
 def test_unseen_operational_case_generalises(self):
  f=Graph();f.add((X.freshPathway,E.systemicStressTransmissionOrigin,X.softwareProvider));f.add((X.freshPathway,E.systemicStressTransmissionRecipient,X.hospital));g=self.inferred(f)
  self.assertIn((X.freshPathway,RDF.type,E.RiskTransmissionSpecification),g);self.assertIn((X.freshPathway,RDF.type,E.ScopedMechanismHypothesis),g)
  self.assertIn((X.freshPathway,E.riskTransmissionTo,X.hospital),g)
  self.assertNotIn((X.hospital,RDF.type,E.FinancialInstrument),g)
  self.assertNotIn((X.freshPathway,RDF.type,E.Event),g)
  self.assertFalse(list(g.objects(X.freshPathway,E.systemicStressTransmissionNetworkHypothesis)))
 def test_shared_exposure_alone_does_not_imply_transmission(self):
  f=Graph();f.add((X.overlap,E.sharedExposureParticipant,X.institution));f.add((X.overlap,E.sharedExposureReferent,X.asset));g=self.inferred(f)
  self.assertIn((X.overlap,RDF.type,E.SharedExposureAccount),g)
  self.assertNotIn((X.overlap,RDF.type,E.SystemicStressTransmissionHypothesis),g)
  self.assertFalse(list(g.triples((None,E.systemicStressTransmissionSharedExposureAccount,X.overlap))))
 def test_open_schema_and_unconstrained_comparisons(self):
  for typ in (E.SystemicStressTransmissionHypothesis,E.StressAmplificationAssessment):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
   self.assertTrue(all(isinstance(v,URIRef) for v in self.module.objects(typ,RDFS.subClassOf)))
  for p in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((p,RDF.type,OWL.FunctionalProperty),self.module)
  for p in (E.stressAmplificationAssessmentInitialDisturbance,E.stressAmplificationAssessmentResultingDisturbance):self.assertIn((p,RDFS.range,E.DisturbanceDescription),self.module)
if __name__=='__main__':unittest.main()
