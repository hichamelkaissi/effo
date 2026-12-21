from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef

ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/political-economy/political-economy-context-transfer.ttl'
FIXTURE=ROOT/'tests/fixtures/political-economy/context-transfer-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/political-transfer/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class PoliticalContextTransferTests(unittest.TestCase):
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

    def test_versioned_import_closure_reuses_foundations(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology)); self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI)); self.assertEqual(len(versions),1); self.assertIsInstance(versions[0],URIRef)
        pending,seen,closure=heads[:],set(),Graph()
        while pending:
            head=pending.pop()
            if head in seen: continue
            self.assertIn(head,self.index,f'unresolved import {head}'); seen.add(head); closure+=self.index[head]; pending.extend(self.index[head].objects(head,OWL.imports))
        for name in ('ontology/domains/political-economy-regimes-and-institutional-change','ontology/domains/political-economy-foundations','ontology/epistemic-evaluation'):
            self.assertIn(E[name],seen)
        for typ in (E.ContextTransferAssessment,E.PoliticalEconomyAssessment,E.EvidenceAssessment,E.EconomicMechanismRecord):
            self.assertIn((typ,RDF.type,OWL.Class),closure)
        for prop in (E.transferSourceEntity,E.transferTargetEntity,E.transferSourceContext,E.transferTargetContext,E.transferBridgePremise,E.transferEvaluationClaim):
            self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure)

    def test_names_annotations_and_no_duplicate_declaration(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label))); self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path,graph in self.files.items():
                    if path!=MODULE: self.assertFalse(any((term,RDF.type,k) in graph for k in KINDS),f'duplicate {term} in {path}')
        self.assertFalse(list(self.module.subjects(RDF.type,OWL.ObjectProperty)))
        self.assertFalse(list(self.module.subjects(RDF.type,OWL.DatatypeProperty)))

    def test_joint_classification_and_generic_retrieval(self):
        inferred=self.selected_entailments(self.fixture)
        for typ in (E.ContextTransferAssessment,E.PoliticalEconomyAssessment,E.PoliticalEconomyAccount,E.EvidenceAssessment,E.InformationContent): self.assertIn((X.assessment,RDF.type,typ),inferred)
        rows=set(inferred.query('''PREFIX e: <https://w3id.org/effo/>
          SELECT ?assessment ?origin ?target WHERE {
            ?assessment a e:ContextTransferAssessment ; e:transferSourceEntity ?origin ; e:transferTargetEntity ?target .
          }'''))
        self.assertEqual(rows,{(X.assessment,X.institutionalCase,X.healthAllocationCase)})

    def test_distinguishes_contexts_entities_and_unadopted_claims(self):
        inferred=self.selected_entailments(self.fixture)
        self.assertIn((X.assessment,E.transferSourceContext,X.originalContext),inferred)
        self.assertIn((X.assessment,E.transferTargetContext,X.targetContext),inferred)
        self.assertIn((X.assessment,E.transferBridgePremise,X.bridgeClaim),inferred)
        self.assertNotIn((X.healthAllocationCase,RDF.type,E.Context),inferred)
        self.assertNotIn((X.assessment,E.applicationPremise,X.bridgeClaim),inferred)
        self.assertNotIn((X.assessment,RDF.type,E.Event),inferred)
        self.assertIn((X.evidenceReview,E.assessmentTarget,X.transferClaim),inferred)

    def test_new_graph_allows_general_transfer_query(self):
        fresh=Graph(); fresh.add((X.newReview,RDF.type,E.PoliticalEconomyContextTransferAssessment)); fresh.add((X.newReview,E.transferSourceEntity,X.newSource)); fresh.add((X.newReview,E.transferTargetEntity,X.newTarget))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newReview,RDF.type,E.ContextTransferAssessment),inferred)
        self.assertIn((X.newReview,RDF.type,E.PoliticalEconomyAccount),inferred)
        self.assertIn((X.newSource,RDF.type,E.Entity),inferred)
        self.assertNotIn((X.newTarget,RDF.type,E.Context),inferred)
        self.assertNotIn((X.newReview,RDF.type,E.Event),inferred)

    def test_no_required_transfer_result(self):
        typ=E.PoliticalEconomyContextTransferAssessment
        self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass))); self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)))
        self.assertEqual(set(self.module.objects(typ,RDFS.subClassOf)),{E.ContextTransferAssessment,E.PoliticalEconomyAssessment})

if __name__=='__main__': unittest.main()
