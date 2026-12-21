from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/household-finance/household-finance-saving-investment.ttl'
FIXTURE=ROOT/'tests/fixtures/household-finance/saving-investment-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/household-investment/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HouseholdSavingInvestmentTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for head in g.subjects(RDF.type,OWL.Ontology):
    if head in cls.index:raise AssertionError(f'duplicate ontology IRI: {head}')
    cls.index[head]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure_and_existing_types(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology));seen=set();closure=Graph()
  while pending:
   h=pending.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved {h}');seen.add(h);closure+=self.index[h];pending.extend(self.index[h].objects(h,OWL.imports))
  for iri in ('ontology/domains/household-finance-income-expenditure','ontology/domains/asset-pricing-portfolio'):self.assertIn(E[iri],seen)
  for typ in (E.PortfolioSpecification,E.ReturnSpecification,E.FinancialRiskEstimate,E.StockMeasurement,E.FlowMeasurement):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_documentation_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_descriptions_generalise_without_becoming_events(self):
  for typ in (E.HouseholdSavingAccount,E.HouseholdInvestmentAccount,E.HouseholdPortfolioAccount,E.HouseholdWealthAccount):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf))
   self.assertIn(E.HouseholdFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for other in (E.InvestmentActivity,E.PaymentActivity,E.FinancialPosition):self.assertNotIn(other,supers)
  self.assertIn(E.HouseholdResourceAccount,set(self.all.transitive_objects(E.HouseholdWealthAccount,RDFS.subClassOf)))
 def test_stock_and_flow_generalise_but_remain_distinct(self):
  for prop in (E.householdFinanceStockMeasurement,E.householdFinanceFlowMeasurement):self.assertIn((prop,RDFS.subPropertyOf,E.householdFinanceMonetaryMeasurement),self.all)
  self.assertIn((E.StockMeasurement,OWL.disjointWith,E.FlowMeasurement),self.all)
  self.assertNotIn((X.wealthMeasurement,RDF.type,E.FlowMeasurement),self.fixture)
  self.assertNotIn((X.savingMeasurement,RDF.type,E.StockMeasurement),self.fixture)
 def test_portfolio_and_specification_remain_separate(self):
  self.assertIn((X.portfolio,E.householdPortfolioSpecification,X.composition),self.fixture)
  self.assertNotIn((X.portfolio,OWL.sameAs,X.composition),self.fixture)
  self.assertNotIn((X.investment,RDF.type,E.InvestmentActivity),self.fixture)
  self.assertNotIn((X.positionDescription,RDF.type,E.FinancialPosition),self.fixture)
 def test_existing_vocabulary_ranges(self):
  for prop,typ in ((E.householdPortfolioSpecification,E.PortfolioSpecification),(E.householdInvestmentRiskEstimate,E.FinancialRiskEstimate),(E.householdInvestmentReturnSpecification,E.ReturnSpecification)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
