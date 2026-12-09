package org.effo.validation;

import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.HermiT.ReasonerFactory;

/** B1 formal controls over the actual production import closure.
 * The explicit-data role shape is tested separately; no financial axioms added.
 */
final class RoleBoundaries {
    private static final String NS="https://w3id.org/effo/";
    private final OWLOntologyManager m;
    private final OWLOntology o;
    private final OWLDataFactory d;
    private RoleBoundaries(OWLOntologyManager m, OWLOntology base) throws Exception {
        this.m=m; d=m.getOWLDataFactory();
        o=m.createOntology(IRI.create(NS+"validation/b1"));
        m.applyChange(new AddImport(o,d.getOWLImportsDeclaration(base.getOntologyID().getOntologyIRI().orElseThrow())));
    }
    private OWLNamedIndividual n(String name) {
        var x=d.getOWLNamedIndividual(IRI.create(NS+"validation/b1/"+name));
        m.addAxiom(o,d.getOWLDeclarationAxiom(x)); return x;
    }
    private OWLClass c(String name) { return d.getOWLClass(IRI.create(NS+name)); }
    private OWLObjectProperty p(String name) { return d.getOWLObjectProperty(IRI.create(NS+name)); }
    private OWLAxiom link(String name, OWLNamedIndividual a, OWLNamedIndividual b) {
        var x=d.getOWLObjectPropertyAssertionAxiom(p(name),a,b);
        m.addAxiom(o,x); return x;
    }
    private OWLNamedIndividual typed(String name,String kind) {
        var x=n(name); m.addAxiom(o,d.getOWLClassAssertionAxiom(c(kind),x)); return x;
    }
    private static void check(boolean b,String label) {
        if(!b) throw new IllegalStateException("B1 "+label);
        System.out.println("PASS: B1 "+label);
    }
    static void run(OWLOntologyManager m,OWLOntology base) throws Exception { new RoleBoundaries(m,base).run(); }
    private void run() {
        var a=typed("A","PersistentEntity"); var b=typed("B","PersistentEntity");
        var guarantor=typed("C","PersistentEntity"); var obligation=typed("obligation","Entity");
        var currency=typed("currency","AbstractObject"); var loan=typed("loan","RelationOccurrence");
        var bearers=new OWLNamedIndividual[]{a,b,guarantor,obligation,currency};
        var roles=new String[]{"lender","borrower","guarantor","obligationRole","currencyRole"};
        var assignments=new OWLNamedIndividual[roles.length];
        var designations=new OWLNamedIndividual[roles.length];
        var expected=new java.util.ArrayList<OWLAxiom>();
        for(int i=0;i<roles.length;i++) {
            assignments[i]=typed("assignment"+i,"RoleAssignment");
            designations[i]=typed(roles[i],"RoleType");
            expected.add(link("roleBearer",assignments[i],bearers[i]));
            expected.add(link("roleType",assignments[i],designations[i]));
            expected.add(link("assignmentContext",assignments[i],loan));
        }
        var probe=n("untypedAssignment"); var probeBearer=n("untypedBearer");
        var probeRole=n("untypedRole"); var probeContext=n("untypedContext");
        link("roleBearer",probe,probeBearer); link("roleType",probe,probeRole); link("assignmentContext",probe,probeContext);
        var atom=typed("atom","AtomicContent"); var proposition=typed("proposition","Proposition");
        var claim1=typed("claim1","AssertionRecord"); var claim2=typed("claim2","AssertionRecord");
        var act=typed("act","AssertionAct"); var carrier1=typed("carrier1","SourceVersion");
        var carrier2=typed("carrier2","SourceVersion"); var work=typed("work","SourceWork");
        var prov1=typed("prov1","ProvenanceRecord"); var prov2=typed("prov2","ProvenanceRecord");
        var quotedSubject=n("quotedSubject"); var designator=typed("designator","RelationDesignator");
        link("subjectResource",atom,quotedSubject); link("objectResource",atom,a); link("predicateDesignator",atom,designator);
        m.addAxiom(o,d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(IRI.create(NS+"predicateIRI")),designator,
            d.getOWLLiteral(NS+"roleBearer",d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#anyURI")))));
        link("hasExpression",proposition,atom);
        var loanAtom=typed("loanAtom","AtomicContent"); link("subjectResource",loanAtom,loan);
        var ratingDesignator=typed("ratingDesignator","RelationDesignator");
        var ratingValue=n("ratingValue");
        link("predicateDesignator",loanAtom,ratingDesignator); link("objectResource",loanAtom,ratingValue);
        var ratingProperty=d.getOWLObjectProperty(IRI.create(NS+"validation/b1/hasRating"));
        m.addAxiom(o,d.getOWLDeclarationAxiom(ratingProperty));
        m.addAxiom(o,d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(IRI.create(NS+"predicateIRI")),ratingDesignator,
            d.getOWLLiteral(ratingProperty.getIRI().toString(),d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#anyURI")))));
        // Separate, attributed proposition about the relationship; no predicate is projected.
        var loanProp=typed("loanProposition","Proposition"); link("hasExpression",loanProp,loanAtom);
        expected.add(link("assertsContent",claim1,loanProp)); expected.add(link("assertsContent",claim2,loanProp));
        expected.add(link("hasProvenance",claim1,prov1)); expected.add(link("hasProvenance",claim2,prov2));
        expected.add(link("sourceVersion",prov1,carrier1)); expected.add(link("sourceVersion",prov2,carrier2));
        expected.add(link("originalAct",prov1,act));
        link("sourceWork",carrier1,work); link("sourceWork",carrier2,work); link("assertingAgent",act,a);
        link("stance",claim1,d.getOWLNamedIndividual(IRI.create(NS+"Affirmed")));
        link("stance",claim2,d.getOWLNamedIndividual(IRI.create(NS+"Denied")));
        var labelTwin=typed("labelTwin","PersistentEntity");
        for(var x:new OWLNamedIndividual[]{a,b,labelTwin})
            m.addAxiom(o,d.getOWLAnnotationAssertionAxiom(d.getRDFSLabel(),x.getIRI(),d.getOWLLiteral("Alpha")));
        var explicitDifference=d.getOWLDifferentIndividualsAxiom(a,b); m.addAxiom(o,explicitDifference);
        var amount=d.getOWLDataProperty(IRI.create(NS+"validation/b1/reportedValue"));
        var flag=d.getOWLDataProperty(IRI.create(NS+"validation/b1/reportedFlag"));
        m.addAxiom(o,d.getOWLDeclarationAxiom(amount)); m.addAxiom(o,d.getOWLDeclarationAxiom(flag));
        var missing=typed("missing","Entity"); var zero=typed("zero","Entity");
        var falseRecord=typed("falseRecord","Entity"); var na=typed("na","ApplicabilityContext");
        var zeroValue=d.getOWLLiteral(0); var falseValue=d.getOWLLiteral(false);
        var explicitZero=d.getOWLDataPropertyAssertionAxiom(amount,zero,zeroValue);
        var explicitFalse=d.getOWLDataPropertyAssertionAxiom(flag,falseRecord,falseValue);
        m.addAxiom(o,explicitZero); m.addAxiom(o,explicitFalse);
        var explicitNA=link("qualificationState",na,d.getOWLNamedIndividual(IRI.create(NS+"NotApplicable")));
        check(new OWL2DLProfile().checkOntology(o).isInProfile(),"fixture OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(o);
        try {
            check(r.isConsistent(),"fixture consistent");
            check(expected.stream().allMatch(x->r.isEntailed(x)),"participant and attribution links entailed");
            check(r.isEntailed(d.getOWLClassAssertionAxiom(c("RoleAssignment"),probe)) &&
                r.isEntailed(d.getOWLClassAssertionAxiom(c("Entity"),probeBearer)) &&
                r.isEntailed(d.getOWLClassAssertionAxiom(c("RoleType"),probeRole)) &&
                r.isEntailed(d.getOWLClassAssertionAxiom(c("Entity"),probeContext)),"role property domain and range entailments");
            check(!r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(p("roleBearer"),a,assignments[0])) &&
                !r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(p("roleBearer"),assignments[0],b)),"role direction and assignment separation");
            check(!r.isEntailed(d.getOWLClassAssertionAxiom(c("RoleType"),a)) &&
                !r.isEntailed(d.getOWLSameIndividualAxiom(a,assignments[0])) &&
                !r.isEntailed(d.getOWLSameIndividualAxiom(a,designations[0])),"bearer not identified with its role");
            check(!r.isEntailed(d.getOWLSameIndividualAxiom(loanProp,carrier1)) &&
                !r.isEntailed(d.getOWLSameIndividualAxiom(loanProp,carrier2)) &&
                !r.isEntailed(d.getOWLSameIndividualAxiom(carrier1,carrier2)) &&
                !r.isEntailed(d.getOWLSameIndividualAxiom(act,claim1)),"content carriers act and record not collapsed");
            check(r.isEntailed(explicitDifference) &&
                !r.isEntailed(d.getOWLSameIndividualAxiom(a,labelTwin)) &&
                !r.isEntailed(d.getOWLDifferentIndividualsAxiom(a,labelTwin)),"label match and different names do not settle identity");
            check(r.isEntailed(explicitZero) && r.isEntailed(explicitFalse) && r.isEntailed(explicitNA),"zero false and not-applicable explicitly retained");
            for(var x:new OWLNamedIndividual[]{missing,na}) {
                if(r.isEntailed(d.getOWLDataPropertyAssertionAxiom(amount,x,zeroValue)) ||
                   r.isEntailed(d.getOWLNegativeDataPropertyAssertionAxiom(amount,x,zeroValue)) ||
                   r.isEntailed(d.getOWLDataPropertyAssertionAxiom(flag,x,falseValue)) ||
                   r.isEntailed(d.getOWLNegativeDataPropertyAssertionAxiom(flag,x,falseValue)))
                    throw new IllegalStateException("B1 missing or inapplicable values projected");
            }
            check(true,"missing and inapplicable values do not entail zero or false or their negations");
            check(!r.isEntailed(d.getOWLClassAssertionAxiom(c("RoleAssignment"),quotedSubject)) &&
                !r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(p("roleBearer"),quotedSubject,a)),"quoted role predicate not projected or domain-typed");
            check(!r.isEntailed(d.getOWLSameIndividualAxiom(loan,loanProp)) &&
                !r.isEntailed(d.getOWLSameIndividualAxiom(loan,claim1)) &&
                !r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(p("assignmentContext"),assignments[0],loanProp)) &&
                !r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(ratingProperty,loan,ratingValue)) &&
                !r.isEntailed(d.getOWLNegativeObjectPropertyAssertionAxiom(ratingProperty,loan,ratingValue)),"occurrence and attributed claim not collapsed");
        } finally { r.dispose(); m.removeOntology(o); }
    }
}
