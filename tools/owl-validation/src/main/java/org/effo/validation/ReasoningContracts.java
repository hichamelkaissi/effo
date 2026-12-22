package org.effo.validation;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

import org.semanticweb.HermiT.ReasonerFactory;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.AddImport;
import org.semanticweb.owlapi.model.IRI;
import org.semanticweb.owlapi.model.OWLAxiom;
import org.semanticweb.owlapi.model.OWLClass;
import org.semanticweb.owlapi.model.OWLDataFactory;
import org.semanticweb.owlapi.model.OWLNamedIndividual;
import org.semanticweb.owlapi.model.OWLOntology;
import org.semanticweb.owlapi.model.OWLOntologyManager;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;

public final class ReasoningContracts {
    private static final String VOCABULARY = "https://w3id.org/effo/";
    // Ontology headers use explicit IRIs. OWL API parses and verifies each loaded document.
    private static final Pattern ONTOLOGY_HEADER = Pattern.compile("<([^>]+)>\\s+a\\s+owl:Ontology\\s*;");

    private final OWLOntologyManager manager = OWLManager.createOWLOntologyManager();
    private final OWLDataFactory data = manager.getOWLDataFactory();

    private ReasoningContracts(Path root) throws IOException {
        Map<IRI, IRI> documents = new HashMap<>();
        try (var files = Files.walk(root.resolve("ontology"))) {
            for (Path path : files.filter(p -> p.toString().endsWith(".ttl")).sorted().toList()) {
                var declaration = ONTOLOGY_HEADER.matcher(Files.readString(path));
                if (!declaration.find()) {
                    throw new IOException("Missing explicit ontology IRI in " + path);
                }
                var id = IRI.create(declaration.group(1));
                if (documents.put(id, IRI.create(path.toFile())) != null) {
                    throw new IOException("Multiple local documents for " + id);
                }
            }
        }
        // An unresolved IRI must fail locally rather than fetching a different release.
        var unresolved = IRI.create(root.resolve("tools/owl-validation/unresolved-import.owl").toFile());
        manager.getIRIMappers().add(iri -> documents.getOrDefault(iri, unresolved));
    }

    private static IRI term(String name) {
        return IRI.create(VOCABULARY + name);
    }

    private OWLClass type(String name) {
        return data.getOWLClass(term(name));
    }

    private OWLNamedIndividual example(String name) {
        return data.getOWLNamedIndividual(IRI.create("urn:effo:reasoning-contract:" + name));
    }

    private OWLAxiom membership(OWLNamedIndividual subject, String className) {
        return data.getOWLClassAssertionAxiom(type(className), subject);
    }

