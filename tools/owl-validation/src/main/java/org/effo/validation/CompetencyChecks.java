package org.effo.validation;

import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;
import java.util.Set;

/** Isolated synthetic controls; never modify the production import closure. */
final class CompetencyChecks {
    private static final String NS = "https://w3id.org/effo/validation/cq/";
    private static IRI iri(String s) { return IRI.create(NS + s); }
    private static void check(boolean ok, String label) {
        if (!ok) throw new IllegalStateException(label);
        System.out.println("PASS: " + label);
    }
    private static OWLReasoner reason(OWLOntology o) { return new ReasonerFactory().createReasoner(o); }
    static void run() throws Exception {
        var m = OWLManager.createOWLOntologyManager();
        var d = m.getOWLDataFactory();
        var o = m.createOntology(iri("controls"));
        var a = d.getOWLNamedIndividual(iri("a"));
        var b = d.getOWLNamedIndividual(iri("b"));
        var c = d.getOWLClass(iri("C"));
        var left = d.getOWLClass(iri("Left"));
        var right = d.getOWLClass(iri("Right"));
        var p = d.getOWLObjectProperty(iri("p"));
        var inverse = d.getOWLObjectProperty(iri("inverse"));
        for (OWLEntity e : Set.<OWLEntity>of(a,b,c,left,right,p,inverse))
            m.addAxiom(o,d.getOWLDeclarationAxiom(e));
        m.addAxiom(o,d.getOWLDifferentIndividualsAxiom(a,b));
        m.addAxiom(o,d.getOWLInverseObjectPropertiesAxiom(p,inverse));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(p,a,b));
        m.addAxiom(o,d.getOWLDisjointClassesAxiom(left,right));
        m.addAxiom(o,d.getOWLSubClassOfAxiom(c,left));
        m.addAxiom(o,d.getOWLSubClassOfAxiom(c,right));
        check(new OWL2DLProfile().checkOntology(o).isInProfile(),"CQ-64 valid control in OWL 2 DL");
        var r = reason(o);
        try {
            check(r.isConsistent(),"CQ-65 unsatisfiable class need not imply inconsistency");
            check(!r.isSatisfiable(c),"CQ-65 detects unsatisfiable named class");
            check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().contains(c),"CQ-65 named class reported");
            check(r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(inverse,b,a)),"CQ-24 inverse entailed");
            check(!r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(p,b,a)),"CQ-24 reverse forward relation not entailed");
        } finally { r.dispose(); }
        var contradiction = d.getOWLClassAssertionAxiom(c,a);
        m.addAxiom(o,contradiction);
        r=reason(o);
        try { check(!r.isConsistent(),"CQ-66 detects inconsistent ABox"); } finally { r.dispose(); }
        m.removeAxiom(o,contradiction);
        var transitive=d.getOWLTransitiveObjectPropertyAxiom(p);
        var functional=d.getOWLFunctionalObjectPropertyAxiom(p);
        m.addAxiom(o,transitive); m.addAxiom(o,functional);
        check(!new OWL2DLProfile().checkOntology(o).isInProfile(),"CQ-64 non-simple functional property rejected");
        m.removeAxiom(o,transitive); m.removeAxiom(o,functional);
        // Same IRIs as the Python SHACL synthetic control. OWL requires existence,
        // not an explicitly recorded edge; no closed-world assumption is made.
        var record=d.getOWLClass(iri("Record"));
        var value=d.getOWLObjectProperty(iri("value"));
        var missing=d.getOWLNamedIndividual(iri("missing"));
        for (OWLEntity e : Set.<OWLEntity>of(record,value,missing))
            m.addAxiom(o,d.getOWLDeclarationAxiom(e));
        m.addAxiom(o,d.getOWLSubClassOfAxiom(record,d.getOWLObjectSomeValuesFrom(value,d.getOWLThing())));
        m.addAxiom(o,d.getOWLClassAssertionAxiom(record,missing));
        r=reason(o);
        try {
            check(r.isConsistent(),"CQ-52 existential restriction consistent without explicit value");
            check(r.isEntailed(d.getOWLClassAssertionAxiom(d.getOWLObjectSomeValuesFrom(value,d.getOWLThing()),missing)),"CQ-52 existential value entailed");
            check(!r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(value,missing,a)),"CQ-52 no particular named value entailed");
        } finally { r.dispose(); }
        // Bounded extension regression: same baseline signature and individual.
        var target=d.getOWLClass(iri("Target"));
        m.addAxiom(o,d.getOWLDeclarationAxiom(target));
        var query=d.getOWLClassAssertionAxiom(target,a);
        r=reason(o);
        try { check(!r.isEntailed(query),"CQ-81 baseline target assertion not entailed"); } finally { r.dispose(); }
        var extension=m.createOntology(iri("extension"));
        m.applyChange(new AddImport(extension,d.getOWLImportsDeclaration(iri("controls"))));
        var fresh=d.getOWLClass(iri("Fresh"));
        m.addAxiom(extension,d.getOWLDeclarationAxiom(fresh));
        m.addAxiom(extension,d.getOWLSubClassOfAxiom(fresh,target));
        r=reason(extension);
        try {
            check(r.isConsistent(),"CQ-62 additive synthetic extension consistent");
            check(!r.isEntailed(query),"CQ-62 sampled baseline non-entailment preserved");
        } finally { r.dispose(); }
        m.addAxiom(extension,d.getOWLClassAssertionAxiom(fresh,a));
        r=reason(extension);
        try {
            check(r.isConsistent(),"CQ-81 extension remains consistent");
            check(r.isEntailed(query),"CQ-81 changed baseline entailment detected");
        } finally { r.dispose(); }
        r=reason(o);
        try { check(!r.isEntailed(query),"CQ-81 original ontology unmodified"); } finally { r.dispose(); }
    }
}
