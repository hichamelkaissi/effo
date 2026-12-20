from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/energy-natural-resource-economics/energy-natural-resource-economics-foundations.ttl'
E = Namespace('https://w3id.org/effo/')

class FoundationsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {}
        cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            g = Graph().parse(path, format='turtle')
            for head in g.subjects(RDF.type, OWL.Ontology):
                if head in cls.index:
                    raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = (path, g)
            cls.all += g
        cls.module = Graph().parse(MODULE, format='turtle')

    def test_import_closure_resolves(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'Unresolved import {head}')
            seen.add(head)
            pending.extend(self.index[head][1].objects(head, OWL.imports))

    def test_no_duplicate_entity_definitions(self):
        terms = set()
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
            terms.update(self.module.subjects(RDF.type, kind))
        for term in terms:
            definitions = []
            for p in (ROOT / 'ontology').rglob('*.ttl'):
                if p == MODULE: continue
                if any((term, RDF.type, k) in self.index[h][1] for h,(path,_) in self.index.items() if path == p for k in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)):
                    definitions.append(str(p))
            self.assertFalse(definitions, f'{term} already declared in {definitions}')

    def test_physical_not_monetary(self):
        for c in (E.PhysicalStockObservation, E.PhysicalFlowObservation):
            supers = set(self.all.transitive_objects(c, RDFS.subClassOf))
            self.assertIn(E.PhysicalQuantityObservation, supers)
            self.assertNotIn(E.MonetaryMeasurement, supers)
            self.assertNotIn(E.StockMeasurement, supers)
            self.assertNotIn(E.FlowMeasurement, supers)

    def test_assessment_not_actual_extraction(self):
        supers = set(self.all.transitive_objects(E.ResourceScarcityAssessment, RDFS.subClassOf))
        self.assertIn(E.ResourceDynamicsAccount, supers)
        self.assertNotIn(E.NaturalResourceExtraction, supers)
        self.assertNotIn(E.ResourceRegeneration, supers)

    def test_novel_non_financial_physical_subject(self):
        example = Namespace('https://example.org/unseen/')
        instance = Graph()
        instance.add((example.volcanicHeatObservation, RDF.type, E.PhysicalFlowObservation))
        instance.add((example.volcanicHeatObservation, E.physicalObservationSubject, example.volcanicVent))
        self.assertIn((example.volcanicHeatObservation, E.physicalObservationSubject, example.volcanicVent), instance)
        self.assertNotIn((example.volcanicVent, RDF.type, E.EconomicResource), instance + self.all)
        self.assertNotIn((example.volcanicHeatObservation, RDF.type, E.EnergyConversion), instance + self.all)

if __name__ == '__main__': unittest.main()
