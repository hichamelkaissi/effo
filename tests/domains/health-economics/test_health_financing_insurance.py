from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/health-economics/health-economics-financing-insurance.ttl'
FIXTURE = ROOT / 'tests/fixtures/health-economics/financing-insurance-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/health-financing/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class HealthFinancingInsuranceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_import_closure_resolves_and_reuses_existing_vocabularies(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for iri in ('ontology/domains/health-economics-economic-evaluation', 'ontology/domains/actuarial-finance-insurance-foundations', 'ontology/domains/public-economics/public-finance-arrangements'):
            self.assertIn(E[iri], seen)
        for typ in (E.InsuranceArrangementAccount, E.InsuranceCoverageSpecification, E.PublicFinanceArrangementSpecification, E.HealthCostAccount, E.HealthServiceAccount):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_entity_names_are_explanatory_and_declarations_unique(self):
        terms = {s for kind in KINDS for s in self.module.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'duplicate {term} in {path}')

    def test_accounts_are_descriptions_and_do_not_assert_events_or_rights(self):
        for typ in (E.HealthFinancingAccount, E.HealthCoverageAssessment, E.HealthFinancialProtectionAssessment):
            supers = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.InformationContent, supers)
            for other in (E.EconomicAgreement, E.EconomicRight, E.PaymentActivity, E.HealthcareIntervention, E.InsuranceCoverageSpecification):
                self.assertNotIn(other, supers)
        self.assertIn(E.HealthFinancingAccount, set(self.all.transitive_objects(E.HealthCoverageAssessment, RDFS.subClassOf)))
        for node in (X.insuranceFinancing, X.coverageAssessment, X.costDescription, X.serviceDescription):
            for typ in (E.EconomicRight, E.PaymentActivity, E.HealthcareIntervention):
                self.assertNotIn((node, RDF.type, typ), self.fixture)

    def test_range_links_reuse_existing_descriptions(self):
        expected = {E.healthFinancingInsuranceArrangement: E.InsuranceArrangementAccount,
                    E.healthFinancingInsuranceCoverage: E.InsuranceCoverageSpecification,
                    E.healthFinancingPublicArrangement: E.PublicFinanceArrangementSpecification,
                    E.healthFinancingServiceAccount: E.HealthServiceAccount,
                    E.healthFinancingCostAccount: E.HealthCostAccount,
                    E.healthFinancingCoverageAssessment: E.HealthCoverageAssessment}
        for prop, typ in expected.items():
            self.assertEqual(list(self.module.objects(prop, RDFS.range)), [typ])
            self.assertEqual(list(self.module.objects(prop, RDFS.domain)), [E.HealthFinancingAccount])

    def test_public_and_insurance_examples_remain_distinct_and_contextual(self):
        self.assertIn((X.insuranceFinancing, E.healthFinancingInsuranceCoverage, X.coverageSpecification), self.fixture)
        self.assertIn((X.insuranceFinancing, E.healthFinancingCoverageAssessment, X.coverageAssessment), self.fixture)
        self.assertIn((X.publicFinancing, E.healthFinancingPublicArrangement, X.publicArrangement), self.fixture)
        self.assertFalse(list(self.fixture.objects(X.publicFinancing, E.healthFinancingInsuranceCoverage)))
        self.assertNotEqual(self.fixture.value(X.publicFinancing, E.healthFinancingAccountContext), self.fixture.value(X.insuranceFinancing, E.healthFinancingAccountContext))
        self.assertNotIn((X.coverageAssessment, OWL.sameAs, X.coverageSpecification), self.fixture)
        self.assertNotIn((X.coverageAssessment, RDF.type, E.InsuranceCoverageSpecification), self.fixture)
        self.assertNotIn((X.insuranceClaim, RDF.type, E.EconomicRight), self.fixture)

if __name__ == '__main__': unittest.main()
