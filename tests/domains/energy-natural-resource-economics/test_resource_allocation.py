from pathlib import Path
import re
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/energy-natural-resource-economics/energy-natural-resource-economics-resource-allocation.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/unseen-resource/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class ResourceAllocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {}; cls.all = Graph(); cls.files = {}
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            g = Graph().parse(path, format='turtle'); cls.files[path] = g; cls.all += g
            for h in g.subjects(RDF.type, OWL.Ontology):
                if h in cls.index: raise AssertionError('duplicate ontology IRI: ' + str(h))
                cls.index[h] = g
        cls.new = cls.files[MODULE]

    def test_local_import_closure(self):
        pending = list(self.new.subjects(RDF.type, OWL.Ontology)); visited = set()
        while pending:
            h = pending.pop()
            if h in visited: continue
            self.assertIn(h, self.index, f'missing import {h}')
            visited.add(h); pending.extend(self.index[h].objects(h, OWL.imports))
        self.assertIn(E.ResourceDynamicsAccount, set(self.all.subjects(RDF.type, OWL.Class)))

    def test_no_existing_declarations_or_arbitrary_names(self):
        terms = {s for k in KINDS for s in self.new.subjects(RDF.type, k)}
        for term in terms:
            local = str(term).removeprefix(str(E))
            self.assertRegex(local, r'^[A-Za-z][A-Za-z]*$')
            self.assertFalse(re.match(r'^(?:stage|phase|module)\d', local, re.I))
            for p, graph in self.files.items():
                if p != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'{term} already declared in {p}')

    def test_assessments_are_accounts_not_acts(self):
        for typ in (E.ResourceRenewabilityAssessment, E.ResourceDepletionAssessment, E.ResourceAllocationAccount, E.ResourceStockChangeAccount):
            parents = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.ResourceDynamicsAccount, parents)
            for act in (E.NaturalResourceExtraction, E.ResourceRegeneration): self.assertNotIn(act, parents)
        parents = set(self.all.transitive_objects(E.ResourceManagementPlan, RDFS.subClassOf))
        self.assertIn(E.ActivityPlan, parents)
        self.assertNotIn(E.EconomicActivity, parents)

    def test_two_unseen_domains_share_account_pattern(self):
        data = Graph()
        for account, subject, context, observation in (
            (X.fishAssessment, X.fishStock, X.fishingPeriod, X.fishMeasurement),
            (X.groundwaterAssessment, X.groundwater, X.droughtPeriod, X.waterMeasurement)):
            data.add((account, RDF.type, E.ResourceDepletionAssessment))
            data.add((account, E.environmentalReferent, subject))
            data.add((account, E.environmentalInteractionContext, context))
            data.add((account, E.resourceDynamicsPhysicalObservation, observation))
        inferred_accounts = set()
        for subject, typ in data.subject_objects(RDF.type):
            if E.ResourceDynamicsAccount in set(self.all.transitive_objects(typ, RDFS.subClassOf)):
                inferred_accounts.add(subject)
        self.assertEqual(inferred_accounts, {X.fishAssessment, X.groundwaterAssessment})
        for account in inferred_accounts:
            self.assertEqual(len(list(data.objects(account, E.environmentalReferent))), 1)
            self.assertEqual(len(list(data.objects(account, E.resourceDynamicsPhysicalObservation))), 1)
            self.assertNotIn((account, RDF.type, E.NaturalResourceExtraction), data)
            self.assertNotIn((account, RDF.type, E.ResourceRegeneration), data)

    def test_renewability_does_not_imply_sustainability(self):
        supers = set(self.all.transitive_objects(E.ResourceRenewabilityAssessment, RDFS.subClassOf))
        self.assertNotIn(E.ResourceSustainabilityAccount, supers)
        self.assertNotIn(E.NaturalResourceExtraction, supers)

if __name__ == '__main__': unittest.main()
