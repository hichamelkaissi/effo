from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/household-finance/household-finance-policy-integration.ttl'
FIXTURE=ROOT/'tests/fixtures/household-finance/policy-integration-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/household-finance-policy/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HouseholdPolicyIntegrationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index:raise AssertionError(f'duplicate ontology IRI: {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure_and_existing_types(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology));seen=set();closure=Graph()
  while pending:
   h=pending.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved {h}');seen.add(h);closure+=self.index[h];pending.extend(self.index[h].objects(h,OWL.imports))
  for iri in ('ontology/domains/household-finance-vulnerability-inclusion','ontology/domains/public-economics/public-finance-arrangements'):self.assertIn(E[iri],seen)
  for typ in (E.InstitutionalRule,E.PublicFinanceArrangementSpecification,E.HouseholdDebtAccount,E.HouseholdFinancialBehaviourAccount,E.HouseholdFinancialInclusionAssessment):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_descriptions_generalise_without_events_or_rights(self):
  for typ in (E.HouseholdFinancePolicyAccount,E.HouseholdFinancePolicyAssessment,E.HouseholdConsumerProtectionAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.HouseholdFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for other in (E.PaymentActivity,E.EconomicObligation,E.EconomicRight):self.assertNotIn(other,supers)
  supers=set(self.all.transitive_objects(E.HouseholdConsumerProtectionAssessment,RDFS.subClassOf))
  self.assertIn(E.HouseholdFinancePolicyAssessment,supers);self.assertIn(E.HouseholdFinancialAssessment,supers)
 def test_debt_link_generalises(self):
  self.assertIn((E.householdPolicyAssessmentDebtAccount,RDFS.subPropertyOf,E.householdFinancePositionAccount),self.all)
  self.assertIn((X.assessment,E.householdPolicyAssessmentDebtAccount,X.debt),self.fixture)
  self.assertNotIn((X.debt,RDF.type,E.FinancialPosition),self.fixture)
 def test_connected_assessments_do_not_equate_to_effects(self):
  for prop,node in ((E.householdPolicyAssessmentPolicyAccount,X.policy),(E.householdPolicyAssessmentBehaviourAccount,X.behaviour),(E.householdPolicyAssessmentDistributionAssessment,X.distribution),(E.householdPolicyAssessmentInclusionAssessment,X.inclusion)):
   self.assertIn((X.assessment,prop,node),self.fixture);self.assertNotIn((X.assessment,OWL.sameAs,node),self.fixture)
  self.assertNotIn((X.claim,RDF.type,E.PaymentActivity),self.fixture)
 def test_existing_policy_vocabulary_ranges(self):
  for prop,typ in ((E.householdPolicyInstitutionalRule,E.InstitutionalRule),(E.householdPolicyPublicFinanceArrangement,E.PublicFinanceArrangementSpecification),(E.householdPolicyAssessmentVulnerabilityAssessment,E.HouseholdFinancialVulnerabilityAssessment)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
