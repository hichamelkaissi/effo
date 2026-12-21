from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/real-estate-urban-economics/real-estate-urban-economics-valuation-investment.ttl'
FIXTURE = ROOT / 'tests/fixtures/real-estate-urban-economics/valuation-investment-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/property-investment/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class ValuationInvestmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_import_closure_reuses_existing_concepts(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for iri in ('ontology/domains/real-estate-urban-economics-housing-development', 'ontology/domains/corporate-finance-valuation-scenarios', 'ontology/domains/financial-mathematics-interest-cash-flows', 'ontology/domains/risk-management/risk-situations', 'ontology/extensions/epistemology/guarded-cross-domain-generalisation'):
            self.assertIn(E[iri], seen)
        for typ in (E.ValuationRecord, E.FinancialCashFlowScheduleAccount, E.ScopedGeneralisationAssessment):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_names_unique_and_documented(self):
        terms = {s for kind in KINDS for s in self.module.subjects(RDF.type, kind)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'duplicate {term}: {path}')

    def test_appraisal_and_valuation_are_not_transactions(self):
        for typ in (E.PropertyValuationAccount, E.RealEstateInvestmentAppraisal):
            supers = set(self.all.transitive_objects(typ, RDFS.subClassOf))
            self.assertIn(E.InformationContent, supers)
            for target in (E.InvestmentActivity, E.MarketTransaction, E.ValuationRecord):
                self.assertNotIn(target, supers)
        self.assertNotIn((X.appraisal, RDF.type, E.InvestmentActivity), self.fixture)
        self.assertNotIn((X.valuationAccount, RDF.type, E.ValuationRecord), self.fixture)

    def test_forecast_flows_and_uncertainty_are_separately_typed(self):
        self.assertEqual(list(self.module.objects(E.propertyInvestmentCashFlowSchedule, RDFS.range)), [E.FinancialCashFlowScheduleAccount])
        self.assertEqual(list(self.module.objects(E.propertyInvestmentUncertainty, RDFS.range)), [E.UncertaintyDescription])
        self.assertNotIn((X.forecastCashFlows, RDF.type, E.PaymentActivity), self.fixture)
        self.assertNotIn(E.ProbabilityMeasureSpecification, set(self.all.transitive_objects(E.UncertaintyDescription, RDFS.subClassOf)))

    def test_scoped_transfer_records_conditions_not_warrant(self):
        self.assertEqual(list(self.module.objects(E.propertyInvestmentGeneralisationAssessment, RDFS.range)), [E.ScopedGeneralisationAssessment])
        self.assertIn((X.transferReview, E.scopedGeneralisationAssessmentSourceContext, X.sourceContext), self.fixture)
        self.assertIn((X.transferReview, E.scopedGeneralisationAssessmentTargetContext, X.marketContext), self.fixture)
        self.assertIn((X.transferReview, E.scopedGeneralisationAssessmentProposedPremise, X.transferPremise), self.fixture)
        self.assertIn((X.transferReview, E.scopedGeneralisationAssessmentCandidateConclusion, X.candidateConclusion), self.fixture)
        self.assertFalse(list(self.fixture.objects(X.transferReview, E.scopedGeneralisationAssessmentReviewWarrant)))
        self.assertNotIn((X.candidateConclusion, RDF.type, E.ScientificResult), self.fixture)

if __name__ == '__main__': unittest.main()
