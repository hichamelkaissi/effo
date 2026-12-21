from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/systemic-risk-and-financial-contagion/systemic-risk-context-transfer.ttl'
FIXTURE=ROOT/'tests/fixtures/systemic-risk-and-financial-contagion/context-transfer-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/systemic-risk-transfer/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class SystemicRiskContextTransferTests(unittest.TestCase):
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
  for term in (E.SystemicRiskAssessment,E.ContextTransferAssessment,E.EvidenceAssessment,E.FundingStressTransmissionHypothesis,E.Context,E.Proposition,E.InformationContent):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
  for prop in (E.transferSourceEntity,E.transferTargetEntity,E.transferSourceContext,E.transferTargetContext,E.transferBridgePremise,E.transferEvaluationClaim,E.systemicRiskAssessmentProposition):self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure,str(prop))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
  self.assertFalse(list(self.module.subjects(RDF.type,OWL.ObjectProperty)));self.assertFalse(list(self.module.subjects(RDF.type,OWL.DatatypeProperty)))
 def test_selected_rdfs_generalisation(self):
  g=self.inferred(self.fixture)
  for typ in (E.SystemicRiskContextTransferAssessment,E.SystemicRiskAssessment,E.ContextTransferAssessment,E.EvidenceAssessment,E.InformationContent):self.assertIn((X.assessment,RDF.type,typ),g)
  for triple in ((X.assessment,E.transferSourceEntity,X.fundingPathway),(X.assessment,E.transferTargetEntity,X.healthSystem),(X.assessment,E.transferBridgePremise,X.bridgeClaim),(X.assessment,E.systemicRiskAssessmentProposition,X.mechanismClaim)):self.assertIn(triple,g)
  self.assertIn((X.fundingPathway,RDF.type,E.SystemicStressTransmissionHypothesis),g)
 def test_transfer_claims_do_not_establish_occurrence_or_application(self):
  g=self.inferred(self.fixture)
  for node in (X.assessment,X.bridgeClaim,X.transferClaim,X.mechanismClaim,X.fundingPathway):
   for typ in (E.Event,E.PaymentActivity,E.FinancialLossEvent,E.MarketTransaction):self.assertNotIn((node,RDF.type,typ),g)
  self.assertNotIn((X.healthSystem,RDF.type,E.Context),g)
  self.assertNotIn((X.assessment,E.applicationPremise,X.bridgeClaim),g)
  self.assertNotIn((X.healthSystem,RDF.type,E.FundingStressTransmissionHypothesis),g)
 def test_unseen_cross_domain_case_generalises(self):
  f=Graph();f.add((X.newReview,RDF.type,E.SystemicRiskContextTransferAssessment));f.add((X.newReview,E.transferSourceEntity,X.bankCase));f.add((X.newReview,E.transferTargetEntity,X.powerGrid));g=self.inferred(f)
  for typ in (E.ContextTransferAssessment,E.SystemicRiskAssessment,E.EvidenceAssessment):self.assertIn((X.newReview,RDF.type,typ),g)
  self.assertIn((X.powerGrid,RDF.type,E.Entity),g);self.assertNotIn((X.powerGrid,RDF.type,E.Bank),g)
  self.assertNotIn((X.newReview,RDF.type,E.Event),g)
 def test_open_schema_and_no_automatic_transfer_result(self):
  typ=E.SystemicRiskContextTransferAssessment
  self.assertEqual(set(self.module.objects(typ,RDFS.subClassOf)),{E.SystemicRiskAssessment,E.ContextTransferAssessment})
  self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
  f=Graph();f.add((X.unfinished,RDF.type,typ));g=self.inferred(f)
  self.assertFalse(list(g.objects(X.unfinished,E.transferEvaluationClaim)))
  self.assertFalse(list(g.objects(X.unfinished,E.transferBridgePremise)))
 def test_context_and_entity_roles_remain_separate(self):
  g=self.inferred(self.fixture)
  self.assertIn((X.assessment,E.transferSourceContext,X.sourceContext),g);self.assertIn((X.assessment,E.transferTargetContext,X.targetContext),g)
  self.assertNotIn((X.sourceContext,RDF.type,E.FundingStressTransmissionHypothesis),g)
  self.assertNotIn((X.healthSystem,RDF.type,E.Context),g)
if __name__=='__main__':unittest.main()
