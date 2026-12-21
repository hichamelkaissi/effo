from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/real-estate-urban-economics/real-estate-urban-economics-planning-policy.ttl'
FIXTURE = ROOT / 'tests/fixtures/real-estate-urban-economics/planning-policy-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/spatial-policy/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class PlanningPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_import_closure_and_existing_semantics(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for iri in ('ontology/domains/real-estate-urban-economics-valuation-investment', 'ontology/domains/real-estate-urban-economics-housing-development', 'ontology/domains/institutional-economics-economic-history-rights-enforcement'):
            self.assertIn(E[iri], seen)
        for typ in (E.PropertyDevelopmentAccount, E.InstitutionalRuleInterpretationAccount, E.InstitutionalComplianceAssessment):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_unique_descriptive_names(self):
        terms = {s for kind in KINDS for s in self.module.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'duplicate {term} in {path}')

    def test_policy_and_decision_accounts_not_actual_or_legal_findings(self):
        for cls in (E.LandUsePolicyAccount, E.PlanningDecisionAccount):
            supers = set(self.all.transitive_objects(cls, RDFS.subClassOf))
            self.assertIn(E.SpatialPlanningAccount, supers)
            self.assertIn(E.InformationContent, supers)
            for typ in (E.EconomicActivity, E.LegalApplicabilityRecord, E.InstitutionalComplianceAssessment): self.assertNotIn(typ, supers)
        self.assertNotIn((X.decisionReport, RDF.type, E.LegalApplicabilityRecord), self.fixture)
        self.assertNotIn((X.proposal, RDF.type, E.BuildingConstruction), self.fixture)

    def test_shared_policy_pattern_across_contexts(self):
        accounts = set(self.fixture.subjects(RDF.type, E.SpatialPlanningAccount))
        self.assertEqual(accounts, {X.urbanPlanning, X.habitatPlanning})
        for account in accounts:
            self.assertEqual(len(list(self.fixture.objects(account, E.spatialPlanningSubject))), 1)
            self.assertEqual(len(list(self.fixture.objects(account, E.spatialPlanningContext))), 1)
            self.assertEqual(len(list(self.fixture.objects(account, E.spatialPlanningPolicyAccount))), 1)
        self.assertNotIn((X.habitatPlanning, E.spatialPlanningContext, X.urbanContext), self.fixture)
        self.assertNotIn((X.habitatPlanning, E.spatialPlanningRuleInterpretation, X.ruleInterpretation), self.fixture)

    def test_rule_and_evidence_are_separate_from_conclusions(self):
        self.assertEqual(list(self.module.objects(E.spatialPlanningRuleInterpretation, RDFS.range)), [E.InstitutionalRuleInterpretationAccount])
        self.assertEqual(list(self.module.objects(E.spatialPlanningComplianceAssessment, RDFS.range)), [E.InstitutionalComplianceAssessment])
        self.assertEqual(list(self.module.objects(E.spatialPlanningEvidenceAssessment, RDFS.range)), [E.EvidenceAssessment])
        self.assertIn((X.urbanPlanning, E.spatialPlanningRuleInterpretation, X.ruleInterpretation), self.fixture)
        self.assertNotIn((X.urbanPolicyClaim, RDF.type, E.BuildingConstruction), self.fixture)

if __name__ == '__main__': unittest.main()
