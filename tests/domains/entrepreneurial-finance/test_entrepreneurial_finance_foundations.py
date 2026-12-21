from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/entrepreneurial-finance/entrepreneurial-finance-foundations.ttl'
FIXTURE=ROOT/'tests/fixtures/entrepreneurial-finance/foundations-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/entrepreneurial-finance/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class EntrepreneurialFinanceFoundationsTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for path in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(path);cls.files[path]=g;cls.all+=g
   for head in g.subjects(RDF.type,OWL.Ontology):
    if head in cls.index:raise AssertionError(f'duplicate ontology IRI: {head}')
    cls.index[head]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_versioned_import_closure_and_existing_types(self):
  heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
  self.assertEqual(len(list(self.module.objects(heads[0],OWL.versionIRI))),1)
  self.assertIsInstance(self.module.value(heads[0],OWL.versionIRI),URIRef)
  pending=heads[:];seen=set();closure=Graph()
  while pending:
   h=pending.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved {h}');seen.add(h);closure+=self.index[h];pending.extend(self.index[h].objects(h,OWL.imports))
  for typ in (E.Entity,E.InformationContent,E.Context,E.Proposition,E.SourceVersion,E.EvidenceAssessment,E.DecisionSituation,E.FinancialPosition):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_documentation_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$')
    self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_description_subclass_is_not_actual_firm_or_event(self):
  for typ in (E.EntrepreneurialVentureAccount,E.EntrepreneurialFinanceAccount,E.EntrepreneurialFinancingNeedAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.InformationContent,supers)
   for other in (E.Firm,E.FinancialPosition,E.PaymentActivity,E.EconomicAgreement):self.assertNotIn(other,supers)
 def test_generalisation_of_new_need_assessment_and_subject(self):
  self.assertIn(E.EntrepreneurialFinanceAccount,set(self.all.transitive_objects(E.EntrepreneurialFinancingNeedAssessment,RDFS.subClassOf)))
  self.assertIn((E.entrepreneurialFinancingNeedSubject,RDFS.subPropertyOf,E.entrepreneurialFinanceSubject),self.all)
  self.assertIn((X.needAssessment,E.entrepreneurialFinancingNeedSubject,X.project),self.fixture)
 def test_claims_and_ventures_are_separate_from_facts(self):
  self.assertIn((X.needAssessment,E.entrepreneurialFinanceProposition,X.claim),self.fixture)
  self.assertIn((X.needAssessment,E.entrepreneurialFinanceVentureAccount,X.ventureDescription),self.fixture)
  self.assertNotIn((X.project,RDF.type,E.Firm),self.fixture)
  self.assertNotIn((X.claim,RDF.type,E.PaymentActivity),self.fixture)
  self.assertNotIn((X.ventureDescription,OWL.sameAs,X.project),self.fixture)
 def test_existing_position_and_decision_ranges(self):
  self.assertEqual(list(self.module.objects(E.entrepreneurialFinanceFinancialPosition,RDFS.range)),[E.FinancialPosition])
  self.assertEqual(list(self.module.objects(E.entrepreneurialFinanceDecisionSituation,RDFS.range)),[E.DecisionSituation])
if __name__=='__main__':unittest.main()
