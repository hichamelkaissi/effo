from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/entrepreneurial-finance/entrepreneurial-finance-funding-sources.ttl'
FIXTURE=ROOT/'tests/fixtures/entrepreneurial-finance/funding-sources-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/entrepreneurial-funding/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class EntrepreneurialFundingSourceTests(unittest.TestCase):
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
  self.assertIn(E['ontology/domains/entrepreneurial-finance-foundations'],seen)
  for typ in (E.EntrepreneurialFinanceAccount,E.EntrepreneurialFinancingNeedAssessment,E.FinancialInstrument,E.DecisionSituation):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_accounts_generalise_without_becoming_transactions(self):
  for typ in (E.EntrepreneurialFundingSourceAccount,E.EntrepreneurialFundingArrangementAccount,E.EntrepreneurialFundingSourceAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.EntrepreneurialFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for forbidden in (E.InvestmentActivity,E.PaymentActivity,E.EconomicAgreement,E.FinancialInstrument):self.assertNotIn(forbidden,supers)
 def test_specialised_links_support_general_queries(self):
  for child,parent in ((E.entrepreneurialFundingSourceSubject,E.entrepreneurialFinanceSubject),(E.entrepreneurialFundingArrangementDecisionSituation,E.entrepreneurialFinanceDecisionSituation)):
   self.assertIn((child,RDFS.subPropertyOf,parent),self.all)
  self.assertIn((X.founderSource,E.entrepreneurialFundingSourceSubject,X.founder),self.fixture)
 def test_multiple_sources_do_not_establish_transactions_or_identity(self):
  self.assertEqual(set(self.fixture.objects(X.arrangement,E.entrepreneurialFundingArrangementSourceAccount)),{X.founderSource,X.communitySource})
  self.assertNotIn((X.founder,OWL.differentFrom,X.community),self.fixture)
  for node in (X.arrangement,X.assessment,X.founderSource,X.communitySource,X.claim):
   for typ in (E.InvestmentActivity,E.PaymentActivity,E.EconomicAgreement):self.assertNotIn((node,RDF.type,typ),self.fixture)
 def test_instrument_link_is_optional_and_has_existing_range(self):
  self.assertEqual(list(self.module.objects(E.entrepreneurialFundingArrangementInstrument,RDFS.range)),[E.FinancialInstrument])
  self.assertFalse(list(self.fixture.objects(X.arrangement,E.entrepreneurialFundingArrangementInstrument)))
if __name__=='__main__':unittest.main()
