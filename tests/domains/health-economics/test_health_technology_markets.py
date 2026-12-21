from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/health-economics/health-economics-technology-markets.ttl'
FIXTURE=ROOT/'tests/fixtures/health-economics/technology-market-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/health-technology-market/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HealthTechnologyMarketTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={}; cls.index={}; cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p); cls.files[p]=g; cls.all+=g
   for head in g.subjects(RDF.type,OWL.Ontology):
    if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
    cls.index[head]=g
  cls.module=cls.files[MODULE]; cls.fixture=Graph().parse(FIXTURE)
 def test_imports_resolve(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology)); seen=set()
  while pending:
   head=pending.pop()
   if head in seen: continue
   self.assertIn(head,self.index); seen.add(head); pending.extend(self.index[head].objects(head,OWL.imports))
  self.assertIn(E['ontology/domains/health-economics-workforce'],seen)
  for typ in (E.HealthEconomicEvaluation,E.HealthFinancingAccount,E.EvidenceAssessment): self.assertIn((typ,RDF.type,OWL.Class),self.all)
 def test_unique_documented_names(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label))); self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for path,g in self.files.items():
     if path!=MODULE: self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {path}')
 def test_accounts_are_descriptions(self):
  for typ in (E.HealthTechnologyAccount,E.HealthTechnologyMarketAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf)); self.assertIn(E.InformationContent,supers)
   for forbidden in (E.HealthcareIntervention,E.PaymentActivity,E.EconomicRight): self.assertNotIn(forbidden,supers)
 def test_links_reuse_evaluation_and_financing(self):
  for prop,typ in ((E.healthTechnologyMarketTechnologyAccount,E.HealthTechnologyAccount),(E.healthTechnologyMarketEconomicEvaluation,E.HealthEconomicEvaluation),(E.healthTechnologyMarketFinancingAccount,E.HealthFinancingAccount)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
  self.assertIn((X.assessment,E.healthTechnologyMarketEconomicEvaluation,X.evaluation),self.fixture)
 def test_fictional_claim_not_treated_as_an_event(self):
  self.assertIn((X.assessment,E.healthTechnologyMarketProposition,X.claim),self.fixture)
  self.assertNotIn((X.claim,RDF.type,E.HealthcareIntervention),self.fixture)
  self.assertNotIn((X.technologyDescription,OWL.sameAs,X.technology),self.fixture)
if __name__=='__main__': unittest.main()
