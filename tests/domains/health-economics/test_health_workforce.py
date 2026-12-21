from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/health-economics/health-economics-workforce.ttl'
FIXTURE = ROOT / 'tests/fixtures/health-economics/workforce-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/health-workforce/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
class HealthWorkforceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files = {}; cls.index = {}; cls.all = Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g = Graph().parse(p); cls.files[p] = g; cls.all += g
   for head in g.subjects(RDF.type, OWL.Ontology):
    if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
    cls.index[head] = g
  cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE)
 def test_import_closure(self):
  todo=list(self.module.subjects(RDF.type, OWL.Ontology)); seen=set()
  while todo:
   h=todo.pop()
   if h in seen: continue
   self.assertIn(h,self.index); seen.add(h); todo.extend(self.index[h].objects(h,OWL.imports))
  self.assertIn(E['ontology/domains/health-economics-financing-insurance'],seen)
  for typ in (E.HealthFinancingAccount,E.HealthServiceAccount,E.EvidenceAssessment): self.assertIn((typ,RDF.type,OWL.Class),self.all)
 def test_names_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label))); self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p != MODULE: self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_assessments_are_information_not_events(self):
  for typ in (E.HealthWorkforceSupplyAssessment,E.HealthWorkforceDemandAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf))
   self.assertIn(E.HealthWorkforceAccount,supers); self.assertIn(E.InformationContent,supers)
   self.assertNotIn(E.HealthcareIntervention,supers); self.assertNotIn(E.PaymentActivity,supers)
  self.assertNotIn((E.HealthWorkforceSupplyAssessment,OWL.disjointWith,E.HealthWorkforceDemandAssessment),self.all)
 def test_separate_contextual_examples(self):
  self.assertIn((X.supply,E.healthWorkforceServiceAccount,X.service),self.fixture)
  self.assertIn((X.demand,E.healthWorkforceFinancingAccount,X.financing),self.fixture)
  self.assertNotIn((X.supply,OWL.sameAs,X.demand),self.fixture)
  self.assertNotIn((X.claim,RDF.type,E.HealthcareIntervention),self.fixture)
 def test_ranges_use_existing_vocabulary(self):
  for prop,typ in ((E.healthWorkforceServiceAccount,E.HealthServiceAccount),(E.healthWorkforceFinancingAccount,E.HealthFinancingAccount),(E.healthWorkforceAccountContext,E.Context),(E.healthWorkforceAccountProposition,E.Proposition)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__ == '__main__': unittest.main()
