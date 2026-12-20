from pathlib import Path
import re
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/energy-natural-resource-economics/energy-natural-resource-economics-investment-appraisal.ttl'
FIXTURE = ROOT / 'tests/fixtures/energy-natural-resource-economics/resource-investment-appraisal-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/resource-appraisal/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class ResourceInvestmentAppraisalTests(unittest.TestCase):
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

    def test_import_closure_uses_existing_ontologies(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'missing import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for stem in ('energy-natural-resource-economics-governance', 'financial-mathematics-interest-cash-flows', 'corporate-finance-valuation-scenarios', 'microeconomics-uncertainty'):
            self.assertIn(E['ontology/domains/' + stem], seen)
        self.assertIn(E['ontology/extensions/epistemology/guarded-cross-domain-generalisation'], seen)
        for typ in (E.EnvironmentalValuationAccount, E.FinancialTimeValueConvention, E.UncertaintyDescription, E.ScopedGeneralisationAssessment):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_entity_names_are_distinct_and_described(self):
        terms = {term for typ in KINDS for term in self.module.subjects(RDF.type, typ)}
        self.assertTrue(terms)
        for term in terms:
            name = str(term).removeprefix(str(E))
            self.assertRegex(name, r'^[A-Za-z][A-Za-z]*$')
            self.assertIsNone(re.search(r'(?:^|[a-z])(?:Stage|Phase|Module)[0-9]', name))
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, kind) in graph for kind in KINDS), f'{term} already declared in {path}')

    def test_appraisal_not_realised_investment_or_monetary_valuation(self):
        supers = set(self.all.transitive_objects(E.ResourceInvestmentAppraisal, RDFS.subClassOf))
        self.assertIn(E.InformationContent, supers)
        for typ in (E.InvestmentActivity, E.EnvironmentalValuationAccount, E.MonetaryMeasurement, E.EconomicValueRecord):
            self.assertNotIn(typ, supers)
        self.assertEqual(list(self.module.objects(E.resourceInvestmentAppraisalEnvironmentalValuation, RDFS.range)), [E.EnvironmentalValuationAccount])

    def test_financial_and_nonfinancial_cases_share_pattern(self):
        hits = {a for a in self.fixture.subjects(RDF.type, E.ResourceInvestmentAppraisal)
                if list(self.fixture.objects(a, E.resourceInvestmentAppraisalContext))
                and list(self.fixture.objects(a, E.resourceInvestmentAppraisalEnvironmentalValuation))}
        self.assertEqual(hits, {X.energyAppraisal, X.waterAppraisal})
        self.assertFalse(list(self.fixture.objects(X.waterAppraisal, E.resourceInvestmentAppraisalFinancialScenario)))
        self.assertFalse(list(self.fixture.objects(X.waterAppraisal, E.resourceInvestmentAppraisalTimeConvention)))
        self.assertIn((X.waterAppraisal, E.resourceInvestmentAppraisalUncertainty, X.waterUncertainty), self.fixture)

    def test_transfer_record_preserves_context_and_guard(self):
        self.assertEqual(list(self.module.objects(E.resourceInvestmentAppraisalGeneralisationAssessment, RDFS.range)), [E.ScopedGeneralisationAssessment])
        self.assertIn((X.proposedTransfer, E.scopedGeneralisationAssessmentSourceContext, X.sourceContext), self.fixture)
        self.assertIn((X.proposedTransfer, E.scopedGeneralisationAssessmentTargetContext, X.energyContext), self.fixture)
        self.assertIn((X.proposedTransfer, E.scopedGeneralisationAssessmentProposedPremise, X.transferPremise), self.fixture)
        self.assertIn((X.proposedTransfer, E.scopedGeneralisationAssessmentCandidateConclusion, X.transferConclusion), self.fixture)
        self.assertFalse(list(self.fixture.objects(X.proposedTransfer, E.scopedGeneralisationAssessmentReviewWarrant)))
        self.assertNotIn((X.energyAppraisal, RDF.type, E.InvestmentActivity), self.fixture)
        self.assertNotIn((X.transferConclusion, RDF.type, E.InvestmentActivity), self.fixture)

    def test_uncertainty_is_not_forced_into_probability(self):
        self.assertEqual(list(self.module.objects(E.resourceInvestmentAppraisalUncertainty, RDFS.range)), [E.UncertaintyDescription])
        self.assertNotIn(E.ProbabilityMeasureSpecification, set(self.all.transitive_objects(E.UncertaintyDescription, RDFS.subClassOf)))
        self.assertNotIn((X.waterUncertainty, RDF.type, E.ProbabilityMeasureSpecification), self.fixture)

if __name__ == '__main__': unittest.main()
