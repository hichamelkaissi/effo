from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/real-estate-urban-economics/real-estate-urban-economics-housing-development.ttl'
FIXTURE = ROOT / 'tests/fixtures/real-estate-urban-economics/housing-development-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/housing-development/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class HousingDevelopmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {}; cls.index = {}; cls.all = Graph()
        for path in (ROOT / 'ontology').rglob('*.ttl'):
            graph = Graph().parse(path, format='turtle'); cls.files[path] = graph; cls.all += graph
            for head in graph.subjects(RDF.type, OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI {head}')
                cls.index[head] = graph
        cls.module = cls.files[MODULE]; cls.fixture = Graph().parse(FIXTURE, format='turtle')

    def test_local_import_closure(self):
        pending = list(self.module.subjects(RDF.type, OWL.Ontology)); seen = set()
        while pending:
            head = pending.pop()
            if head in seen: continue
            self.assertIn(head, self.index, f'unresolved import: {head}')
            seen.add(head); pending.extend(self.index[head].objects(head, OWL.imports))
        for iri in ('ontology/domains/real-estate-urban-economics-spatial-structure', 'ontology/domains/real-estate-urban-economics-property-markets', 'ontology/domains/real-estate-urban-economics-foundations'):
            self.assertIn(E[iri], seen)
        for cls in (E.LandUseAccount, E.ActivityPlan, E.InstitutionalRuleInterpretationAccount):
            self.assertIn((cls, RDF.type, OWL.Class), self.all)

    def test_names_and_existing_declarations(self):
        terms = {s for typ in KINDS for s in self.module.subjects(RDF.type, typ)}
        self.assertTrue(terms)
        for term in terms:
            self.assertRegex(str(term).removeprefix(str(E)), r'^[A-Za-z][A-Za-z]*$')
            self.assertTrue(list(self.module.objects(term, RDFS.label)))
            self.assertTrue(list(self.module.objects(term, RDFS.comment)))
            for path, graph in self.files.items():
                if path != MODULE:
                    self.assertFalse(any((term, RDF.type, k) in graph for k in KINDS), f'duplicate {term} in {path}')

    def test_proposal_plan_and_actual_work_are_distinct(self):
        supers = set(self.all.transitive_objects(E.PropertyDevelopmentAccount, RDFS.subClassOf))
        self.assertIn(E.InformationContent, supers)
        for typ in (E.BuildingConstruction, E.Process, E.ActivityPlan): self.assertNotIn(typ, supers)
        self.assertIn(E.Process, set(self.all.transitive_objects(E.BuildingConstruction, RDFS.subClassOf)))
        self.assertIn((X.proposal, E.propertyDevelopmentPlan, X.developmentPlan), self.fixture)
        self.assertNotIn((X.proposal, RDF.type, E.BuildingConstruction), self.fixture)
        self.assertNotIn((X.proposal, RDF.type, E.LegalApplicabilityRecord), self.fixture)

    def test_housing_assessments_share_pattern_across_contexts(self):
        found = set()
        for subject, typ in self.fixture.subject_objects(RDF.type):
            if E.HousingAssessment in set(self.all.transitive_objects(typ, RDFS.subClassOf)):
                found.add(subject)
        self.assertEqual(found, {X.urbanNeed, X.ruralNeed, X.affordability})
        for account in found:
            self.assertEqual(len(list(self.fixture.objects(account, E.housingAssessmentSubject))), 1)
            self.assertEqual(len(list(self.fixture.objects(account, E.housingAssessmentContext))), 1)
            self.assertEqual(len(list(self.fixture.objects(account, E.housingAssessmentProposition))), 1)
        self.assertNotIn((X.urbanNeedClaim, RDF.type, E.DwellingUnit), self.fixture)

    def test_housing_units_do_not_imply_ownership_or_market_status(self):
        supers = set(self.all.transitive_objects(E.DwellingUnit, RDFS.subClassOf))
        self.assertIn(E.PersistentEntity, supers)
        for typ in (E.EconomicRight, E.PropertyTenancyAgreement, E.Market): self.assertNotIn(typ, supers)
        self.assertEqual(list(self.module.objects(E.housingAssessmentEvidence, RDFS.range)), [E.EvidenceAssessment])

if __name__ == '__main__': unittest.main()
