from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/real-estate-urban-economics/real-estate-urban-economics-foundations.ttl'
FIXTURE = ROOT / 'tests/fixtures/real-estate-urban-economics/urban-foundations-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/spatial-foundations/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class UrbanFoundationsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {}; cls.files = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_imports_resolve(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        self.assertIn(E['ontology/core/activities'], seen)
        self.assertIn(E['ontology/core/measurement'], seen)

    def test_names_and_existing_declarations(self):
        terms = {s for k in KINDS for s in self.module.subjects(RDF.type, k)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'{term}: {path}')

    def test_land_and_structure_are_not_ownership(self):
        for typ in (E.LandArea, E.BuiltStructure):
            supers = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.PersistentEntity, supers)
            self.assertNotIn(E.EconomicRight, supers)
            self.assertNotIn(E.EconomicResource, supers)
        self.assertIn(E.Market, set(self.all.transitive_objects(E.RealEstateMarket, RDFS.subClassOf)))

    def test_shared_spatial_pattern_and_context(self):
        accounts = set(self.fixture.subjects(RDF.type, E.SpatialInteractionAccount))
        self.assertEqual(accounts, {X.spatialStudy, X.otherStudy})
        for subject in accounts:
            self.assertEqual(len(list(self.fixture.objects(subject, E.spatialInteractionReferent))), 2)
            self.assertEqual(len(list(self.fixture.objects(subject, E.spatialInteractionContext))), 1)
            self.assertEqual(len(list(self.fixture.objects(subject, E.spatialInteractionProposition))), 1)
        self.assertNotIn((X.useClaim, RDF.type, E.EconomicActivity), self.fixture)
        self.assertNotIn((X.proposedUse, RDF.type, E.EconomicRight), self.fixture)

if __name__ == '__main__': unittest.main()
