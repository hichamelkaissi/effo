from pathlib import Path
import unittest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[3]
MODULE = ROOT / 'ontology/domains/political-economy/political-economy-power-and-distribution.ttl'
FIXTURE = ROOT / 'tests/fixtures/political-economy/power-and-distribution-examples.ttl'
E = Namespace('https://w3id.org/effo/')
X = Namespace('https://example.org/political-distribution/')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)

class PowerAndDistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files, cls.index, cls.all = {}, {}, Graph()
        for path in (ROOT/'ontology').rglob('*.ttl'):
            graph=Graph().parse(path); cls.files[path]=graph; cls.all+=graph
            for head in graph.subjects(RDF.type,OWL.Ontology):
                if head in cls.index: raise AssertionError(f'duplicate ontology IRI: {head}')
                cls.index[head]=graph
        cls.module=cls.files[MODULE]
        cls.fixture=Graph().parse(FIXTURE)

    @classmethod
    def selected_entailments(cls, assertions):
        # Selected subclass, subproperty, domain and range rules only; not full RDFS or OWL.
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

    def test_version_and_cross_domain_import_closure(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology)); self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI)); self.assertEqual(len(versions),1); self.assertIsInstance(versions[0],URIRef)
        pending,seen,closure=heads[:],set(),Graph()
        while pending:
            h=pending.pop()
            if h in seen: continue
            self.assertIn(h,self.index,f'unresolved {h}'); seen.add(h); closure+=self.index[h]; pending.extend(self.index[h].objects(h,OWL.imports))
        for name in ('ontology/domains/political-economy-representation-and-accountability','ontology/domains/political-economy-foundations','ontology/domains/public-economics/expenditure-distribution-assessments','ontology/domains/public-economics/tax-incidence-assessments'):
            self.assertIn(E[name],seen)
        for t in (E.ExpenditureDistributionAssessmentSpecification,E.TaxIncidenceAssessmentSpecification,E.PoliticalEconomyAssessment,E.PoliticalInstitutionAccount):
            self.assertIn((t,RDF.type,OWL.Class),closure)

    def test_names_annotations_and_no_duplicate_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)),str(term))
                self.assertTrue(list(self.module.objects(term,RDFS.comment)),str(term))
                for path,graph in self.files.items():
                    if path!=MODULE: self.assertFalse(any((term,RDF.type,k) in graph for k in KINDS),f'duplicate {term} in {path}')

    def test_generalises_assessments_and_links(self):
        inferred=self.selected_entailments(self.fixture)
        for typ in (E.PoliticalDistributionAssessment,E.PoliticalEconomyAssessment,E.PoliticalEconomyAccount,E.InformationContent): self.assertIn((X.assessment,RDF.type,typ),inferred)
        self.assertIn((X.power,RDF.type,E.PoliticalEconomyAccount),inferred)
        self.assertIn((X.proposal,RDF.type,E.PublicPolicyAccount),inferred)
        self.assertIn((X.assessment,E.politicalEconomyPolicyAccount,X.proposal),inferred)
        self.assertIn((X.assessment,E.politicalEconomySubject,X.community),inferred)
        self.assertIn((X.assessment,E.politicalEconomyProposition,X.effectClaim),inferred)

    def test_explicit_cross_domain_ranges(self):
        for prop,typ,node in ((E.politicalDistributionExpenditureAssessment,E.ExpenditureDistributionAssessmentSpecification,X.fiscalAssessment),(E.politicalDistributionTaxIncidenceAssessment,E.TaxIncidenceAssessmentSpecification,X.incidenceAssessment)):
            self.assertIn((prop,RDFS.range,typ),self.module)
            self.assertIn((X.assessment,prop,node),self.fixture)
            self.assertIn((node,RDF.type,typ),self.fixture)

    def test_new_graph_generalises_without_ascribing_outcome(self):
        fresh=Graph(); fresh.add((X.newAssessment,E.politicalDistributionAffectedSubject,X.newPopulation))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newAssessment,RDF.type,E.PoliticalDistributionAssessment),inferred)
        self.assertIn((X.newAssessment,RDF.type,E.PoliticalEconomyAssessment),inferred)
        self.assertIn((X.newAssessment,E.politicalEconomySubject,X.newPopulation),inferred)
        self.assertIn((X.newPopulation,RDF.type,E.Entity),inferred)
        self.assertNotIn((X.newAssessment,RDF.type,E.Event),inferred)
        self.assertNotIn((X.newAssessment,RDF.type,E.PoliticalDistributionalConflictAssessment),inferred)

    def test_open_and_nonexclusive_schema(self):
        for typ in (E.PoliticalPowerAccount,E.PoliticalDistributionAssessment,E.PoliticalDistributionalConflictAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)))
            self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(t,URIRef) for t in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty): self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)

if __name__=='__main__': unittest.main()
