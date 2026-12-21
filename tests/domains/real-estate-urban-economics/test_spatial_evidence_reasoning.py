from pathlib import Path
import sys
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.scoped_conditional_reasoning import derive_model_results_with_trace, compare_model_snapshots
MODULE = ROOT / 'ontology/domains/real-estate-urban-economics/real-estate-urban-economics-evidence-reasoning.ttl'
FIXTURE = ROOT / 'tests/fixtures/real-estate-urban-economics/spatial-conditional-reasoning.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/spatial-reasoning/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class SpatialEvidenceReasoningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_imports_and_reused_concepts(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for iri in ('ontology/domains/real-estate-urban-economics-planning-policy', 'ontology/extensions/scoped-conditional-inference', 'ontology/extensions/epistemology/guarded-cross-domain-generalisation'):
            self.assertIn(E[iri], seen)
        for typ in (E.ScopedInferenceRule, E.ModelApplication, E.ScopedGeneralisationAssessment, E.EvidenceAssessment):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_identifiers_unique_and_explained(self):
        terms = {s for kind in KINDS for s in self.module.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'duplicate {term}: {path}')

    def test_scoped_reasoner_derives_chain_and_witnesses(self):
        before = set(self.fixture); result = derive_model_results_with_trace(self.fixture)
        self.assertEqual(before, set(self.fixture))
        self.assertEqual(set(result.objects(None, E.resultContent)), {X.conditionalAccessibilityConclusion, X.conditionalPlanningConclusion, X.otherConditionalConclusion})
        first = next(result.subjects(E.resultContent, X.conditionalAccessibilityConclusion))
        second = next(result.subjects(E.resultContent, X.conditionalPlanningConclusion))
        self.assertEqual(set(result.objects(first, E.resultPremise)), {X.spatialInputPremise, X.accessibilityBridgePremise})
        self.assertEqual(set(result.objects(second, E.resultDependency)), {first})
        self.assertIn((first, E.resultApplication, X.urbanApplication), result)
        self.assertIn((second, E.resultSpecification, X.urbanModel), result)
        self.assertNotIn((X.urbanApplication, E.applicationPremise, X.conditionalPlanningConclusion), self.fixture)

    def test_removing_bridge_removes_dependent_results_only(self):
        revised = self.fixture + Graph()
        revised.remove((X.urbanApplication, E.applicationPremise, X.accessibilityBridgePremise))
        revised.add((X.sourceAssertion, E.assertsContent, X.accessibilityBridgePremise))
        result = derive_model_results_with_trace(revised)
        self.assertEqual(set(result.objects(None, E.resultContent)), {X.otherConditionalConclusion})
        change = compare_model_snapshots(self.fixture, revised)
        self.assertEqual({row[-1] for row in change['no_longer_derivable']}, {X.conditionalAccessibilityConclusion, X.conditionalPlanningConclusion})
        self.assertEqual({row[-1] for row in change['still_derivable']}, {X.otherConditionalConclusion})
        self.assertEqual(change['assessment_status'], 'not_assessed')

    def test_context_or_model_mismatch_blocks_only_affected_application(self):
        for predicate, replacement in ((E.applicationContext, X.otherContext), (E.usesSpecification, X.otherModel)):
            graph = self.fixture + Graph(); graph.remove((X.urbanApplication, predicate, None)); graph.add((X.urbanApplication, predicate, replacement))
            self.assertEqual(set(derive_model_results_with_trace(graph).objects(None, E.resultContent)), {X.otherConditionalConclusion})

    def test_claim_and_source_do_not_become_accepted_premise_or_evidence(self):
        self.assertIn((X.sourceAssertion, E.assertsContent, X.reportedClaim), self.fixture)
        self.assertFalse(list(self.fixture.triples((None, E.applicationPremise, X.reportedClaim))))
        self.assertNotIn((X.reportedClaim, RDF.type, E.ScientificResult), self.fixture)
        self.assertNotIn((X.urbanApplication, RDF.type, E.EvidenceAssessment), self.fixture)
        supers = set(self.all.transitive_objects(E.SpatialResearchAccount, RDFS.subClassOf))
        self.assertIn(E.InformationContent, supers)
        self.assertNotIn(E.ScientificResult, supers)

if __name__ == '__main__': unittest.main()
