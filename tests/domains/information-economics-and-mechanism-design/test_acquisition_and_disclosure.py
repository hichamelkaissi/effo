from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/information-economics-and-mechanism-design/information-economics-acquisition-and-disclosure.ttl'
FIXTURE=ROOT/'tests/fixtures/information-economics-and-mechanism-design/acquisition-and-disclosure-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/information-quality/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class AcquisitionAndDisclosureTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.files={};cls.index={};cls.all=Graph()
  for p in (ROOT/'ontology').rglob('*.ttl'):
   g=Graph().parse(p);cls.files[p]=g;cls.all+=g
   for h in g.subjects(RDF.type,OWL.Ontology):
    if h in cls.index:raise AssertionError(f'duplicate ontology IRI {h}')
    cls.index[h]=g
  cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)
 @classmethod
 def inferred(cls,assertions):
  g=Graph();g+=assertions
  while True:
   size=len(g)
   for s,p,o in list(g):
    for q in cls.all.transitive_objects(p,RDFS.subPropertyOf):
     g.add((s,q,o))
     for d in cls.all.objects(q,RDFS.domain):g.add((s,RDF.type,d))
     for r in cls.all.objects(q,RDFS.range):
      if isinstance(o,URIRef):g.add((o,RDF.type,r))
    if p==RDF.type:
     for t in cls.all.transitive_objects(o,RDFS.subClassOf):g.add((s,RDF.type,t))
   if len(g)==size:return g
 def test_import_closure(self):
  heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
  versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
  todo=heads[:];seen=set();closure=Graph()
  while todo:
   h=todo.pop()
   if h in seen:continue
   self.assertIn(h,self.index,f'unresolved import {h}');seen.add(h);closure+=self.index[h];todo.extend(self.index[h].objects(h,OWL.imports))
  for term in (E.InformationEconomicsAccount,E.InformationEconomicsAssessment,E.BeliefRecord,E.SourceVersion,E.EvidenceAssessment,E.Proposition):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
 def test_names_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_generalisation_and_existing_beliefs_sources(self):
  g=self.inferred(self.fixture)
  for node in (X.acquisition,X.disclosure,X.assessment):self.assertIn((node,RDF.type,E.InformationEconomicsAccount),g)
  self.assertIn((X.assessment,RDF.type,E.InformationEconomicsAssessment),g)
  self.assertIn((X.acquisition,E.informationEconomicsBeliefRecord,X.belief),g)
  self.assertIn((X.disclosure,E.informationEconomicsSource,X.source),g)
  self.assertIn((X.assessment,E.informationEconomicsProposition,X.qualityClaim),g)
 def test_accounts_do_not_establish_events_or_actual_access(self):
  g=self.inferred(self.fixture)
  for node in (X.acquisition,X.disclosure,X.assessment,X.disclosureClaim):
   for typ in (E.Event,E.EconomicAgent,E.EconomicAgreement):self.assertNotIn((node,RDF.type,typ),g)
  self.assertIn((X.qualityClaim,RDF.type,E.Proposition),g)
 def test_fresh_case_generalises(self):
  f=Graph();f.add((X.newAccount,E.informationDisclosureProposition,X.newClaim));g=self.inferred(f)
  self.assertIn((X.newAccount,RDF.type,E.InformationDisclosureAccount),g);self.assertIn((X.newAccount,RDF.type,E.InformationEconomicsAccount),g)
  self.assertIn((X.newAccount,E.informationEconomicsProposition,X.newClaim),g);self.assertNotIn((X.newAccount,RDF.type,E.Event),g)
 def test_open_schema_and_reused_ranges(self):
  for typ in (E.InformationAcquisitionAccount,E.InformationDisclosureAccount,E.InformationQualityAssessment):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
  for p in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((p,RDF.type,OWL.FunctionalProperty),self.module)
  self.assertIn((E.informationAcquisitionBeliefRecord,RDFS.range,E.BeliefRecord),self.module);self.assertIn((E.informationDisclosureSource,RDFS.range,E.SourceVersion),self.module)
if __name__=='__main__':unittest.main()
