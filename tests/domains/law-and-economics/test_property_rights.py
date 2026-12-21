from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef

ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/law-and-economics/law-and-economics-property-rights.ttl'
FIXTURE=ROOT/'tests/fixtures/law-and-economics/property-rights-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/property-rights/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class PropertyRightsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files={};cls.index={};cls.all=Graph()
        for path in (ROOT/'ontology').rglob('*.ttl'):
            g=Graph().parse(path);cls.files[path]=g;cls.all+=g
            for head in g.subjects(RDF.type,OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI {head}')
                cls.index[head]=g
        cls.module=cls.files[MODULE];cls.fixture=Graph().parse(FIXTURE)

    @classmethod
    def selected_entailments(cls,assertions):
        # Subclass, subproperty, domain and range rules only; not a complete reasoner.
        result=Graph(); result+=assertions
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

    def test_versioned_local_import_closure(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
        seen=set();todo=heads[:];closure=Graph()
        while todo:
            head=todo.pop()
            if head in seen:continue
            self.assertIn(head,self.index,f'unresolved import {head}');seen.add(head);closure+=self.index[head];todo.extend(self.index[head].objects(head,OWL.imports))
        for name in ('law-and-economics-foundations','real-estate-urban-economics-property-markets','institutional-economics-economic-history-rights-enforcement'):
            self.assertIn(E['ontology/domains/'+name],seen)
        for typ in (E.InstitutionalRightsArrangementAccount,E.PropertyTenureAccount,E.EconomicRight,E.PropertyTenancyAgreement,E.ResourceHoldingRecord):
            self.assertIn((typ,RDF.type,OWL.Class),closure)

    def test_names_annotations_and_uniqueness(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path,g in self.files.items():
                    if path!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term}: {path}')

    def test_generalisation_to_law_and_institutional_rights(self):
        inferred=self.selected_entailments(self.fixture)
        for typ in (E.LawAndEconomicsAccount,E.InstitutionalRightsArrangementAccount,E.InformationContent):self.assertIn((X.property,RDF.type,typ),inferred)
        self.assertIn((X.property,E.lawAndEconomicsProposition,X.accessClaim),inferred)
        self.assertIn((X.property,E.institutionalRightsArrangementAccountClaim,X.accessClaim),inferred)
        self.assertIn((X.assessment,RDF.type,E.LawAndEconomicsAssessment),inferred)
        self.assertIn((X.assessment,E.lawAndEconomicsProposition,X.effectClaim),inferred)

    def test_identified_right_range_and_claims_are_distinct(self):
        self.assertIn((E.propertyRightsIdentifiedRight,RDFS.range,E.EconomicRight),self.module)
        self.assertIn((E.propertyRightsIdentifiedRight,RDFS.subPropertyOf,E.institutionalRightsArrangementAccountRight),self.module)
        inferred=self.selected_entailments(self.fixture)
        self.assertNotIn((X.accessClaim,RDF.type,E.EconomicRight),inferred)
        self.assertNotIn((X.property,RDF.type,E.EconomicRight),inferred)
        self.assertNotIn((X.use,RDF.type,E.ResourceHoldingRecord),inferred)
        self.assertNotIn((X.tenure,RDF.type,E.PropertyTenancyAgreement),inferred)

    def test_new_case_generalises_without_ownership(self):
        fresh=Graph();fresh.add((X.newAccount,E.propertyRightsProposition,X.newClaim))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newAccount,RDF.type,E.PropertyRightsAccount),inferred)
        self.assertIn((X.newAccount,RDF.type,E.InstitutionalRightsArrangementAccount),inferred)
        self.assertIn((X.newAccount,E.lawAndEconomicsProposition,X.newClaim),inferred)
        self.assertIn((X.newAccount,E.institutionalRightsArrangementAccountClaim,X.newClaim),inferred)
        self.assertIn((X.newClaim,RDF.type,E.Proposition),inferred)
        self.assertNotIn((X.newClaim,RDF.type,E.EconomicRight),inferred)

    def test_nonexclusive_unrestricted_accounts(self):
        for typ in (E.PropertyRightsAccount,E.PropertyUseAccount,E.PropertyRightsEconomicAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(x,URIRef) for x in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)

if __name__=='__main__':unittest.main()
