from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/entrepreneurial-finance/entrepreneurial-finance-funding-over-time.ttl'
FIXTURE=ROOT/'tests/fixtures/entrepreneurial-finance/funding-over-time-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/entrepreneurial-financing-time/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class EntrepreneurialFundingOverTimeTests(unittest.TestCase):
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
  self.assertIn(E['ontology/domains/entrepreneurial-finance-contracts-governance'],seen)
  for typ in (E.EntrepreneurialFinanceAccount,E.EntrepreneurialInvestmentAccount,E.EntrepreneurialFundingArrangementAccount,E.TemporalContext,E.Proposition):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_accounts_generalise_without_actual_events(self):
  for typ in (E.EntrepreneurialFundingRoundAccount,E.EntrepreneurialFinancingMilestoneAccount,E.EntrepreneurialFollowOnInvestmentAccount,E.EntrepreneurialFinancingChangeAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.EntrepreneurialFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for forbidden in (E.InvestmentActivity,E.PaymentActivity,E.Event,E.EconomicAgreement):self.assertNotIn(forbidden,supers)
  self.assertIn(E.EntrepreneurialInvestmentAccount,set(self.all.transitive_objects(E.EntrepreneurialFollowOnInvestmentAccount,RDFS.subClassOf)))
 def test_specialised_properties_generalise(self):
  for child,parent in ((E.entrepreneurialFinancingMilestoneProposition,E.entrepreneurialFinanceProposition),(E.entrepreneurialFinancingReferencePeriod,E.entrepreneurialFinanceContext)):
   self.assertIn((child,RDFS.subPropertyOf,parent),self.all)
  self.assertIn((X.milestone,E.entrepreneurialFinancingMilestoneProposition,X.claim),self.fixture)
 def test_directional_descriptions_do_not_assert_occurred_events(self):
  self.assertIn((X.followOn,E.entrepreneurialFollowOnPriorInvestment,X.priorInvestment),self.fixture)
  self.assertNotIn((X.priorInvestment,E.entrepreneurialFollowOnPriorInvestment,X.followOn),self.fixture)
  self.assertIn((X.changeAssessment,E.entrepreneurialFinancingChangeEarlierArrangement,X.earlier),self.fixture)
  self.assertIn((X.changeAssessment,E.entrepreneurialFinancingChangeLaterArrangement,X.later),self.fixture)
  for node in (X.round,X.milestone,X.followOn,X.priorInvestment,X.claim):
   for typ in (E.InvestmentActivity,E.PaymentActivity,E.Event):self.assertNotIn((node,RDF.type,typ),self.fixture)
 def test_no_fixed_sequence_or_identity_constraints(self):
  for prop in (E.entrepreneurialFollowOnPriorInvestment,E.entrepreneurialFinancingChangeEarlierArrangement,E.entrepreneurialFinancingChangeLaterArrangement):
   self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module);self.assertNotIn((prop,RDF.type,OWL.TransitiveProperty),self.module)
  self.assertNotIn((X.earlier,OWL.differentFrom,X.later),self.fixture)
if __name__=='__main__':unittest.main()
