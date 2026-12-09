package org.effo.validation;

import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.HermiT.ReasonerFactory;

/** Bounded production-schema entailment probes; fixture is never saved. */
final class SemanticBoundaries {
    private final OWLOntologyManager m;
    private final OWLOntology o;
    private final OWLDataFactory d;
    private static final String NS="https://w3id.org/effo/";
    private SemanticBoundaries(OWLOntologyManager m, OWLOntology base) throws Exception {
        this.m=m; d=m.getOWLDataFactory();
        o=m.createOntology(IRI.create(NS+"validation/semantic-boundaries"));
        m.applyChange(new AddImport(o,d.getOWLImportsDeclaration(base.getOntologyID().getOntologyIRI().orElseThrow())));
    }
    private OWLNamedIndividual n(String local) {
        var x=d.getOWLNamedIndividual(IRI.create(NS+"validation/d3/"+local));
        m.addAxiom(o,d.getOWLDeclarationAxiom(x)); return x;
    }
    private OWLNamedIndividual value(String local) { return d.getOWLNamedIndividual(IRI.create(NS+local)); }
    private OWLObjectProperty p(String local) { return d.getOWLObjectProperty(IRI.create(NS+local)); }
    private OWLObjectProperty synthetic(String local) {
        var x=p("validation/d3/"+local); m.addAxiom(o,d.getOWLDeclarationAxiom(x)); return x;
    }
    private OWLAxiom ax(String prop, OWLNamedIndividual a, OWLNamedIndividual b) { return d.getOWLObjectPropertyAssertionAxiom(p(prop),a,b); }
    private OWLAxiom add(String prop, OWLNamedIndividual a, OWLNamedIndividual b) { var x=ax(prop,a,b); m.addAxiom(o,x); return x; }
    private static void check(boolean b,String label) { if(!b) throw new IllegalStateException(label); System.out.println("PASS: "+label); }
    static void run(OWLOntologyManager m, OWLOntology base) throws Exception { new SemanticBoundaries(m,base).run(); }
    private void run() {
        var x=n("x"); var y=n("y"); var z=n("z"); var g=n("graph"); var h=n("otherGraph"); var edge=n("edge");
        var association=synthetic("associatedWith"); var cause=synthetic("causes");
        var assoc=d.getOWLObjectPropertyAssertionAxiom(association,x,y); m.addAxiom(o,assoc);
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(association,y,z));
        var graphEdge=add("graphEdge",g,edge); add("edgeCause",edge,x); add("edgeEffect",edge,y);
        for(var v: new OWLNamedIndividual[]{x,y,z}) { add("graphVariable",g,v); add("graphVariable",h,v); }
        var obs=n("observation"); var assignment=n("assignment");
        var observed=add("queryObservation",obs,assignment); add("queryGraph",obs,g); add("queryMode",obs,value("ObservationalQuery"));
        var s1=n("spec1"); var s2=n("spec2"); var model=n("model"); var result=n("result"); var content=n("content");
        add("specifiesModel",s1,model); add("specifiesModel",s2,model);
        var resultSpec=add("resultSpecification",result,s1); add("resultContent",result,content);
        var role=n("role"); var sufficient=add("scientificRole",role,value("SufficientConditionRole")); add("roleContext",role,result); add("roleContent",role,content);
        var comparison=n("comparison"); add("comparisonBaseline",comparison,s1); add("comparisonTarget",comparison,s2);
        var alternative=add("comparisonKind",comparison,value("AlternativeFormulationComparison"));
        var support=n("support"); var challenge=n("challenge"); var report=n("denial");
        add("assessmentTarget",support,content); add("assessmentTarget",challenge,content);
        var supports=add("assessmentConclusion",support,value("Supports")); var challenges=add("assessmentConclusion",challenge,value("Challenges"));
        add("assertsContent",report,content); var denied=add("stance",report,value("Denied"));
        check(new OWL2DLProfile().checkOntology(o).isInProfile(),"D3 fixture OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(o);
        try {
            check(r.isConsistent(),"D3 fixture consistent");
            for(var a:new OWLAxiom[]{assoc,graphEdge,observed,resultSpec,sufficient,alternative,supports,challenges,denied}) check(r.isEntailed(a),"D3 positive control "+a);
            for(var a:new OWLAxiom[]{d.getOWLObjectPropertyAssertionAxiom(cause,x,y),d.getOWLObjectPropertyAssertionAxiom(cause,x,z),d.getOWLNegativeObjectPropertyAssertionAxiom(cause,x,y),ax("graphEdge",h,edge),ax("queryIntervention",obs,assignment),ax("resultSpecification",result,s2),ax("scientificRole",role,value("NecessaryConditionRole")),d.getOWLSameIndividualAxiom(s1,s2),ax("comparisonKind",comparison,value("ConditionalEquivalenceComparison")),ax("stance",report,value("Affirmed"))}) check(!r.isEntailed(a),"D3 forbidden entailment absent "+a);
        } finally { r.dispose(); m.removeOntology(o); }
    }
}
