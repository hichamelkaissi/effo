from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/household-finance/household-finance-borrowing-debt.ttl'
FIXTURE=ROOT/'tests/fixtures/household-finance/borrowing-debt-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/household-borrowing/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HouseholdBorrowingDebtTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for head in g.subjects(RDF.type,OWL.Ontology):
    if head in cls.index:raise AssertionError(f'duplicate ontology IRI: {head}')
    cls.index[head]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure_and_reused_types(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology));seen=set();closure=Graph()
  while pending:
   h=pending.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved {h}');seen.add(h);closure+=self.index[h];pending.extend(self.index[h].objects(h,OWL.imports))
  self.assertIn(E['ontology/domains/household-finance-saving-investment'],seen)
  for typ in (E.DebtInstrument,E.FinancialLiabilityPosition,E.EconomicObligation,E.ContractualCashFlow,E.HouseholdBudgetAccount):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_documentation_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_descriptions_are_not_actual_events_or_obligations(self):
  for typ in (E.HouseholdBorrowingAccount,E.HouseholdDebtAccount,E.HouseholdRepaymentAccount,E.HouseholdCreditAffordabilityAssessment,E.HouseholdArrearsAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf))
   self.assertIn(E.HouseholdFinanceAccount,supers)
   for other in (E.PaymentActivity,E.EconomicObligation,E.FinancialPosition):self.assertNotIn(other,supers)
  for node in (X.borrowing,X.debt,X.repayment,X.affordability,X.arrears,X.claim):
   for typ in (E.PaymentActivity,E.EconomicObligation,E.FinancialPosition):self.assertNotIn((node,RDF.type,typ),self.fixture)
 def test_debt_and_position_property_generalisation(self):
  self.assertIn(E.HouseholdFinancialPositionAccount,set(self.all.transitive_objects(E.HouseholdDebtAccount,RDFS.subClassOf)))
  self.assertIn((E.householdBorrowingDebtAccount,RDFS.subPropertyOf,E.householdFinancePositionAccount),self.all)
  self.assertIn((E.householdDebtFinancialLiabilityPosition,RDFS.subPropertyOf,E.householdFinanceRelatedFinancialPosition),self.all)
  self.assertIn((X.borrowing,E.householdBorrowingDebtAccount,X.debt),self.fixture)
 def test_affordability_and_arrears_are_separate(self):
  self.assertIn((X.affordability,E.householdCreditAffordabilityBudget,X.budget),self.fixture)
  self.assertIn((X.arrears,E.householdArrearsRepaymentAccount,X.repayment),self.fixture)
  self.assertNotIn((X.affordability,OWL.sameAs,X.arrears),self.fixture)
  self.assertFalse(list(self.fixture.objects(X.debt,E.householdDebtObligation)))
 def test_explicit_identified_vocabulary_ranges(self):
  for prop,typ in ((E.householdBorrowingDebtInstrument,E.DebtInstrument),(E.householdDebtFinancialLiabilityPosition,E.FinancialLiabilityPosition),(E.householdDebtObligation,E.EconomicObligation),(E.householdRepaymentContractualCashFlow,E.ContractualCashFlow)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
