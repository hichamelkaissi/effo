package org.effo.validation;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;

/** Independent Phase 9 reasoning. Never writes ontology files or loads remote imports. */
public final class ModularCompetencyChecks {
    private static final String NS = "https://w3id.org/effo/";
    private static void require(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }
    private static OWLClass cls(OWLDataFactory d, String local) {
        return d.getOWLClass(IRI.create(NS + local));
    }
    private static OWLNamedIndividual individual(OWLDataFactory d, String name, String alias) {
        return d.getOWLNamedIndividual(IRI.create("urn:effo:phase9:" + name + ":" + alias));
    }
    private record Link(String subject, String property, String object, String domain,
                        String range, String parent, String forbidden, boolean disjoint) {}

    private static void run(Path repo, Path manifest) throws Exception {
        Map<IRI, Path> documents = new LinkedHashMap<>();
        Set<IRI> roots = new LinkedHashSet<>();
        List<Link> links = new ArrayList<>();
        String name = null;
        for (String line : Files.readAllLines(manifest)) {
            String[] f = line.split("\t", -1);
            switch (f[0]) {
                case "case" -> {
                    require(f.length == 2 && name == null && !f[1].isBlank(), "Invalid case header");
                    name = f[1];
                }
                case "module" -> {
                    require(f.length == 3, "Invalid module row");
                    Path path = repo.resolve(f[2]).normalize();
                    require(path.startsWith(repo.resolve("ontology")) && Files.isRegularFile(path),
                            "Missing or out-of-scope ontology: " + path);
                    require(documents.putIfAbsent(IRI.create(f[1]), path) == null, "Duplicate ontology: " + f[1]);
                }
                case "root" -> {
                    require(f.length == 2 && roots.add(IRI.create(f[1])), "Invalid or duplicate root");
                }
                case "link" -> {
                    require(f.length == 9 && Set.of("true", "false").contains(f[8]), "Invalid link row");
                    links.add(new Link(f[1], f[2], f[3], f[4], f[5], f[6], f[7], Boolean.parseBoolean(f[8])));
                }
                default -> throw new IllegalArgumentException("Unknown manifest row: " + line);
            }
        }
        require(name != null && !roots.isEmpty() && !links.isEmpty() && documents.keySet().containsAll(roots),
                "Incomplete competency manifest: " + manifest);
        System.out.println("CASE: " + name);

        // A new manager per case ensures no earlier case can supply missing imports.
        OWLOntologyManager m = OWLManager.createOWLOntologyManager();
        m.setOntologyLoaderConfiguration(new OWLOntologyLoaderConfiguration()
                .setMissingImportHandlingStrategy(MissingImportHandlingStrategy.THROW_EXCEPTION));
        m.getIRIMappers().add(id -> {
            Path path = documents.get(id);
            // Match the existing Foundation validator's local-only fallback.
            // An unresolved import fails; anonymous in-memory ontology creation
            // must not be blocked merely because it has no source document.
            return IRI.create((path == null ? repo.resolve("tools/owl-validation/UNRESOLVED-IMPORT") : path).toFile());
        });
        Set<OWLOntology> imported = new HashSet<>();
        for (IRI root : roots) {
            OWLOntology o = m.getOntology(root);
            if (o == null) o = m.loadOntologyFromOntologyDocument(documents.get(root).toFile());
            require(o.getOntologyID().getOntologyIRI().orElseThrow().equals(root), "Root IRI mismatch: " + root);
            imported.addAll(o.getImportsClosure());
        }
        Set<IRI> actual = new HashSet<>();
        for (OWLOntology o : imported) actual.add(o.getOntologyID().getOntologyIRI().orElseThrow());
        require(actual.equals(documents.keySet()), "Import closure differs from Python plan: " + actual);
        OWLOntology combined = m.createOntology();
        for (OWLOntology o : imported) m.addAxioms(combined, o.getAxioms());
        OWLDataFactory d = m.getOWLDataFactory();
        var profile = new OWL2DLProfile().checkOntology(combined);
        require(profile.isInProfile(), "OWL 2 DL violations: " + profile.getViolations());
        OWLReasoner baseline = new ReasonerFactory().createReasoner(combined);
        try {
            require(baseline.isConsistent(), "Selected TBox inconsistent: " + name);
            require(baseline.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                    "Unsatisfiable named classes: " + name);
        } finally { baseline.dispose(); }

        // Only property assertions, no pre-asserted domain/range types. Aliases
        // shared by links in a case denote the same hypothetical agent/source.
        Set<OWLClass> declaredClasses = combined.getClassesInSignature();
        Set<OWLObjectProperty> declaredProperties = combined.getObjectPropertiesInSignature();
        for (Link l : links) {
            OWLObjectProperty p = d.getOWLObjectProperty(IRI.create(NS + l.property()));
            require(declaredProperties.contains(p), "Undeclared property: " + p);
            for (String term : List.of(l.domain(), l.range(), l.parent(), l.forbidden()))
                require(declaredClasses.contains(cls(d, term)), "Undeclared class: " + term);
            OWLNamedIndividual s = individual(d, name, l.subject());
            OWLNamedIndividual o = individual(d, name, l.object());
            m.addAxiom(combined, d.getOWLDeclarationAxiom(s));
            m.addAxiom(combined, d.getOWLDeclarationAxiom(o));
            m.addAxiom(combined, d.getOWLObjectPropertyAssertionAxiom(p, s, o));
        }
        OWLReasoner r = new ReasonerFactory().createReasoner(combined);
        try {
            require(r.isConsistent(), "Synthetic partial descriptions inconsistent: " + name);
            for (Link l : links) {
                OWLNamedIndividual s = individual(d, name, l.subject());
                OWLNamedIndividual o = individual(d, name, l.object());
                OWLClass domain = cls(d, l.domain()), range = cls(d, l.range());
                OWLClass parent = cls(d, l.parent()), forbidden = cls(d, l.forbidden());
                require(r.isEntailed(d.getOWLClassAssertionAxiom(domain, s)), "Domain not inferred: " + l);
                require(r.isEntailed(d.getOWLClassAssertionAxiom(range, o)), "Range not inferred: " + l);
                require(r.isEntailed(d.getOWLClassAssertionAxiom(parent, s)), "Superclass not inferred: " + l);
                require(!r.isEntailed(d.getOWLClassAssertionAxiom(forbidden, s)), "Unwarranted event inferred: " + l);
                if (l.disjoint()) {
                    require(!r.isSatisfiable(d.getOWLObjectIntersectionOf(domain, forbidden)),
                            "Expected disjointness lost: " + l);
                }
                System.out.println("PASS: " + name + " / " + l.property() + " / inference boundaries");
            }
        } finally { r.dispose(); }
        System.out.println("PASS: " + name + " / " + actual.size() + " selected documents / OWL 2 DL / consistency / coherence");
    }

    public static void main(String[] args) throws Exception {
        require(args.length == 2, "Usage: ModularCompetencyChecks REPO PLAN_DIRECTORY");
        Path repo = Path.of(args[0]).toAbsolutePath().normalize();
        List<Path> cases;
        try (var stream = Files.list(Path.of(args[1]))) {
            cases = stream.filter(p -> p.getFileName().toString().endsWith(".tsv")).sorted().toList();
        }
        require(!cases.isEmpty(), "No competency plans supplied");
        for (Path manifest : cases) run(repo, manifest);
        System.out.println("PASS: " + cases.size() + " independent modular competency selections");
    }
}
