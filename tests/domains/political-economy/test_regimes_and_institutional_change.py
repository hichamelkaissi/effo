from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/political-economy/political-economy-regimes-and-institutional-change.ttl'
FIXTURE=ROOT/'tests/fixtures/political-economy/regimes-and-institutional-change-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/political-regime/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class RegimeAndInstitutionalChangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files,cls.index,cls.all={},{},Graph()
        for path in (ROOT/'ontology').rglob('*.ttl'):
            graph=Graph().parse(path); cls.files[path]=graph; cls.all+=graph
            for head in graph.subjects(RDF.type,OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head]=graph
        cls.module=cls.files[MODULE]; cls.fixture=Graph().parse(FIXTURE)

    @classmethod
    def selected_entailments(cls,assertions):
        # Selected subclass, subproperty, domain and range rules; not full RDFS or OWL.
        result=Graph(); result+=assertions
        while True:
            size=len(result)
            for subject,prop,obj in list(result):
                for parent in cls.all.transitive_objects(prop,RDFS.subPropertyOf):
                    result.add((subject,parent,obj))
                    for domain in cls.all.objects(parent,RDFS.domain): result.add((subject,RDF.type,domain))
                    for rng in cls.all.objects(parent,RDFS.range):
                        if isinstance(obj,URIRef): result.add((obj,RDF.type,rng))
                if prop==RDF.type:
                    for parent in cls.all.transitive_objects(obj,RDFS.subClassOf): result.add((subject,RDF.type,parent))
            if size==len(result): return result

    def test_versioned_import_closure(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology)); self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI)); self.assertEqual(len(versions),1); self.assertIsInstance(versions[0],URIRef)
        pending,seen,closure=heads[:],set(),Graph()
        while pending:
            head=pending.pop()
            if head in seen: continue
            self.assertIn(head,self.index,f'unresolved import {head}'); seen.add(head); closure+=self.index[head]; pending.extend(self.index[head].objects(head,OWL.imports))
        for name in ('political-economy-power-and-distribution','political-economy-policy-formation','political-economy-foundations'):
            self.assertIn(E['ontology/domains/'+name],seen)
        for term in (E.PoliticalInstitutionAccount,E.InstitutionalChangeAssessment,E.PoliticalPowerAccount,E.PoliticalRepresentationAccount):
            self.assertIn((term,RDF.type,OWL.Class),closure)
        for prop in (E.institutionalChangeEarlierInstitutionAccount,E.institutionalChangeLaterInstitutionAccount):
            self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure)

    def test_names_annotations_and_unique_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)),str(term)); self.assertTrue(list(self.module.objects(term,RDFS.comment)),str(term))
                for path,graph in self.files.items():
                    if path!=MODULE: self.assertFalse(any((term,RDF.type,k) in graph for k in KINDS),f'duplicate {term} in {path}')

    def test_generalises_accounts_and_comparisons(self):
        inferred=self.selected_entailments(self.fixture)
        for node in (X.earlier,X.later):
            for typ in (E.PoliticalInstitutionAccount,E.PoliticalEconomyAccount,E.InformationContent): self.assertIn((node,RDF.type,typ),inferred)
        for typ in (E.InstitutionalChangeAssessment,E.PoliticalEconomyAssessment,E.PoliticalEconomyAccount): self.assertIn((X.transition,RDF.type,typ),inferred)
        self.assertIn((X.comparison,RDF.type,E.PoliticalEconomyAssessment),inferred)
        self.assertIn((X.comparison,E.politicalEconomyInstitutionAccount,X.earlier),inferred)
        self.assertIn((X.comparison,E.politicalEconomyProposition,X.comparisonClaim),inferred)

    def test_temporal_roles_generalise_but_do_not_imply_inequality(self):
        inferred=self.selected_entailments(self.fixture)
        self.assertIn((X.transition,E.institutionalChangeEarlierInstitutionAccount,X.earlier),inferred)
        self.assertIn((X.transition,E.institutionalChangeLaterInstitutionAccount,X.later),inferred)
        self.assertNotIn((X.earlier,OWL.differentFrom,X.later),inferred)
        self.assertNotIn((X.transition,RDF.type,E.Event),inferred)

    def test_new_graph_receives_explicit_general_types(self):
        fresh=Graph(); fresh.add((X.newAssessment,E.politicalRegimeTransitionEarlierRegimeAccount,X.newRegime))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newAssessment,RDF.type,E.PoliticalRegimeTransitionAssessment),inferred)
        self.assertIn((X.newAssessment,RDF.type,E.InstitutionalChangeAssessment),inferred)
        self.assertIn((X.newRegime,RDF.type,E.PoliticalRegimeAccount),inferred)
        self.assertIn((X.newRegime,RDF.type,E.PoliticalInstitutionAccount),inferred)
        self.assertIn((X.newAssessment,E.institutionalChangeEarlierInstitutionAccount,X.newRegime),inferred)
        self.assertNotIn((X.newAssessment,RDF.type,E.Event),inferred)

    def test_open_schema_and_independent_claims(self):
        for typ in (E.PoliticalRegimeAccount,E.PoliticalRegimeTransitionAssessment,E.PoliticalRegimeComparisonAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith))); self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(t,URIRef) for t in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty): self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)
        self.assertIn((X.earlier,E.politicalRegimeProposition,X.formalRuleClaim),self.fixture)
        self.assertIn((X.later,E.politicalRegimeProposition,X.practiceClaim),self.fixture)

if __name__=='__main__': unittest.main()
