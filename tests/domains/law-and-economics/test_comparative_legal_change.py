from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/law-and-economics/law-and-economics-comparative-legal-change.ttl'
FIXTURE=ROOT/'tests/fixtures/law-and-economics/comparative-legal-change-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/comparative-legal-economics/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class ComparativeLegalChangeTests(unittest.TestCase):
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
        for name in ('law-and-economics-regulation-and-institutional-design','law-and-economics-foundations','institutional-economics-economic-history-foundations'):
            self.assertIn(E['ontology/domains/'+name],seen)
        for typ in (E.InstitutionalConfigurationAccount,E.Jurisdiction,E.InstitutionalDesignAccount,E.LegalArrangementAccount,E.Proposition):
            self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))

    def test_names_annotations_and_unique_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path,g in self.files.items():
                    if path!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term}: {path}')

    def test_legal_system_and_comparison_generalise(self):
        inferred=self.selected_entailments(self.fixture)
        for typ in (E.LawAndEconomicsAccount,E.InstitutionalConfigurationAccount,E.InformationContent):self.assertIn((X.system,RDF.type,typ),inferred)
        self.assertIn((X.system,E.lawAndEconomicsProposition,X.systemClaim),inferred)
        self.assertIn((X.system,E.institutionalConfigurationAccountClaim,X.systemClaim),inferred)
        for node in (X.change,X.comparison):self.assertIn((node,RDF.type,E.LawAndEconomicsAssessment),inferred)
        for node in (X.earlier,X.later):self.assertIn((X.comparison,E.lawAndEconomicsArrangementAccount,node),inferred)

    def test_temporal_roles_do_not_imply_distinctness_or_actual_change(self):
        inferred=self.selected_entailments(self.fixture)
        self.assertIn((X.change,E.legalChangeEarlierArrangementAccount,X.earlier),inferred)
        self.assertIn((X.change,E.legalChangeLaterArrangementAccount,X.later),inferred)
        self.assertIn((X.change,E.lawAndEconomicsArrangementAccount,X.earlier),inferred)
        self.assertNotIn((X.earlier,OWL.differentFrom,X.later),inferred)
        for node in (X.change,X.comparison,X.system,X.earlier,X.later):
            for typ in (E.Event,E.LegalRule,E.Jurisdiction):self.assertNotIn((node,RDF.type,typ),inferred)

    def test_fresh_case_generalises_without_legal_conclusion(self):
        fresh=Graph();fresh.add((X.newSystem,E.legalSystemProposition,X.newClaim))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newSystem,RDF.type,E.LegalSystemAccount),inferred)
        self.assertIn((X.newSystem,RDF.type,E.InstitutionalConfigurationAccount),inferred)
        self.assertIn((X.newSystem,E.lawAndEconomicsProposition,X.newClaim),inferred)
        self.assertIn((X.newSystem,E.institutionalConfigurationAccountClaim,X.newClaim),inferred)
        self.assertNotIn((X.newClaim,RDF.type,E.LegalRule),inferred)
        self.assertNotIn((X.newSystem,RDF.type,E.Jurisdiction),inferred)

    def test_open_schema_and_identified_jurisdiction(self):
        for typ in (E.LegalSystemAccount,E.LegalInstitutionalChangeAssessment,E.ComparativeLegalEconomicAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(x,URIRef) for x in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)
        self.assertIn((E.legalSystemIdentifiedJurisdiction,RDFS.range,E.Jurisdiction),self.module)

if __name__=='__main__':unittest.main()
