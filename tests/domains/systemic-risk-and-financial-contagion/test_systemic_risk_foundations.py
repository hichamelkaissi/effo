from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/systemic-risk-and-financial-contagion/systemic-risk-and-financial-contagion-foundations.ttl'
FIXTURE=ROOT/'tests/fixtures/systemic-risk-and-financial-contagion/foundations-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/systemic-risk/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class SystemicRiskFoundationsTests(unittest.TestCase):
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
 def test_import_closure_and_existing_terms(self):
  heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
  versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
  todo=heads[:];seen=set();closure=Graph()
  while todo:
   h=todo.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved import {h}');seen.add(h);closure+=self.index[h];todo.extend(self.index[h].objects(h,OWL.imports))
  for term in (E.RiskSituationSpecification,E.RiskTransmissionSpecification,E.FinancialNetworkSnapshot,E.EvidenceAssessment,E.Proposition,E.Context,E.SourceVersion):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
  for term in (E.riskSubject,E.riskDriver,E.riskAssessment,E.riskSource):self.assertIn((term,RDF.type,OWL.ObjectProperty),closure,str(term))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    name=str(term).removeprefix(str(E));self.assertRegex(name,r'^[A-Za-z]+$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)),name);self.assertTrue(list(self.module.objects(term,RDFS.comment)),name)
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_generalises_to_existing_risk_vocabulary(self):
  g=self.inferred(self.fixture)
  for typ in (E.SystemicRiskSituationSpecification,E.RiskSituationSpecification,E.InformationContent):self.assertIn((X.risk,RDF.type,typ),g)
  for prop,obj in ((E.riskSubject,X.financialSystem),(E.riskDriver,X.commonExposure),(E.riskAssessment,X.evidenceReview),(E.riskSource,X.paper)):self.assertIn((X.risk,prop,obj),g)
  for node,typ in ((X.network,E.FinancialNetworkSnapshot),(X.pathway,E.RiskTransmissionSpecification),(X.assessment,E.SystemicRiskAssessment),(X.contagionAssessment,E.FinancialContagionAssessment)):self.assertIn((node,RDF.type,typ),g)
 def test_claims_remain_distinct_from_actual_events(self):
  g=self.inferred(self.fixture)
  for node in (X.risk,X.pathway,X.contagionAssessment,X.riskClaim,X.contagionClaim):
   for typ in (E.Event,E.EconomicActivity,E.EconomicAgreement,E.EnvironmentalRelease):self.assertNotIn((node,RDF.type,typ),g)
  self.assertNotIn((X.financialSystem,E.riskTransmissionTo,X.provider),g)
  self.assertNotIn((X.commonExposure,RDF.type,E.FinancialNetworkSnapshot),g)
 def test_unseen_nonbank_risk_needs_no_contagion(self):
  f=Graph();f.add((X.newRisk,E.systemicRiskSubject,X.paymentSystem));f.add((X.newRisk,E.systemicRiskDriver,X.sharedProvider));g=self.inferred(f)
  self.assertIn((X.newRisk,RDF.type,E.RiskSituationSpecification),g)
  self.assertIn((X.newRisk,E.riskDriver,X.sharedProvider),g)
  self.assertFalse(list(g.objects(X.newRisk,E.systemicRiskTransmissionSpecification)))
  self.assertFalse(list(g.objects(X.newRisk,E.systemicRiskNetworkSnapshot)))
  self.assertNotIn((X.newRisk,RDF.type,E.Event),g)
 def test_network_and_pathway_remain_independent(self):
  f=Graph();f.add((X.unseenRisk,E.systemicRiskNetworkSnapshot,X.unseenNetwork));g=self.inferred(f)
  self.assertIn((X.unseenNetwork,RDF.type,E.FinancialNetworkSnapshot),g)
  self.assertFalse(list(g.objects(X.unseenRisk,E.systemicRiskTransmissionSpecification)))
  self.assertNotIn((X.unseenNetwork,RDF.type,E.RiskTransmissionSpecification),g)
 def test_open_schema_and_optional_associations(self):
  for typ in (E.SystemicRiskSituationSpecification,E.SystemicRiskAssessment,E.FinancialContagionAssessment):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
   self.assertFalse(any(isinstance(c,URIRef) is False for c in self.module.objects(typ,RDFS.subClassOf)))
  for p in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((p,RDF.type,OWL.FunctionalProperty),self.module)
  self.assertIn((E.systemicRiskTransmissionSpecification,RDFS.range,E.RiskTransmissionSpecification),self.module)
if __name__=='__main__':unittest.main()
