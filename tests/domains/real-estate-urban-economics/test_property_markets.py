from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/real-estate-urban-economics/real-estate-urban-economics-property-markets.ttl'
FIXTURE = ROOT / 'tests/fixtures/real-estate-urban-economics/property-market-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/property-market/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class PropertyMarketsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            g = Graph().parse(path, format='turtle'); cls.files[path] = g; cls.all += g
            for h in g.subjects(RDF.type, OWL.Ontology):
                if h in cls.index: raise AssertionError(f'duplicate ontology IRI {h}')
                cls.index[h] = g
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_local_imports_and_reused_terms(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            h = pending.pop()
            if h in seen: continue
            self.assertIn(h, self.index, f'unresolved import: {h}')
            seen.add(h); pending.extend(self.index[h].objects(h, OWL.imports))
        for h in ('ontology/domains/real-estate-urban-economics-foundations', 'ontology/domains/institutional-economics-economic-history-rights-enforcement', 'ontology/domains/market-microstructure/market-mechanisms'):
            self.assertIn(E[h], seen)
        for typ in (E.EconomicRight, E.InstitutionalRightsArrangementAccount, E.MarketMechanismSpecification):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_new_names_unique_and_documented(self):
        terms = {s for k in KINDS for s in self.module.subjects(RDF.type, k)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'duplicate {term}: {path}')

    def test_tenure_description_is_not_legal_right_or_agreement(self):
        supers = set(self.all.transitive_objects(E.PropertyTenureAccount, RDFS.subClassOf))
        self.assertIn(E.InstitutionalRightsArrangementAccount, supers)
        self.assertIn(E.InformationContent, supers)
        for typ in (E.EconomicRight, E.EconomicAgreement, E.PropertyTenancyAgreement): self.assertNotIn(typ, supers)
        self.assertIn(E.EconomicAgreement, set(self.all.transitive_objects(E.PropertyTenancyAgreement, RDFS.subClassOf)))
        self.assertNotIn((X.tenureReport, RDF.type, E.EconomicRight), self.fixture)
        self.assertNotIn((X.tenureReport, RDF.type, E.PropertyTenancyAgreement), self.fixture)

    def test_two_market_perspectives_share_pattern_without_equivalence(self):
        analyses = set(self.fixture.subjects(RDF.type, E.RealEstateMarketAnalysis))
        self.assertEqual(analyses, {X.spaceAnalysis, X.assetAnalysis})
        for a in analyses:
            self.assertEqual(len(list(self.fixture.objects(a, E.realEstateMarketAnalysisMarket))), 1)
            self.assertEqual(len(list(self.fixture.objects(a, E.realEstateMarketAnalysisProposition))), 1)
        self.assertNotIn((X.spaceMarket, OWL.sameAs, X.assetMarket), self.fixture)
        self.assertNotIn((X.occupancyReport, RDF.type, E.EconomicRight), self.fixture)
        self.assertEqual(list(self.module.objects(E.realEstateMarketAnalysisMechanism, RDFS.range)), [E.MarketMechanismSpecification])

if __name__ == '__main__': unittest.main()
