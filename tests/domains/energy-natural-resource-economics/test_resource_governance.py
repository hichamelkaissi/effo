from pathlib import Path
import re
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/energy-natural-resource-economics/energy-natural-resource-economics-governance.ttl'
FIXTURE = ROOT / 'tests/fixtures/energy-natural-resource-economics/resource-governance-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/resource-governance/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class ResourceGovernanceTests(unittest.TestCase):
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

    def test_closure_includes_real_reused_modules(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'missing import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for stem in ('energy-natural-resource-economics-environmental-impacts', 'environmental-climate-economics-policy-market-mechanisms'):
            self.assertIn(E['ontology/domains/' + stem], seen)
        self.assertIn(E['ontology/domains/market-microstructure/market-mechanisms'], seen)
        for typ in (E.EnvironmentalPolicyInstrumentAccount, E.EnvironmentalUnitAccount, E.InstitutionalRightsArrangementAccount, E.MarketMechanismSpecification):
            self.assertIn((typ, RDF.type, OWL.Class), self.all)

    def test_no_entity_declaration_collision_and_full_names(self):
        for typ in KINDS:
            for term in self.module.subjects(RDF.type, typ):
                name = str(term).removeprefix(str(E))
                self.assertRegex(name, r'^[A-Za-z][A-Za-z]*$')
                self.assertIsNone(re.search(r'(?:^|[a-z])(?:Stage|Phase|Module)[0-9]', name))
                self.assertTrue(list(self.module.objects(term, RDFS.label)))
                self.assertTrue(list(self.module.objects(term, RDFS.comment)))
                for path, graph in self.files.items():
                    if path != MODULE:
                        self.assertFalse(any((term, RDF.type, kind) in graph for kind in KINDS), f'{term} already declared in {path}')

    def test_limit_account_is_not_unit_quantity_or_actual_emission(self):
        supers = set(self.all.transitive_objects(E.EnvironmentalLimitAccount, RDFS.subClassOf))
        self.assertIn(E.InformationContent, supers)
        for typ in (E.EnvironmentalUnitAccount, E.QuantityValue, E.EnvironmentalRelease, E.EconomicRight, E.EconomicObligation):
            self.assertNotIn(typ, supers)
        self.assertEqual(list(self.module.objects(E.environmentalLimitQuantity, RDFS.range)), [E.QuantityValue])
        self.assertNotIn((X.periodLimit, RDF.type, E.EnvironmentalUnitAccount), self.fixture)
        self.assertNotIn((X.allowanceDescription, RDF.type, E.EnvironmentalLimitAccount), self.fixture)

    def test_contextual_pattern_covers_trading_and_community(self):
        results = {s for s in self.fixture.subjects(RDF.type, E.ResourceGovernanceAccount)
                   if list(self.fixture.objects(s, E.resourceGovernanceContext))
                   and list(self.fixture.objects(s, E.resourceGovernanceLimitAccount))}
        self.assertEqual(results, {X.emissionsGovernance, X.forestGovernance})
        self.assertIn((X.emissionsGovernance, E.resourceGovernanceMarketMechanism, X.tradingMechanism), self.fixture)
        self.assertIn((X.forestGovernance, E.resourceGovernanceRightsAccount, X.accessArrangement), self.fixture)
        self.assertFalse(list(self.fixture.objects(X.forestGovernance, E.resourceGovernanceMarketMechanism)))

    def test_no_blanket_legal_or_effectiveness_inference(self):
        supers = set(self.all.transitive_objects(E.ResourceGovernanceAccount, RDFS.subClassOf))
        for typ in (E.InstitutionalComplianceAssessment, E.InstitutionalEntitlementAssessment, E.EnvironmentalRelease, E.Market):
            self.assertNotIn(typ, supers)
        self.assertNotIn((X.forestGovernance, RDF.type, E.InstitutionalComplianceAssessment), self.fixture)
        self.assertNotIn((X.accessClaim, RDF.type, E.EconomicRight), self.fixture)
        self.assertNotIn((X.periodLimit, RDF.type, E.EnvironmentalRelease), self.fixture)

if __name__ == '__main__': unittest.main()
