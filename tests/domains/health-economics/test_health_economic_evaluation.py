from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/health-economics/health-economics-economic-evaluation.ttl'
FIXTURE = ROOT / 'tests/fixtures/health-economics/economic-evaluation-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/health-evaluation/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class HealthEconomicEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_imports_resolve_and_reuse_foundation(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for iri in ('ontology/domains/health-economics-services-access', 'ontology/domains/health-economics-foundations', 'ontology/core/measurement'):
            self.assertIn(E[iri], seen)
        for typ in (E.HealthEconomicAssessment, E.HealthEconomicAlternativeAccount, E.MonetaryMeasurement, E.QuantityValue):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_new_entity_names_and_declarations(self):
        terms = {s for kind in KINDS for s in self.module.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'duplicate {term} in {path}')

    def test_evaluation_and_measures_are_descriptions(self):
        self.assertIn(E.HealthEconomicAssessment, set(self.all.transitive_objects(E.HealthEconomicEvaluation, RDFS.subClassOf)))
        for typ in (E.HealthEconomicEvaluation, E.HealthEconomicComparisonAccount, E.HealthOutcomeMeasureAccount, E.HealthCostAccount):
            supers = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.InformationContent, supers)
            for other in (E.HealthcareIntervention, E.PaymentActivity, E.HealthCondition): self.assertNotIn(other, supers)
        self.assertNotIn((X.evaluation, RDF.type, E.HealthcareIntervention), self.fixture)
        self.assertNotIn((X.costAccount, RDF.type, E.PaymentActivity), self.fixture)

    def test_reference_and_candidate_roles_remain_directional(self):
        self.assertIn((X.comparison, E.healthComparisonCandidateAlternative, X.candidate), self.fixture)
        self.assertIn((X.comparison, E.healthComparisonReferenceAlternative, X.reference), self.fixture)
        self.assertNotIn((X.comparison, E.healthComparisonCandidateAlternative, X.reference), self.fixture)
        self.assertNotIn((E.healthComparisonCandidateAlternative, OWL.equivalentProperty, E.healthComparisonReferenceAlternative), self.all)
        self.assertNotIn((X.candidate, OWL.sameAs, X.reference), self.fixture)

    def test_cost_outcome_and_resource_descriptions_remain_separate(self):
        self.assertEqual(list(self.module.objects(E.healthCostMonetaryMeasurement, RDFS.range)), [E.MonetaryMeasurement])
        self.assertEqual(list(self.module.objects(E.healthOutcomeMeasureQuantity, RDFS.range)), [E.QuantityValue])
        self.assertIn((X.costAccount, E.healthCostResourceUseAccount, X.resourceUse), self.fixture)
        self.assertNotIn((X.resourceUse, RDF.type, E.MonetaryMeasurement), self.fixture)
        self.assertNotIn((X.outcomeMeasure, RDF.type, E.RatioMeasurement), self.fixture)
        self.assertNotIn((X.comparisonClaim, RDF.type, E.ScientificResult), self.fixture)

if __name__ == '__main__': unittest.main()
