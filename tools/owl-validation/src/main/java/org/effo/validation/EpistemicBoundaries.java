package org.effo.validation;

import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.HermiT.ReasonerFactory;

/** Isolated OWL probes; expression list structure is checked in Python. */
final class EpistemicBoundaries {
    private static final String NS="https://w3id.org/effo/";
    private final OWLOntologyManager m;
    private final OWLOntology o;
    private final OWLDataFactory d;
    private EpistemicBoundaries(OWLOntologyManager m, OWLOntology base) throws Exception {
        this.m=m; d=m.getOWLDataFactory();
        o=m.createOntology(IRI.create(NS+"validation/d5b"));
        m.applyChange(new AddImport(o,d.getOWLImportsDeclaration(base.getOntologyID().getOntologyIRI().orElseThrow())));
    }
    private OWLNamedIndividual n(String name) {
        var x=d.getOWLNamedIndividual(IRI.create(NS+"validation/d5b/"+name));
        m.addAxiom(o,d.getOWLDeclarationAxiom(x)); return x;
    }
    private OWLClass c(String name) { return d.getOWLClass(IRI.create(NS+name)); }
    private OWLAxiom link(String name, OWLNamedIndividual a, OWLNamedIndividual b) {
        var x=d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(IRI.create(NS+name)),a,b);
        m.addAxiom(o,x); return x;
    }
    private void type(OWLNamedIndividual a,String name) { m.addAxiom(o,d.getOWLClassAssertionAxiom(c(name),a)); }
    private static void check(boolean b,String label) { if(!b) throw new IllegalStateException(label); System.out.println("PASS: D5b "+label); }
    static void run(OWLOntologyManager m,OWLOntology base) throws Exception { new EpistemicBoundaries(m,base).run(); }
    private void run() {
        var a=n("entityA"); var b=n("entityB"); var carrier=n("carrier"); var event=n("event");
        type(a,"PersistentEntity"); type(b,"PersistentEntity"); type(carrier,"InformationArtefact"); type(event,"Event");
        for(var x:new OWLNamedIndividual[]{a,b}) m.addAxiom(o,d.getOWLAnnotationAssertionAxiom(d.getRDFSLabel(),x.getIRI(),d.getOWLLiteral("Alpha")));
        var atom=n("atom"); var neg=n("neg"); var positive=n("positive"); var negative=n("negative"); var deny=n("deny"); var affirm=n("affirm"); var affirmNeg=n("affirmNeg");
        type(atom,"AtomicContent"); type(neg,"NotExpression"); type(positive,"Proposition"); type(negative,"Proposition");
        var p=d.getOWLObjectProperty(IRI.create(NS+"validation/d5b/hasRating")); m.addAxiom(o,d.getOWLDeclarationAxiom(p));
        var designator=n("designator"); type(designator,"RelationDesignator");
        link("subjectResource",atom,a); link("objectResource",atom,b); link("predicateDesignator",atom,designator);
        m.addAxiom(o,d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(IRI.create(NS+"predicateIRI")),designator,d.getOWLLiteral(p.getIRI().toString(),d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#anyURI")))));
        var pp=link("hasExpression",positive,atom); var pn=link("hasExpression",negative,neg);
        for(var x:new OWLNamedIndividual[]{deny,affirm,affirmNeg}) type(x,"AssertionRecord");
        var denied=link("assertsContent",deny,positive); var affirmed=link("assertsContent",affirm,positive); var affirmedNeg=link("assertsContent",affirmNeg,negative);
        link("stance",deny,d.getOWLNamedIndividual(IRI.create(NS+"Denied")));
        link("stance",affirm,d.getOWLNamedIndividual(IRI.create(NS+"Affirmed")));
        link("stance",affirmNeg,d.getOWLNamedIndividual(IRI.create(NS+"Affirmed")));
        check(new OWL2DLProfile().checkOntology(o).isInProfile(),"fixture OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(o);
        try {
            check(r.isConsistent(),"competing quoted records consistent");
            for(var x:new OWLAxiom[]{pp,pn,denied,affirmed,affirmedNeg}) check(r.isEntailed(x),"positive control "+x);
            for(var x:new OWLAxiom[]{d.getOWLObjectPropertyAssertionAxiom(p,a,b),d.getOWLNegativeObjectPropertyAssertionAxiom(p,a,b),d.getOWLSameIndividualAxiom(a,b),d.getOWLDifferentIndividualsAxiom(a,b),d.getOWLSameIndividualAxiom(carrier,event),d.getOWLSameIndividualAxiom(positive,negative),d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(IRI.create(NS+"assertsContent")),deny,negative)}) check(!r.isEntailed(x),"non-entailment "+x);
            check(r.isSatisfiable(d.getOWLObjectIntersectionOf(c("Event"),c("Process"))),"event/process overlap permitted");
        } finally { r.dispose(); m.removeOntology(o); }
    }
}
