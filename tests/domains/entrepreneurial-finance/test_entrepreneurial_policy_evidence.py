from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/entrepreneurial-finance/entrepreneurial-finance-policy-evidence.ttl'
FIXTURE=ROOT/'tests/fixtures/entrepreneurial-finance/policy-evidence-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/entrepreneurial-policy/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class EntrepreneurialPolicyEvidenceTests(unittest.TestCase):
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
  for iri in ('ontology/domains/entrepreneurial-finance-ecosystems-access','ontology/domains/public-economics/public-finance-arrangements'):self.assertIn(E[iri],seen)
  for typ in (E.InstitutionalRule,E.PublicFinanceArrangementSpecification,E.EntrepreneurialFinanceAccessAssessment,E.EntrepreneurialOutcomeAccount,E.EconomicMechanismRecord):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_accounts_generalise_without_events_or_rights(self):
  for typ in (E.EntrepreneurialFinancePolicyAccount,E.EntrepreneurialFinancePolicyAssessment,E.EntrepreneurialFinanceResearchAccount):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.EntrepreneurialFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for forbidden in (E.Event,E.InvestmentActivity,E.PaymentActivity,E.EconomicRight):self.assertNotIn(forbidden,supers)
 def test_subject_property_generalises(self):
  self.assertIn((E.entrepreneurialPolicyAssessmentSubject,RDFS.subPropertyOf,E.entrepreneurialFinanceSubject),self.all)
  self.assertIn((X.assessment,E.entrepreneurialPolicyAssessmentSubject,X.programme),self.fixture)
 def test_policy_and_outcome_descriptions_remain_distinct(self):
  for prop,node in ((E.entrepreneurialPolicyAssessmentPolicyAccount,X.policy),(E.entrepreneurialPolicyAssessmentAccessAssessment,X.access),(E.entrepreneurialPolicyAssessmentOutcomeAccount,X.outcome)):
   self.assertIn((X.assessment,prop,node),self.fixture);self.assertNotIn((X.assessment,OWL.sameAs,node),self.fixture)
  for node in (X.assessment,X.policy,X.claim,X.outcome):
   for typ in (E.Event,E.PaymentActivity,E.EconomicRight):self.assertNotIn((node,RDF.type,typ),self.fixture)
 def test_existing_vocabulary_ranges(self):
  for prop,typ in ((E.entrepreneurialPolicyInstitutionalRule,E.InstitutionalRule),(E.entrepreneurialPolicyPublicFinanceArrangement,E.PublicFinanceArrangementSpecification),(E.entrepreneurialResearchMechanismRecord,E.EconomicMechanismRecord)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
