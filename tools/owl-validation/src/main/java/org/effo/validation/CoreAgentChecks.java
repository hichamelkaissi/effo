package org.effo.validation;

import java.nio.file.Path;
import java.util.Set;
import java.util.HashSet;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.HermiT.ReasonerFactory;

/** Scoped Phase 2.2a controls over the actual core module and Alpha 11 imports. */
final class CoreAgentChecks {
    private static final String NS="https://w3id.org/effo/";
    private static IRI iri(String s) { return IRI.create(NS+s); }
    private static void check(boolean ok,String label) {
        if(!ok) throw new IllegalStateException("CORE agents "+label);
        System.out.println("PASS: CORE agents "+label);
    }
    static void run(OWLOntologyManager m, Path root, OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/agents.ttl").toFile());
        Set<IRI> ids=new HashSet<>();
        for(var o:core.getImportsClosure()) ids.add(o.getOntologyID().getOntologyIRI().orElseThrow());
        Set<IRI> expected=new HashSet<>();
        for(var o:foundation.getImportsClosure()) expected.add(o.getOntologyID().getOntologyIRI().orElseThrow());
        expected.add(iri("ontology/core/agents"));
        check(ids.size()==6 && ids.equals(expected) && foundation.getImportsClosure().size()==5,"separate six-module closure");
        check(core.getOntologyID().getVersionIRI().orElseThrow().equals(iri("ontology/core/agents/0.1.0-alpha.1")),"version identity");
        var profile=new OWL2DLProfile().checkOntology(core);
        profile.getViolations().forEach(System.out::println);
        check(profile.isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try {
            check(r.isConsistent(),"consistency");
            check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"all named classes satisfiable");
        } finally { r.dispose(); }
        new CoreAgentChecks(m,core).fixture();
    }
    private final OWLOntologyManager m;
    private final OWLOntology o;
    private final OWLDataFactory d;
    private CoreAgentChecks(OWLOntologyManager m,OWLOntology core) throws Exception {
        this.m=m; d=m.getOWLDataFactory();
        o=m.createOntology(iri("validation/core/agents"));
        m.applyChange(new AddImport(o,d.getOWLImportsDeclaration(core.getOntologyID().getOntologyIRI().orElseThrow())));
    }
    private OWLClass c(String s){return d.getOWLClass(iri(s));}
    private OWLNamedIndividual n(String name,String kind){
        var n=d.getOWLNamedIndividual(iri("validation/core/agents/"+name));
        m.addAxiom(o,d.getOWLDeclarationAxiom(n));
        if(kind!=null)m.addAxiom(o,d.getOWLClassAssertionAxiom(c(kind),n));
        return n;
    }
    private OWLAxiom assertion(String prop,OWLNamedIndividual a,OWLNamedIndividual b){return d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri(prop)),a,b);}
    private OWLAxiom link(String prop,OWLNamedIndividual a,OWLNamedIndividual b){var ax=assertion(prop,a,b);m.addAxiom(o,ax);return ax;}
    private void fixture(){
        var h=n("household","Household");var modelAgent=n("representative","RepresentativeHousehold");
        var spec=n("spec","ModelSpecification");var model=n("model","ScientificModel");
        link("specifiesModel",spec,model);var representation=link("representedInSpecification",modelAgent,spec);
        var org=n("bank","Organisation"); var pop=n("population","EconomicPopulation");
        var rule=n("rule","FormalInstitutionalRule");var informal=n("informal","InformalInstitutionalRule");
        var app=n("application","InstitutionalApplicability");
        link("institutionalParticipant",app,org);link("applicableInstitutionalRule",app,rule);
        var time=n("validity","TemporalContext");link("institutionalValidity",app,time);
        var x=n("x","RelationOccurrence");var y=n("y","RelationOccurrence");
        m.addAxiom(o,d.getOWLDifferentIndividualsAxiom(x,y));
        var borrow=n("borrow","EconomicRoleAssignment");var lend=n("lend","EconomicRoleAssignment");
        link("roleBearer",borrow,org);link("roleBearer",lend,org);
        var bRole=d.getOWLNamedIndividual(iri("BorrowerRole"));var lRole=d.getOWLNamedIndividual(iri("LenderRole"));
        link("roleType",borrow,bRole);link("roleType",lend,lRole);var cx=link("assignmentContext",borrow,x);var cy=link("assignmentContext",lend,y);
        link("economicRoleValidity",borrow,time);link("economicRoleValidity",lend,time);
        var assumption=n("assumption","ScientificRoleAssignment");var proposition=n("proposition","Proposition");var atom=n("atom","AtomicContent");
        link("roleContent",assumption,proposition);link("roleContext",assumption,spec);
        var aRole=link("scientificRole",assumption,d.getOWLNamedIndividual(iri("AssumptionRole")));
        link("hasExpression",proposition,atom);link("subjectResource",atom,modelAgent);
        var designator=n("assumptionDesignator","RelationDesignator");link("predicateDesignator",atom,designator);
        var complete=n("completeTransitivePreferences",null);link("objectResource",atom,complete);
        var p=d.getOWLObjectProperty(iri("validation/core/agents/assumedBehaviour"));
        m.addAxiom(o,d.getOWLDeclarationAxiom(p));
        m.addAxiom(o,d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(iri("predicateIRI")),designator,d.getOWLLiteral(p.getIRI().toString(),d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#anyURI")))));
        for(var n:new OWLNamedIndividual[]{h,modelAgent})m.addAxiom(o,d.getOWLAnnotationAssertionAxiom(d.getRDFSLabel(),n.getIRI(),d.getOWLLiteral("Household A")));
        check(new OWL2DLProfile().checkOntology(o).isInProfile(),"fixture OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(o);
        try {
            check(r.isConsistent(),"fixture consistency");
            check(r.isEntailed(representation)&&r.isEntailed(d.getOWLClassAssertionAxiom(c("EconomicAgent"),h)),"ECQ-001 positive representation and actual agent");
            check(!r.isEntailed(d.getOWLClassAssertionAxiom(c("Household"),modelAgent))&&!r.isEntailed(d.getOWLSameIndividualAxiom(h,modelAgent)),"ECQ-002 model not actual household or same individual");
            check(r.isEntailed(aRole)&&!r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(p,modelAgent,complete))&&!r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(p,org,complete)),"ECQ-004 quoted rationality not projected");
            check(r.isEntailed(cx)&&r.isEntailed(cy)&&!r.isEntailed(assertion("assignmentContext",borrow,y))&&!r.isEntailed(assertion("assignmentContext",lend,x)),"ECQ-006 no cross-context role entailment");
            check(!r.isEntailed(d.getOWLClassAssertionAxiom(c("Proposition"),borrow))&&!r.isEntailed(d.getOWLClassAssertionAxiom(c("Proposition"),app)),"record validity does not imply proposition");
            check(!r.isEntailed(d.getOWLClassAssertionAxiom(c("InstitutionalRule"),org))&&!r.isEntailed(d.getOWLClassAssertionAxiom(c("LegalRule"),rule))&&!r.isEntailed(d.getOWLClassAssertionAxiom(c("LegalRule"),informal)),"ECQ-008 organisation not rule and rule not necessarily law");
            check(!r.isEntailed(d.getOWLClassAssertionAxiom(c("EconomicAgent"),pop)),"statistical population not agent");
        } finally {r.dispose();}
    }
}
