from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/entrepreneurial-finance/entrepreneurial-finance-contracts-governance.ttl'
FIXTURE=ROOT/'tests/fixtures/entrepreneurial-finance/contracts-governance-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/entrepreneurial-governance/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class EntrepreneurialContractsGovernanceTests(unittest.TestCase):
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
  self.assertIn(E['ontology/domains/entrepreneurial-finance-investment-valuation'],seen)
  for typ in (E.InstrumentTerms,E.EconomicAgreement,E.EconomicRight,E.EconomicObligation,E.InstitutionalRule):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_descriptions_generalise_without_agreements_or_rights(self):
  for typ in (E.EntrepreneurialFinancingTermsAccount,E.EntrepreneurialGovernanceAccount,E.EntrepreneurialFinancingRelationshipAccount,E.EntrepreneurialFinancingTermsAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.EntrepreneurialFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for forbidden in (E.EconomicAgreement,E.EconomicRight,E.EconomicObligation,E.PaymentActivity):self.assertNotIn(forbidden,supers)
 def test_participant_relation_generalises(self):
  self.assertIn((E.entrepreneurialRelationshipParticipant,RDFS.subPropertyOf,E.entrepreneurialFinanceSubject),self.all)
  self.assertEqual(set(self.fixture.objects(X.relationship,E.entrepreneurialRelationshipParticipant)),{X.founder,X.investor})
  self.assertNotIn((X.founder,OWL.differentFrom,X.investor),self.fixture)
 def test_described_terms_do_not_establish_contract_or_rights(self):
  self.assertIn((X.assessment,E.entrepreneurialTermsAssessmentTermsAccount,X.terms),self.fixture)
  for node in (X.terms,X.governance,X.arrangement,X.claim):
   for typ in (E.EconomicAgreement,E.EconomicRight,E.EconomicObligation,E.PaymentActivity):self.assertNotIn((node,RDF.type,typ),self.fixture)
  self.assertFalse(list(self.fixture.objects(X.terms,E.entrepreneurialTermsAgreement)))
 def test_existing_vocabulary_ranges(self):
  for prop,typ in ((E.entrepreneurialTermsInstrumentTerms,E.InstrumentTerms),(E.entrepreneurialTermsAgreement,E.EconomicAgreement),(E.entrepreneurialGovernanceRight,E.EconomicRight),(E.entrepreneurialTermsObligation,E.EconomicObligation)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
