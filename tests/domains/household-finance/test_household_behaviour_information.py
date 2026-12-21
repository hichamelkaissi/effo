from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/household-finance/household-finance-behaviour-information.ttl'
FIXTURE=ROOT/'tests/fixtures/household-finance/behaviour-information-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/household-financial-behaviour/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HouseholdBehaviourInformationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index:raise AssertionError(f'duplicate ontology IRI: {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure_and_existing_vocabulary(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology));seen=set();closure=Graph()
  while pending:
   h=pending.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved {h}');seen.add(h);closure+=self.index[h];pending.extend(self.index[h].objects(h,OWL.imports))
  self.assertIn(E['ontology/domains/household-finance-insurance-retirement'],seen)
  for typ in (E.DecisionSituation,E.PreferenceRelationRecord,E.BeliefRecord,E.EconomicExpectationRecord,E.ObservedChoiceRecord,E.BehaviouralAssumptionRecord):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_documentation_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_descriptions_generalise_without_becoming_actions(self):
  for typ in (E.HouseholdFinancialBehaviourAccount,E.HouseholdFinancialInformationAccount,E.HouseholdFinancialUnderstandingAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.HouseholdFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for other in (E.PaymentActivity,E.InvestmentActivity,E.EconomicAgent):self.assertNotIn(other,supers)
  self.assertIn(E.HouseholdFinancialAssessment,set(self.all.transitive_objects(E.HouseholdFinancialUnderstandingAssessment,RDFS.subClassOf)))
 def test_behaviour_decision_link_generalises(self):
  self.assertIn((E.householdBehaviourDecisionSituation,RDFS.subPropertyOf,E.householdFinanceDecisionSituation),self.all)
  self.assertIn((X.firstAccount,E.householdBehaviourDecisionSituation,X.decision),self.fixture)
  self.assertNotIn((X.firstAccount,RDF.type,E.InvestmentActivity),self.fixture)
 def test_alternative_accounts_keep_contexts_and_claims_separate(self):
  self.assertEqual(self.fixture.value(X.firstAccount,E.householdFinanceAccountSubject),self.fixture.value(X.secondAccount,E.householdFinanceAccountSubject))
  self.assertNotEqual(self.fixture.value(X.firstAccount,E.householdFinanceAccountContext),self.fixture.value(X.secondAccount,E.householdFinanceAccountContext))
  self.assertNotIn((X.assumption,RDF.type,E.ObservedChoiceRecord),self.fixture)
  self.assertNotIn((X.information,OWL.sameAs,X.understanding),self.fixture)
 def test_existing_record_ranges(self):
  for prop,typ in ((E.householdBehaviourPreferenceRecord,E.PreferenceRelationRecord),(E.householdBehaviourBeliefRecord,E.BeliefRecord),(E.householdBehaviourExpectationRecord,E.EconomicExpectationRecord),(E.householdBehaviourChoiceRecord,E.ObservedChoiceRecord),(E.householdBehaviourAssumptionRecord,E.BehaviouralAssumptionRecord)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
