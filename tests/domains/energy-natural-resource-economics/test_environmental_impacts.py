from pathlib import Path
import re
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/energy-natural-resource-economics/energy-natural-resource-economics-environmental-impacts.ttl'
FIXTURE = ROOT / 'tests/fixtures/energy-natural-resource-economics/environmental-impacts-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/environmental-interactions/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class EnvironmentalImpactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {}; cls.all = Graph(); cls.files = {}
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle')
            cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]
        cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_import_closure_and_existing_terms(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'missing import {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for stem in ('energy-natural-resource-economics-energy-systems', 'environmental-climate-economics-externalities-collective-action', 'environmental-climate-economics-valuation-welfare', 'environmental-climate-economics-climate-risk'):
            self.assertIn(E['ontology/domains/' + stem], seen)
        for typ in (E.EnvironmentalPressureAccount, E.EnvironmentalExternalityAccount, E.EnvironmentalValuationAccount, E.ClimateImpactAccount):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_new_identifiers_are_unique_and_described(self):
        terms = {term for kind in KINDS for term in self.module.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            name = str(term).removeprefix(str(E))
            self.assertRegex(name, r'^[A-Za-z][A-Za-z]*$')
            self.assertIsNone(re.search(r'(?:^|[a-z])(?:Stage|Phase|Module)[0-9]', name))
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, kind) in graph for kind in KINDS), f'duplicate {term} in {path}')

    def test_accounts_do_not_become_release_or_externality(self):
        for cls in (E.EnvironmentalImpactAccount, E.EnvironmentalExposureAccount):
            parents = set(self.all.transitive_objects(cls, RDFS.subClassOf))
            self.assertIn(E.EnvironmentEconomyInteractionAccount, parents)
            self.assertIn(E.InformationContent, parents)
            for other in (E.EnvironmentalRelease, E.EnvironmentalChange, E.EnvironmentalExternalityAccount):
                self.assertNotIn(other, parents)
        release_parents = set(self.all.transitive_objects(E.EnvironmentalRelease, RDFS.subClassOf))
        self.assertIn(E.Process, release_parents)
        self.assertNotIn(E.InformationContent, release_parents)

    def test_common_query_retrieves_two_unfamiliar_cases(self):
        # RDFS subclass traversal is restricted to the stated schema; no causal rules are assumed.
        hits = set()
        for subject, typ in self.fixture.subject_objects(RDF.type):
            if E.EnvironmentEconomyInteractionAccount in set(self.all.transitive_objects(typ, RDFS.subClassOf)):
                if any(self.fixture.objects(subject, E.environmentalImpactPressureAccount)):
                    hits.add(subject)
        self.assertEqual(hits, {X.energyImpact, X.agriculturalImpact})
        for account in hits:
            self.assertEqual(len(list(self.fixture.objects(account, E.environmentalInteractionContext))), 1)
            self.assertEqual(len(list(self.fixture.objects(account, E.environmentalInteractionProposition))), 1)

    def test_links_do_not_equate_claim_with_actual_harm(self):
        self.assertIn((X.energyImpact, E.environmentalImpactExternalityAccount, X.externalityAssessment), self.fixture)
        self.assertEqual(list(self.all.objects(E.environmentalImpactPressureAccount, RDFS.range)), [E.EnvironmentalPressureAccount])
        self.assertEqual(list(self.all.objects(E.environmentalImpactExternalityAccount, RDFS.range)), [E.EnvironmentalExternalityAccount])
        self.assertNotIn((X.energyImpact, RDF.type, E.EnvironmentalRelease), self.fixture)
        self.assertNotIn((X.temperatureChangeClaim, RDF.type, E.EnvironmentalChange), self.fixture)
        self.assertNotIn((X.energyImpact, RDF.type, E.EnvironmentalExternalityAccount), self.fixture)

if __name__ == '__main__': unittest.main()
