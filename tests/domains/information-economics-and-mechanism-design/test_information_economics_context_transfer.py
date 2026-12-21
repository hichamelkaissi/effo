from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef
ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/information-economics-and-mechanism-design/information-economics-context-transfer.ttl'
FIXTURE=ROOT/'tests/fixtures/information-economics-and-mechanism-design/context-transfer-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/information-economics-transfer/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class InformationEconomicsContextTransferTests(unittest.TestCase):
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

    def test_versioned_import_closure_and_reuse(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
        seen=set();todo=heads[:];closure=Graph()
        while todo:
            head=todo.pop()
            if head in seen:continue
            self.assertIn(head,self.index,f'unresolved import {head}');seen.add(head);closure+=self.index[head];todo.extend(self.index[head].objects(head,OWL.imports))
        for iri in ('ontology/domains/information-economics-acquisition-and-disclosure','ontology/domains/information-economics-foundations','ontology/epistemic-evaluation'):
            self.assertIn(E[iri],seen)
        for typ in (E.InformationEconomicsAssessment,E.ContextTransferAssessment,E.EvidenceAssessment,E.EconomicMechanismRecord):
            self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))
        for prop in (E.transferSourceEntity,E.transferTargetEntity,E.transferSourceContext,E.transferTargetContext,E.transferBridgePremise,E.transferEvaluationClaim):
            self.assertIn((prop,RDF.type,OWL.ObjectProperty),closure,str(prop))

    def test_names_annotations_and_unique_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path,g in self.files.items():
                    if path!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term}: {path}')
        self.assertFalse(list(self.module.subjects(RDF.type,OWL.ObjectProperty)))
        self.assertFalse(list(self.module.subjects(RDF.type,OWL.DatatypeProperty)))

    def test_generalises_to_economic_and_transfer_assessments(self):
        inferred=self.selected_entailments(self.fixture)
        for typ in (E.InformationEconomicsAssessment,E.InformationEconomicsAccount,E.ContextTransferAssessment,E.EvidenceAssessment,E.InformationContent):
            self.assertIn((X.assessment,RDF.type,typ),inferred)
        self.assertIn((X.assessment,E.transferSourceEntity,X.sourceMechanism),inferred)
        self.assertIn((X.assessment,E.transferTargetEntity,X.healthAllocationCase),inferred)
        self.assertIn((X.assessment,E.informationEconomicsProposition,X.mechanismClaim),inferred)

    def test_contexts_are_distinct_from_entities_and_claims_not_adopted(self):
        inferred=self.selected_entailments(self.fixture)
        self.assertIn((X.assessment,E.transferSourceContext,X.sourceContext),inferred)
        self.assertIn((X.assessment,E.transferTargetContext,X.targetContext),inferred)
        self.assertIn((X.assessment,E.transferBridgePremise,X.bridgeClaim),inferred)
        self.assertIn((X.evidenceReview,E.assessmentTarget,X.transferClaim),inferred)
        self.assertNotIn((X.healthAllocationCase,RDF.type,E.Context),inferred)
        self.assertNotIn((X.assessment,E.applicationPremise,X.bridgeClaim),inferred)
        for node in (X.assessment,X.bridgeClaim,X.transferClaim,X.mechanismClaim):
            for typ in (E.Event,E.LegalRule,E.EconomicObligation):self.assertNotIn((node,RDF.type,typ),inferred)

    def test_new_assessment_supports_generic_transfer_queries(self):
        fresh=Graph();fresh.add((X.newAssessment,RDF.type,E.InformationEconomicsContextTransferAssessment));fresh.add((X.newAssessment,E.transferSourceEntity,X.newSource));fresh.add((X.newAssessment,E.transferTargetEntity,X.newTarget))
        inferred=self.selected_entailments(fresh)
        self.assertIn((X.newAssessment,RDF.type,E.ContextTransferAssessment),inferred)
        self.assertIn((X.newAssessment,RDF.type,E.InformationEconomicsAccount),inferred)
        self.assertIn((X.newSource,RDF.type,E.Entity),inferred)
        self.assertNotIn((X.newTarget,RDF.type,E.Context),inferred)
        self.assertNotIn((X.newAssessment,RDF.type,E.Event),inferred)

    def test_no_automatic_transfer_result(self):
        typ=E.InformationEconomicsContextTransferAssessment
        self.assertEqual(set(self.module.objects(typ,RDFS.subClassOf)),{E.InformationEconomicsAssessment,E.ContextTransferAssessment})
        self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))

if __name__=='__main__':unittest.main()
