from pathlib import Path
import re
import sys
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.scoped_conditional_reasoning import derive_model_results_with_trace, compare_model_snapshots
MODULE = ROOT / 'ontology/domains/energy-natural-resource-economics/energy-natural-resource-economics-evidence-reasoning.ttl'
FIXTURE = ROOT / 'tests/fixtures/energy-natural-resource-economics/resource-conditional-inference.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/resource-conditional-reasoning/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class ResourceEvidenceReasoningTests(unittest.TestCase):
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

    def test_import_closure_and_reuse(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'missing import {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        self.assertIn(E['ontology/domains/energy-natural-resource-economics-investment-appraisal'], seen)
        self.assertIn(E['ontology/extensions/scoped-conditional-inference'], seen)
        self.assertIn(E['ontology/extensions/epistemology/guarded-cross-domain-generalisation'], seen)
        for typ in (E.ScopedInferenceRule, E.ModelApplication, E.ScopedGeneralisationAssessment, E.EvidenceAssessment):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_identifiers_are_unique_and_fully_named(self):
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

    def test_real_conditional_chain_has_witnesses(self):
        before = set(self.fixture)
        results = derive_model_results_with_trace(self.fixture)
        self.assertEqual(before, set(self.fixture))
        self.assertEqual(set(results.objects(None, E.resultContent)), {X.conditionalAvailabilityConclusion, X.conditionalPlanningConclusion, X.otherConditionalConclusion})
        first = next(results.subjects(E.resultContent, X.conditionalAvailabilityConclusion))
        second = next(results.subjects(E.resultContent, X.conditionalPlanningConclusion))
        self.assertEqual(set(results.objects(first, E.resultPremise)), {X.observedTrendPremise, X.bridgePremise})
        self.assertEqual(set(results.objects(second, E.resultDependency)), {first})
        self.assertIn((first, E.resultApplication, X.resourceApplication), results)
        self.assertIn((second, E.resultSpecification, X.resourceModel), results)
        self.assertNotIn((X.resourceApplication, E.applicationPremise, X.conditionalPlanningConclusion), self.fixture)

    def test_missing_bridge_prevents_chain_but_preserves_other_domain(self):
        revised = self.fixture + Graph()
        revised.remove((X.resourceApplication, E.applicationPremise, X.bridgePremise))
        # A report citing the missing proposition cannot substitute for adoption.
        revised.add((X.sourceAssertion, E.assertsContent, X.bridgePremise))
        results = derive_model_results_with_trace(revised)
        self.assertEqual(set(results.objects(None, E.resultContent)), {X.otherConditionalConclusion})
        comparison = compare_model_snapshots(self.fixture, revised)
        self.assertEqual({row[-1] for row in comparison['no_longer_derivable']}, {X.conditionalAvailabilityConclusion, X.conditionalPlanningConclusion})
        self.assertEqual({row[-1] for row in comparison['still_derivable']}, {X.otherConditionalConclusion})
        self.assertEqual(comparison['assessment_status'], 'not_assessed')

    def test_changed_context_or_model_blocks_only_that_application(self):
        for predicate, replacement in ((E.applicationContext, X.otherContext), (E.usesSpecification, X.otherModel)):
            revised = self.fixture + Graph()
            revised.remove((X.resourceApplication, predicate, None))
            revised.add((X.resourceApplication, predicate, replacement))
            results = derive_model_results_with_trace(revised)
            self.assertEqual(set(results.objects(None, E.resultContent)), {X.otherConditionalConclusion})

    def test_links_do_not_promote_claims_to_truth_or_warrant(self):
        self.assertIn((X.sourceAssertion, E.assertsContent, X.reportedClaim), self.fixture)
        self.assertFalse(list(self.fixture.triples((None, E.applicationPremise, X.reportedClaim))))
        self.assertNotIn((X.reportedClaim, RDF.type, E.ScientificResult), self.fixture)
        self.assertNotIn((X.resourceApplication, RDF.type, E.EvidenceAssessment), self.fixture)
        supers = set(self.all.transitive_objects(E.ResourceResearchAccount, RDFS.subClassOf))
        self.assertIn(E.InformationContent, supers)
        self.assertNotIn(E.ScientificResult, supers)

if __name__ == '__main__': unittest.main()
