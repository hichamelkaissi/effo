from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/political-economy/political-economy-collective-decisions.ttl'
FIXTURE=ROOT/'tests/fixtures/political-economy/collective-decisions-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/collective-decision/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)
class PoliticalCollectiveDecisionTests(unittest.TestCase):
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
  for iri in ('ontology/domains/political-economy-foundations','ontology/domains/microeconomics-welfare-social-choice'):self.assertIn(E[iri],seen)
  for typ in (E.SocialChoiceProblemSpecification,E.SocialAggregationRuleSpecification,E.PoliticalEconomyAccount,E.PublicPolicyAccount):self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
 def test_names_annotations_and_unique_declarations(self):
  for kind in KINDS:
   for term in self.module.subjects(RDF.type,kind):
    self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z][A-Za-z]*$');self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
    for p,g in self.files.items():
     if p!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {p}')
 def test_accounts_are_descriptions_and_generalise(self):
  for typ in (E.CollectiveDecisionAccount,E.PoliticalVotingAccount,E.PoliticalBargainingAccount,E.PoliticalCoalitionAccount,E.PoliticalDelegationAccount):
   supers=set(self.all.transitive_objects(typ,RDFS.subClassOf));self.assertIn(E.PoliticalEconomyAccount,supers);self.assertIn(E.InformationContent,supers)
   for other in (E.Event,E.EconomicAgent,E.EconomicAgreement):self.assertNotIn(other,supers)
  self.assertIn(E.CollectiveDecisionAccount,set(self.all.transitive_objects(E.PoliticalVotingAccount,RDFS.subClassOf)))
 def test_specialised_links_generalise(self):
  for prop,parent in ((E.collectiveDecisionParticipant,E.politicalEconomySubject),(E.collectiveDecisionInstitution,E.politicalEconomyInstitutionAccount),(E.collectiveDecisionPolicy,E.politicalEconomyPolicyAccount)):self.assertIn((prop,RDFS.subPropertyOf,parent),self.all)
  self.assertIn((X.voting,E.collectiveDecisionParticipant,X.actor),self.fixture)
 def test_descriptions_do_not_prove_actual_vote_or_mandate(self):
  self.assertIn((X.voting,E.collectiveDecisionSocialChoiceProblem,X.problem),self.fixture)
  for node in (X.voting,X.bargaining,X.coalition,X.delegation,X.claim):
   for typ in (E.Event,E.EconomicAgent,E.EconomicAgreement):self.assertNotIn((node,RDF.type,typ),self.fixture)
  self.assertNotIn((E.PoliticalVotingAccount,OWL.disjointWith,E.PoliticalBargainingAccount),self.all)
 def test_reused_social_choice_ranges(self):
  self.assertEqual(list(self.module.objects(E.collectiveDecisionSocialChoiceProblem,RDFS.range)),[E.SocialChoiceProblemSpecification])
  self.assertEqual(list(self.module.objects(E.collectiveDecisionAggregationRule,RDFS.range)),[E.SocialAggregationRuleSpecification])
if __name__=='__main__':unittest.main()
