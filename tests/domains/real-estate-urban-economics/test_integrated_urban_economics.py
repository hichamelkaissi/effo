from pathlib import Path
import sys
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
from rdflib.collection import Collection
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.scoped_conditional_reasoning import derive_model_results_with_trace, compare_model_snapshots
DIRECTORY = ROOT / 'ontology/domains/real-estate-urban-economics'
MODULE = DIRECTORY / 'real-estate-urban-economics.ttl'
FIXTURE = ROOT / 'tests/fixtures/real-estate-urban-economics/integrated-urban-reasoning.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/integrated-urban-reasoning/')

class IntegratedUrbanEconomicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {}; cls.files = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology identifier: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_umbrella_imports_all_stages_and_energy_is_separate(self):
        roots = list(self.module.subjects(RDF.type, OWL.Ontology))
        self.assertEqual(roots, [E['ontology/domains/real-estate-urban-economics']])
        pending = roots[:]; seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved local import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        stems = ('foundations', 'property-markets', 'spatial-structure', 'housing-development', 'valuation-investment', 'planning-policy', 'evidence-reasoning')
        for stem in stems:
            self.assertIn(E['ontology/domains/real-estate-urban-economics-' + stem], seen)
        self.assertIn(E['ontology/domains/energy-natural-resource-economics'], self.index)
        self.assertNotIn(E['ontology/domains/energy-natural-resource-economics'], seen)

    def test_unique_entity_declarations(self):
        kinds = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty); new = {}
        for path, graph in self.files.items():
            if path.parent != DIRECTORY: continue
            for kind in kinds:
                for term in graph.subjects(RDF.type, kind):
                    self.assertNotIn(term, new, f'duplicate within domain: {term}')
                    new[term] = path
        self.assertTrue(new)
        for path, graph in self.files.items():
            if path.parent == DIRECTORY: continue
            for kind in kinds:
                for term in graph.subjects(RDF.type, kind): self.assertNotIn(term, new, f'duplicate {term} in {path}')

    def test_new_named_classes_have_no_explicit_disjoint_superclasses(self):
        # A named-subclass screen, not a full OWL consistency proof.
        pairs = set()
        for a, b in self.all.subject_objects(OWL.disjointWith): pairs.update(((a, b), (b, a)))
        for ax in self.all.subjects(RDF.type, OWL.AllDisjointClasses):
            for node in self.all.objects(ax, OWL.members):
                items = list(Collection(self.all, node)); pairs.update((a, b) for a in items for b in items if a != b)
        for path, graph in self.files.items():
            if path.parent != DIRECTORY: continue
            for cls in graph.subjects(RDF.type, OWL.Class):
                supers = set(self.all.transitive_objects(cls, RDFS.subClassOf)) | {cls}
                for a, b in pairs: self.assertFalse(a in supers and b in supers, f'{cls} subclasses disjoint {a} and {b}')

    def test_contextual_cross_domain_representation(self):
        expected = {X.useDescription: E.LandUseAccount, X.occupancy: E.PropertyOccupancyAccount,
                    X.accessibility: E.SpatialAccessibilityAssessment, X.housingNeed: E.HousingNeedAssessment,
                    X.valuation: E.PropertyValuationAccount, X.policy: E.LandUsePolicyAccount,
                    X.energySupply: E.EnergySupplyAccount, X.research: E.SpatialResearchAccount}
        for account, typ in expected.items(): self.assertIn((account, RDF.type, typ), self.fixture)
        for account, predicate in ((X.useDescription, E.landUseAccountContext), (X.occupancy, E.propertyOccupancyContext), (X.accessibility, E.spatialInteractionContext), (X.housingNeed, E.housingAssessmentContext), (X.valuation, E.propertyValuationContext), (X.policy, E.spatialPlanningContext), (X.energySupply, E.energySystemAccountContext), (X.research, E.spatialResearchContext)):
            self.assertIn((account, predicate, X.urbanContext), self.fixture)
        self.assertNotIn((X.policy, RDF.type, E.LegalApplicabilityRecord), self.fixture)
        self.assertNotIn((X.useDescription, RDF.type, E.BuildingConstruction), self.fixture)

    def test_scoped_reasoning_and_missing_bridge(self):
        original = set(self.fixture); result = derive_model_results_with_trace(self.fixture)
        self.assertEqual(original, set(self.fixture))
        self.assertEqual(set(result.objects(None, E.resultContent)), {X.conditionalAccessConclusion, X.conditionalPlanningConclusion, X.otherConclusion})
        first = next(result.subjects(E.resultContent, X.conditionalAccessConclusion))
        second = next(result.subjects(E.resultContent, X.conditionalPlanningConclusion))
        self.assertEqual(set(result.objects(first, E.resultPremise)), {X.spatialPremise, X.energyBridgePremise})
        self.assertIn((second, E.resultDependency, first), result)
        revised = self.fixture + Graph(); revised.remove((X.urbanApplication, E.applicationPremise, X.energyBridgePremise))
        revised.add((X.assertion, E.assertsContent, X.energyBridgePremise))
        self.assertEqual(set(derive_model_results_with_trace(revised).objects(None, E.resultContent)), {X.otherConclusion})
        change = compare_model_snapshots(self.fixture, revised)
        self.assertEqual({x[-1] for x in change['no_longer_derivable']}, {X.conditionalAccessConclusion, X.conditionalPlanningConclusion})
        self.assertEqual({x[-1] for x in change['still_derivable']}, {X.otherConclusion})
        self.assertEqual(change['assessment_status'], 'not_assessed')

    def test_wrong_model_or_context_does_not_leak_results(self):
        for predicate, replacement in ((E.applicationContext, X.otherContext), (E.usesSpecification, X.otherModel)):
            graph = self.fixture + Graph(); graph.remove((X.urbanApplication, predicate, None)); graph.add((X.urbanApplication, predicate, replacement))
            self.assertEqual(set(derive_model_results_with_trace(graph).objects(None, E.resultContent)), {X.otherConclusion})
        self.assertNotIn((X.accessibilityClaim, RDF.type, E.ScientificResult), self.fixture)
        self.assertNotIn((X.conditionalPlanningConclusion, RDF.type, E.GuardianInferenceWarrant), self.fixture)

if __name__ == '__main__': unittest.main()
