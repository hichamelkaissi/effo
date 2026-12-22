package org.effo.validation;

import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;

/** Formal checks over the locked rights closure and shared synthetic fixture. */
final class CoreRightsChecks {
    private static IRI iri(String s){return IRI.create("https://w3id.org/effo/"+s);}
    private static void check(boolean ok,String label){
        if(!ok)throw new IllegalStateException("CORE rights "+label);
        System.out.println("PASS: CORE rights "+label);
    }
    private static Set<IRI> closure(OWLOntology o){
        Set<IRI> ids=new HashSet<>();
        for(var imported:o.getImportsClosure())ids.add(imported.getOntologyID().getOntologyIRI().orElseThrow());
        return ids;
    }
    static void run(OWLOntologyManager m,Path root,OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/rights-obligations.ttl").toFile());
        var expected=closure(foundation);
        expected.add(iri("ontology/core/agents"));expected.add(iri("ontology/core/resources"));expected.add(iri("ontology/core/rights-obligations"));
        check(expected.size()==8&&closure(core).equals(expected)&&closure(foundation).size()==5,"eight-module closure");
        check(core.getOntologyID().getVersionIRI().orElseThrow().equals(iri("ontology/core/rights-obligations/0.1.0-alpha.4")),"version identity");
        var profile=new OWL2DLProfile().checkOntology(core);profile.getViolations().forEach(System.out::println);
        check(profile.isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try{check(r.isConsistent(),"consistency");check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"all named classes satisfiable");}finally{r.dispose();}
        // The same fixture is parsed by the Python tests; its only import is the rights module.
        var fixture=m.loadOntologyFromOntologyDocument(root.resolve("validation/examples/core_rights_positive.ttl").toFile());
        expected.add(iri("validation/core/rights"));
        check(closure(fixture).equals(expected)&&expected.size()==9,"isolated fixture closure");
        profile=new OWL2DLProfile().checkOntology(fixture);profile.getViolations().forEach(System.out::println);
        check(profile.isInProfile(),"fixture OWL 2 DL");
        r=new ReasonerFactory().createReasoner(fixture);
        try{check(r.isConsistent(),"fixture consistency");new CoreRightsChecks(m.getOWLDataFactory(),r).controls();}finally{r.dispose();}
    }
    private final OWLDataFactory d;
    private final OWLReasoner r;
    private CoreRightsChecks(OWLDataFactory d,OWLReasoner r){this.d=d;this.r=r;}
    private OWLClass c(String s){return d.getOWLClass(iri(s));}
    private OWLObjectProperty p(String s){return d.getOWLObjectProperty(iri(s));}
    private OWLNamedIndividual n(String s){return d.getOWLNamedIndividual(iri("fixture/core/rights/"+s));}
    private OWLNamedIndividual designator(String s){return d.getOWLNamedIndividual(iri(s));}
    private boolean type(OWLIndividual a,OWLClassExpression kind){return r.isEntailed(d.getOWLClassAssertionAxiom(kind,a));}
    private boolean link(String prop,OWLIndividual a,OWLIndividual b){return r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(p(prop),a,b));}
    private boolean distinct(String a,String b){return r.isEntailed(d.getOWLDifferentIndividualsAxiom(n(a),n(b)));}
    private OWLClassExpression holderOf(String rightClass,String resource){
        return d.getOWLObjectSomeValuesFrom(d.getOWLObjectInverseOf(p("rightHolder")),d.getOWLObjectIntersectionOf(c(rightClass),d.getOWLObjectHasValue(p("entitlementResource"),n(resource))));
    }
    private OWLClassExpression applicabilityIn(String jurisdiction){
        return d.getOWLObjectSomeValuesFrom(d.getOWLObjectInverseOf(p("applicableLegalRule")),d.getOWLObjectIntersectionOf(c("LegalApplicabilityRecord"),d.getOWLObjectHasValue(p("applicableJurisdiction"),n(jurisdiction))));
    }
    private OWLClassExpression enforceableIn(String jurisdiction){
        return d.getOWLObjectSomeValuesFrom(d.getOWLObjectInverseOf(p("assessedAgreement")),d.getOWLObjectIntersectionOf(c("LegalEnforceabilityAssessment"),d.getOWLObjectHasValue(p("assessmentJurisdiction"),n(jurisdiction)),d.getOWLObjectHasValue(p("enforceabilityStatus"),designator("RecordedEnforceable"))));
    }
    private void controls(){
        var owner=holderOf("OwnershipRight","machine");var beneficiary=holderOf("BeneficialInterest","machine");
        check(type(n("owner"),owner)&&type(n("beneficiary"),beneficiary)&&link("holdingAgent",n("custody"),n("custodian"))&&link("holdingKind",n("custody"),designator("CustodyHolding"))&&link("holdingAgent",n("control"),n("controller"))&&link("holdingKind",n("control"),designator("ControlHolding")),"ECQ-011 distinct recorded relationships");
        check(!type(n("custodian"),owner)&&!type(n("custodian"),beneficiary)&&!type(n("controller"),owner),"ECQ-012 custody and control not ownership");
        // Canonical ownership vocabulary, with a positive entitlement control above.
        check(link("usedResource",n("use"),n("machine"))&&link("resourceUseOccurrence",n("use"),n("service"))&&link("roleBearer",n("producer"),n("user"))&&link("assignmentContext",n("producer"),n("service"))&&link("roleType",n("producer"),designator("ProducerRole"))&&link("holdingKind",n("possession"),designator("PossessionHolding"))&&!type(n("user"),owner)&&!type(n("user"),beneficiary),"ECQ-010 resource use and possession not canonical ownership");
        check(link("agreementClaim",n("agreement"),n("claim"))&&link("agreementObligation",n("agreement"),n("duty"))&&link("agreementDocument",n("agreement"),n("document"))&&link("correspondingObligation",n("claim"),n("duty"))&&distinct("claim","duty")&&distinct("agreement","document"),"ECQ-013 agreement claim duty and document");
        check(distinct("claim","document")&&!type(n("duty"),c("FinancialDebtObligation"))&&!r.isEntailed(d.getOWLSameIndividualAxiom(n("claim"),n("document"))),"ECQ-014 claim document and debt boundary");
        check(type(n("rule"),applicabilityIn("jurisdiction"))&&link("legalRuleText",n("rule"),n("text"))&&link("legalExceptionStatus",n("applicability"),designator("ExceptionUnknown"))&&distinct("rule","text"),"ECQ-039 scoped legal applicability and text");
        check(!type(n("rule"),applicabilityIn("otherJurisdiction"))&&type(n("agreement"),enforceableIn("jurisdiction"))&&!type(n("agreement"),enforceableIn("otherJurisdiction")),"ECQ-040 no cross-jurisdiction projection");
        var anyAssessment=d.getOWLObjectSomeValuesFrom(d.getOWLObjectInverseOf(p("assessedAgreement")),c("LegalEnforceabilityAssessment"));
        check(type(n("anotherDocument"),c("SignedAgreementDocument"))&&link("agreementDocument",n("anotherAgreement"),n("anotherDocument"))&&!type(n("anotherAgreement"),anyAssessment),"ECQ-040 signed document not enforceability assessment");
        check(!type(n("title"),c("Proposition"))&&!type(n("custody"),c("Proposition"))&&!type(n("assessment"),c("Proposition")),"record validity not proposition");
    }
}
