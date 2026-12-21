from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/health-economics/health-economics-foundations.ttl'
FIXTURE = ROOT / 'tests/fixtures/health-economics/health-foundations-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/health-foundations/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class HealthFoundationsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_import_closure_and_existing_health_vocabulary(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for iri in ('ontology/core/decisions', 'ontology/domains/development-economics-human-capital-health-demography'):
            self.assertIn(E[iri], seen)
        for typ in (E.DevelopmentHealthBurdenAssessment, E.EvidenceAssessment, E.ServiceProvision):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_unique_self_explanatory_entity_names(self):
        terms = {s for kind in KINDS for s in self.module.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, kind) in graph for kind in KINDS), f'duplicate {term}: {path}')

    def test_accounts_are_distinct_from_interventions_and_conditions(self):
        for typ in (E.HealthServiceAccount, E.HealthOutcomeAccount, E.HealthEconomicAssessment):
            supers = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.InformationContent, supers)
            for other in (E.HealthCondition, E.HealthcareIntervention, E.EconomicValueRecord): self.assertNotIn(other, supers)
        self.assertIn(E.Process, set(self.all.transitive_objects(E.HealthcareIntervention, RDFS.subClassOf)))
        self.assertIn(E.State, set(self.all.transitive_objects(E.HealthCondition, RDFS.subClassOf)))

    def test_contextual_appraisal_links_but_does_not_assert_outcomes(self):
        self.assertIn((X.healthAppraisal, E.healthEconomicAssessmentOutcome, X.healthOutcome), self.fixture)
        self.assertIn((X.healthOutcome, E.healthOutcomeAccountContext, X.communityContext), self.fixture)
        self.assertIn((X.healthAppraisal, E.healthEconomicAssessmentProposition, X.appraisalClaim), self.fixture)
        self.assertNotIn((X.healthAppraisal, RDF.type, E.HealthcareIntervention), self.fixture)
        self.assertNotIn((X.outcomeClaim, RDF.type, E.HealthCondition), self.fixture)
        self.assertEqual(list(self.module.objects(E.healthEconomicAssessmentEvidence, RDFS.range)), [E.EvidenceAssessment])

    def test_alternatives_remain_separately_identified(self):
        alternatives = set(self.fixture.objects(X.healthAppraisal, E.healthEconomicAssessmentAlternative))
        self.assertEqual(alternatives, {X.proposedCare, X.existingCare})
        for alternative in alternatives:
            self.assertIn((alternative, RDF.type, E.HealthEconomicAlternativeAccount), self.fixture)
            self.assertEqual(list(self.fixture.objects(alternative, E.healthEconomicAlternativeContext)), [X.communityContext])
            self.assertNotIn((alternative, RDF.type, E.HealthcareIntervention), self.fixture)
        self.assertNotIn((X.proposedCare, OWL.sameAs, X.existingCare), self.fixture)

    def test_resource_use_description_is_not_an_actual_use_or_cost(self):
        self.assertIn((X.healthAppraisal, E.healthEconomicAssessmentResourceUse, X.resourceUseDescription), self.fixture)
        supers = set(self.all.transitive_objects(E.HealthResourceUseAccount, RDFS.subClassOf))
        self.assertIn(E.InformationContent, supers)
        for kind in (E.ResourceUseRecord, E.MonetaryMeasurement, E.EconomicValueRecord):
            self.assertNotIn(kind, supers)
        self.assertEqual(list(self.module.objects(E.healthResourceUseQuantity, RDFS.range)), [E.QuantityValue])
        self.assertNotIn((X.resourceUseDescription, RDF.type, E.ResourceUseRecord), self.fixture)

if __name__ == '__main__': unittest.main()
