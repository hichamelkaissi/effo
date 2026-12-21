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
 * Check the historical specialised root and independent accounting/network roots.
 * The historical 55-document specialised chain stays intact; an additive,
 * import-only accounting and network distributions must resolve to core +
 * foundations without importing unrelated specialist economics.
 * Every imported IRI is mapped to a local document; no network fallback.
 */
public final class SpecialisedProfileChecks {
    private static final String NS = "https://w3id.org/effo/";
    private static final String ACCOUNTING = NS + "ontology/profiles/effo-accounting";
    private static final String HISTORICAL = NS + "ontology/profiles/effo-accounting-phase9-closure";
    private static final String NETWORK = NS + "ontology/profiles/effo-financial-networks";
    private static final String NETWORK_DOMAIN = NS + "ontology/domains/financial-network-foundations";
    private static final String TOPOLOGY = NS + "ontology/domains/financial-network-topology";
    private static final String CLEARING = NS + "ontology/domains/financial-network-clearing";
    private static final String STRATEGIC = NS + "ontology/domains/financial-network-strategic-repayment";
    private static final String SUPPORT = NS + "ontology/domains/contingent-financial-support";
    private static final Pattern IMPORT_DECL = Pattern.compile("owl:imports\\s+((?:<[^>]+>\\s*,?\\s*)+)");
    private static final Pattern IMPORT_TARGET = Pattern.compile("<([^>]+)>");
    private static final Pattern ONTOLOGY_DECL = Pattern.compile(
        "<([^>]+)>\\s+a\\s+owl:Ontology\\s*;", Pattern.MULTILINE);

    private static void require(boolean condition, String name) {
        if (!condition) throw new IllegalStateException("Specialised profile: " + name);
        System.out.println("PASS: " + name);
    }

