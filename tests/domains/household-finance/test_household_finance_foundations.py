from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/household-finance/household-finance-foundations.ttl'
FIXTURE=ROOT/'tests/fixtures/household-finance/foundations-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/household-finance/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HouseholdFinanceFoundationsTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={}; cls.index={}; cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p); cls.files[p]=g; cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index: raise AssertionError(f'duplicate ontology IRI: {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE]; cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure_and_existing_classes(self):
  todo=list(self.module.subjects(RDF.type,OWL.Ontology)); seen=set(); closure=Graph()
  while todo:
   head=todo.pop()
   if head in seen: continue
   self.assertIn(head,self.index,f'unresolved {head}'); seen.add(head); closure+=self.index[head]; todo.extend(self.index[head].objects(head,OWL.imports))
  for typ in (E.Household,E.RepresentativeHousehold,E.FinancialPosition,E.DecisionSituation,E.EvidenceAssessment,E.SourceVersion,E.Proposition,E.Context,E.Entity,E.InformationContent): self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_new_names_are_documented_and_unique(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label))); self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE: self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_account_subclasses_support_generalisation(self):
  for typ in (E.HouseholdResourceAccount,E.HouseholdFinancialPositionAccount,E.HouseholdFinancialAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf))
   self.assertIn(E.HouseholdFinanceAccount,supers); self.assertIn(E.InformationContent,supers)
   for other in (E.Household,E.FinancialPosition,E.PaymentActivity): self.assertNotIn(other,supers)
 def test_representative_does_not_become_actual_household(self):
  self.assertIn((X.modelAccount,E.householdFinanceAccountSubject,X.representative),self.fixture)
  self.assertNotIn(E.Household,set(self.all.transitive_objects(E.RepresentativeHousehold,RDFS.subClassOf)))
  self.assertEqual(list(self.module.objects(E.householdFinanceAccountSubject,RDFS.range)),[E.Entity])
  self.assertNotIn((X.representative,RDF.type,E.Household),self.fixture)
 def test_descriptions_and_claims_remain_separate(self):
  self.assertIn((X.reportedAssessment,E.householdFinancePositionAccount,X.positionDescription),self.fixture)
  self.assertNotIn((X.positionDescription,RDF.type,E.FinancialPosition),self.fixture)
  self.assertNotIn((X.claim,RDF.type,E.PaymentActivity),self.fixture)
  self.assertNotIn((X.household,OWL.sameAs,X.representative),self.fixture)
 def test_existing_decision_and_position_ranges(self):
  self.assertEqual(list(self.module.objects(E.householdFinanceRelatedFinancialPosition,RDFS.range)),[E.FinancialPosition])
  self.assertEqual(list(self.module.objects(E.householdFinanceDecisionSituation,RDFS.range)),[E.DecisionSituation])
if __name__=='__main__': unittest.main()
