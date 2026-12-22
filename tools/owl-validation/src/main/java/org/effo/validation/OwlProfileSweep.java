package org.effo.validation;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

import org.semanticweb.HermiT.ReasonerFactory;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.IRI;
import org.semanticweb.owlapi.model.OWLOntology;
import org.semanticweb.owlapi.model.OWLOntologyManager;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;

public final class OwlProfileSweep {
    private static Map<IRI, Path> catalogue(Path root, Path manifest) throws Exception {
        var directory = root.resolve("ontology").toRealPath();
        Map<IRI, Path> entries = new LinkedHashMap<>();
        for (String line : Files.readAllLines(manifest)) {
            String[] fields = line.split("\t", -1);
            if (fields.length != 2) {
                throw new IllegalArgumentException("Malformed catalogue row: " + line);
            }
            Path document = root.resolve(fields[1]).toRealPath();
            if (!document.startsWith(directory) || !Files.isRegularFile(document)) {
                throw new IllegalArgumentException("Ontology is outside the local catalogue: " + document);
            }
            if (entries.put(IRI.create(fields[0]), document) != null) {
                throw new IllegalArgumentException("Repeated ontology IRI: " + fields[0]);
            }
        }
        if (entries.isEmpty()) {
            throw new IllegalArgumentException("The local catalogue is empty");
        }
        return entries;
    }

    private static Set<IRI> check(Map<IRI, Path> entries, Path unresolved, IRI root, Set<IRI> expected) throws Exception {
        OWLOntologyManager manager = OWLManager.createOWLOntologyManager();
        manager.getIRIMappers().add(iri -> IRI.create(entries.getOrDefault(iri, unresolved).toFile()));
        OWLOntology loaded = manager.loadOntology(root);
        Set<IRI> actual = loaded.getImportsClosure().stream().map(item -> item.getOntologyID().getOntologyIRI().orElseThrow())
            .collect(Collectors.toSet());
        if (!actual.equals(expected)) {
            var missing = new HashSet<>(expected);
            missing.removeAll(actual);
            var extra = new HashSet<>(actual);
            extra.removeAll(expected);
            throw new IllegalStateException("Import closure differs. Missing: " + missing + " Extra: " + extra);
        }
        var profile = new OWL2DLProfile().checkOntology(loaded);
        if (!profile.isInProfile()) {
            throw new IllegalStateException("Outside OWL 2 DL: " + profile.getViolations());
        }
        var contracts = root.toString().equals("urn:effo:general-consolidation:complete") ? new AuthoringContracts(loaded) : null;
        if (contracts != null) contracts.addCases();
        var reasoner = new ReasonerFactory().createReasoner(loaded);
        try {
            if (!reasoner.isConsistent()) {
                throw new IllegalStateException("Inconsistent ontology");
            }
            if (contracts != null) contracts.verify(reasoner);
            var unsatisfiable = reasoner.getUnsatisfiableClasses().getEntitiesMinusBottom();
            if (!unsatisfiable.isEmpty()) {
                throw new IllegalStateException("Unsatisfiable named classes: " + unsatisfiable);
            }
        } finally {
            reasoner.dispose();
        }
        return actual;
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 4) {
            throw new IllegalArgumentException("Supply repository root, catalogue TSV, profile TSV and report TSV");
        }
        Path root = Path.of(args[0]).toRealPath();
        var entries = catalogue(root, Path.of(args[1]));
        var unresolved = root.resolve("tools/owl-validation/unresolved-import.owl");
        var roots = new HashSet<IRI>();
        var covered = new HashSet<IRI>();
        int failed = 0;
        try (var report = Files.newBufferedWriter(Path.of(args[3]))) {
            report.write("entry_point\tmodules\tstatus\tdetail\n");
            for (String line : Files.readAllLines(Path.of(args[2]))) {
                String[] fields = line.split("\t");
                if (fields.length < 2) {
                    throw new IllegalArgumentException("Malformed profile row: " + line);
                }
                var iri = IRI.create(fields[0]);
                var planned = Arrays.stream(fields).skip(1).map(IRI::create).collect(Collectors.toSet());
                if (!entries.containsKey(iri) || !planned.contains(iri) || !entries.keySet().containsAll(planned) || !roots.add(iri)) {
                    throw new IllegalArgumentException("Unresolved or repeated profile root: " + iri);
                }
                try {
                    covered.addAll(check(entries, unresolved, iri, planned));
                    report.write(iri + "\t" + planned.size() + "\tPASS\t\n");
                    System.out.println("PASS " + iri + " (" + planned.size() + " modules)");
                } catch (Exception ex) {
                    failed++;
                    String detail = ex.toString().replaceAll("[\\r\\n\\t]+", " ");
                    report.write(iri + "\t" + planned.size() + "\tFAIL\t" + detail + "\n");
                    System.err.println("FAIL " + iri + " " + detail);
                }
                report.flush();
            }
        }
        System.out.println("Checked " + roots.size() + " entry points. Passing closures cover " +
                           covered.size() + " of " + entries.size() + " local ontology modules.");
        if (failed > 0 || !covered.equals(entries.keySet())) {
            throw new IllegalStateException("OWL sweep incomplete or failing: " + failed + " failed entry points");
        }
    }
}