    private static Set<IRI> importClosure(OWLOntology ontology) {
        Set<IRI> result = new HashSet<>();
        for (OWLOntology item : ontology.getImportsClosure()) {
            result.add(item.getOntologyID().getOntologyIRI().orElseThrow());
        }
        return result;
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
                while (imports.find()) {
                    Matcher target = IMPORT_TARGET.matcher(imports.group(1));
                    while (target.find()) imported.add(IRI.create(target.group(1)));
                }
                if (documents.put(id, IRI.create(p.toFile())) != null)
                    throw new IOException("Duplicate ontology IRI: " + id);
            }
        }
        IRI accountingIRI = IRI.create(ACCOUNTING);
        IRI historicalIRI = IRI.create(HISTORICAL);
        IRI networkIRI = IRI.create(NETWORK);
        IRI networkDomainIRI = IRI.create(NETWORK_DOMAIN);
        IRI topologyIRI = IRI.create(TOPOLOGY);
        IRI clearingIRI = IRI.create(CLEARING);
        IRI strategicIRI = IRI.create(STRATEGIC);
        IRI supportIRI = IRI.create(SUPPORT);
        IRI dataIRI = IRI.create(NS + "ontology/domains/statistical-data");
        IRI estimationIRI = IRI.create(NS + "ontology/domains/statistical-estimation");
        IRI inferenceIRI = IRI.create(NS + "ontology/domains/statistical-inference");
        IRI identificationIRI = IRI.create(NS + "ontology/domains/causal-identification");
        IRI evaluationIRI = IRI.create(NS + "ontology/domains/statistical-evaluation");
        IRI payoffIRI = IRI.create(NS + "ontology/domains/asset-pricing-payoffs");
        IRI portfolioIRI = IRI.create(NS + "ontology/domains/asset-pricing-portfolio");
        IRI pricingIRI = IRI.create(NS + "ontology/domains/asset-pricing-mechanisms");
        IRI intertemporalIRI = IRI.create(NS + "ontology/domains/asset-pricing-intertemporal");
        Set<IRI> heads = new HashSet<>(documents.keySet());
        heads.removeAll(imported);
        // ML1 may import E3. E2 remains an E3 dependency, and E3's standalone
        // seven-document import closure and reasoning checks remain mandatory.
        require(documents.containsKey(dataIRI) && documents.containsKey(estimationIRI) &&
                !heads.contains(dataIRI),
                "E3: statistical estimation head and data dependency");
        heads.remove(estimationIRI); // Head status is not independent importability.
        // E4 may be imported by an optional consumer such as D5. Its standalone
        // six-document OWL import closure and reasoning checks remain mandatory below.
        require(documents.containsKey(inferenceIRI), "E4: independent statistical inference head");
        heads.remove(inferenceIRI);
        // DE8 imports E5; independent importability does not require global head status.
        // Keep the historical PASS identifier and verify the exact E5 closure below.
        require(documents.containsKey(identificationIRI), "E5: independent causal identification head");
        heads.remove(identificationIRI);
        // ML1 may also import E6. Retain the historical evidence identifier
        // and the independent evaluation import closure/OWL checks below.
        require(documents.containsKey(evaluationIRI), "E6: independent statistical evaluation head");
        heads.remove(evaluationIRI);
        require(documents.containsKey(payoffIRI), "AP2: independent payoff ontology head");
        heads.remove(payoffIRI); // A later domain may legitimately import this standalone module.
        require(documents.containsKey(portfolioIRI), "AP3: independent portfolio ontology head");
        heads.remove(portfolioIRI); // Household finance may import AP3; its independent closure remains checked below.
        // Preserve the historical AP4 PASS identifier used by archived evidence.
        // AP4 may be imported by FIM5; it need not be a graph head.
        require(documents.containsKey(pricingIRI), "AP4: independent pricing mechanism ontology head");
        heads.remove(pricingIRI); // Later optional domains (FIM5) may legitimately import AP4.
        // AP5 may be imported by FIC3: independent importability is not root status.
        require(documents.containsKey(intertemporalIRI), "AP5: independent intertemporal ontology head");
        heads.remove(intertemporalIRI); // Preserve independent closure and OWL 2 DL checks below.
        // DE7 may reuse the standalone support ontology; its exact
        // twelve-document closure is verified below, regardless of head status.
        Set<IRI> requiredHistoricalHeads = Set.of(historicalIRI, accountingIRI, networkIRI, clearingIRI, strategicIRI);
        Set<IRI> legacyHeads = Set.of(historicalIRI, accountingIRI, networkIRI, clearingIRI, strategicIRI, supportIRI);
        Set<IRI> supplementalHeads = new HashSet<>(heads);
        supplementalHeads.removeAll(legacyHeads);
        if (!supplementalHeads.stream().allMatch(id -> {
            String rel = directory.relativize(Path.of(documents.get(id).toURI()))
                .toString().replace('\\', '/');
            return rel.startsWith("domains/") || rel.startsWith("extensions/") || rel.startsWith("profiles/");
        })) throw new IllegalStateException("Optional ontology root outside recognised modular paths");
        // S0 continues to describe the *historical specialised chain*;
        // the standalone accounting root is deliberately not part of it.
        Set<IRI> historicalHeads = new HashSet<>(heads);
        historicalHeads.remove(accountingIRI);
        historicalHeads.remove(networkIRI);
        historicalHeads.remove(clearingIRI);
        historicalHeads.remove(strategicIRI);
        historicalHeads.remove(supportIRI);
        historicalHeads.removeAll(supplementalHeads);
        require(documents.containsKey(accountingIRI) && documents.containsKey(networkIRI) &&
                documents.containsKey(networkDomainIRI) && documents.containsKey(topologyIRI) &&
                documents.containsKey(clearingIRI) && documents.containsKey(strategicIRI) && documents.containsKey(supportIRI) &&
                heads.containsAll(requiredHistoricalHeads) &&
                historicalHeads.equals(Set.of(historicalIRI)),
                "S0: exactly one specialised import-chain head");

        OWLOntologyManager m = OWLManager.createOWLOntologyManager();
        m.getIRIMappers().add(id -> documents.getOrDefault(id,
            IRI.create(root.resolve("tools/owl-validation/UNRESOLVED-SPECIALISED-IMPORT").toFile())));
        OWLOntology ontology = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(historicalIRI).toURI()).toFile());
        OWLOntology standalone = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(accountingIRI).toURI()).toFile());
        OWLOntology network = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(networkIRI).toURI()).toFile());
        OWLOntology topology = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(topologyIRI).toURI()).toFile());
        OWLOntology clearing = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(clearingIRI).toURI()).toFile());
        OWLOntology strategic = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(strategicIRI).toURI()).toFile());
        OWLOntology support = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(supportIRI).toURI()).toFile());
        OWLOntology data = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(dataIRI).toURI()).toFile());
        OWLOntology estimation = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(estimationIRI).toURI()).toFile());
        OWLOntology inference = m.loadOntologyFromOntologyDocument(
            Path.of(documents.get(inferenceIRI).toURI()).toFile());
        Set<IRI> dataExpected = new HashSet<>();
        for (String name : Set.of("effo", "entity", "relation", "epistemology", "context")) {
            dataExpected.add(IRI.create(NS + "ontology/" + name));
        }
        dataExpected.add(dataIRI);
        Set<IRI> estimationExpected = new HashSet<>(dataExpected);
        estimationExpected.add(estimationIRI);
        require(importClosure(data).equals(dataExpected) &&
                importClosure(estimation).equals(estimationExpected),
                "E3: independent statistical import closures");
        Set<IRI> inferenceExpected = new HashSet<>(dataExpected);
        inferenceExpected.remove(dataIRI);
        inferenceExpected.add(inferenceIRI);
        require(importClosure(inference).equals(inferenceExpected) &&
                inference.getImportsDeclarations().size() == 1 &&
                inference.getImportsDeclarations().iterator().next().getIRI().equals(IRI.create(NS + "ontology/effo")),
                "E4: independent six-document inference closure");
        OWLOntology identification = m.loadOntologyFromOntologyDocument(Path.of(documents.get(identificationIRI).toURI()).toFile());
        Set<IRI> identificationExpected = new HashSet<>(inferenceExpected);
        identificationExpected.remove(inferenceIRI);
        identificationExpected.add(identificationIRI);
        require(importClosure(identification).equals(identificationExpected) && identification.getImportsDeclarations().size() == 1 && identification.getImportsDeclarations().iterator().next().getIRI().equals(IRI.create(NS + "ontology/effo")), "E5: independent six-document identification closure");
        OWLOntology evaluation = m.loadOntologyFromOntologyDocument(Path.of(documents.get(evaluationIRI).toURI()).toFile());
        Set<IRI> evaluationExpected = new HashSet<>(inferenceExpected);
        evaluationExpected.remove(inferenceIRI);
        evaluationExpected.add(evaluationIRI);
        require(importClosure(evaluation).equals(evaluationExpected) && evaluation.getImportsDeclarations().size() == 1 &&
                evaluation.getImportsDeclarations().iterator().next().getIRI().equals(IRI.create(NS + "ontology/effo")),
                "E6: independent six-document evaluation closure");
        Set<IRI> historicClosure = importClosure(ontology);
        Set<IRI> supplementalOnly = new HashSet<>();
        for (IRI rootIRI : supplementalHeads) {
            OWLOntology optional = m.loadOntologyFromOntologyDocument(
                Path.of(documents.get(rootIRI).toURI()).toFile());
            Set<IRI> optionalClosure = importClosure(optional);
            if (optionalClosure.contains(historicalIRI))
                throw new IllegalStateException("Independent module imports locked historical profile: " + rootIRI);
            OWLOntology optionalCombined = m.createOntology();
            for (OWLOntology member : optional.getImportsClosure())
                m.addAxioms(optionalCombined, member.getAxioms());
            var optionalProfile = new OWL2DLProfile().checkOntology(optionalCombined);
            if (!optionalProfile.isInProfile())
                throw new IllegalStateException("Optional imported closure is not OWL 2 DL: " + rootIRI +
                    "\n" + optionalProfile.getViolations().stream().limit(16)
                        .map(Object::toString).collect(java.util.stream.Collectors.joining("\n")));
            OWLReasoner optionalReasoner = new ReasonerFactory().createReasoner(optional);
            try {
                if (!(optionalReasoner.isConsistent() &&
                    optionalReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty()))
                    throw new IllegalStateException("Optional ontology inconsistent or unsatisfiable: " + rootIRI);
            } finally { optionalReasoner.dispose(); }
            supplementalOnly.addAll(optionalClosure);
        }
        supplementalOnly.removeAll(historicClosure);
        Set<IRI> historicalDocuments = new HashSet<>(documents.keySet());
        historicalDocuments.removeAll(supplementalOnly);
        historicalDocuments.remove(accountingIRI);
        historicalDocuments.remove(networkIRI);
        historicalDocuments.remove(networkDomainIRI);
        historicalDocuments.remove(topologyIRI);
        historicalDocuments.remove(clearingIRI);
        historicalDocuments.remove(strategicIRI);
        historicalDocuments.remove(supportIRI);
        historicalDocuments.remove(dataIRI);
        historicalDocuments.remove(estimationIRI);
        historicalDocuments.remove(inferenceIRI);
        historicalDocuments.remove(identificationIRI);
        historicalDocuments.remove(evaluationIRI);
        historicalDocuments.remove(payoffIRI);
        historicalDocuments.remove(portfolioIRI);
        historicalDocuments.remove(pricingIRI);
        historicalDocuments.remove(intertemporalIRI);
        require(documents.size() >= 71 && historicClosure.size() == 55 &&
                historicClosure.equals(historicalDocuments),
                "S1: complete 55-module specialised import closure");

        // Check the independent accounting closure by exact local document
        // membership, not merely by its module count or by its human label.
        Set<IRI> accountingExpected = new HashSet<>();
        for (Map.Entry<IRI, IRI> item : documents.entrySet()) {
            String rel = directory.relativize(Path.of(item.getValue().toURI()))
                                  .toString().replace('\\', '/');
            if (rel.equals("profiles/effo-accounting.ttl") || rel.equals("effo.ttl") ||
                rel.startsWith("foundations/") || rel.startsWith("core/") ||
                rel.startsWith("domains/accounting/")) {
                accountingExpected.add(item.getKey());
            }
        }
        Set<IRI> accountingActual = importClosure(standalone);
        if (accountingExpected.size() != 23 || !accountingActual.equals(accountingExpected) ||
            accountingActual.contains(historicalIRI)) {
            throw new IllegalStateException("Standalone accounting import closure differs from independent 23-document scope");
        }

        // Independently check the new consumer scope without importing accounting,
        // specialist game theory, the Guardian or legacy historical profiles.
        Set<String> networkExpectedPaths = Set.of(
            "effo.ttl", "foundations/entity.ttl", "foundations/relation.ttl",
            "foundations/epistemology.ttl", "foundations/context.ttl",
            "core/agents.ttl", "core/resources.ttl", "core/rights-obligations.ttl",
            "core/value-money.ttl", "core/activities.ttl", "core/financial-instruments.ttl",
            "domains/financial-networks/financial-network-foundations.ttl",
            "profiles/effo-financial-networks.ttl");
        Set<IRI> networkExpected = new HashSet<>();
        for (Map.Entry<IRI, IRI> item : documents.entrySet()) {
            String rel = directory.relativize(Path.of(item.getValue().toURI()))
                                  .toString().replace('\\', '/');
            if (networkExpectedPaths.contains(rel)) networkExpected.add(item.getKey());
        }
        Set<IRI> networkActual = importClosure(network);
        if (networkExpected.size() != 13 || !networkActual.equals(networkExpected) ||
            networkActual.contains(accountingIRI) || networkActual.contains(historicalIRI)) {
            throw new IllegalStateException("Independent network import closure violates 13-document scope");
        }
        // The opt-in Phase 3 topology root must extend precisely the Phase 2
        // network-domain closure, WITHOUT changing the older consumer closure.
        Set<IRI> topologyActual = importClosure(topology);
        Set<IRI> topologyExpected = new HashSet<>(networkActual);
        topologyExpected.remove(networkIRI);
        topologyExpected.add(topologyIRI);
        if (topologyExpected.size() != 13 || !topologyActual.equals(topologyExpected) ||
            topologyActual.contains(accountingIRI) || topologyActual.contains(historicalIRI)) {
            throw new IllegalStateException("Independent topology import closure violates 13-document scope");
        }
        // The new clearing root imports exactly the preceding Phase 3 ontology;
        // previous standalone consumer closures are unchanged, not relocked.
        Set<IRI> clearingActual = importClosure(clearing);
        Set<IRI> clearingExpected = new HashSet<>(topologyActual);
        clearingExpected.add(clearingIRI);
        if (clearingExpected.size() != 14 || !clearingActual.equals(clearingExpected) ||
            clearingActual.contains(accountingIRI) || clearingActual.contains(historicalIRI)) {
            throw new IllegalStateException("Independent clearing import closure violates 14-document scope");
        }

        // Phase 5 alpha.2 imports the common topology only: strategic repayment is
        // NOT a logical subtheory of classical Eisenberg-Noe clearing. Both
        // independent theory closures must be complete and must remain distinct.
        Set<IRI> strategicActual = importClosure(strategic);
        Set<IRI> strategicExpected = new HashSet<>(topologyActual);
        strategicExpected.add(strategicIRI);
        if (strategicExpected.size() != 14 || !strategicActual.equals(strategicExpected) ||
            strategicActual.contains(clearingIRI) || strategicActual.contains(accountingIRI) ||
            strategicActual.contains(historicalIRI)) {
            throw new IllegalStateException("Independent strategic import closure violates 14-document scope");
        }

        // Theory-neutral Phase 6 root extends shared financial instruments only.
        // It does not import strategic repayment, clearing, accounting or network
        // topology; the 55 historical and previous consumer closures stay intact.
        Set<IRI> supportActual = importClosure(support);
        Set<IRI> supportExpected = new HashSet<>(networkActual);
        supportExpected.remove(networkIRI);
        supportExpected.remove(networkDomainIRI);
        supportExpected.add(supportIRI);
        if (supportExpected.size() != 12 || !supportActual.equals(supportExpected) ||
            supportActual.contains(clearingIRI) || supportActual.contains(strategicIRI) ||
            supportActual.contains(topologyIRI) || supportActual.contains(accountingIRI)) {
            throw new IllegalStateException("Independent contingent support closure violates 12-document scope");
        }

        OWLOntology payoff = m.loadOntologyFromOntologyDocument(Path.of(documents.get(payoffIRI).toURI()).toFile());
        Set<IRI> payoffExpected = new HashSet<>(supportExpected);
        payoffExpected.remove(supportIRI);
        payoffExpected.add(payoffIRI);
        require(payoffExpected.size() == 12 && importClosure(payoff).equals(payoffExpected) &&
                payoff.getImportsDeclarations().size() == 1 &&
                payoff.getImportsDeclarations().iterator().next().getIRI().equals(IRI.create(NS + "ontology/core/financial-instruments")),
                "AP2: independent twelve-document payoff closure");

        OWLOntology portfolio = m.loadOntologyFromOntologyDocument(Path.of(documents.get(portfolioIRI).toURI()).toFile());
        Set<IRI> portfolioExpected = new HashSet<>(payoffExpected);
        portfolioExpected.remove(payoffIRI);
        portfolioExpected.add(IRI.create(NS + "ontology/core/measurement"));
        portfolioExpected.add(IRI.create(NS + "ontology/core/decisions"));
        portfolioExpected.add(portfolioIRI);
        require(portfolioExpected.size() == 14 && importClosure(portfolio).equals(portfolioExpected) &&
                portfolio.getImportsDeclarations().size() == 1 &&
                portfolio.getImportsDeclarations().iterator().next().getIRI().equals(IRI.create(NS + "ontology/core/decisions")),
                "AP3: independent fourteen-document portfolio closure");

        OWLOntology pricing = m.loadOntologyFromOntologyDocument(Path.of(documents.get(pricingIRI).toURI()).toFile());
        Set<IRI> pricingExpected = new HashSet<>(portfolioExpected);
        pricingExpected.remove(portfolioIRI);
        pricingExpected.add(pricingIRI);
        require(pricingExpected.size() == 14 && importClosure(pricing).equals(pricingExpected) &&
                pricing.getImportsDeclarations().size() == 1 &&
                pricing.getImportsDeclarations().iterator().next().getIRI().equals(IRI.create(NS + "ontology/core/decisions")),
                "AP4: independent fourteen-document pricing mechanism closure");

        OWLOntology intertemporal = m.loadOntologyFromOntologyDocument(Path.of(documents.get(intertemporalIRI).toURI()).toFile());
        Set<IRI> intertemporalExpected = new HashSet<>(inferenceExpected);
        intertemporalExpected.remove(inferenceIRI);
        intertemporalExpected.add(intertemporalIRI);
        require(intertemporalExpected.size() == 6 && importClosure(intertemporal).equals(intertemporalExpected) &&
                intertemporal.getImportsDeclarations().size() == 1 &&
                intertemporal.getImportsDeclarations().iterator().next().getIRI().equals(IRI.create(NS + "ontology/effo")),
                "AP5: independent six-document intertemporal closure");

        // Check the union of the *historical* import closure, preserving the
        // original semantics and the archived OWL 2 DL declaration policy.
        OWLOntology combined = m.createOntology();
        for (OWLOntology item : ontology.getImportsClosure()) {
            m.addAxioms(combined, item.getAxioms());
        }
        OWLOntology accountingCombined = m.createOntology();
        for (OWLOntology item : standalone.getImportsClosure()) {
            m.addAxioms(accountingCombined, item.getAxioms());
        }
        OWLOntology networkCombined = m.createOntology();
        for (OWLOntology item : network.getImportsClosure()) {
            m.addAxioms(networkCombined, item.getAxioms());
        }
        OWLOntology topologyCombined = m.createOntology();
        for (OWLOntology item : topology.getImportsClosure()) {
            m.addAxioms(topologyCombined, item.getAxioms());
        }
        OWLOntology clearingCombined = m.createOntology();
        for (OWLOntology item : clearing.getImportsClosure()) {
            m.addAxioms(clearingCombined, item.getAxioms());
        }
        OWLOntology strategicCombined = m.createOntology();
        for (OWLOntology item : strategic.getImportsClosure()) {
            m.addAxioms(strategicCombined, item.getAxioms());
        }
        OWLOntology supportCombined = m.createOntology();
        for (OWLOntology item : support.getImportsClosure()) {
            m.addAxioms(supportCombined, item.getAxioms());
        }
        OWLOntology dataCombined = m.createOntology();
        for (OWLOntology item : data.getImportsClosure()) {
            m.addAxioms(dataCombined, item.getAxioms());
        }
        OWLOntology estimationCombined = m.createOntology();
        for (OWLOntology item : estimation.getImportsClosure()) {
            m.addAxioms(estimationCombined, item.getAxioms());
        }
        OWLOntology inferenceCombined = m.createOntology();
        for (OWLOntology item : inference.getImportsClosure()) {
            m.addAxioms(inferenceCombined, item.getAxioms());
        }
        OWLOntology identificationCombined = m.createOntology();
        for (OWLOntology item : identification.getImportsClosure()) m.addAxioms(identificationCombined, item.getAxioms());
        var identificationViolations = new OWL2DLProfile().checkOntology(identificationCombined);
        require(identificationViolations.isInProfile(), "E5: causal identification OWL 2 DL profile");
        OWLOntology evaluationCombined = m.createOntology();
        for (OWLOntology item : evaluation.getImportsClosure()) m.addAxioms(evaluationCombined, item.getAxioms());
        var evaluationViolations = new OWL2DLProfile().checkOntology(evaluationCombined);
        evaluationViolations.getViolations().forEach(System.out::println);
        require(evaluationViolations.isInProfile(), "E6: statistical evaluation OWL 2 DL profile");
        var inferenceViolations = new OWL2DLProfile().checkOntology(inferenceCombined);
        inferenceViolations.getViolations().forEach(System.out::println);
        require(inferenceViolations.isInProfile(), "E4: statistical inference OWL 2 DL profile");
        var dataViolations = new OWL2DLProfile().checkOntology(dataCombined);
        var estimationViolations = new OWL2DLProfile().checkOntology(estimationCombined);
        dataViolations.getViolations().forEach(System.out::println);
        estimationViolations.getViolations().forEach(System.out::println);
        var violations = new OWL2DLProfile().checkOntology(combined);
        var accountingViolations = new OWL2DLProfile().checkOntology(accountingCombined);
        var networkViolations = new OWL2DLProfile().checkOntology(networkCombined);
        var topologyViolations = new OWL2DLProfile().checkOntology(topologyCombined);
        var clearingViolations = new OWL2DLProfile().checkOntology(clearingCombined);
        var strategicViolations = new OWL2DLProfile().checkOntology(strategicCombined);
        var supportViolations = new OWL2DLProfile().checkOntology(supportCombined);
        violations.getViolations().forEach(System.out::println);
        accountingViolations.getViolations().forEach(System.out::println);
        networkViolations.getViolations().forEach(System.out::println);
        topologyViolations.getViolations().forEach(System.out::println);
        clearingViolations.getViolations().forEach(System.out::println);
        strategicViolations.getViolations().forEach(System.out::println);
        supportViolations.getViolations().forEach(System.out::println);
        require(violations.isInProfile() && accountingViolations.isInProfile() &&
                networkViolations.isInProfile() && topologyViolations.isInProfile() &&
                clearingViolations.isInProfile() && strategicViolations.isInProfile() &&
                supportViolations.isInProfile() && dataViolations.isInProfile() && estimationViolations.isInProfile(),
                "S2: specialised OWL 2 DL profile");

        // Both independent roots must be coherent. Neither constitutes an
        // endorsement of source assertions, IFRS compliance or economic truth.
        OWLReasoner accountingReasoner = new ReasonerFactory().createReasoner(standalone);
        boolean accountingConsistent;
        boolean accountingSatisfiable;
        try {
            accountingConsistent = accountingReasoner.isConsistent();
            accountingSatisfiable = accountingConsistent &&
                accountingReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty();
        } finally {
            accountingReasoner.dispose();
        }
        OWLReasoner networkReasoner = new ReasonerFactory().createReasoner(network);
        boolean networkConsistent;
        boolean networkSatisfiable;
        try {
            networkConsistent = networkReasoner.isConsistent();
            networkSatisfiable = networkConsistent &&
                networkReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty();
        } finally {
            networkReasoner.dispose();
        }
        OWLReasoner topologyReasoner = new ReasonerFactory().createReasoner(topology);
        boolean topologyConsistent;
        boolean topologySatisfiable;
        try {
            topologyConsistent = topologyReasoner.isConsistent();
            topologySatisfiable = topologyConsistent &&
                topologyReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty();
        } finally {
            topologyReasoner.dispose();
        }
        OWLReasoner clearingReasoner = new ReasonerFactory().createReasoner(clearing);
        boolean clearingConsistent;
        boolean clearingSatisfiable;
        try {
            clearingConsistent = clearingReasoner.isConsistent();
            clearingSatisfiable = clearingConsistent &&
                clearingReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty();
        } finally {
            clearingReasoner.dispose();
        }
        OWLReasoner strategicReasoner = new ReasonerFactory().createReasoner(strategic);
        boolean strategicConsistent;
        boolean strategicSatisfiable;
        try {
            strategicConsistent = strategicReasoner.isConsistent();
            strategicSatisfiable = strategicConsistent &&
                strategicReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty();
        } finally {
            strategicReasoner.dispose();
        }
        OWLReasoner supportReasoner = new ReasonerFactory().createReasoner(support);
        boolean supportConsistent;
        boolean supportSatisfiable;
        try {
            supportConsistent = supportReasoner.isConsistent();
            supportSatisfiable = supportConsistent &&
                supportReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty();
        } finally {
            supportReasoner.dispose();
        }
        // Check both roots separately; no reasoner is shared across selections.
        for (OWLOntology statisticalRoot : java.util.List.of(data, estimation)) {
            OWLReasoner statisticalReasoner = new ReasonerFactory().createReasoner(statisticalRoot);
            try {
                require(statisticalReasoner.isConsistent(), "E3: statistical consistency " + statisticalRoot.getOntologyID());
                require(statisticalReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                        "E3: statistical named-class satisfiability " + statisticalRoot.getOntologyID());
            } finally {
                statisticalReasoner.dispose();
            }
        }
        OWLReasoner inferenceReasoner = new ReasonerFactory().createReasoner(inference);
        try {
            require(inferenceReasoner.isConsistent(), "E4: statistical inference consistency");
            require(inferenceReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                    "E4: statistical inference named-class satisfiability");
        } finally {
            inferenceReasoner.dispose();
        }
        OWLReasoner identificationReasoner = new ReasonerFactory().createReasoner(identification);
        try {
            require(identificationReasoner.isConsistent(), "E5: causal identification consistency");
            require(identificationReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(), "E5: causal identification named-class satisfiability");
        } finally { identificationReasoner.dispose(); }
        OWLReasoner evaluationReasoner = new ReasonerFactory().createReasoner(evaluation);
        try {
            require(evaluationReasoner.isConsistent(), "E6: statistical evaluation consistency");
            require(evaluationReasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(), "E6: statistical evaluation named-class satisfiability");
        } finally { evaluationReasoner.dispose(); }
        checkPayoffSemantics(m, payoff);
        checkPortfolioSemantics(m, portfolio, payoff);
        checkPricingSemantics(m, pricing, portfolio, payoff);
        checkIntertemporalSemantics(m, intertemporal, pricing, portfolio, payoff, inference);
        IRI epistemicIRI = IRI.create(NS + "ontology/epistemic-evaluation");
        OWLOntology epistemic = m.getOntology(epistemicIRI);
        if (epistemic == null) epistemic = m.loadOntology(epistemicIRI);
        AssetPricingAP6Checks.run(m, evaluation, inference, intertemporal, pricing, epistemic);
        AssetPricingAP7Checks.run(root, m, payoff, portfolio, pricing, intertemporal, network, estimation, evaluation, epistemic);
        OWLReasoner reasoner = new ReasonerFactory().createReasoner(ontology);
        try {
            require(accountingConsistent && networkConsistent && topologyConsistent && clearingConsistent && strategicConsistent && supportConsistent &&
                    reasoner.isConsistent(),
                    "S3: specialised ontology consistency");
            require(accountingSatisfiable && networkSatisfiable && topologySatisfiable && clearingSatisfiable && strategicSatisfiable && supportSatisfiable &&
                    reasoner.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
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
    private static void checkPayoffSemantics(OWLOntologyManager m, OWLOntology payoff) throws Exception {
        OWLOntology combined = m.createOntology();
        for (OWLOntology item : payoff.getImportsClosure()) m.addAxioms(combined, item.getAxioms());
        var profile = new OWL2DLProfile().checkOntology(combined);
        profile.getViolations().forEach(System.out::println);
        require(profile.isInProfile(), "AP2: payoff OWL 2 DL profile");
        OWLReasoner schema = new ReasonerFactory().createReasoner(combined);
        try {
            require(schema.isConsistent() && schema.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                    "AP2: payoff consistency and named-class satisfiability");
        } finally { schema.dispose(); }
        OWLDataFactory d = m.getOWLDataFactory();
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLClass> cls =
                name -> d.getOWLClass(IRI.create(NS + name));
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLNamedIndividual> ind =
                name -> d.getOWLNamedIndividual(IRI.create("urn:effo:ap2:formal:" + name));
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLObjectProperty> prop =
                name -> d.getOWLObjectProperty(IRI.create(NS + name));
        java.util.function.BiConsumer<String, String> type = (name, kind) ->
                m.addAxiom(combined, d.getOWLClassAssertionAxiom(cls.apply(kind), ind.apply(name)));
        String[][] links = {
            {"payoff-a", "payoffSubject", "resource"},
            {"payoff-a", "payoffRepresentation", "symbol-a"},
            {"payoff-a", "payoffCondition", "condition"},
            {"payoff-b", "payoffSubject", "resource"},
            {"payoff-c", "payoffSubject", "equipment"},
            {"payoff-c", "payoffRepresentation", "performance-description"},
            {"valuation-a", "valuationPayoff", "payoff-a"},
            {"valuation-b", "valuationPayoff", "payoff-b"},
            {"valuation-a", "valuationSpecification", "model-a"},
            {"valuation-b", "valuationSpecification", "model-b"},
            {"model-a", "specificationComponent", "payoff-a"},
            {"model-b", "specificationComponent", "payoff-b"},
            {"valuation-a", "valueSubject", "resource"},
            {"valuation-b", "valueSubject", "resource"},
            {"quote", "valueSubject", "resource"},
            {"payoff-b", "payoffContractualFlow", "flow"},
            {"flow", "cashFlowCondition", "condition"}
        };
        for (String[] link : links) {
            m.addAxiom(combined, d.getOWLObjectPropertyAssertionAxiom(prop.apply(link[1]), ind.apply(link[0]), ind.apply(link[2])));
        }
        type.accept("resource", "EconomicResource");
        type.accept("quote", "QuotedPriceRecord");
        type.accept("symbol-a", "MathematicalSymbol");
        type.accept("incomplete", "PayoffSpecification");
        // An application-local subclass is not a new EFFO vocabulary term.
        var novel = d.getOWLClass(IRI.create("urn:effo:ap2:formal:NovelPayoff"));
        m.addAxiom(combined, d.getOWLDeclarationAxiom(novel));
        m.addAxiom(combined, d.getOWLSubClassOfAxiom(novel, cls.apply("PayoffSpecification")));
        m.addAxiom(combined, d.getOWLClassAssertionAxiom(novel, ind.apply("payoff-b")));
        OWLReasoner fixture = new ReasonerFactory().createReasoner(combined);
        try {
            if (!fixture.isConsistent()) throw new IllegalStateException("AP2: inconsistent synthetic payoff fixture");
            java.util.function.BiPredicate<String, String> entails = (name, kind) ->
                    fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply(kind), ind.apply(name)));
            require(entails.test("payoff-a", "PayoffSpecification") && entails.test("payoff-a", "InformationContent") &&
                    entails.test("valuation-a", "ValuationRecord") && entails.test("valuation-a", "MonetaryValueRecord") &&
                    entails.test("model-a", "ModelSpecification") && entails.test("condition", "Proposition") &&
                    entails.test("flow", "ContractualCashFlow") && entails.test("payoff-b", "PayoffSpecification") &&
                    entails.test("payoff-c", "PayoffSpecification") && entails.test("performance-description", "InformationContent"),
                    "AP2: payoff and valuation positive typing");
            require(!entails.test("payoff-a", "PaymentActivity") && !entails.test("payoff-a", "ContractualCashFlow") &&
                    !entails.test("payoff-b", "ContractualCashFlow") && !entails.test("payoff-b", "DirectedClaim") &&
                    !entails.test("flow", "PaymentActivity") && !entails.test("valuation-a", "PriceRecord") &&
                    !entails.test("quote", "ValuationRecord") && !entails.test("quote", "TransactionPriceRecord") &&
                    !entails.test("resource", "FinancialInstrument") && !entails.test("equipment", "FinancialInstrument") &&
                    !entails.test("payoff-c", "ValuationRecord") && !entails.test("payoff-c", "ContractualCashFlow") &&
                    !fixture.isEntailed(d.getOWLSameIndividualAxiom(ind.apply("valuation-a"), ind.apply("valuation-b"))) &&
                    !fixture.isEntailed(d.getOWLSameIndividualAxiom(ind.apply("payoff-b"), ind.apply("flow"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("valuationPayoff"), ind.apply("valuation-a"), ind.apply("payoff-b"))),
                    "AP2: payoff and valuation epistemic non-entailments");
        } finally { fixture.dispose(); }
        // A later assertion can extend an incomplete record without forcing a model,
        // contractual flow, price, probability distribution or occurrence.
        m.addAxiom(combined, d.getOWLObjectPropertyAssertionAxiom(prop.apply("payoffSubject"), ind.apply("incomplete"), ind.apply("resource")));
        OWLReasoner extended = new ReasonerFactory().createReasoner(combined);
        try {
            require(extended.isConsistent() &&
                    extended.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("PayoffSpecification"), ind.apply("incomplete"))) &&
                    !extended.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("ContractualCashFlow"), ind.apply("incomplete"))),
                    "AP2: incomplete and extended payoff descriptions consistent");
        } finally { extended.dispose(); }
    }

    private static void checkPortfolioSemantics(OWLOntologyManager m, OWLOntology portfolio, OWLOntology payoff) throws Exception {
        OWLOntology combined = m.createOntology();
        for (OWLOntology item : portfolio.getImportsClosure()) m.addAxioms(combined, item.getAxioms());
        var profile = new OWL2DLProfile().checkOntology(combined);
        profile.getViolations().forEach(System.out::println);
        require(profile.isInProfile(), "AP3: portfolio OWL 2 DL profile");
        OWLReasoner schema = new ReasonerFactory().createReasoner(combined);
        try {
            require(schema.isConsistent() && schema.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                    "AP3: portfolio consistency and named-class satisfiability");
        } finally { schema.dispose(); }
        OWLDataFactory d = m.getOWLDataFactory();
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLClass> cls =
                name -> d.getOWLClass(IRI.create(NS + name));
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLNamedIndividual> ind =
                name -> d.getOWLNamedIndividual(IRI.create("urn:effo:ap3:formal:" + name));
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLObjectProperty> prop =
                name -> d.getOWLObjectProperty(IRI.create(NS + name));
        java.util.function.BiConsumer<String, String> type = (name, kind) ->
                m.addAxiom(combined, d.getOWLClassAssertionAxiom(cls.apply(kind), ind.apply(name)));
        java.util.function.Consumer<String[]> link = a -> m.addAxiom(combined,
                d.getOWLObjectPropertyAssertionAxiom(prop.apply(a[1]), ind.apply(a[0]), ind.apply(a[2])));
        String[][] links = {
            {"portfolio-a", "portfolioComponent", "component-a"},
            {"portfolio-a", "portfolioComponent", "component-short"},
            {"portfolio-b", "portfolioComponent", "component-b"},
            {"component-a", "allocationSubject", "instrument"},
            {"component-short", "allocationSubject", "instrument-short"},
            {"component-b", "allocationSubject", "project"},
            {"component-a", "allocationMagnitude", "weight-a"},
            {"component-short", "allocationMagnitude", "weight-short"},
            {"component-b", "allocationMagnitude", "symbol"},
            {"return-a", "returnSubject", "portfolio-a"},
            {"return-a", "returnBasis", "basis-a"},
            {"return-b", "returnSubject", "portfolio-b"},
            {"return-b", "returnRepresentation", "symbol"},
            {"forecast", "forecastReturnSpecification", "return-a"},
            {"outcome", "outcomeReturnSpecification", "return-a"},
            {"model", "specificationComponent", "portfolio-b"},
            {"decision", "feasibleAlternative", "portfolio-b"},
            {"risk", "uncertaintyTarget", "return-a"},
            {"assessment", "assessmentTarget", "portfolio-b"}
        };
        for (String[] a : links) link.accept(a);
        type.accept("instrument", "FinancialInstrument");
        type.accept("instrument-short", "FinancialInstrument");
        type.accept("project", "Entity");
        type.accept("weight-a", "QuantityValue");
        type.accept("weight-short", "QuantityValue");
        type.accept("symbol", "MathematicalSymbol");
        type.accept("incomplete", "PortfolioSpecification");
        // Negative and non-normalised magnitudes are admissible representations.
        var decimal = d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#decimal"));
        var number = d.getOWLDataProperty(IRI.create(NS + "quantityNumber"));
        m.addAxiom(combined, d.getOWLDataPropertyAssertionAxiom(number, ind.apply("weight-a"), d.getOWLLiteral("1.2", decimal)));
        m.addAxiom(combined, d.getOWLDataPropertyAssertionAxiom(number, ind.apply("weight-short"), d.getOWLLiteral("-0.5", decimal)));
        var novel = d.getOWLClass(IRI.create("urn:effo:ap3:formal:NovelPortfolio"));
        m.addAxiom(combined, d.getOWLDeclarationAxiom(novel));
        m.addAxiom(combined, d.getOWLSubClassOfAxiom(novel, cls.apply("PortfolioSpecification")));
        m.addAxiom(combined, d.getOWLClassAssertionAxiom(novel, ind.apply("portfolio-b")));
        OWLReasoner fixture = new ReasonerFactory().createReasoner(combined);
        try {
            if (!fixture.isConsistent()) throw new IllegalStateException("AP3: inconsistent synthetic portfolio fixture");
            java.util.function.BiPredicate<String, String> entails = (name, kind) ->
                    fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply(kind), ind.apply(name)));
            require(entails.test("portfolio-a", "PortfolioSpecification") && entails.test("portfolio-a", "InformationContent") &&
                    entails.test("portfolio-b", "PortfolioSpecification") && entails.test("portfolio-b", "DecisionAlternative") &&
                    entails.test("component-short", "PortfolioComponentSpecification") && entails.test("return-a", "ReturnSpecification") &&
                    entails.test("return-b", "ReturnSpecification") && entails.test("forecast", "EconomicForecastRecord") &&
                    entails.test("outcome", "RealisedOutcomeRecord") && entails.test("risk", "UncertaintyDescription") &&
                    entails.test("assessment", "EvidenceAssessment"), "AP3: portfolio and return positive typing");
            require(!entails.test("portfolio-a", "FinancialPosition") && !entails.test("portfolio-a", "ObservedChoiceRecord") &&
                    !entails.test("portfolio-a", "DecisionAlternative") && !entails.test("portfolio-b", "FinancialInstrument") &&
                    !entails.test("project", "FinancialInstrument") && !entails.test("component-a", "FinancialPosition") &&
                    !entails.test("forecast", "RealisedOutcomeRecord") && !entails.test("outcome", "EconomicForecastRecord") &&
                    !entails.test("return-a", "RealisedOutcomeRecord") && !entails.test("risk", "FinancialRiskEstimate") &&
                    !fixture.isEntailed(d.getOWLSameIndividualAxiom(ind.apply("forecast"), ind.apply("outcome"))) &&
                    !fixture.isEntailed(d.getOWLSameIndividualAxiom(ind.apply("portfolio-a"), ind.apply("portfolio-b"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("portfolioComponent"), ind.apply("portfolio-a"), ind.apply("component-b"))),
                    "AP3: portfolio and return epistemic non-entailments");
        } finally { fixture.dispose(); }
        link.accept(new String[]{"incomplete", "portfolioComponent", "component-b"});
        OWLReasoner extended = new ReasonerFactory().createReasoner(combined);
        try {
            require(extended.isConsistent() &&
                    extended.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("PortfolioSpecification"), ind.apply("incomplete"))) &&
                    !extended.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("FinancialPosition"), ind.apply("incomplete"))),
                    "AP3: incomplete and extended portfolio descriptions consistent");
        } finally { extended.dispose(); }
        // Test an optional union without altering either import closure or the historical ontology.
        OWLOntology union = m.createOntology();
        for (OWLOntology root : java.util.List.of(portfolio, payoff)) {
            for (OWLOntology item : root.getImportsClosure()) m.addAxioms(union, item.getAxioms());
        }
        var unionProfile = new OWL2DLProfile().checkOntology(union);
        unionProfile.getViolations().forEach(System.out::println);
        OWLReasoner joint = new ReasonerFactory().createReasoner(union);
        try {
            require(unionProfile.isInProfile() && joint.isConsistent() && joint.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                    "AP3: optional payoff and portfolio union consistent and satisfiable in OWL 2 DL");
        } finally { joint.dispose(); }
    }

    private static void checkPricingSemantics(OWLOntologyManager m, OWLOntology pricing,
            OWLOntology portfolio, OWLOntology payoff) throws Exception {
        OWLOntology combined = m.createOntology();
        for (OWLOntology item : pricing.getImportsClosure()) m.addAxioms(combined, item.getAxioms());
        var profile = new OWL2DLProfile().checkOntology(combined);
        profile.getViolations().forEach(System.out::println);
        require(profile.isInProfile(), "AP4: pricing mechanism OWL 2 DL profile");
        OWLReasoner schema = new ReasonerFactory().createReasoner(combined);
        try {
            require(schema.isConsistent() && schema.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                    "AP4: pricing mechanism consistency and named-class satisfiability");
        } finally { schema.dispose(); }
        OWLDataFactory d = m.getOWLDataFactory();
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLClass> cls =
                name -> d.getOWLClass(IRI.create(NS + name));
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLNamedIndividual> ind =
                name -> d.getOWLNamedIndividual(IRI.create("urn:effo:ap4:formal:" + name));
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLObjectProperty> prop =
                name -> d.getOWLObjectProperty(IRI.create(NS + name));
        java.util.function.BiConsumer<String, String> type = (name, kind) ->
                m.addAxiom(combined, d.getOWLClassAssertionAxiom(cls.apply(kind), ind.apply(name)));
        java.util.function.Consumer<String[]> link = a -> m.addAxiom(combined,
                d.getOWLObjectPropertyAssertionAxiom(prop.apply(a[1]), ind.apply(a[0]), ind.apply(a[2])));
        String[][] links = {
            {"account-a", "pricingMarket", "market"},
            {"account-b", "pricingMarket", "market"},
            {"account-a", "mechanismSpecification", "model-a"},
            {"account-b", "mechanismSpecification", "model-b"},
            {"account-a", "mechanismAssumption", "assumption-a"},
            {"assumption-a", "roleContext", "model-a"},
            {"assumption-a", "roleContent", "no-arbitrage"},
            {"account-a", "pricingRepresentation", "symbol-a"},
            {"symbol-a", "symbolScope", "model-a"},
            {"account-b", "pricingRepresentation", "novel-rule"},
            {"account-a", "pricingResult", "result-a"},
            {"result-a", "resultSpecification", "model-a"},
            {"result-a", "resultContent", "conclusion"},
            {"account-a", "pricingEquilibriumCandidate", "candidate"},
            {"candidate", "equilibriumSpecification", "model-a"},
            {"account-a", "pricingAssessment", "assessment-a"},
            {"account-a", "pricingAssessment", "assessment-b"},
            {"assessment-a", "assessmentTarget", "conclusion"},
            {"assessment-b", "assessmentTarget", "conclusion"},
            {"report-a", "assertsContent", "conclusion"},
            {"report-b", "assertsContent", "conclusion"},
            {"report-a", "hasProvenance", "provenance-a"},
            {"report-b", "hasProvenance", "provenance-b"},
            {"provenance-a", "sourceVersion", "source-a"},
            {"provenance-b", "sourceVersion", "source-b"},
            {"account-a", "competingMechanism", "account-b"}
        };
        for (String[] a : links) link.accept(a);
        for (String[] a : new String[][]{{"assumption-a", "scientificRole", "AssumptionRole"},
                {"report-a", "stance", "Affirmed"}, {"report-b", "stance", "Denied"},
                {"assessment-a", "assessmentConclusion", "Supports"}, {"assessment-b", "assessmentConclusion", "Challenges"}}) {
            m.addAxiom(combined, d.getOWLObjectPropertyAssertionAxiom(prop.apply(a[1]), ind.apply(a[0]),
                    d.getOWLNamedIndividual(IRI.create(NS + a[2]))));
        }
        type.accept("symbol-a", "MathematicalSymbol");
        type.accept("incomplete", "PricingMechanismRecord");
        var novel = d.getOWLClass(IRI.create("urn:effo:ap4:formal:NovelPricingAccount"));
        m.addAxiom(combined, d.getOWLDeclarationAxiom(novel));
        m.addAxiom(combined, d.getOWLSubClassOfAxiom(novel, cls.apply("PricingMechanismRecord")));
        m.addAxiom(combined, d.getOWLClassAssertionAxiom(novel, ind.apply("account-b")));
        m.addAxiom(combined, d.getOWLClassAssertionAxiom(novel, ind.apply("novel-only")));
        OWLReasoner fixture = new ReasonerFactory().createReasoner(combined);
        try {
            if (!fixture.isConsistent()) throw new IllegalStateException("AP4: inconsistent synthetic pricing fixture");
            java.util.function.BiPredicate<String, String> entails = (name, kind) ->
                    fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply(kind), ind.apply(name)));
            require(entails.test("account-a", "PricingMechanismRecord") &&
                    entails.test("account-a", "EconomicMechanismRecord") && entails.test("account-a", "InformationContent") &&
                    entails.test("account-b", "PricingMechanismRecord") && entails.test("novel-only", "PricingMechanismRecord") && entails.test("market", "Market") &&
                    entails.test("novel-rule", "InformationContent") && entails.test("model-a", "ModelSpecification") &&
                    entails.test("result-a", "ScientificResult") && entails.test("candidate", "ModelEquilibriumSolution") &&
                    entails.test("no-arbitrage", "Proposition") && entails.test("assessment-a", "EvidenceAssessment") &&
                    entails.test("report-b", "AssertionRecord") &&
                    fixture.isEntailed(d.getOWLClassAssertionAxiom(d.getOWLObjectComplementOf(cls.apply("Occurrence")), ind.apply("account-a"))),
                    "AP4: pricing mechanism and conditional result positive typing");
            require(!entails.test("account-a", "CausalMechanismHypothesis") && !entails.test("account-a", "MarketTransaction") &&
                    !entails.test("account-a", "ValuationRecord") && !entails.test("candidate", "Market") &&
                    !entails.test("result-a", "Occurrence") && !entails.test("novel-rule", "RandomVariable") &&
                    !fixture.isEntailed(d.getOWLSameIndividualAxiom(ind.apply("model-a"), ind.apply("model-b"))) &&
                    !fixture.isEntailed(d.getOWLSameIndividualAxiom(ind.apply("report-a"), ind.apply("report-b"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("marketNoArbitrageAssessment"), ind.apply("market"), ind.apply("no-arbitrage"))) &&
                    !fixture.isEntailed(d.getOWLNegativeObjectPropertyAssertionAxiom(prop.apply("marketNoArbitrageAssessment"), ind.apply("market"), ind.apply("no-arbitrage"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("marketClearingAssessment"), ind.apply("market"), ind.apply("conclusion"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("marketEfficiencyAssessment"), ind.apply("market"), ind.apply("conclusion"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("mechanismAssumption"), ind.apply("account-b"), ind.apply("assumption-a"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("resultSpecification"), ind.apply("result-a"), ind.apply("model-b"))),
                    "AP4: pricing mechanism epistemic non-entailments");
        } finally { fixture.dispose(); }
        link.accept(new String[]{"incomplete", "pricingRepresentation", "novel-rule"});
        OWLReasoner extended = new ReasonerFactory().createReasoner(combined);
        try {
            require(extended.isConsistent() && extended.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("PricingMechanismRecord"), ind.apply("incomplete"))) &&
                    !extended.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("Market"), ind.apply("incomplete"))),
                    "AP4: incomplete and extended pricing accounts consistent");
        } finally { extended.dispose(); }
        OWLOntology union = m.createOntology();
        for (OWLOntology root : java.util.List.of(pricing, portfolio, payoff)) {
            for (OWLOntology item : root.getImportsClosure()) m.addAxioms(union, item.getAxioms());
        }
        var unionProfile = new OWL2DLProfile().checkOntology(union);
        unionProfile.getViolations().forEach(System.out::println);
        OWLReasoner joint = new ReasonerFactory().createReasoner(union);
        try {
            require(unionProfile.isInProfile() && joint.isConsistent() && joint.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                    "AP4: optional pricing payoff and portfolio union consistent and satisfiable in OWL 2 DL");
        } finally { joint.dispose(); }
    }

    private static void checkIntertemporalSemantics(OWLOntologyManager m, OWLOntology intertemporal,
            OWLOntology pricing, OWLOntology portfolio, OWLOntology payoff, OWLOntology inference) throws Exception {
        OWLOntology combined = m.createOntology();
        for (OWLOntology item : intertemporal.getImportsClosure()) m.addAxioms(combined, item.getAxioms());
        var profile = new OWL2DLProfile().checkOntology(combined);
        profile.getViolations().forEach(System.out::println);
        require(profile.isInProfile(), "AP5: intertemporal OWL 2 DL profile");
        OWLReasoner schema = new ReasonerFactory().createReasoner(combined);
        try {
            require(schema.isConsistent() && schema.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),
                    "AP5: intertemporal consistency and named-class satisfiability");
        } finally { schema.dispose(); }
        OWLDataFactory d = m.getOWLDataFactory();
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLClass> cls =
                name -> d.getOWLClass(IRI.create(NS + name));
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLNamedIndividual> ind =
                name -> d.getOWLNamedIndividual(IRI.create("urn:effo:ap5:formal:" + name));
        java.util.function.Function<String, org.semanticweb.owlapi.model.OWLObjectProperty> prop =
                name -> d.getOWLObjectProperty(IRI.create(NS + name));
        java.util.function.BiConsumer<String, String> type = (name, kind) ->
                m.addAxiom(combined, d.getOWLClassAssertionAxiom(cls.apply(kind), ind.apply(name)));
        java.util.function.Consumer<String[]> link = a -> m.addAxiom(combined,
                d.getOWLObjectPropertyAssertionAxiom(prop.apply(a[1]), ind.apply(a[0]), ind.apply(a[2])));
        String[][] links = {
            {"relation-a", "intertemporalOrigin", "t"},
            {"relation-a", "intertemporalTarget", "s"},
            {"relation-a", "intertemporalSubject", "subject"},
            {"relation-a", "intertemporalRepresentation", "expression-a"},
            {"relation-a", "intertemporalInformationBasis", "source"},
            {"relation-b", "intertemporalOrigin", "calendar-origin"},
            {"relation-b", "intertemporalTarget", "calendar-target"},
            {"relation-b", "intertemporalRepresentation", "expression-b"},
            {"model-a", "specificationComponent", "relation-a"},
            {"model-b", "specificationComponent", "relation-b"},
            {"t", "symbolScope", "model-a"},
            {"s", "symbolScope", "model-a"},
            {"source", "publicationTime", "calendar-target"},
            {"report-a", "assertsContent", "claim"},
            {"report-b", "assertsContent", "claim"}
        };
        for (String[] a : links) link.accept(a);
        type.accept("t", "MathematicalSymbol"); type.accept("s", "MathematicalSymbol");
        type.accept("calendar-origin", "TemporalContext"); type.accept("calendar-target", "TemporalContext");
        type.accept("expression-a", "MathematicalSymbol");
        type.accept("expression-b", "InformationContent");
        type.accept("source", "SourceVersion"); type.accept("availability", "AvailabilityRecord");
        type.accept("incomplete", "IntertemporalRelationSpecification");
        m.addAxiom(combined, d.getOWLObjectPropertyAssertionAxiom(prop.apply("stance"), ind.apply("report-a"),
                d.getOWLNamedIndividual(IRI.create(NS + "Affirmed"))));
        m.addAxiom(combined, d.getOWLObjectPropertyAssertionAxiom(prop.apply("stance"), ind.apply("report-b"),
                d.getOWLNamedIndividual(IRI.create(NS + "Denied"))));
        OWLReasoner fixture = new ReasonerFactory().createReasoner(combined);
        try {
            require(fixture.isConsistent() &&
                    fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("IntertemporalRelationSpecification"), ind.apply("relation-a"))) &&
                    fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("InformationContent"), ind.apply("relation-b"))) &&
                    fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("Entity"), ind.apply("subject"))) &&
                    fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("MathematicalSymbol"), ind.apply("t"))),
                    "AP5: intertemporal positive typing and symbolic temporal arguments");
            require(!fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("Occurrence"), ind.apply("relation-a"))) &&
                    !fixture.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("TemporalContext"), ind.apply("t"))) &&
                    !fixture.isEntailed(d.getOWLSameIndividualAxiom(ind.apply("t"), ind.apply("s"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("hasAvailability"), ind.apply("source"), ind.apply("availability"))) &&
                    !fixture.isEntailed(d.getOWLNegativeObjectPropertyAssertionAxiom(prop.apply("hasAvailability"), ind.apply("source"), ind.apply("availability"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("intertemporalInformationBasis"), ind.apply("relation-b"), ind.apply("source"))) &&
                    !fixture.isEntailed(d.getOWLObjectPropertyAssertionAxiom(prop.apply("specificationComponent"), ind.apply("model-b"), ind.apply("relation-a"))) &&
                    !fixture.isEntailed(d.getOWLSameIndividualAxiom(ind.apply("report-a"), ind.apply("report-b"))) &&
                    !fixture.isEntailed(d.getOWLClassAssertionAxiom(d.getOWLObjectSomeValuesFrom(prop.apply("intertemporalTarget"), d.getOWLThing()), ind.apply("incomplete"))),
                    "AP5: intertemporal epistemic non-entailments");
        } finally { fixture.dispose(); }
        var novel = d.getOWLClass(IRI.create("urn:effo:ap5:formal:NovelTransition"));
        m.addAxiom(combined, d.getOWLDeclarationAxiom(novel));
        m.addAxiom(combined, d.getOWLSubClassOfAxiom(novel, cls.apply("IntertemporalRelationSpecification")));
        m.addAxiom(combined, d.getOWLClassAssertionAxiom(novel, ind.apply("incomplete")));
        link.accept(new String[]{"incomplete", "intertemporalRepresentation", "expression-b"});
        OWLReasoner extended = new ReasonerFactory().createReasoner(combined);
        try {
            require(extended.isConsistent() && extended.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("IntertemporalRelationSpecification"), ind.apply("incomplete"))) &&
                    !extended.isEntailed(d.getOWLClassAssertionAxiom(d.getOWLObjectSomeValuesFrom(prop.apply("intertemporalOrigin"), d.getOWLThing()), ind.apply("incomplete"))),
                    "AP5: incomplete and extended intertemporal specifications consistent");
        } finally { extended.dispose(); }
        OWLOntology union = m.createOntology();
        for (OWLOntology root : java.util.List.of(intertemporal, pricing, portfolio, payoff, inference)) {
            for (OWLOntology item : root.getImportsClosure()) m.addAxioms(union, item.getAxioms());
        }
        var unionProfile = new OWL2DLProfile().checkOntology(union);
        unionProfile.getViolations().forEach(System.out::println);
        // One application-local representation reused across independent modules.
        String[][] jointLinks = {
            {"joint-pricing", "pricingRepresentation", "joint-relation"},
            {"joint-payoff", "payoffRepresentation", "joint-relation"},
            {"joint-return", "returnRepresentation", "joint-relation"},
            {"joint-result", "statisticalInferenceResultRepresentation", "joint-relation"},
            {"joint-relation", "intertemporalSubject", "joint-payoff"}
        };
        for (String[] a : jointLinks) m.addAxiom(union,
                d.getOWLObjectPropertyAssertionAxiom(prop.apply(a[1]), ind.apply(a[0]), ind.apply(a[2])));
        OWLReasoner joint = new ReasonerFactory().createReasoner(union);
        try {
            require(unionProfile.isInProfile() && joint.isConsistent() && joint.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty() &&
                    joint.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("IntertemporalRelationSpecification"), ind.apply("joint-relation"))) &&
                    joint.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("PricingMechanismRecord"), ind.apply("joint-pricing"))) &&
                    joint.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("PayoffSpecification"), ind.apply("joint-payoff"))) &&
                    joint.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("ReturnSpecification"), ind.apply("joint-return"))) &&
                    joint.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("StatisticalInferenceResult"), ind.apply("joint-result"))) &&
                    !joint.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("PaymentActivity"), ind.apply("joint-payoff"))) &&
                    !joint.isEntailed(d.getOWLClassAssertionAxiom(cls.apply("Market"), ind.apply("joint-pricing"))),
                    "AP5: optional intertemporal pricing and inference union consistent and satisfiable in OWL 2 DL");
        } finally { joint.dispose(); }
    }

    private SpecialisedProfileChecks() { }
}
