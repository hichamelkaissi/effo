from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/entrepreneurial-finance/entrepreneurial-finance-investment-valuation.ttl'
FIXTURE=ROOT/'tests/fixtures/entrepreneurial-finance/investment-valuation-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/entrepreneurial-valuation/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class EntrepreneurialInvestmentValuationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index:raise AssertionError(f'duplicate ontology IRI: {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_versioned_import_closure_and_existing_types(self):
  heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
  versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
  pending=heads[:];seen=set();closure=Graph()
  while pending:
   h=pending.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved {h}');seen.add(h);closure+=self.index[h];pending.extend(self.index[h].objects(h,OWL.imports))
  self.assertIn(E['ontology/domains/entrepreneurial-finance-funding-sources'],seen)
  for typ in (E.EntrepreneurialFinanceAccount,E.ValuationRecord,E.FinancialPosition,E.AssessmentMethod,E.UncertaintyDescription):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_accounts_generalise_without_events_or_rights(self):
  for typ in (E.EntrepreneurialInvestmentAccount,E.EntrepreneurialValuationAssessment,E.EntrepreneurialOwnershipAccount,E.EntrepreneurialDilutionAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.EntrepreneurialFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for forbidden in (E.InvestmentActivity,E.PaymentActivity,E.OwnershipRight,E.FinancialPosition):self.assertNotIn(forbidden,supers)
 def test_specialised_links_generalise(self):
  for child,parent in ((E.entrepreneurialValuationSubject,E.entrepreneurialFinanceSubject),(E.entrepreneurialOwnershipPosition,E.entrepreneurialFinanceFinancialPosition)):
   self.assertIn((child,RDFS.subPropertyOf,parent),self.all)
  self.assertIn((X.valuation,E.entrepreneurialValuationSubject,X.project),self.fixture)
 def test_valuation_and_ownership_do_not_imply_execution(self):
  self.assertIn((X.investment,E.entrepreneurialInvestmentValuationAssessment,X.valuation),self.fixture)
  self.assertIn((X.dilution,E.entrepreneurialDilutionOwnershipAccount,X.ownership),self.fixture)
  for node in (X.investment,X.valuation,X.ownership,X.dilution,X.claim):
   for typ in (E.InvestmentActivity,E.PaymentActivity,E.OwnershipRight,E.FinancialPosition):self.assertNotIn((node,RDF.type,typ),self.fixture)
  self.assertNotIn((X.investment,OWL.sameAs,X.valuation),self.fixture)
 def test_existing_vocabulary_ranges(self):
  for prop,typ in ((E.entrepreneurialValuationRecord,E.ValuationRecord),(E.entrepreneurialValuationMethod,E.AssessmentMethod),(E.entrepreneurialValuationUncertainty,E.UncertaintyDescription),(E.entrepreneurialOwnershipPosition,E.FinancialPosition)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
