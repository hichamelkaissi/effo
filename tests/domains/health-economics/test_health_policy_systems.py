from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/health-economics/health-economics-policy-systems.ttl'
FIXTURE=ROOT/'tests/fixtures/health-economics/policy-systems-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/health-system-policy/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HealthPolicySystemsTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={}; cls.index={}; cls.all=Graph()
  for path in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(path); cls.files[path]=g; cls.all+=g
   for head in g.subjects(RDF.type,OWL.Ontology):
    if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
    cls.index[head]=g
  cls.module=cls.files[MODULE]; cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology)); seen=set()
  while pending:
   head=pending.pop()
   if head in seen: continue
   self.assertIn(head,self.index); seen.add(head); pending.extend(self.index[head].objects(head,OWL.imports))
  self.assertIn(E['ontology/domains/health-economics-population-equity'],seen)
  for typ in (E.HealthFinancingAccount,E.HealthWorkforceAccount,E.HealthTechnologyAccount,E.PopulationHealthAssessment,E.HealthEconomicAssessment,E.EvidenceAssessment): self.assertIn((typ,RDF.type,OWL.Class),self.all)
 def test_unique_documented_names(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label))); self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for path,g in self.files.items():
     if path!=MODULE: self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {path}')
 def test_descriptions_do_not_become_events(self):
  for typ in (E.HealthPolicyAccount,E.HealthSystemAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf)); self.assertIn(E.InformationContent,supers)
   for forbidden in (E.HealthcareIntervention,E.PaymentActivity,E.EconomicRight): self.assertNotIn(forbidden,supers)
 def test_subclasses_enable_cross_domain_connections(self):
  for child,parent in ((E.HealthWorkforceSupplyAssessment,E.HealthWorkforceAccount),(E.HealthEquityAssessment,E.PopulationHealthAssessment),(E.HealthEconomicEvaluation,E.HealthEconomicAssessment)):
   self.assertIn(parent,set(self.all.transitive_objects(child,RDFS.subClassOf)))
  for prop,typ in ((E.healthSystemWorkforceAccount,E.HealthWorkforceAccount),(E.healthSystemPopulationAssessment,E.PopulationHealthAssessment),(E.healthSystemEconomicAssessment,E.HealthEconomicAssessment)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
 def test_fictional_policy_and_claim_remain_distinct(self):
  self.assertIn((X.systemAssessment,E.healthSystemPolicyAccount,X.policy),self.fixture)
  self.assertIn((X.systemAssessment,E.healthSystemAssessmentProposition,X.claim),self.fixture)
  self.assertNotIn((X.policy,OWL.sameAs,X.systemAssessment),self.fixture)
  self.assertNotIn((X.claim,RDF.type,E.HealthcareIntervention),self.fixture)
if __name__=='__main__': unittest.main()
