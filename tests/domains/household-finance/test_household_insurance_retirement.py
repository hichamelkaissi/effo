from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/household-finance/household-finance-insurance-retirement.ttl'
FIXTURE=ROOT/'tests/fixtures/household-finance/insurance-retirement-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/household-retirement/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class HouseholdInsuranceRetirementTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index:raise AssertionError(f'duplicate ontology IRI: {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure_and_existing_classes(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology));seen=set();closure=Graph()
  while pending:
   h=pending.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved {h}');seen.add(h);closure+=self.index[h];pending.extend(self.index[h].objects(h,OWL.imports))
  for iri in ('ontology/domains/household-finance-borrowing-debt','ontology/domains/actuarial-finance-insurance-pensions-longevity'):self.assertIn(E[iri],seen)
  for typ in (E.InsuranceArrangementAccount,E.InsuranceCoverageSpecification,E.RetirementProvisionArrangementAccount,E.PensionBenefitSpecification,E.PensionContributionSpecification,E.PensionParticipationAccount,E.LifeCourseStateSpecification):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_documentation_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_accounts_generalise_without_events_or_rights(self):
  for typ in (E.HouseholdInsuranceAccount,E.HouseholdRetirementFinanceAccount,E.HouseholdPensionAccount,E.HouseholdLifeCourseFinanceAccount):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.HouseholdFinanceAccount,supers);self.assertIn(E.InformationContent,supers)
   for other in (E.EconomicAgreement,E.EconomicRight,E.PaymentActivity):self.assertNotIn(other,supers)
  self.assertIn(E.HouseholdRetirementFinanceAccount,set(self.all.transitive_objects(E.HouseholdPensionAccount,RDFS.subClassOf)))
 def test_nonpension_retirement_remains_possible(self):
  self.assertNotIn(E.HouseholdPensionAccount,set(self.all.transitive_objects(E.HouseholdRetirementFinanceAccount,RDFS.subClassOf)))
  self.assertEqual(list(self.module.objects(E.householdLifeCourseRetirementAccount,RDFS.range)),[E.HouseholdRetirementFinanceAccount])
  self.assertIn((X.lifeCourse,E.householdLifeCourseRetirementAccount,X.pension),self.fixture)
 def test_coverage_and_pension_are_descriptions(self):
  self.assertIn((X.insurance,E.householdInsuranceCoverageSpecification,X.coverage),self.fixture)
  self.assertIn((X.pension,E.householdPensionBenefitSpecification,X.benefits),self.fixture)
  for node in (X.insurance,X.pension,X.coverage,X.benefits,X.contributions):
   for typ in (E.EconomicAgreement,E.EconomicRight,E.PaymentActivity):self.assertNotIn((node,RDF.type,typ),self.fixture)
 def test_reused_pension_and_insurance_ranges(self):
  for prop,typ in ((E.householdInsuranceCoverageSpecification,E.InsuranceCoverageSpecification),(E.householdRetirementProvisionArrangement,E.RetirementProvisionArrangementAccount),(E.householdPensionContributionSpecification,E.PensionContributionSpecification),(E.householdLifeCourseStateSpecification,E.LifeCourseStateSpecification)):
   self.assertEqual(list(self.module.objects(prop,RDFS.range)),[typ])
if __name__=='__main__':unittest.main()
