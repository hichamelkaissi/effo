from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/political-economy/political-economy-policy-formation.ttl'
FIXTURE = ROOT / 'tests/fixtures/political-economy/policy-formation-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/policy-formation/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class PolicyFormationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.index, cls.all = {}, {}, Graph()
        for p in (ROOT / 'ontology').rglob('*.ttl'):
            g = Graph().parse(p)
            cls.files[p] = g
            cls.all += g
            for h in g.subjects(RDF.type, OWL.Ontology):
                if h in cls.index:
                    raise AssertionError(f'duplicate ontology IRI {h}')
                cls.index[h] = g
        cls.module = cls.files[MODULE]
        cls.fixture = Graph().parse(FIXTURE)

    def test_import_closure_and_version(self):
        heads = list(self.module.subjects(RDF.type, OWL.Ontology))
        self.assertEqual(len(heads), 1)
        versions = list(self.module.objects(heads[0], OWL.versionIRI))
        self.assertEqual(len(versions), 1)
        self.assertIsInstance(versions[0], URIRef)
        seen, pending, closure = set(), heads[:], Graph()
        while pending:
            head = pending.pop()
            if head in seen:
                continue
            self.assertIn(head, self.index, f'unresolved import {head}')
            seen.add(head)
            closure += self.index[head]
            pending.extend(self.index[head].objects(head, OWL.imports))
        self.assertIn(E['ontology/domains/political-economy-collective-decisions'], seen)
        self.assertIn(E['ontology/domains/political-economy-foundations'], seen)
        for term in (E.PoliticalEconomyAccount, E.PublicPolicyAccount, E.CollectiveDecisionAccount, E.Proposition):
            self.assertIn((term, RDF.type, OWL.Class), closure)

    def test_names_annotations_and_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type, kind):
                self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term, RDFS.label)), term)
                self.assertTrue(list(self.module.objects(term, RDFS.comment)), term)
                for path, graph in self.files.items():
                    if path != MODULE:
                        self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'{term} in {path}')

    def test_account_subclass_generalisation(self):
        for typ in (E.PolicyFormationAccount, E.PolicyProposalAccount, E.PolicyImplementationAccount, E.InstitutionalChangeAssessment):
            supers = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.PoliticalEconomyAccount, supers)
            self.assertIn(E.InformationContent, supers)
            self.assertNotIn(E.Event, supers)
        self.assertIn(E.PublicPolicyAccount, set(self.all.transitive_objects(E.PolicyProposalAccount, RDFS.subClassOf)))
        self.assertIn(E.PoliticalEconomyAssessment, set(self.all.transitive_objects(E.InstitutionalChangeAssessment, RDFS.subClassOf)))

    def test_specialised_relations_generalise(self):
        pairs = ((E.policyFormationProposalAccount,E.politicalEconomyPolicyAccount), (E.policyImplementationPolicyAccount,E.politicalEconomyPolicyAccount), (E.policyFormationInstitutionAccount,E.politicalEconomyInstitutionAccount), (E.institutionalChangeEarlierInstitutionAccount,E.politicalEconomyInstitutionAccount), (E.institutionalChangeLaterInstitutionAccount,E.politicalEconomyInstitutionAccount), (E.policyFormationAgendaProposition,E.politicalEconomyProposition))
        for prop, parent in pairs:
            self.assertIn(parent, set(self.all.transitive_objects(prop, RDFS.subPropertyOf)))
        self.assertIn((X.formation, E.policyFormationProposalAccount, X.proposal), self.fixture)
        self.assertIn((X.formation, E.policyFormationAgendaProposition, X.agendaClaim), self.fixture)

    def test_distinct_comparison_roles_without_identity_assumption(self):
        self.assertIn((X.comparison, E.institutionalChangeEarlierInstitutionAccount, X.earlier), self.fixture)
        self.assertIn((X.comparison, E.institutionalChangeLaterInstitutionAccount, X.later), self.fixture)
        self.assertNotIn((X.earlier, OWL.differentFrom, X.later), self.fixture)
        for prop in (E.institutionalChangeEarlierInstitutionAccount, E.institutionalChangeLaterInstitutionAccount):
            self.assertNotIn((prop, RDF.type, OWL.FunctionalProperty), self.all)

    def test_fixture_does_not_assert_events_or_policy_effects(self):
        for node in (X.formation, X.proposal, X.decision, X.implementation, X.comparison):
            self.assertNotIn((node, RDF.type, E.Event), self.fixture)
        for typ in (E.PolicyFormationAccount,E.PolicyProposalAccount,E.PolicyImplementationAccount,E.InstitutionalChangeAssessment):
            self.assertFalse(list(self.module.objects(typ, OWL.equivalentClass)))
            self.assertFalse(list(self.module.objects(typ, OWL.disjointWith)))

if __name__ == '__main__':
    unittest.main()
