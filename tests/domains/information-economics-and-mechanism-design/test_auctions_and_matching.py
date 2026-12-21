from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/information-economics-and-mechanism-design/information-economics-auctions-and-matching.ttl'
FIXTURE=ROOT/'tests/fixtures/information-economics-and-mechanism-design/auctions-and-matching-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/auction-matching/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class AuctionsAndMatchingTests(unittest.TestCase):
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
  for term in (E.MechanismDesignSpecification,E.MechanismOutcomeAccount,E.MechanismDesignAssessment,E.LabourMatchingMechanism,E.MarketMechanismSpecification,E.Proposition):self.assertIn((term,RDF.type,OWL.Class),closure,str(term))
 def test_names_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_generalisation_and_existing_mechanisms(self):
  g=self.inferred(self.fixture)
  for node in (X.auction,X.matching):
   self.assertIn((node,RDF.type,E.MechanismDesignSpecification),g);self.assertIn((node,RDF.type,E.InformationEconomicsAccount),g)
  self.assertIn((X.outcome,RDF.type,E.MechanismOutcomeAccount),g)
  self.assertIn((X.assessment,RDF.type,E.MechanismDesignAssessment),g)
  self.assertIn((X.matching,E.mechanismDesignOutcomeAccount,X.outcome),g)
  self.assertIn((X.assessment,E.mechanismDesignAssessmentProposition,X.claim),g)
 def test_descriptions_do_not_establish_events(self):
  g=self.inferred(self.fixture)
  for node in (X.auction,X.matching,X.bid,X.outcome,X.assessment):
   for typ in (E.Event,E.EconomicAgreement,E.EconomicAgent):self.assertNotIn((node,RDF.type,typ),g)
  self.assertNotIn((X.matching,RDF.type,E.LabourMatchingMechanism),g)
 def test_fresh_case_generalises(self):
  f=Graph();f.add((X.newMatching,E.matchingMechanismOutcomeAccount,X.newOutcome));g=self.inferred(f)
  self.assertIn((X.newMatching,RDF.type,E.MatchingMechanismSpecification),g);self.assertIn((X.newMatching,RDF.type,E.MechanismDesignSpecification),g)
  self.assertIn((X.newMatching,E.mechanismDesignOutcomeAccount,X.newOutcome),g);self.assertIn((X.newOutcome,RDF.type,E.MechanismOutcomeAccount),g)
  self.assertNotIn((X.newOutcome,RDF.type,E.Event),g)
 def test_open_schema_and_reused_ranges(self):
  for typ in (E.AuctionMechanismSpecification,E.MatchingMechanismSpecification,E.AuctionBidAccount,E.MatchingOutcomeAccount,E.MarketDesignAssessment):
   self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
  for p in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((p,RDF.type,OWL.FunctionalProperty),self.module)
  self.assertIn((E.matchingMechanismLabourSpecification,RDFS.range,E.LabourMatchingMechanism),self.module)
  self.assertIn((E.auctionMechanismMarketSpecification,RDFS.range,E.MarketMechanismSpecification),self.module)
if __name__=='__main__':unittest.main()
