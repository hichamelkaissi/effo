from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/entrepreneurial-finance/entrepreneurial-finance-ecosystems-access.ttl'
FIXTURE=ROOT/'tests/fixtures/entrepreneurial-finance/ecosystems-access-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/entrepreneurial-ecosystem/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class EntrepreneurialEcosystemsAccessTests(unittest.TestCase):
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
  self.assertIn(E['ontology/domains/entrepreneurial-finance-uncertainty-outcomes'],seen)
  for typ in (E.EntrepreneurialFinanceAccount,E.EntrepreneurialFinancingRelationshipAccount,E.EntrepreneurialFundingSourceAccount,E.InstitutionalRule):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_descriptions_generalise_without_becoming_actors_or_events(self):
  for typ in (E.EntrepreneurialFinanceEcosystemAccount,E.EntrepreneurialFinanceParticipantAccount,E.EntrepreneurialFinanceNetworkAccount,E.EntrepreneurialFinanceAccessAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.EntrepreneurialFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for forbidden in (E.EconomicAgent,E.InvestmentActivity,E.PaymentActivity,E.EconomicAgreement):self.assertNotIn(forbidden,supers)
 def test_specialised_subject_links_generalise(self):
  for prop in (E.entrepreneurialParticipantSubject,E.entrepreneurialAccessSubject):self.assertIn((prop,RDFS.subPropertyOf,E.entrepreneurialFinanceSubject),self.all)
  self.assertIn((X.participant,E.entrepreneurialParticipantSubject,X.intermediary),self.fixture)
  self.assertIn((X.access,E.entrepreneurialAccessSubject,X.venture),self.fixture)
 def test_network_descriptions_do_not_assert_actual_participation(self):
  self.assertIn((X.ecosystem,E.entrepreneurialEcosystemNetworkAccount,X.network),self.fixture)
  self.assertIn((X.network,E.entrepreneurialNetworkRelationshipAccount,X.relationship),self.fixture)
  self.assertNotIn((X.intermediary,RDF.type,E.EconomicAgent),self.fixture)
  for node in (X.ecosystem,X.participant,X.network,X.access,X.claim):
   for typ in (E.InvestmentActivity,E.PaymentActivity,E.EconomicAgreement):self.assertNotIn((node,RDF.type,typ),self.fixture)
 def test_reused_account_and_rule_ranges(self):
  for prop,typ in ((E.entrepreneurialEcosystemInstitutionalRule,E.InstitutionalRule),(E.entrepreneurialAccessFundingSourceAccount,E.EntrepreneurialFundingSourceAccount),(E.entrepreneurialNetworkRelationshipAccount,E.EntrepreneurialFinancingRelationshipAccount)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
