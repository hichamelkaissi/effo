from pathlib import Path
from collections import Counter
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/information-economics-and-mechanism-design/information-economics-foundations.ttl'
FIXTURE=ROOT/'tests/fixtures/information-economics-and-mechanism-design/foundations-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/information-economics/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class InformationEconomicsFoundationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index:raise AssertionError(f'duplicate ontology IRI {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 def test_import_closure(self):
  heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
  versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
  todo=heads[:];seen=set();closure=Graph()
  while todo:
   h=todo.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved import {h}');seen.add(h);closure+=self.index[h];todo.extend(self.index[h].objects(h,OWL.imports))
  for term in (E.BeliefRecord,E.PrivateTypeSpecification,E.DecisionSituation,E.EconomicMechanismRecord,E.Proposition,E.SourceVersion,E.EvidenceAssessment):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
 def test_annotated_unique_names(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_generalises_accounts(self):
  for typ in (E.InformationStructureAccount,E.InformationEconomicsAssessment):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.InformationEconomicsAccount,supers);self.assertIn(E.InformationContent,supers);self.assertNotIn(E.Event,supers)
 def test_unseen_classification(self):
  fresh=URIRef('https://example.org/unseen/information-assessment'); g=Graph();g.add((fresh,RDF.type,E.InformationEconomicsAssessment))
  for sup in self.all.transitive_objects(E.InformationEconomicsAssessment,RDFS.subClassOf):g.add((fresh,RDF.type,sup))
  self.assertIn((fresh,RDF.type,E.InformationEconomicsAccount),g);self.assertIn((fresh,RDF.type,E.InformationContent),g);self.assertNotIn((fresh,RDF.type,E.Event),g)
 def test_claims_and_beliefs_not_facts(self):
  self.assertIn((X.assessment,E.informationEconomicsProposition,X.claim),self.fixture);self.assertIn((X.evidence,E.assessmentTarget,X.claim),self.fixture)
  for typ in (E.InformationEconomicsAccount,E.InformationStructureAccount,E.InformationEconomicsAssessment):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
   self.assertTrue(all(isinstance(x,URIRef) for x in self.module.objects(typ,RDFS.subClassOf)))
  for prop in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)
 def test_historical_inventory(self):
  excluded={'energy-natural-resource-economics','real-estate-urban-economics','health-economics','household-finance','entrepreneurial-finance','political-economy','law-and-economics','information-economics-and-mechanism-design','economic-geography-and-spatial-economics','systemic-risk-and-financial-contagion'};counts=Counter()
  for p,g in self.files.items():
   # The optional reference vocabulary was added after this inventory.
   if p in {
       ROOT / 'ontology/extensions/epistemology/shared-reference-properties.ttl',
       ROOT / 'ontology/extensions/epistemology/accounting-framework-query-mappings.ttl',
   }:
       continue
   if excluded.intersection(p.parts):continue
   for kind in KINDS:counts[kind]+=sum(1 for t in g.subjects(RDF.type,kind) if isinstance(t,URIRef) and str(t).startswith(str(E)))
  self.assertEqual(counts,{OWL.Class:1638,OWL.ObjectProperty:5059,OWL.DatatypeProperty:251})
if __name__=='__main__':unittest.main()
