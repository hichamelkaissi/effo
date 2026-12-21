from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/health-economics/health-economics-services-access.ttl'
FIXTURE = ROOT / 'tests/fixtures/health-economics/services-access-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/health-services/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class HealthServicesAccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_local_import_closure_and_existing_types(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        self.assertIn(E['ontology/domains/health-economics-foundations'], seen)
        for typ in (E.HealthServiceAccount, E.HealthResourceUseAccount, E.HealthOutcomeAccount, E.EvidenceAssessment):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_new_names_unique_and_documented(self):
        terms = {s for kind in KINDS for s in self.module.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, kind) in graph for kind in KINDS), f'duplicate {term} in {path}')

    def test_service_descriptions_do_not_become_provision_or_outcomes(self):
        for typ in (E.HealthServiceCapacityAccount, E.HealthServiceAccessAssessment, E.HealthServiceUtilisationAccount, E.HealthServiceQualityAssessment):
            supers = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.HealthServiceAccount, supers)
            self.assertIn(E.InformationContent, supers)
            for other in (E.HealthcareIntervention, E.ServiceProvision, E.HealthCondition, E.HealthOutcomeAccount): self.assertNotIn(other, supers)
        self.assertNotIn((X.urbanAccess, RDF.type, E.ServiceProvision), self.fixture)
        self.assertNotIn((X.urbanQuality, RDF.type, E.HealthcareIntervention), self.fixture)

    def test_shared_access_pattern_keeps_contexts_distinct(self):
        accounts = set(self.fixture.subjects(RDF.type, E.HealthServiceAccessAssessment))
        self.assertEqual(accounts, {X.urbanAccess, X.ruralAccess})
        for a in accounts:
            self.assertEqual(len(list(self.fixture.objects(a, E.healthServiceAccountContext))), 1)
            self.assertEqual(len(list(self.fixture.objects(a, E.healthServiceAccountProposition))), 1)
        self.assertNotIn((X.ruralAccess, E.healthServiceAccountContext, X.urbanContext), self.fixture)
        self.assertNotIn((X.ruralAccess, RDF.type, E.HealthServiceUtilisationAccount), self.fixture)

    def test_linked_outcome_does_not_establish_causation(self):
        self.assertIn((X.urbanService, E.healthServiceAccountOutcome, X.urbanOutcome), self.fixture)
        self.assertEqual(list(self.module.objects(E.healthServiceAccountOutcome, RDFS.range)), [E.HealthOutcomeAccount])
        self.assertEqual(list(self.module.objects(E.healthServiceAccountEvidence, RDFS.range)), [E.EvidenceAssessment])
        self.assertNotIn((X.urbanOutcomeClaim, RDF.type, E.HealthCondition), self.fixture)
        self.assertNotIn((X.urbanService, RDF.type, E.HealthcareIntervention), self.fixture)

if __name__ == '__main__': unittest.main()
