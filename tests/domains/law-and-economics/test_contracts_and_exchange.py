from pathlib import Path
import unittest
from rdflib import Graph,Namespace,RDF,RDFS,OWL,URIRef

ROOT=Path(__file__).resolve().parents[3]
MODULE=ROOT/'ontology/domains/law-and-economics/law-and-economics-contracts-and-exchange.ttl'
FIXTURE=ROOT/'tests/fixtures/law-and-economics/contracts-and-exchange-examples.ttl'
E=Namespace('https://w3id.org/effo/')
X=Namespace('https://example.org/contract-economics/')
KINDS=(OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty)

class ContractsAndExchangeTests(unittest.TestCase):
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
        # Subclass, subproperty, domain and range rules only; not complete RDFS or OWL.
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

    def test_versioned_local_import_closure(self):
        heads=list(self.module.subjects(RDF.type,OWL.Ontology));self.assertEqual(len(heads),1)
        versions=list(self.module.objects(heads[0],OWL.versionIRI));self.assertEqual(len(versions),1);self.assertIsInstance(versions[0],URIRef)
        seen=set();todo=heads[:];closure=Graph()
        while todo:
            head=todo.pop()
            if head in seen:continue
            self.assertIn(head,self.index,f'unresolved import {head}');seen.add(head);closure+=self.index[head];todo.extend(self.index[head].objects(head,OWL.imports))
        for name in ('law-and-economics-property-rights','law-and-economics-foundations','institutional-economics-economic-history-transaction-costs-contracts-organisation'):
            self.assertIn(E['ontology/domains/'+name],seen)
        self.assertIn(E['ontology/domains/fixed-income-credit/obligation-performance-assessments'],seen)
        for typ in (E.InstitutionalContractGovernanceAccount,E.InstitutionalIncompleteAgreementAssessment,E.ObligationPerformanceAssessment,E.EconomicAgreement,E.LegalEnforceabilityAssessment,E.AgreementDocument):
            self.assertIn((typ,RDF.type,OWL.Class),closure,str(typ))

    def test_names_annotations_and_unique_declarations(self):
        for kind in KINDS:
            for term in self.module.subjects(RDF.type,kind):
                self.assertRegex(str(term).removeprefix(str(E)),r'^[A-Za-z]+$')
                self.assertTrue(list(self.module.objects(term,RDFS.label)));self.assertTrue(list(self.module.objects(term,RDFS.comment)))
                for path,g in self.files.items():
                    if path!=MODULE:self.assertFalse(any((term,RDF.type,k) in g for k in KINDS),f'duplicate {term}: {path}')

    def test_generalises_to_governance_and_law(self):
        inferred=self.selected_entailments(self.fixture)
        for typ in (E.LawAndEconomicsAccount,E.InstitutionalContractGovernanceAccount,E.InformationContent):self.assertIn((X.arrangement,RDF.type,typ),inferred)
        self.assertIn((X.arrangement,E.lawAndEconomicsProposition,X.agreementClaim),inferred)
        self.assertIn((X.arrangement,E.institutionalContractGovernanceAccountClaim,X.agreementClaim),inferred)
        self.assertIn((X.assessment,RDF.type,E.LawAndEconomicsAssessment),inferred)
        self.assertIn((X.assessment,E.lawAndEconomicsProposition,X.incompletenessClaim),inferred)

    def test_accounts_do_not_assert_actual_agreement_or_breach(self):
        inferred=self.selected_entailments(self.fixture)
        for node in (X.arrangement,X.terms,X.performance,X.assessment,X.agreementClaim,X.termClaim):
            for typ in (E.EconomicAgreement,E.EconomicObligation,E.LegalEnforceabilityAssessment,E.Event):self.assertNotIn((node,RDF.type,typ),inferred)
        self.assertIn((E.contractualArrangementIdentifiedAgreement,RDFS.range,E.EconomicAgreement),self.module)
        self.assertIn((E.contractualArrangementEnforceabilityAssessment,RDFS.range,E.LegalEnforceabilityAssessment),self.module)
        self.assertIn((E.EconomicAgreement,OWL.disjointWith,E.AgreementDocument),self.all)

    def test_fresh_case_infers_general_claim_but_not_agreement(self):
        fresh=Graph();fresh.add((X.newAccount,E.contractualArrangementProposition,X.newClaim))
        inferred=self.selected_entailments(fresh)
        for typ in (E.ContractualArrangementAccount,E.InstitutionalContractGovernanceAccount,E.LawAndEconomicsAccount):self.assertIn((X.newAccount,RDF.type,typ),inferred)
        self.assertIn((X.newAccount,E.lawAndEconomicsProposition,X.newClaim),inferred)
        self.assertIn((X.newAccount,E.institutionalContractGovernanceAccountClaim,X.newClaim),inferred)
        self.assertNotIn((X.newClaim,RDF.type,E.EconomicAgreement),inferred)
        self.assertNotIn((X.newAccount,RDF.type,E.Event),inferred)

    def test_open_schema_and_reused_assessments(self):
        for typ in (E.ContractualArrangementAccount,E.ContractTermsAccount,E.ContractPerformanceAccount,E.ContractEconomicAssessment):
            self.assertFalse(list(self.module.objects(typ,OWL.disjointWith)));self.assertFalse(list(self.module.objects(typ,OWL.equivalentClass)))
            self.assertTrue(all(isinstance(x,URIRef) for x in self.module.objects(typ,RDFS.subClassOf)))
        for prop in self.module.subjects(RDF.type,OWL.ObjectProperty):self.assertNotIn((prop,RDF.type,OWL.FunctionalProperty),self.module)
        self.assertIn((E.contractEconomicAssessmentIncompleteAgreement,RDFS.range,E.InstitutionalIncompleteAgreementAssessment),self.module)
        self.assertIn((E.contractEconomicAssessmentPerformance,RDFS.range,E.ObligationPerformanceAssessment),self.module)

if __name__=='__main__':unittest.main()
