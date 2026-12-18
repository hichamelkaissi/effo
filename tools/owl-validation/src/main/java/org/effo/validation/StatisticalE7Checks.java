package org.effo.validation;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;

/** E7 cross-module ABox competencies. No remote ontology resolution or source mutation. */
public final class StatisticalE7Checks {
    private static final String NS = "https://w3id.org/effo/";
    private static final Set<String> CASES = Set.of("financial-exposure", "equipment-reliability", "labour-policy");
    private static void require(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }
    private static void check(OWLReasoner r, OWLAxiom a, boolean expected, String message) {
        require(r.isEntailed(a) == expected, message + ": " + a);
    }
    private static OWLClass cls(OWLDataFactory d, String name) {
        return d.getOWLClass(IRI.create(NS + name));
    }
    private static OWLObjectProperty prop(OWLDataFactory d, String name) {
        return d.getOWLObjectProperty(IRI.create(NS + name));
    }
    private static OWLNamedIndividual ind(OWLDataFactory d, String caseName, String name) {
        return d.getOWLNamedIndividual(IRI.create("urn:effo:e7:" + caseName + ":" + name));
    }
    private static OWLObjectPropertyAssertionAxiom link(OWLDataFactory d, String c, String s, String p, String o) {
        return d.getOWLObjectPropertyAssertionAxiom(prop(d,p), ind(d,c,s), ind(d,c,o));
    }
    private static OWLClassAssertionAxiom type(OWLDataFactory d, String c, String s, String t) {
        return d.getOWLClassAssertionAxiom(cls(d,t), ind(d,c,s));
    }
    private static void run(Path repo, Path folder) throws Exception {
        String c = folder.getFileName().toString();
        Map<IRI, Path> documents = new LinkedHashMap<>();
        for (String line : Files.readAllLines(folder.resolve("modules.tsv"))) {
            String[] f = line.split("\t", -1);
            require(f.length == 2, "Invalid module row");
            Path path = repo.resolve(f[1]).normalize();
            require(path.startsWith(repo.resolve("ontology")) && Files.isRegularFile(path), "Invalid module path: " + path);
            require(documents.putIfAbsent(IRI.create(f[0]), path) == null, "Duplicate module IRI");
        }
        require(!documents.isEmpty(), "Empty module selection");
        OWLOntologyManager m = OWLManager.createOWLOntologyManager();
        m.setOntologyLoaderConfiguration(new OWLOntologyLoaderConfiguration()
                .setMissingImportHandlingStrategy(MissingImportHandlingStrategy.THROW_EXCEPTION));
        m.getIRIMappers().add(id -> IRI.create(documents.getOrDefault(id,
                repo.resolve("tools/owl-validation/UNRESOLVED-IMPORT")).toFile()));
        OWLOntology fixture = m.loadOntologyFromOntologyDocument(folder.resolve("fixture.rdf").toFile());
        require(fixture.getOntologyID().getOntologyIRI().orElseThrow().equals(IRI.create("urn:effo:e7:" + c + ":ontology")),
                "Fixture IRI mismatch");
        Set<IRI> actual = new HashSet<>();
        OWLOntology combined = m.createOntology();
        for (OWLOntology o : fixture.getImportsClosure()) {
            if (!o.equals(fixture)) actual.add(o.getOntologyID().getOntologyIRI().orElseThrow());
            m.addAxioms(combined, o.getAxioms());
        }
        require(actual.equals(documents.keySet()), "Actual import closure differs from plan: " + actual);
        var profile = new OWL2DLProfile().checkOntology(combined);
        require(profile.isInProfile(), "OWL 2 DL violations: " + profile.getViolations());
        OWLDataFactory d = m.getOWLDataFactory();
        OWLNamedIndividual result = ind(d,c,"result"), run = ind(d,c,"reported-run");
        OWLNamedIndividual sourceA = ind(d,c,"source-a"), sourceB = ind(d,c,"source-b");
        OWLObjectProperty application = prop(d,"statisticalInferenceResultApplication");
        OWLAxiom reported = d.getOWLObjectPropertyAssertionAxiom(application,result,run);
        OWLAxiom denial = d.getOWLNegativeObjectPropertyAssertionAxiom(application,result,run);
        OWLReasoner r = new ReasonerFactory().createReasoner(combined);
        try {
            require(r.isConsistent(), "Inconsistent combined fixture: " + c);
            require(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(), "Unsatisfiable named classes: " + c);
            check(r,type(d,c,"estimator","StatisticalEstimator"),true,"Estimator range/subclass inference");
            check(r,type(d,c,"estimator","InformationContent"),true,"Estimator superclass inference");
            check(r,type(d,c,"evaluation-a","EvidenceAssessment"),true,"Evaluation superclass inference");
            check(r,type(d,c,"evaluation-a","InformationContent"),true,"Evaluation record inference");
            check(r,link(d,c,"estimate","statisticalEstimateEstimand","target"),true,"Recorded target");
            check(r,link(d,c,"record-a","assertsContent","claim"),true,"First report retained");
            check(r,link(d,c,"record-b","assertsContent","claim"),true,"Second report retained");
            check(r,d.getOWLObjectPropertyAssertionAxiom(prop(d,"stance"),ind(d,c,"record-a"),
                    d.getOWLNamedIndividual(IRI.create(NS+"Affirmed"))),true,"Affirmation retained");
            check(r,d.getOWLObjectPropertyAssertionAxiom(prop(d,"stance"),ind(d,c,"record-b"),
                    d.getOWLNamedIndividual(IRI.create(NS+"Denied"))),true,"Denial retained");
            check(r,d.getOWLDifferentIndividualsAxiom(ind(d,c,"record-a"),ind(d,c,"record-b")),true,"Explicit report distinction");
            check(r,link(d,c,"evaluation-a","hasEvidence","shared-evidence"),true,"First evidence link");
            check(r,link(d,c,"evaluation-b","hasEvidence","shared-evidence"),true,"Shared evidence link");
            check(r,d.getOWLSameIndividualAxiom(sourceA,sourceB),false,"Source identity not inferred");
            check(r,d.getOWLDifferentIndividualsAxiom(sourceA,sourceB),false,"Source difference not inferred");
            check(r,d.getOWLSameIndividualAxiom(ind(d,c,"estimate"),ind(d,c,"target")),false,"Estimate not identified with estimand");
            check(r,link(d,c,"claim","hasExpression","atomic"),true,"Quoted proposition expression retained");
            check(r,link(d,c,"atomic","subjectResource","result"),true,"Quoted subject retained");
            check(r,link(d,c,"atomic","predicateDesignator","designator"),true,"Quoted predicate retained");
            check(r,link(d,c,"atomic","objectResource","reported-run"),true,"Quoted object retained");
            check(r,d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(IRI.create(NS+"predicateIRI")),
                    ind(d,c,"designator"),d.getOWLLiteral(NS+"statisticalInferenceResultApplication",
                    d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#anyURI")))),true,"Quoted predicate IRI retained");
            check(r,reported,false,"Quoted application must not be projected");
            check(r,denial,false,"Reported denial must not become OWL negation");
            check(r,type(d,c,"reported-run","ModelApplication"),false,"Quoted object must not be range-typed");
            check(r,d.getOWLClassAssertionAxiom(d.getOWLObjectSomeValuesFrom(application,cls(d,"ModelApplication")),result),false,
                    "No execution existential from a report");
            check(r,d.getOWLClassAssertionAxiom(d.getOWLObjectSomeValuesFrom(application,cls(d,"ModelApplication")),ind(d,c,"unknown-result")),false,
                    "No compulsory application for incomplete result");
            check(r,d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(IRI.create(NS+"statisticalDatumLiteral")),ind(d,c,"datum"),d.getOWLLiteral("0",d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#integer")))),true,"Recorded zero retained");
            check(r,d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(IRI.create(NS+"statisticalDatumLiteral")),ind(d,c,"missing"),d.getOWLLiteral("0",d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#integer")))),false,"Missing datum is not zero");
            check(r,d.getOWLNegativeDataPropertyAssertionAxiom(d.getOWLDataProperty(IRI.create(NS+"statisticalDatumLiteral")),ind(d,c,"missing"),d.getOWLLiteral("0",d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#integer")))),false,"Missing datum is not nonzero either");
            check(r,type(d,c,"identification","Occurrence"),false,"Identification argument is not an event");
            check(r,type(d,c,"procedure","ModelApplication"),false,"Procedure is not its execution");
            if (!c.equals("equipment-reliability")) {
                check(r,link(d,c,"defeater","defeaterTargetAssessment","evaluation-a"),true,"Defeater retained");
                check(r,link(d,c,"defeater","defeaterTargetAssessment","evaluation-b"),false,"Defeater not projected onto another assessment");
            }
            if (c.equals("financial-exposure")) {
                check(r,type(d,c,"unit","EconomicAgent"),true,"Optional finance domain range inference");
                check(r,type(d,c,"liability-entry","FinancialNetworkLiabilityEntry"),true,"Optional finance domain typing");
                check(r,type(d,c,"liability-entry","PaymentActivity"),false,"Liability entry not a payment");
                check(r,link(d,c,"observed-result","statisticalInferenceResultApplication","observed-run"),true,"Explicit application retained");
            } else if (c.equals("equipment-reliability")) {
                check(r,d.getOWLClassAssertionAxiom(d.getOWLClass(IRI.create("urn:effo:e7:"+c+":NovelReliabilityEstimator")),ind(d,c,"estimator")),true,"Application-local class retained");
                check(r,d.getOWLClassAssertionAxiom(d.getOWLObjectSomeValuesFrom(prop(d,"statisticalDatasetSample"),cls(d,"StatisticalSample")),ind(d,c,"dataset")),false,"No compulsory sample");
                check(r,d.getOWLClassAssertionAxiom(d.getOWLObjectSomeValuesFrom(prop(d,"statisticalInferenceSpecification"),cls(d,"ModelSpecification")),ind(d,c,"procedure")),false,"No compulsory model");
            } else {
                check(r,link(d,c,"alternative-identification","identificationTarget","target"),true,"Competing identification retained");
                check(r,d.getOWLSameIndividualAxiom(ind(d,c,"identification"),ind(d,c,"alternative-identification")),false,"Competing arguments not collapsed");
            }
        } finally { r.dispose(); }
        // Open-world completion: either an independently established positive
        // fact or an explicit negative fact can be added without contradiction.
        // These are isolated hypothetical completions, not assertions about a paper.
        for (OWLAxiom addition : List.of(reported, denial)) {
            m.addAxiom(combined, addition);
            OWLReasoner completion = new ReasonerFactory().createReasoner(combined);
            try {
                require(completion.isConsistent(), "Open-world completion rejected: " + addition);
                check(completion,addition,true,"Completion positive control");
                if (addition.equals(reported)) check(completion,type(d,c,"reported-run","ModelApplication"),true,"Actual assertion range control");
            } finally { completion.dispose(); m.removeAxiom(combined,addition); }
        }
        System.out.println("PASS: E7 " + c + " / " + actual.size() + " local modules / OWL 2 DL / open-world and epistemic controls");
    }
    public static void main(String[] args) throws Exception {
        require(args.length == 2, "Usage: StatisticalE7Checks REPO CASE_DIRECTORY");
        Path repo = Path.of(args[0]).toAbsolutePath().normalize();
        Path directory = Path.of(args[1]);
        Set<String> found = new HashSet<>();
        try (var stream = Files.list(directory)) {
            for (Path folder : stream.sorted().toList()) {
                require(Files.isDirectory(folder) && CASES.contains(folder.getFileName().toString()), "Unexpected case: " + folder);
                found.add(folder.getFileName().toString());
                run(repo, folder);
            }
        }
        require(found.equals(CASES), "Missing E7 cases: " + found);
        System.out.println("PASS: E7 all " + found.size() + " cross-module reasoning cases");
    }
}
