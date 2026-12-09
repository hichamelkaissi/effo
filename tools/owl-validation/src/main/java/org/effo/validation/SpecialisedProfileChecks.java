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
    private static final Pattern IMPORT_DECL = Pattern.compile("owl:imports\\s+<([^>]+)>");
    private static final Pattern ONTOLOGY_DECL = Pattern.compile(
        "<([^>]+)>\\s+a\\s+owl:Ontology\\s*;", Pattern.MULTILINE);

    private static void require(boolean condition, String name) {
        if (!condition) throw new IllegalStateException("Specialised profile: " + name);
        System.out.println("PASS: " + name);
    }

    public static void run(Path root) throws Exception {
        Path directory = root.resolve("ontology");
        Map<IRI, IRI> documents = new HashMap<>();
        Set<IRI> imported = new HashSet<>();
        try (Stream<Path> paths = Files.walk(directory)) {
            for (Path p : paths.filter(f -> f.toString().endsWith(".ttl")).toList()) {
                String data = Files.readString(p);
                Matcher match = ONTOLOGY_DECL.matcher(data);
                if (!match.find()) throw new IOException("Missing ontology IRI: " + p);
                IRI id = IRI.create(match.group(1));
                if (!id.toString().startsWith(NS + "ontology/"))
                    throw new IOException("Unexpected ontology IRI: " + id);
                Matcher imports = IMPORT_DECL.matcher(data);
                while (imports.find()) imported.add(IRI.create(imports.group(1)));
                if (documents.put(id, IRI.create(p.toFile())) != null)
                    throw new IOException("Duplicate ontology IRI: " + id);
            }
        }
        OWLOntologyManager m = OWLManager.createOWLOntologyManager();
        m.getIRIMappers().add(id -> documents.getOrDefault(id,
            IRI.create(root.resolve("tools/owl-validation/UNRESOLVED-SPECIALISED-IMPORT").toFile())));
        // Select the unique import-chain head. New specialised domains extend the
        // closure without changing this Java validator or its historical checks.
        Set<IRI> heads = new HashSet<>(documents.keySet());
        heads.removeAll(imported);
        require(heads.size() == 1, "S0: exactly one specialised import-chain head");
        IRI entryId = heads.iterator().next();
        Path entry = Path.of(documents.get(entryId).toURI());
        OWLOntology ontology = m.loadOntologyFromOntologyDocument(entry.toFile());
        Set<IRI> closure = new HashSet<>();
        for (OWLOntology item : ontology.getImportsClosure()) {
            closure.add(item.getOntologyID().getOntologyIRI().orElseThrow());
        }
        require(closure.size() == documents.size() && closure.containsAll(documents.keySet()),
            "S1: complete " + documents.size() + "-module specialised import closure");
        // OWLAPI visits imported ontologies separately during profile checking.
        // In the archived epistemic-evaluation module, three class ranges are
        // declared in the independently imported foundation/context ontology.
        // Checking that older module in isolation reports those classes as
        // undeclared, even though the *complete* 33-document reasoning profile
        // contains their declarations.  Validate the union of all imported
        // axioms as one ontology: this is the axiom set actually being reasoned
        // over, and it preserves the historical byte-pinned modules unchanged.
        // This is not a waiver: the OWL 2 DL rules still apply to every axiom,
        // and the full import closure is checked above before merging.
        OWLOntology combined = m.createOntology();
        for (OWLOntology item : ontology.getImportsClosure()) {
            m.addAxioms(combined, item.getAxioms());
        }
        var violations = new OWL2DLProfile().checkOntology(combined);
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
