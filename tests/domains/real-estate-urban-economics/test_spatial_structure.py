from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/real-estate-urban-economics/real-estate-urban-economics-spatial-structure.ttl'
FIXTURE = ROOT / 'tests/fixtures/real-estate-urban-economics/spatial-structure-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/spatial-structure/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class SpatialStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            g = Graph().parse(path, format='turtle'); cls.files[path] = g; cls.all += g
            for h in g.subjects(RDF.type, OWL.Ontology):
                if h in cls.index: raise AssertionError(f'duplicate ontology IRI {h}')
                cls.index[h] = g
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_import_closure_and_reuse(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            h = pending.pop()
            if h in seen: continue
            self.assertIn(h, self.index, f'unresolved import: {h}')
            seen.add(h); pending.extend(self.index[h].objects(h, OWL.imports))
        for name in ('ontology/domains/real-estate-urban-economics-property-markets', 'ontology/domains/real-estate-urban-economics-foundations', 'ontology/domains/development-economics-rural-urban-migration'):
            self.assertIn(E[name], seen)
        for typ in (E.SpatialInteractionAccount, E.DevelopmentSettlementSystemAccount, E.DevelopmentUrbanisationAssessment):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_new_names_are_unique_and_explained(self):
        terms = {s for k in KINDS for s in self.module.subjects(RDF.type, k)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'duplicate {term}: {path}')

    def test_accounts_are_descriptions_not_actual_movement(self):
        for typ in (E.SpatialMovementAccount, E.SpatialAccessibilityAssessment):
            supers = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.SpatialInteractionAccount, supers)
            self.assertIn(E.InformationContent, supers)
            self.assertNotIn(E.Occurrence, supers)
            self.assertNotIn(E.EconomicTransaction, supers)
        self.assertNotIn((X.commutingDescription, RDF.type, E.EconomicTransaction), self.fixture)

    def test_origin_and_destination_remain_directional(self):
        self.assertIn((X.commutingDescription, E.spatialMovementOrigin, X.neighbourhood), self.fixture)
        self.assertIn((X.commutingDescription, E.spatialMovementDestination, X.workplace), self.fixture)
        self.assertNotIn((X.commutingDescription, E.spatialMovementOrigin, X.workplace), self.fixture)
        self.assertNotIn((E.spatialMovementOrigin, OWL.equivalentProperty, E.spatialMovementDestination), self.all)

    def test_shared_pattern_across_urban_and_ecological_contexts(self):
        accounts = set(self.fixture.subjects(RDF.type, E.SpatialMovementAccount))
        self.assertEqual(accounts, {X.commutingDescription, X.animalMovementDescription})
        for account in accounts:
            self.assertEqual(len(list(self.fixture.objects(account, E.spatialMovementOrigin))), 1)
            self.assertEqual(len(list(self.fixture.objects(account, E.spatialMovementDestination))), 1)
            self.assertEqual(len(list(self.fixture.objects(account, E.spatialInteractionContext))), 1)
            self.assertEqual(len(list(self.fixture.objects(account, E.spatialInteractionProposition))), 1)
        self.assertNotIn((X.animalMovementClaim, RDF.type, E.EconomicTransaction), self.fixture)
        self.assertEqual(list(self.module.objects(E.spatialInteractionModel, RDFS.range)), [E.ModelSpecification])

if __name__ == '__main__': unittest.main()
