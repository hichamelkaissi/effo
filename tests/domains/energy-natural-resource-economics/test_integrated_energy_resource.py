from pathlib import Path
import sys
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
from rdflib.collection import Collection

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.scoped_conditional_reasoning import derive_model_results_with_trace, compare_model_snapshots
DIRECTORY = ROOT / 'ontology/domains/energy-natural-resource-economics'
MODULE = DIRECTORY / 'energy-natural-resource-economics.ttl'
FIXTURE = ROOT / 'tests/fixtures/energy-natural-resource-economics/integrated-resource-reasoning.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/integrated-resource-reasoning/')

class IntegratedEnergyResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = {}; cls.all = Graph(); cls.files = {}
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle')
            cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology identifier: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]
        cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_umbrella_closure_contains_every_stage(self):
        roots = list(self.module.subjects(RDF.type, OWL.Ontology))
        self.assertEqual(roots, [E['ontology/domains/energy-natural-resource-economics']])
        self.assertFalse(list(self.module.subjects(RDF.type, OWL.Class)))
        pending = roots[:]; seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved local import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        stems = ('foundations', 'resource-allocation', 'energy-systems', 'environmental-impacts', 'governance', 'investment-appraisal', 'evidence-reasoning')
        for stem in stems:
            self.assertIn(E['ontology/domains/energy-natural-resource-economics-' + stem], seen)

    def test_no_duplicate_named_entities_across_domain_and_baseline(self):
        kinds = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
        new = {}
        for path, graph in self.files.items():
            if path.parent != DIRECTORY: continue
            for kind in kinds:
                for term in graph.subjects(RDF.type, kind):
                    self.assertNotIn(term, new, f'duplicate within domain: {term}')
                    new[term] = (path, kind)
        self.assertTrue(new)
        for path, graph in self.files.items():
            if path.parent == DIRECTORY: continue
            for kind in kinds:
                for term in graph.subjects(RDF.type, kind):
                    self.assertNotIn(term, new, f'duplicate baseline declaration: {term} in {path}')

    def test_no_named_subclass_conflicts_in_explicit_disjoint_pairs(self):
        # Useful structural screen, not an OWL consistency proof.
        pairs = set()
        for a, b in self.all.subject_objects(OWL.disjointWith):
            pairs.add((a, b)); pairs.add((b, a))
        for ax in self.all.subjects(RDF.type, OWL.AllDisjointClasses):
            for node in self.all.objects(ax, OWL.members):
                items = list(Collection(self.all, node))
                pairs.update((a, b) for a in items for b in items if a != b)
        classes = {c for p, g in self.files.items() if p.parent == DIRECTORY for c in g.subjects(RDF.type, OWL.Class)}
        for cls in classes:
            supers = set(self.all.transitive_objects(cls, RDFS.subClassOf)) | {cls}
            for a, b in pairs:
                self.assertFalse(a in supers and b in supers, f'{cls} subclasses disjoint {a} and {b}')

    def test_shared_context_links_cross_domain_accounts_without_type_collapse(self):
        expected = {X.energyDemand: E.EnergyDemandAccount, X.environmentalImpact: E.EnvironmentalImpactAccount,
                    X.governance: E.ResourceGovernanceAccount, X.investmentAppraisal: E.ResourceInvestmentAppraisal,
                    X.research: E.ResourceResearchAccount}
        for account, typ in expected.items(): self.assertIn((account, RDF.type, typ), self.fixture)
        self.assertIn((X.energyDemand, E.energySystemAccountContext, X.scenario), self.fixture)
        self.assertIn((X.environmentalImpact, E.environmentalInteractionContext, X.scenario), self.fixture)
        self.assertIn((X.governance, E.resourceGovernanceContext, X.scenario), self.fixture)
        self.assertIn((X.investmentAppraisal, E.resourceInvestmentAppraisalContext, X.scenario), self.fixture)
        self.assertIn((X.research, E.resourceResearchContext, X.scenario), self.fixture)
        self.assertNotIn((X.limitDescription, RDF.type, E.EnvironmentalUnitAccount), self.fixture)
        self.assertNotIn((X.investmentAppraisal, RDF.type, E.InvestmentActivity), self.fixture)

    def test_qualified_inference_and_retraction_by_recomputation(self):
        initial = set(self.fixture); out = derive_model_results_with_trace(self.fixture)
        self.assertEqual(initial, set(self.fixture))
        self.assertEqual(set(out.objects(None, E.resultContent)), {X.conditionalImpactConclusion, X.conditionalAppraisalConclusion, X.otherConclusion})
        impact = next(out.subjects(E.resultContent, X.conditionalImpactConclusion))
        appraisal = next(out.subjects(E.resultContent, X.conditionalAppraisalConclusion))
        self.assertIn((appraisal, E.resultDependency, impact), out)
        self.assertEqual(set(out.objects(impact, E.resultPremise)), {X.resourceInputPremise, X.ecologicalBridgePremise})
        revised = self.fixture + Graph()
        revised.remove((X.application, E.applicationPremise, X.ecologicalBridgePremise))
        # Reporting the missing claim is not equivalent to adopting a model premise.
        revised.add((X.assertion, E.assertsContent, X.ecologicalBridgePremise))
        new = derive_model_results_with_trace(revised)
        self.assertEqual(set(new.objects(None, E.resultContent)), {X.otherConclusion})
        change = compare_model_snapshots(self.fixture, revised)
        self.assertEqual({x[-1] for x in change['no_longer_derivable']}, {X.conditionalImpactConclusion, X.conditionalAppraisalConclusion})
        self.assertEqual({x[-1] for x in change['still_derivable']}, {X.otherConclusion})
        self.assertEqual(change['assessment_status'], 'not_assessed')

    def test_no_scope_or_rule_leakage(self):
        for predicate, replacement in ((E.applicationContext, X.otherScenario), (E.usesSpecification, X.otherModel)):
            graph = self.fixture + Graph(); graph.remove((X.application, predicate, None)); graph.add((X.application, predicate, replacement))
            out = derive_model_results_with_trace(graph)
            self.assertEqual(set(out.objects(None, E.resultContent)), {X.otherConclusion})
        self.assertFalse(list(self.fixture.objects(X.research, E.resourceResearchGeneralisationAssessment)))
        self.assertNotIn((X.conditionalAppraisalConclusion, RDF.type, E.GuardianInferenceWarrant), self.fixture)

if __name__ == '__main__': unittest.main()
