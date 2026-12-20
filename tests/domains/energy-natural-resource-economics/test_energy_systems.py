from pathlib import Path
import re
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/energy-natural-resource-economics/energy-natural-resource-economics-energy-systems.ttl'
FIXTURE = ROOT / 'tests/fixtures/energy-natural-resource-economics/energy-systems-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/energy-systems/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class EnergySystemsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {}; cls.all = Graph(); cls.files = {}
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            g = Graph().parse(path, format='turtle'); cls.files[path] = g; cls.all += g
            for h in g.subjects(RDF.type, OWL.Ontology):
                if h in cls.index: raise AssertionError(f'duplicate ontology IRI: {h}')
                cls.index[h] = g
        cls.new = cls.files[MODULE]
        cls.example = Graph().parse(FIXTURE, format='turtle')

    def test_local_import_closure(self):
        pending = list(self.new.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            h = pending.pop()
            if h in seen: continue
            self.assertIn(h, self.index, f'missing local import: {h}')
            seen.add(h); pending.extend(self.index[h].objects(h, OWL.imports))
        for iri in ('energy-natural-resource-economics-resource-allocation', 'energy-natural-resource-economics-foundations', 'environmental-climate-economics-resource-dynamics'):
            self.assertIn(E['ontology/domains/' + iri], seen)

    def test_unique_and_readable_entity_names(self):
        terms = {s for kind in KINDS for s in self.new.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            name = str(term).removeprefix(str(E))
            self.assertRegex(name, r'^[A-Za-z][A-Za-z]*$')
            self.assertIsNone(re.search(r'(?:^|[a-z])(?:Stage|Phase|Module)[0-9]', name))
            self.assertTrue(list(self.new.objects(term, RDFS.label)))
            self.assertTrue(list(self.new.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'{term} already declared in {path}')

    def test_accounts_and_actual_processes_are_separate(self):
        for cls in (E.EnergySupplyAccount, E.EnergyDemandAccount, E.EnergyBalanceAccount, E.EnergySecurityAssessment):
            parents = set(self.all.transitive_objects(cls, RDFS.subClassOf))
            self.assertIn(E.EnergySystemAccount, parents)
            self.assertIn(E.InformationContent, parents)
            self.assertNotIn(E.Process, parents)
        for cls in (E.EnergyStorage, E.EnergyDelivery):
            parents = set(self.all.transitive_objects(cls, RDFS.subClassOf))
            self.assertIn(E.Process, parents)
            self.assertNotIn(E.InformationContent, parents)

    def test_cross_domain_account_retrieval_by_subclass(self):
        found = set()
        for subject, typ in self.example.subject_objects(RDF.type):
            if E.EnergySystemAccount in set(self.all.transitive_objects(typ, RDFS.subClassOf)):
                found.add(subject)
        self.assertEqual(found, {X.futureDemandAccount, X.heatSupplyAccount})
        for account in found:
            self.assertEqual(len(list(self.example.objects(account, E.energySystemAccountSubject))), 1)
            self.assertEqual(len(list(self.example.objects(account, E.energySystemAccountContext))), 1)
        self.assertNotIn(X.pumpedStorageOperation, found)

    def test_storage_conversion_and_markets_are_not_conflated(self):
        storage_parents = set(self.all.transitive_objects(E.EnergyStorage, RDFS.subClassOf))
        self.assertNotIn(E.EnergyConversion, storage_parents)
        self.assertNotIn(E.EnergyInfrastructure, storage_parents)
        self.assertIn(E.Market, set(self.all.transitive_objects(E.ElectricityMarket, RDFS.subClassOf)))
        self.assertEqual(list(self.all.objects(E.energyStorageCarrier, RDFS.range)), [E.EnergyCarrier])
        self.assertEqual(list(self.all.objects(E.energySystemAccountObservation, RDFS.range)), [E.PhysicalQuantityObservation])

    def test_scenario_does_not_assert_outcome(self):
        self.assertIn((X.futureDemandAccount, E.energySystemAccountProposition, X.futureDemandProposition), self.example)
        self.assertNotIn((X.futureDemandAccount, RDF.type, E.EnergySecurityAssessment), self.example)
        self.assertNotIn((X.futureDemandObservation, RDF.type, E.MonetaryMeasurement), self.example)
        self.assertNotIn((X.futureDemandAccount, RDF.type, E.EnergyStorage), self.example)

if __name__ == '__main__': unittest.main()
