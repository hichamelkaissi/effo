from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/political-economy/political-economy-representation-and-accountability.ttl'
FIXTURE = ROOT / 'tests/fixtures/political-economy/representation-and-accountability-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/political-accountability/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class RepresentationAccountabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.index, cls.all = {}, {}, Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path)
            cls.files[path] = graph
            cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]
        cls.fixture = Graph().parse(FIXTURE)

    @classmethod
    def selected_entailments(cls, assertions):
        # Implements only subclass, subproperty, domain and range rules; not full RDFS or OWL.
        result = Graph()
        result += assertions
        while True:
            size = len(result)
            for subject, prop, obj in list(result):
                for parent in cls.all.transitive_objects(prop,RDFS.subPropertyOf):
                    result.add((subject,parent,obj))
                    for domain in cls.all.objects(parent,RDFS.domain): result.add((subject,RDF.type,domain))
                    for rng in cls.all.objects(parent,RDFS.range):
                        if isinstance(obj,URIRef): result.add((obj,RDF.type,rng))
                if prop == RDF.type:
                    for parent in cls.all.transitive_objects(obj,RDFS.subClassOf): result.add((subject,RDF.type,parent))
            if size == len(result): return result

    def test_versioned_import_closure(self):
        heads = list(self.module.subjects(RDF.type,OWL.Ontology))
        self.assertEqual(len(heads),1)
        versions = list(self.module.objects(heads[0],OWL.versionIRI))
        self.assertEqual(len(versions),1)
        self.assertIsInstance(versions[0],URIRef)
        pending, seen, closure = heads[:], set(), Graph()
        while pending:
            head=pending.pop()
            if head in seen: continue
            self.assertIn(head,self.index,f'unresolved {head}')
            seen.add(head)
            closure += self.index[head]
            pending.extend(self.index[head].objects(head,OWL.imports))
        for name in ('political-economy-collective-action-and-advocacy','political-economy-policy-formation','political-economy-collective-decisions','political-economy-foundations'):
            self.assertIn(E['ontology/domains/'+name],seen)
        for typ in (E.PoliticalDelegationAccount,E.CollectiveDecisionAccount,E.PublicPolicyAccount,E.Proposition,E.Entity):
            self.assertIn((typ,RDF.type,OWL.Class),closure)

    def test_names_annotations_and_no_duplicate_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)),str(term))
                self.assertTrue(list(self.module.objects(term,RDFS.comment)),str(term))
                for path,graph in self.files.items():
                    if path != MODULE:
                        self.assertFalse(any((term,RDF.type,k) in graph for k in KINDS),f'duplicate {term} in {path}')

    def test_account_and_policy_generalisation(self):
        inferred=self.selected_entailments(self.fixture)
        for node in (X.representation,X.accountability,X.oversight,X.assessment):
            self.assertIn((node,RDF.type,E.PoliticalEconomyAccount),inferred)
            self.assertIn((node,RDF.type,E.InformationContent),inferred)
        self.assertIn((X.assessment,RDF.type,E.PoliticalEconomyAssessment),inferred)
        self.assertIn((X.policy,RDF.type,E.PublicPolicyAccount),inferred)
        self.assertIn((X.oversight,E.politicalEconomyPolicyAccount,X.policy),inferred)

    def test_roles_and_claims_generalise_without_assuming_events(self):
        inferred=self.selected_entailments(self.fixture)
        for node in (X.representative,X.community):
            self.assertIn((X.representation,E.politicalEconomySubject,node),inferred)
            self.assertIn((X.accountability,E.politicalEconomySubject,node),inferred)
        self.assertIn((X.oversight,E.politicalEconomyProposition,X.reviewClaim),inferred)
        self.assertIn((X.assessment,E.politicalEconomyProposition,X.effectClaim),inferred)
        for node in (X.representation,X.accountability,X.oversight,X.assessment):
            self.assertNotIn((node,RDF.type,E.Event),inferred)

    def test_unseen_example_domain_range_and_superproperty(self):
        fresh=Graph()
        fresh.add((X.newOversight,E.politicalOversightPolicyAccount,X.newPolicy))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newOversight,RDF.type,E.PoliticalOversightAccount),inferred)
        self.assertIn((X.newOversight,RDF.type,E.PoliticalEconomyAccount),inferred)
        self.assertIn((X.newPolicy,RDF.type,E.PublicPolicyAccount),inferred)
        self.assertIn((X.newOversight,E.politicalEconomyPolicyAccount,X.newPolicy),inferred)
        self.assertNotIn((X.newOversight,RDF.type,E.Event),inferred)

    def test_no_mandatory_or_exclusive_roles(self):
        for typ in (E.PoliticalRepresentationAccount,E.PoliticalAccountabilityAccount,E.PoliticalOversightAccount,E.PoliticalAccountabilityAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)))
            self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(s,URIRef) for s in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty):
            self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)

if __name__=='__main__': unittest.main()