    private OWLAxiom edge(OWLNamedIndividual subject, String property, OWLNamedIndividual object) {
        return data.getOWLObjectPropertyAssertionAxiom(data.getOWLObjectProperty(term(property)), subject, object);
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new IllegalStateException(message);
        }
    }

    private void check(String description, List<String> roots, Set<OWLAxiom> assertions,
                       Consumer<OWLReasoner> conditions) throws Exception {
        var application = manager.createOntology();
        try {
            for (String root : roots) {
                IRI ontology = term("ontology/" + root);
                manager.loadOntology(ontology);
                manager.applyChange(new AddImport(application, data.getOWLImportsDeclaration(ontology)));
            }
            var signature = assertions.stream().flatMap(OWLAxiom::signature)
                .filter(iri -> iri.getIRI().toString().startsWith("urn:effo:reasoning-contract:"))
                .map(data::getOWLDeclarationAxiom).collect(Collectors.toSet());
            manager.addAxioms(application, signature);
            manager.addAxioms(application, assertions);

            var profile = new OWL2DLProfile().checkOntology(application);
            require(profile.isInProfile(), description + ": OWL 2 DL violations: " + profile.getViolations());
            var reasoner = new ReasonerFactory().createReasoner(application);
            try {
                require(reasoner.isConsistent(), description + ": inconsistent import closure or fixture");
                var unsatisfiable = reasoner.getUnsatisfiableClasses().getEntitiesMinusBottom();
                require(unsatisfiable.isEmpty(), description + ": unsatisfiable classes: " + unsatisfiable);
                conditions.accept(reasoner);
            } finally {
                reasoner.dispose();
            }
            System.out.println("PASS: " + description + " (OWL 2 DL, HermiT and competency checks)");
        } finally {
            manager.removeOntology(application);
        }
    }

    private void foundation() throws Exception {
        var statement = example("statement");
        var bank = example("bank");
        var designator = example("designator");
        var creditRating = example("creditRating");
        var ratingProperty = data.getOWLObjectProperty(IRI.create("urn:effo:reasoning-contract:rating"));
        var asserted = data.getOWLObjectPropertyAssertionAxiom(ratingProperty, bank, creditRating);
        var contradicted = data.getOWLNegativeObjectPropertyAssertionAxiom(ratingProperty, bank, creditRating);
        check("Foundational distinction between quoted content and fact", List.of("effo"), Set.of(
            membership(statement, "AtomicContent"),
            edge(statement, "subjectResource", bank),
            edge(statement, "predicateDesignator", designator),
            edge(statement, "objectResource", creditRating),
            data.getOWLDeclarationAxiom(ratingProperty),
            data.getOWLDataPropertyAssertionAxiom(data.getOWLDataProperty(term("predicateIRI")), designator,
                data.getOWLLiteral(ratingProperty.getIRI().toString(),
                    data.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#anyURI"))))
        ), reasoner -> {
            require(reasoner.isEntailed(data.getOWLSubClassOfAxiom(type("Event"), type("Entity"))),
                "Events must remain entities");
            require(!reasoner.isSatisfiable(data.getOWLObjectIntersectionOf(type("PersistentEntity"), type("Occurrence"))),
                "Persistent entities and occurrences must remain disjoint");
            require(reasoner.isEntailed(membership(statement, "AtomicContent")), "Missing positive control");
            require(!reasoner.isEntailed(asserted), "Quoted content became a world assertion");
            require(!reasoner.isEntailed(contradicted), "Unendorsed content became a negated world assertion");
        });
    }

    private void accounting() throws Exception {
        var journal = example("journal");
        var resource = example("unclassifiedRecord");
        var framework = example("framework");
        var specialised = edge(journal, "accountingJournalEntryFramework", framework);
        var common = edge(journal, "hasAccountingFramework", framework);
        var generalOnly = edge(resource, "hasAccountingFramework", framework);
        check("Optional accounting query mapping", List.of("extensions/epistemology/accounting-framework-query-mappings"),
            Set.of(specialised, generalOnly), reasoner -> {
                require(reasoner.isEntailed(common), "Specialised assertion failed to roll up");
                require(reasoner.isEntailed(membership(journal, "AccountingJournalEntry")), "Legacy journal typing changed");
                require(!reasoner.isEntailed(edge(resource, "accountingJournalEntryFramework", framework)),
                    "Shared link incorrectly entailed the journal-specific assertion");
                require(!reasoner.isEntailed(membership(resource, "AccountingJournalEntry")),
                    "Shared link incorrectly classified its subject as a journal");
            });
    }

    private void systemicRisk() throws Exception {
        var specialised = example("reviewWithDomainType");
        var general = example("reviewWithGeneralTypes");
        check("Systemic transfer has one-way classification", List.of(
                "domains/systemic-risk-context-transfer", "profiles/effo-epistemic-evaluation-context"),
            Set.of(membership(specialised, "SystemicRiskContextTransferAssessment"),
                   membership(general, "SystemicRiskAssessment"), membership(general, "ContextTransferAssessment")), reasoner -> {
                require(reasoner.isEntailed(membership(specialised, "SystemicRiskAssessment"))
                     && reasoner.isEntailed(membership(specialised, "ContextTransferAssessment")),
                     "Specialised assessment did not participate in both broader categories");
                require(!reasoner.isEntailed(membership(general, "SystemicRiskContextTransferAssessment")),
                     "Two superclass assertions incorrectly established a specialised assessment");
            });
    }

    private void domainScope() throws Exception {
        var scopeClasses = Map.of(
            "healthEconomicAssessmentContext", "HealthEconomicAssessment",
            "householdFinanceAccountContext", "HouseholdFinanceAccount",
            "propertyValuationContext", "PropertyValuationAccount");
        var generic = example("genericScopeRecord");
        var genericScope = example("genericScope");
        Set<OWLAxiom> assertions = new HashSet<>();
        assertions.add(edge(generic, "hasScopeContext", genericScope));
        scopeClasses.forEach((property, domain) ->
            assertions.add(edge(example(domain + "Record"), property, example(domain + "Scope"))));

        check("Optional scope queries across health, household finance and property valuation",
            List.of("extensions/epistemology/domain-scope-query-mappings"), assertions, reasoner -> {
                require(reasoner.isEntailed(membership(genericScope, "Context")), "Shared scope lost its range");
                scopeClasses.forEach((property, domain) -> {
                    var subject = example(domain + "Record");
                    var context = example(domain + "Scope");
                    require(reasoner.isEntailed(edge(subject, "hasScopeContext", context)),
                        "Scope query missed " + property);
                    require(reasoner.isEntailed(membership(subject, domain)),
                        "Specialised typing changed for " + property);
                    require(!reasoner.isEntailed(edge(generic, property, genericScope)),
                        "Shared scope entailed the specialised property " + property);
                    require(!reasoner.isEntailed(membership(generic, domain)),
                        "Shared scope assigned the specialised type " + domain);
                });
            });
    }

    private void financialNetworks() throws Exception {
        var record = example("networkLiabilityDescription");
        check("Financial network records stay separate from payment activity",
            List.of("profiles/effo-financial-networks"), Set.of(membership(record, "FinancialNetworkLiabilityEntry")),
            reasoner -> {
                require(reasoner.isEntailed(membership(record, "InformationContent")), "Liability description lost its classification");
                require(!reasoner.isEntailed(membership(record, "PaymentActivity")), "A liability description became a payment event");
            });
    }

    public static void main(String[] args) throws Exception {
        var suite = new ReasoningContracts(Path.of(args.length == 0 ? "." : args[0]).toAbsolutePath());
        suite.foundation();
        suite.accounting();
        suite.domainScope();
        suite.systemicRisk();
        suite.financialNetworks();
    }
}
