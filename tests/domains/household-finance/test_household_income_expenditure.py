from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/household-finance/household-finance-income-expenditure.ttl'
FIXTURE=ROOT/'tests/fixtures/household-finance/income-expenditure-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/household-budget/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HouseholdIncomeExpenditureTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for path in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(path);cls.files[path]=g;cls.all+=g
   for head in g.subjects(RDF.type,OWL.Ontology):
    if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
    cls.index[head]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure_and_existing_types(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology));seen=set();closure=Graph()
  while pending:
   head=pending.pop()
   if head in seen:continue
   self.assertIn(head,self.index,f'unresolved {head}');seen.add(head);closure+=self.index[head];pending.extend(self.index[head].objects(head,OWL.imports))
  self.assertIn(E['ontology/domains/household-finance-foundations'],seen)
  for typ in (E.HouseholdFinanceAccount,E.FlowMeasurement,E.MonetaryMeasurement,E.ContractualCashFlow):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_documentation_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_accounts_generalise_without_becoming_payments(self):
  for typ in (E.HouseholdIncomeAccount,E.HouseholdExpenditureAccount,E.HouseholdCashFlowAccount,E.HouseholdBudgetAccount):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf))
   self.assertIn(E.HouseholdFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   self.assertNotIn(E.PaymentActivity,supers);self.assertNotIn(E.ContractualCashFlow,supers)
  self.assertNotIn(E.HouseholdCashFlowAccount,set(self.all.transitive_objects(E.HouseholdIncomeAccount,RDFS.subClassOf)))
 def test_measurement_property_generalisation(self):
  self.assertIn((E.householdFinanceFlowMeasurement,RDFS.subPropertyOf,E.householdFinanceMonetaryMeasurement),self.all)
  self.assertIn(E.MonetaryMeasurement,set(self.all.transitive_objects(E.FlowMeasurement,RDFS.subClassOf)))
  self.assertIn((X.income,E.householdFinanceFlowMeasurement,X.incomeMeasure),self.fixture)
 def test_budget_and_flow_descriptions_are_separate(self):
  self.assertIn((X.budget,E.householdBudgetIncomeAccount,X.income),self.fixture)
  self.assertIn((X.budget,E.householdBudgetExpenditureAccount,X.expenditure),self.fixture)
  self.assertIn((X.budget,E.householdBudgetCashFlowAccount,X.cashFlow),self.fixture)
  for node in (X.budget,X.income,X.expenditure,X.cashFlow,X.claim):self.assertNotIn((node,RDF.type,E.PaymentActivity),self.fixture)
  self.assertNotIn((X.income,OWL.sameAs,X.cashFlow),self.fixture)
 def test_optional_contractual_link_has_existing_range(self):
  self.assertEqual(list(self.module.objects(E.householdCashFlowContractualCashFlow,RDFS.range)),[E.ContractualCashFlow])
  self.assertFalse(list(self.fixture.objects(X.cashFlow,E.householdCashFlowContractualCashFlow)))
if __name__=='__main__':unittest.main()
