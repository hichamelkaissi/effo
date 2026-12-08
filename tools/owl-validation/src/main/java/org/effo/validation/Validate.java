package org.effo.validation;

import java.nio.file.Path;
import java.util.Set;
import java.util.HashSet;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;

public final class Validate {
    private static final String NS = "https://w3id.org/effo/";
    private static IRI iri(String local) { return IRI.create(NS + local); }
    private static void require(boolean condition, String message) {
        if (!condition) throw new IllegalStateException(message);
        System.out.println("PASS: " + message);
    }
    public static void main(String[] args) throws Exception {
        Path root = Path.of(args.length == 0 ? "." : args[0]).toAbsolutePath();
        OWLOntologyManager m = OWLManager.createOWLOntologyManager();
        m.getIRIMappers().add(id -> {
            String s = id.toString();
            for (String module : new String[]{"entity", "relation", "epistemology", "context", "effo"}) {
                if (s.equals(NS + "ontology/" + module)) {
                    return IRI.create(root.resolve(module.equals("effo") ? "ontology/effo.ttl" : "ontology/foundations/" + module + ".ttl").toFile());
                }
            }
            // No remote fallback: unknown imports must fail locally.
            return IRI.create(root.resolve("tools/owl-validation/UNRESOLVED-IMPORT").toFile());
        });
        OWLOntology o = m.loadOntologyFromOntologyDocument(root.resolve("ontology/effo.ttl").toFile());
        Set<IRI> ids = new HashSet<>();
        for (OWLOntology imported : o.getImportsClosure()) ids.add(imported.getOntologyID().getOntologyIRI().orElseThrow());
        require(ids.equals(Set.of(iri("ontology/effo"), iri("ontology/entity"), iri("ontology/relation"), iri("ontology/epistemology"), iri("ontology/context"))), "G1: expected local import closure");
        var profile = new OWL2DLProfile().checkOntology(o);
        profile.getViolations().forEach(System.out::println);
        require(profile.isInProfile(), "G2: OWL 2 DL profile");
        OWLDataFactory d = m.getOWLDataFactory();
        OWLReasoner r = new ReasonerFactory().createReasoner(o);
        try {
            require(r.isConsistent(), "G3: ontology consistency");
            require(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(), "G3: all named classes satisfiable");
            require(r.isEntailed(d.getOWLSubClassOfAxiom(d.getOWLClass(iri("Event")), d.getOWLClass(iri("Entity")))), "G6 sample: Event subclass of Entity");
            require(!r.isSatisfiable(d.getOWLObjectIntersectionOf(d.getOWLClass(iri("PersistentEntity")), d.getOWLClass(iri("Occurrence")))), "G6 sample: category disjointness");
        } finally { r.dispose(); }
        // Synthetic ABox deliberately isolated from production ontology files.
        var a = d.getOWLNamedIndividual(iri("validation/atom"));
        var s = d.getOWLNamedIndividual(iri("validation/bank"));
        var p = d.getOWLNamedIndividual(iri("validation/designator"));
        var v = d.getOWLNamedIndividual(iri("validation/rating"));
        var asserted = d.getOWLObjectProperty(iri("validation/hasRating"));
        for (OWLEntity e : Set.<OWLEntity>of(a,s,p,v,asserted)) m.addAxiom(o,d.getOWLDeclarationAxiom(e));
        m.addAxiom(o,d.getOWLClassAssertionAxiom(d.getOWLClass(iri("AtomicContent")),a));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri("subjectResource")),a,s));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri("predicateDesignator")),a,p));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri("objectResource")),a,v));
        m.addAxiom(o,d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(iri("predicateIRI")),p,d.getOWLLiteral(asserted.getIRI().toString(),d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#anyURI")))));
        var positive = d.getOWLObjectPropertyAssertionAxiom(asserted,s,v);
        var negative = d.getOWLNegativeObjectPropertyAssertionAxiom(asserted,s,v);
        r = new ReasonerFactory().createReasoner(o);
        try {
            require(r.isConsistent(), "G6 sample: synthetic quoted content consistent");
            require(!r.isEntailed(positive), "G6 sample: quoted triple not entailed");
            require(!r.isEntailed(negative), "G6 sample: negated quoted triple not entailed");
        } finally { r.dispose(); }
        CompetencyChecks.run();
        System.out.println("Selected formal checks passed; not a complete release certification.");
    }
}
