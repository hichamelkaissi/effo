from pathlib import Path
from collections import Counter
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/law-and-economics/law-and-economics-foundations.ttl'
FIXTURE=ROOT/'tests/fixtures/law-and-economics/foundations-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/law-and-economics/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class LawAndEconomicsFoundationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files={}; cls.index={}; cls.all=Graph()
        for path in (ROOT/'ontology').rglob('*.ttl'):
            g=Graph().parse(path); cls.files[path]=g; cls.all+=g
            for head in g.subjects(RDF.type,OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI {head}')
                cls.index[head]=g
        cls.module=cls.files[MODULE]; cls.fixture=Graph().parse(FIXTURE)

    def test_version_and_import_closure(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology)); self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI)); self.assertEqual(len(versions),1); self.assertIsInstance(versions[0],URIRef)
        pending,seen,closure=heads[:],set(),Graph()
        while pending:
            h=pending.pop()
            if h in seen: continue
            self.assertIn(h,self.index,f'unresolved {h}'); seen.add(h); closure+=self.index[h]; pending.extend(self.index[h].objects(h,OWL.imports))
        for cls in (E.Entity,E.InformationContent,E.LegalRule,E.LegalRuleText,E.EconomicRight,E.Proposition,E.SourceVersion,E.EvidenceAssessment,E.EconomicMechanismRecord,E.IncentiveDescription):
            self.assertIn((cls,RDF.type,OWL.Class),closure,str(cls))

    def test_unique_descriptive_annotated_names(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label))); self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path,g in self.files.items():
                    if path!=MODULE: self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term} in {path}')

    def test_account_class_generalisation(self):
        for typ in (E.LegalArrangementAccount,E.LawAndEconomicsAssessment):
            supers=set(self.all.transitive_objects(typ,RDFS.subClassOf))
            self.assertIn(E.LawAndEconomicsAccount,supers); self.assertIn(E.InformationContent,supers)
            for other in (E.LegalRule,E.EconomicRight,E.EconomicAgreement,E.Event): self.assertNotIn(other,supers)
        self.assertIn((E.LegalRuleText,OWL.disjointWith,E.LegalRule),self.all)
        self.assertIn((E.legalArrangementRule,RDFS.range,E.LegalRule),self.module)
        self.assertIn((E.legalArrangementRuleText,RDFS.range,E.LegalRuleText),self.module)

    def test_unseen_subclass_query(self):
        # Finite RDFS subclass closure over a fresh example, not a full reasoner.
        fresh=URIRef('https://example.org/unseen/legal-assessment')
        g=Graph(); g.add((fresh,RDF.type,E.LawAndEconomicsAssessment))
        for sup in self.all.transitive_objects(E.LawAndEconomicsAssessment,RDFS.subClassOf): g.add((fresh,RDF.type,sup))
        self.assertIn((fresh,RDF.type,E.LawAndEconomicsAccount),g)
        self.assertIn((fresh,RDF.type,E.InformationContent),g)
        self.assertNotIn((fresh,RDF.type,E.LegalRule),g)

    def test_claims_and_actual_rules_are_separate(self):
        self.assertIn((X.arrangement,E.lawAndEconomicsProposition,X.ruleClaim),self.fixture)
        self.assertIn((X.evidence,E.assessmentTarget,X.claim),self.fixture)
        self.assertNotIn((X.arrangement,E.legalArrangementRule,X.ruleClaim),self.fixture)
        self.assertNotIn((X.ruleClaim,RDF.type,E.LegalRule),self.fixture)
        for typ in (E.LawAndEconomicsAccount,E.LegalArrangementAccount,E.LawAndEconomicsAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)))
            self.assertTrue(all(isinstance(t,URIRef) for t in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty): self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)

    def test_historical_inventory_scope(self):
        excluded={'energy-natural-resource-economics','real-estate-urban-economics','health-economics','household-finance','entrepreneurial-finance','political-economy','law-and-economics','information-economics-and-mechanism-design','economic-geography-and-spatial-economics','systemic-risk-and-financial-contagion'}
        counts=Counter()
        for path,g in self.files.items():
            # The optional reference vocabulary was added after this inventory.
            if path in {
                ROOT / 'ontology/extensions/epistemology/shared-reference-properties.ttl',
                ROOT / 'ontology/extensions/epistemology/accounting-framework-query-mappings.ttl',
            }:
                continue
            if excluded.intersection(path.parts): continue
            for kind in KINDS:
                counts[kind]+=sum(1 for t in g.subjects(RDF.type,kind) if isinstance(t,URIRef) and str(t).startswith(str(E)))
        self.assertEqual(counts,{OWL.Class:1638,OWL.ObjectProperty:5059,OWL.DatatypeProperty:251})

if __name__=='__main__': unittest.main()
