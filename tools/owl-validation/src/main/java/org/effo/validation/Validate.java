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
            if (s.equals(NS + "ontology/core/agents")) {
                return IRI.create(root.resolve("ontology/core/agents.ttl").toFile());
            }
            if (s.equals(NS + "ontology/core/resources")) {
                return IRI.create(root.resolve("ontology/core/resources.ttl").toFile());
            }
            if (s.equals(NS + "ontology/core/value-money")) {
                return IRI.create(root.resolve("ontology/core/value-money.ttl").toFile());
            }
            if (s.equals(NS + "validation/core/value")) {
                return IRI.create(root.resolve("validation/examples/core_value_positive.ttl").toFile());
            }
            if (s.equals(NS + "ontology/core/rights-obligations")) {
                return IRI.create(root.resolve("ontology/core/rights-obligations.ttl").toFile());
            }
            if (s.equals(NS + "validation/core/rights")) {
                return IRI.create(root.resolve("validation/examples/core_rights_positive.ttl").toFile());
            }
            for (String module : new String[]{"entity", "relation", "epistemology", "context", "effo"}) {
                if (s.equals(NS + "ontology/" + module)) {
                    return IRI.create(root.resolve(module.equals("effo") ? "ontology/effo.ttl" : "ontology/foundations/" + module + ".ttl").toFile());
                }
            }
            if (s.equals(NS + "ontology/core/activities")) {
                return IRI.create(root.resolve("ontology/core/activities.ttl").toFile());
            }
            if (s.equals(NS + "validation/core/activities")) {
                return IRI.create(root.resolve("validation/examples/core_activities_positive.ttl").toFile());
            }
            if (s.equals(NS + "ontology/core/financial-instruments")) {
                return IRI.create(root.resolve("ontology/core/financial-instruments.ttl").toFile());
            }
            if (s.equals(NS + "validation/core/instruments")) {
                return IRI.create(root.resolve("validation/examples/core_instruments_positive.ttl").toFile());
            }
            if (s.equals(NS + "ontology/core/measurement")) {
                return IRI.create(root.resolve("ontology/core/measurement.ttl").toFile());
            }
            if (s.equals(NS + "validation/core/measurement")) {
                return IRI.create(root.resolve("validation/examples/core_measurement_positive.ttl").toFile());
            }
            if (s.equals(NS + "ontology/core/decisions")) {
                return IRI.create(root.resolve("ontology/core/decisions.ttl").toFile());
            }
            if (s.equals(NS + "validation/core/decisions")) {
                return IRI.create(root.resolve("validation/examples/core_decisions_positive.ttl").toFile());
            }
            if (s.equals(NS + "ontology/core/economic-financial-core")) {
                return IRI.create(root.resolve("ontology/core/economic-financial-core.ttl").toFile());
            }
            if (s.equals(NS + "validation/core/integrated")) {
                return IRI.create(root.resolve("validation/examples/core_integrated_positive.ttl").toFile());
            }
            // OWLAPI uses the mapper when creating named in-memory ontologies too.
            // Give each synthetic fixture a separate local document identity.
            for (String fixture : new String[]{"core/agents", "core/resources", "semantic-boundaries", "d5b", "b1"}) {
                if (s.equals(NS + "validation/" + fixture)) {
                    return IRI.create(root.resolve("tools/owl-validation/target/in-memory-fixtures/" + fixture + ".owl").toFile());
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
        CoreAgentChecks.run(m,root,o);
        CoreResourceChecks.run(m,root,o);
        CoreRightsChecks.run(m,root,o);
        CoreValueChecks.run(m,root,o);
        CoreActivitiesChecks.run(m,root,o);
        CoreInstrumentChecks.run(m,root,o);
        CoreMeasurementChecks.run(m,root,o);
        CoreDecisionChecks.run(m,root,o);
        CoreIntegratedChecks.run(m,root,o);
        SemanticBoundaries.run(m,o);
        EpistemicBoundaries.run(m,o);
        RoleBoundaries.run(m,o);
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
        // CQ-35: a reported recommendation is not automatically an observation
        // or an endorsed claim. Explicit positive controls ensure the test is not vacuous.
        var recommendation = d.getOWLNamedIndividual(iri("validation/recommendation"));
        var observation = d.getOWLNamedIndividual(iri("validation/observationRoleRecord"));
        var measured = d.getOWLNamedIndividual(iri("validation/measured"));
        var report = d.getOWLNamedIndividual(iri("validation/recommendationReport"));
        var recommendationRole = d.getOWLNamedIndividual(iri("validation/recommendationRole"));
        var kind = d.getOWLObjectProperty(iri("contentKind"));
        var role = d.getOWLObjectProperty(iri("scientificRole"));
        var roleContent = d.getOWLObjectProperty(iri("roleContent"));
        var stance = d.getOWLObjectProperty(iri("stance"));
        for (OWLEntity entity : Set.<OWLEntity>of(recommendation, observation, measured, report, recommendationRole))
            m.addAxiom(o,d.getOWLDeclarationAxiom(entity));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(kind,recommendation,d.getOWLNamedIndividual(iri("NormativeContent"))));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(kind,measured,d.getOWLNamedIndividual(iri("DescriptiveContent"))));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(roleContent,observation,measured));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(roleContent,recommendationRole,recommendation));
        m.addAxiom(o,d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri("assertsContent")),report,recommendation));
        var observedRole = d.getOWLNamedIndividual(iri("ObservationRole"));
        var observed = d.getOWLObjectPropertyAssertionAxiom(role,observation,observedRole);
        var reported = d.getOWLObjectPropertyAssertionAxiom(stance,report,d.getOWLNamedIndividual(iri("Reported")));
        m.addAxiom(o,observed); m.addAxiom(o,reported);
        r = new ReasonerFactory().createReasoner(o);
        try {
            require(r.isConsistent(), "CQ-35 classification fixture consistent");
            require(r.isEntailed(observed) && r.isEntailed(reported), "CQ-35 positive controls");
            require(!r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(role,recommendationRole,observedRole)), "CQ-35 observation role not inferred for recommendation");
            require(!r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(stance,report,d.getOWLNamedIndividual(iri("Affirmed")))), "CQ-35 reported content not automatically endorsed");
        } finally { r.dispose(); }
        CompetencyChecks.run();
        SpecialisedProfileChecks.run(root);
        System.out.println("Selected formal checks passed; not a complete release certification.");
    }
}
