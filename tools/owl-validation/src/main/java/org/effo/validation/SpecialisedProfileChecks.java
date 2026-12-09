package org.effo.validation;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.IRI;
import org.semanticweb.owlapi.model.OWLDataFactory;
import org.semanticweb.owlapi.model.OWLOntology;
import org.semanticweb.owlapi.model.OWLOntologyManager;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;

/**
 * Reason over the independent, byte-pinned specialised research profile.
 * Foundation/core acceptance checks are deliberately unchanged.
 * No network IRI fallback is permitted: every import must map to a local file.
 */
public final class SpecialisedProfileChecks {
    private static final String NS = "https://w3id.org/effo/";
    private static final Pattern ONTOLOGY_DECL = Pattern.compile(
        "<([^>]+)>\\s+a\\s+owl:Ontology\\s*;", Pattern.MULTILINE);

    private static void require(boolean condition, String name) {
        if (!condition) throw new IllegalStateException("Specialised profile: " + name);
        System.out.println("PASS: " + name);
    }

    public static void run(Path root) throws Exception {
        Path directory = root.resolve("ontology");
        Map<IRI, IRI> documents = new HashMap<>();
        try (Stream<Path> paths = Files.walk(directory)) {
            for (Path p : paths.filter(f -> f.toString().endsWith(".ttl")).toList()) {
                String data = Files.readString(p);
                Matcher match = ONTOLOGY_DECL.matcher(data);
                if (!match.find()) throw new IOException("Missing ontology IRI: " + p);
                IRI id = IRI.create(match.group(1));
                if (!id.toString().startsWith(NS + "ontology/"))
                    throw new IOException("Unexpected ontology IRI: " + id);
                if (documents.put(id, IRI.create(p.toFile())) != null)
                    throw new IOException("Duplicate ontology IRI: " + id);
            }
        }
        OWLOntologyManager m = OWLManager.createOWLOntologyManager();
        m.getIRIMappers().add(id -> documents.getOrDefault(id,
            IRI.create(root.resolve("tools/owl-validation/UNRESOLVED-SPECIALISED-IMPORT").toFile())));
        Path entry = root.resolve("ontology/profiles/effo-cross-domain-integration.ttl");
        OWLOntology ontology = m.loadOntologyFromOntologyDocument(entry.toFile());
        Set<IRI> closure = new HashSet<>();
        for (OWLOntology item : ontology.getImportsClosure()) {
            closure.add(item.getOntologyID().getOntologyIRI().orElseThrow());
        }
        require(closure.size() == 30 && closure.containsAll(documents.keySet()),
            "S1: complete 30-module specialised import closure");
        var violations = new OWL2DLProfile().checkOntology(ontology);
        violations.getViolations().forEach(System.out::println);
        require(violations.isInProfile(), "S2: specialised OWL 2 DL profile");
        OWLReasoner reasoner = new ReasonerFactory().createReasoner(ontology);
        try {
            require(reasoner.isConsistent(), "S3: specialised ontology consistency");
            require(reasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                "S4: specialised named-class satisfiability");
            OWLDataFactory d = m.getOWLDataFactory();
            require(reasoner.isEntailed(d.getOWLSubClassOfAxiom(
                d.getOWLClass(IRI.create(NS + "GlobalGameSpecification")),
                d.getOWLClass(IRI.create(NS + "GlobalGame")))) &&
                reasoner.isEntailed(d.getOWLSubClassOfAxiom(
                d.getOWLClass(IRI.create(NS + "GlobalGameEquilibriumCandidate")),
                d.getOWLClass(IRI.create(NS + "GameEquilibriumCandidate")))),
                "S5: game-theory semantic alignment entailed");
        } finally {
            reasoner.dispose();
        }
    }
    private SpecialisedProfileChecks() { }
}
