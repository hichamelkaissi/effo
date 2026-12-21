from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/political-economy/political-economy-collective-action-and-advocacy.ttl'
FIXTURE = ROOT / 'tests/fixtures/political-economy/collective-action-and-advocacy-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/collective-action/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class CollectiveActionAdvocacyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.index, cls.all = {}, {}, Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path)
            cls.files[path] = graph
            cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index:
                    raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]
        cls.fixture = Graph().parse(FIXTURE)
        cls.closure = Graph()
        cls.closure += cls.all
        cls.closure += cls.fixture
        # Only the subclass, subproperty, domain and range rules are materialised;
        # this is deliberately not a full RDFS or OWL reasoner.
        changed = True
        while changed:
            before = len(cls.closure)
            for s,p,o in list(cls.closure):
                for parent in cls.closure.objects(p, RDFS.subPropertyOf):
                    cls.closure.add((s,parent,o))
                for domain in cls.closure.objects(p, RDFS.domain):
                    cls.closure.add((s,RDF.type,domain))
                for rng in cls.closure.objects(p, RDFS.range):
                    if isinstance(o, URIRef): cls.closure.add((o,RDF.type,rng))
                if p == RDF.type:
                    for parent in cls.closure.objects(o, RDFS.subClassOf):
                        cls.closure.add((s,RDF.type,parent))
            changed = len(cls.closure) > before

    def test_version_and_local_import_closure(self):
        heads = list(self.module.subjects(RDF.type, OWL.Ontology))
        self.assertEqual(len(heads), 1)
        versions = list(self.module.objects(heads[0], OWL.versionIRI))
        self.assertEqual(len(versions), 1)
        self.assertIsInstance(versions[0], URIRef)
        pending, seen, imported = heads[:], set(), Graph()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import {head}')
            seen.add(head)
            imported += self.index[head]
            pending.extend(self.index[head].objects(head, OWL.imports))
        for path in ('ontology/domains/political-economy-policy-formation', 'ontology/domains/political-economy-collective-decisions', 'ontology/domains/political-economy-foundations'):
            self.assertIn(E[path], seen)
        for typ in (E.Entity, E.Proposition, E.PublicPolicyAccount, E.CollectiveDecisionAccount):
            self.assertIn((typ,RDF.type,OWL.Class), imported)

    def test_names_documentation_and_unique_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type, kind):
                self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)))
                self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path, graph in self.files.items():
                    if path != MODULE:
                        self.assertFalse(any((term,RDF.type,k) in graph for k in KINDS), f'duplicate {term}: {path}')

    def test_generalises_accounts_and_policy(self):
        for node in (X.group, X.collectiveAction, X.advocacy, X.assessment):
            self.assertIn((node,RDF.type,E.PoliticalEconomyAccount),self.closure)
            self.assertIn((node,RDF.type,E.InformationContent),self.closure)
        self.assertIn((X.assessment,RDF.type,E.PoliticalEconomyAssessment), self.closure)
        self.assertIn((X.proposal,RDF.type,E.PublicPolicyAccount), self.closure)
        self.assertIn((X.advocacy,E.politicalEconomyPolicyAccount,X.proposal),self.closure)

    def test_propositions_generalise_without_asserting_contents(self):
        self.assertIn((X.group,E.politicalEconomyProposition,X.interestClaim),self.closure)
        self.assertIn((X.assessment,E.politicalEconomyProposition,X.influenceClaim),self.closure)
        self.assertIn((X.influenceClaim,RDF.type,E.Proposition),self.closure)
        self.assertNotIn((X.advocacy,RDF.type,E.Event),self.closure)
        self.assertNotIn((X.assessment,RDF.type,E.Event),self.closure)

    def test_unseen_graph_infers_only_general_connections(self):
        graph = Graph()
        graph += self.all
        graph.add((X.newAccount,E.politicalAdvocacyPolicyAccount,X.newPolicy))
        for domain in graph.objects(E.politicalAdvocacyPolicyAccount,RDFS.domain):
            graph.add((X.newAccount,RDF.type,domain))
        for rng in graph.objects(E.politicalAdvocacyPolicyAccount,RDFS.range):
            graph.add((X.newPolicy,RDF.type,rng))
        for parent in graph.objects(E.politicalAdvocacyPolicyAccount,RDFS.subPropertyOf):
            graph.add((X.newAccount,parent,X.newPolicy))
        self.assertIn((X.newAccount,RDF.type,E.PoliticalAdvocacyAccount),graph)
        self.assertIn((X.newPolicy,RDF.type,E.PublicPolicyAccount),graph)
        self.assertIn((X.newAccount,E.politicalEconomyPolicyAccount,X.newPolicy),graph)
        self.assertNotIn((X.newAccount,RDF.type,E.Event),graph)

    def test_no_mandatory_roles_or_exclusive_categories(self):
        for typ in (E.InterestGroupAccount,E.PoliticalCollectiveActionAccount,E.PoliticalAdvocacyAccount,E.PoliticalInfluenceAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)))
            self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(s,URIRef) for s in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty):
            self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)

if __name__ == '__main__': unittest.main()
