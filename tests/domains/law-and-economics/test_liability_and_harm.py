from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/law-and-economics/law-and-economics-liability-and-harm.ttl'
FIXTURE=ROOT/'tests/fixtures/law-and-economics/liability-and-harm-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/liability-economics/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class LiabilityAndHarmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files={};cls.index={};cls.all=Graph()
        for path in (ROOT/'ontology').rglob('*.ttl'):
            g=Graph().parse(path);cls.files[path]=g;cls.all+=g
            for head in g.subjects(RDF.type,OWL.Ontology):
                if head in cls.index:raise AssertionError(f'duplicate ontology IRI {head}')
                cls.index[head]=g
        cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)

    @classmethod
    def selected_entailments(cls,assertions):
        # Only selected RDFS subclass, subproperty, domain and range rules.
        result=Graph();result+=assertions
        while True:
            size=len(result)
            for s,p,o in list(result):
                for sup in cls.all.transitive_objects(p,RDFS.subPropertyOf):
                    result.add((s,sup,o))
                    for d in cls.all.objects(sup,RDFS.domain):result.add((s,RDF.type,d))
                    for r in cls.all.objects(sup,RDFS.range):
                        if isinstance(o,URIRef):result.add((o,RDF.type,r))
                if p==RDF.type:
                    for sup in cls.all.transitive_objects(o,RDFS.subClassOf):result.add((s,RDF.type,sup))
            if len(result)==size:return result

    def test_version_and_import_closure(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
        seen=set();todo=heads[:];closure=Graph()
        while todo:
            head=todo.pop()
            if head in seen:continue
            self.assertIn(head,self.index,f'unresolved import {head}');seen.add(head);closure+=self.index[head];todo.extend(self.index[head].objects(head,OWL.imports))
        for name in ('law-and-economics-contracts-and-exchange','law-and-economics-foundations'):
            self.assertIn(E['ontology/domains/'+name],seen)
        for typ in (E.LawAndEconomicsAccount,E.LawAndEconomicsAssessment,E.ContractPerformanceAccount,E.Proposition,E.EconomicObligation):
            self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))

    def test_names_annotations_and_unique_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path,g in self.files.items():
                    if path!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term}: {path}')

    def test_accounts_and_claims_generalise(self):
        inferred=self.selected_entailments(self.fixture)
        for node in (X.harm,X.liability,X.remedy,X.assessment):
            self.assertIn((node,RDF.type,E.LawAndEconomicsAccount),inferred)
            self.assertIn((node,RDF.type,E.InformationContent),inferred)
        self.assertIn((X.assessment,RDF.type,E.LawAndEconomicsAssessment),inferred)
        for node,claim in ((X.harm,X.harmClaim),(X.liability,X.liabilityClaim),(X.remedy,X.remedyClaim),(X.assessment,X.incentiveClaim)):
            self.assertIn((node,E.lawAndEconomicsProposition,claim),inferred)

    def test_description_not_event_or_obligation(self):
        inferred=self.selected_entailments(self.fixture)
        for node in (X.harm,X.liability,X.remedy,X.assessment,X.harmClaim,X.liabilityClaim):
            for typ in (E.Event,E.EconomicObligation,E.FinancialLiabilityPosition):self.assertNotIn((node,RDF.type,typ),inferred)
        self.assertIn((X.liability,E.liabilityHarmAccount,X.harm),self.fixture)
        self.assertIn((X.liability,E.liabilityRemedyAccount,X.remedy),self.fixture)

    def test_fresh_case_generalises_without_actual_harm(self):
        fresh=Graph();fresh.add((X.newAccount,E.harmProposition,X.newClaim))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newAccount,RDF.type,E.HarmAccount),inferred)
        self.assertIn((X.newAccount,RDF.type,E.LawAndEconomicsAccount),inferred)
        self.assertIn((X.newAccount,E.lawAndEconomicsProposition,X.newClaim),inferred)
        self.assertIn((X.newClaim,RDF.type,E.Proposition),inferred)
        self.assertNotIn((X.newAccount,RDF.type,E.Event),inferred)

    def test_open_schema_and_contract_bridge(self):
        for typ in (E.HarmAccount,E.LiabilityAccount,E.RemedyAccount,E.LiabilityEconomicAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(x,URIRef) for x in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)
        self.assertIn((E.liabilityContractPerformanceAccount,RDFS.range,E.ContractPerformanceAccount),self.module)

if __name__=='__main__':unittest.main()
