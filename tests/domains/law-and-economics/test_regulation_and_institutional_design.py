from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/law-and-economics/law-and-economics-regulation-and-institutional-design.ttl'
FIXTURE=ROOT/'tests/fixtures/law-and-economics/regulation-and-institutional-design-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/regulatory-design/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class RegulationAndInstitutionalDesignTests(unittest.TestCase):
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
        # Selected RDFS subclass, subproperty, domain and range rules only.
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

    def test_version_and_local_import_closure(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
        seen=set();todo=heads[:];closure=Graph()
        while todo:
            head=todo.pop()
            if head in seen:continue
            self.assertIn(head,self.index,f'unresolved import {head}');seen.add(head);closure+=self.index[head];todo.extend(self.index[head].objects(head,OWL.imports))
        for name in ('law-and-economics-enforcement-and-dispute-resolution','law-and-economics-foundations','institutional-economics-economic-history-foundations'):
            self.assertIn(E['ontology/domains/'+name],seen)
        for typ in (E.InstitutionalConfigurationAccount,E.RegulatoryApplicabilityAssessment,E.InstitutionalComplianceAssessment,E.EnforcementAccount,E.Proposition):
            self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))

    def test_names_annotations_and_unique_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path,g in self.files.items():
                    if path!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term}: {path}')

    def test_institutional_design_generalises(self):
        inferred=self.selected_entailments(self.fixture)
        for typ in (E.InstitutionalDesignAccount,E.LawAndEconomicsAccount,E.InstitutionalConfigurationAccount,E.InformationContent):self.assertIn((X.design,RDF.type,typ),inferred)
        self.assertIn((X.design,E.lawAndEconomicsProposition,X.designClaim),inferred)
        self.assertIn((X.design,E.institutionalConfigurationAccountClaim,X.designClaim),inferred)
        self.assertIn((X.assessment,RDF.type,E.LawAndEconomicsAssessment),inferred)
        self.assertIn((X.assessment,E.lawAndEconomicsProposition,X.costClaim),inferred)

    def test_descriptions_do_not_establish_events_or_obligations(self):
        inferred=self.selected_entailments(self.fixture)
        for node in (X.design,X.implementation,X.enforcement,X.assessment,X.designClaim):
            for typ in (E.Event,E.EconomicObligation,E.LegalRule):self.assertNotIn((node,RDF.type,typ),inferred)
        self.assertIn((X.design,E.regulatoryDesignImplementationAccount,X.implementation),inferred)

    def test_fresh_case_generalises_without_establishing_implementation(self):
        fresh=Graph();fresh.add((X.newDesign,E.institutionalDesignProposition,X.newClaim))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newDesign,RDF.type,E.InstitutionalDesignAccount),inferred)
        self.assertIn((X.newDesign,RDF.type,E.InstitutionalConfigurationAccount),inferred)
        self.assertIn((X.newDesign,E.institutionalConfigurationAccountClaim,X.newClaim),inferred)
        self.assertIn((X.newDesign,E.lawAndEconomicsProposition,X.newClaim),inferred)
        self.assertNotIn((X.newDesign,RDF.type,E.Event),inferred)
        self.assertNotIn((X.newClaim,RDF.type,E.LegalRule),inferred)

    def test_open_schema_and_existing_assessment_ranges(self):
        for typ in (E.InstitutionalDesignAccount,E.RegulatoryDesignAccount,E.RegulatoryImplementationAccount,E.RegulatoryEconomicAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(x,URIRef) for x in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)
        self.assertIn((E.regulatoryDesignApplicabilityAssessment,RDFS.range,E.RegulatoryApplicabilityAssessment),self.module)
        self.assertIn((E.regulatoryImplementationComplianceAssessment,RDFS.range,E.InstitutionalComplianceAssessment),self.module)

if __name__=='__main__':unittest.main()
