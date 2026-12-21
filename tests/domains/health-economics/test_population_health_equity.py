from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/health-economics/health-economics-population-equity.ttl'
FIXTURE=ROOT/'tests/fixtures/health-economics/population-equity-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/population-health-equity/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class PopulationHealthEquityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={}; cls.index={}; cls.all=Graph()
  for path in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(path); cls.files[path]=g; cls.all+=g
   for head in g.subjects(RDF.type,OWL.Ontology):
    if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
    cls.index[head]=g
  cls.module=cls.files[MODULE]; cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure_and_reused_types(self):
  pending=list(self.module.subjects(RDF.type,OWL.Ontology)); seen=set()
  while pending:
   head=pending.pop()
   if head in seen: continue
   self.assertIn(head,self.index); seen.add(head); pending.extend(self.index[head].objects(head,OWL.imports))
  self.assertIn(E['ontology/domains/health-economics-technology-markets'],seen)
  for typ in (E.HealthOutcomeMeasureAccount,E.HealthServiceAccessAssessment,E.HealthEconomicAssessment,E.EvidenceAssessment): self.assertIn((typ,RDF.type,OWL.Class),self.all)
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label))); self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for path,g in self.files.items():
     if path!=MODULE: self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {path}')
 def test_population_assessments_are_information(self):
  for typ in (E.PopulationHealthAssessment,E.HealthDistributionAssessment,E.HealthEquityAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf)); self.assertIn(E.InformationContent,supers)
   for forbidden in (E.HealthcareIntervention,E.PaymentActivity,E.EconomicRight): self.assertNotIn(forbidden,supers)
  for typ in (E.HealthDistributionAssessment,E.HealthEquityAssessment): self.assertIn(E.PopulationHealthAssessment,set(self.all.transitive_objects(typ,RDFS.subClassOf)))
 def test_comparison_subject_generalises_for_unseen_subjects(self):
  self.assertIn((E.healthDistributionComparisonSubject,RDFS.subPropertyOf,E.populationHealthAssessmentSubject),self.all)
  for subject in (X.groupA,X.groupB): self.assertIn((X.distribution,E.healthDistributionComparisonSubject,subject),self.fixture)
  self.assertNotIn((X.groupA,OWL.differentFrom,X.groupB),self.fixture)
 def test_distribution_and_normative_assessment_are_distinct(self):
  self.assertIn((X.equity,E.healthEquityDistributionAssessment,X.distribution),self.fixture)
  self.assertNotIn((X.equity,OWL.sameAs,X.distribution),self.fixture)
  self.assertNotIn((E.HealthDistributionAssessment,RDFS.subClassOf,E.HealthEquityAssessment),self.all)
  self.assertNotIn((X.claim,RDF.type,E.HealthcareIntervention),self.fixture)
if __name__=='__main__': unittest.main()
