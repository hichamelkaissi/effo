package org.effo.validation;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;

/** Shared synthetic ABox competencies, never imported into the production ontology. */
final class AssetPricingAP7Checks {
    private static final String NS = "https://w3id.org/effo/";
    private static void require(boolean condition, String message) {
        if (!condition) throw new IllegalStateException("AP7: " + message);
    }
    private static final class Fixture {
        final OWLOntologyManager m;
        final OWLOntology o;
        final OWLDataFactory d;
        final String prefix;
        Fixture(OWLOntologyManager manager, String scenario, List<OWLOntology> roots) throws Exception {
            m = manager; d = m.getOWLDataFactory(); prefix = "urn:effo:ap7:" + scenario + ":";
            o = m.createOntology();
            for (OWLOntology root : roots) {
                for (OWLOntology item : root.getImportsClosure()) m.addAxioms(o, item.getAxioms());
            }
        }
        OWLClass cls(String name) {
            return d.getOWLClass(IRI.create(name.startsWith("local:") ? prefix + name.substring(6) : NS + name));
        }
        OWLNamedIndividual ind(String name) {
            return d.getOWLNamedIndividual(IRI.create(name.startsWith("e:") ? NS + name.substring(2) : prefix + name));
        }
        OWLObjectProperty prop(String name) { return d.getOWLObjectProperty(IRI.create(NS + name)); }
        void add(OWLAxiom axiom) { m.addAxiom(o, axiom); }
        void declare(String name) { if (!name.startsWith("e:")) add(d.getOWLDeclarationAxiom(ind(name))); }
        OWLAxiom type(String name, String c) { return d.getOWLClassAssertionAxiom(cls(c), ind(name)); }
        OWLAxiom link(String s, String p, String t) { return d.getOWLObjectPropertyAssertionAxiom(prop(p), ind(s), ind(t)); }
        OWLAxiom neg(String s, String p, String t) { return d.getOWLNegativeObjectPropertyAssertionAxiom(prop(p), ind(s), ind(t)); }
        OWLAxiom some(String s, String p, String c) {
            return d.getOWLClassAssertionAxiom(d.getOWLObjectSomeValuesFrom(prop(p), cls(c)), ind(s));
        }
        void read(Path path, String scenario) throws Exception {
            int count = 0;
            for (String line : Files.readAllLines(path)) {
                if (line.isBlank() || line.startsWith("#")) continue;
                String[] row = line.split("\t", -1);
                require(row.length == 5, "invalid fixture row: " + line);
                if (!row[0].equals(scenario)) continue;
                count++;
                switch (row[1]) {
                    case "link" -> { declare(row[2]); declare(row[4]); add(link(row[2], row[3], row[4])); }
                    case "type" -> { declare(row[2]); add(type(row[2], row[3])); }
                    case "different" -> { declare(row[2]); declare(row[4]); add(d.getOWLDifferentIndividualsAxiom(ind(row[2]), ind(row[4]))); }
                    case "subclass" -> {
                        require(row[2].startsWith("local:"), "fixture must not redefine an EFFO class");
                        add(d.getOWLDeclarationAxiom(cls(row[2])));
                        add(d.getOWLSubClassOfAxiom(cls(row[2]), cls(row[3])));
                    }
                    default -> throw new IllegalArgumentException("Unknown fixture operation: " + row[1]);
                }
            }
            require(count > 0, "empty fixture " + scenario);
        }
    }
    private static void check(OWLReasoner r, OWLAxiom a, boolean expected) {
        require(r.isEntailed(a) == expected, "Unexpected entailment (expected " + expected + "): " + a);
    }
    private static void profile(Fixture f) {
        var result = new OWL2DLProfile().checkOntology(f.o);
        require(result.isInProfile(), "OWL 2 DL violations: " + result.getViolations());
    }
    private static void consistency(OWLReasoner r) {
        require(r.isConsistent(), "inconsistent scenario");
        require(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(), "unsatisfiable named class");
    }
    static void run(Path root, OWLOntologyManager m, OWLOntology payoff, OWLOntology portfolio,
            OWLOntology pricing, OWLOntology intertemporal, OWLOntology network,
            OWLOntology estimation, OWLOntology evaluation, OWLOntology epistemic) throws Exception {
        Path fixture = root.resolve("validation/examples/asset-pricing/ap7-competencies.tsv");
        Fixture finance = new Fixture(m, "finance", List.of(payoff, portfolio, pricing, intertemporal,
                network, estimation, evaluation, epistemic));
        try {
            finance.read(fixture, "finance");
            exerciseFinance(finance);
        } finally { m.removeOntology(finance.o); }
        Fixture engineering = new Fixture(m, "engineering", List.of(intertemporal, estimation, evaluation, epistemic));
        try {
            engineering.read(fixture, "engineering");
            exerciseEngineering(engineering);
        } finally { m.removeOntology(engineering.o); }
        System.out.println("PASS: AP7: financial network valuation and estimation union in OWL 2 DL and satisfiable");
        System.out.println("PASS: AP7: non-financial transition and estimation union in OWL 2 DL and satisfiable");
        System.out.println("PASS: AP7: cross-domain positive typing and scoped epistemic non-entailments");
        System.out.println("PASS: AP7: incomplete descriptions and explicit negative assertions remain distinct");
    }
    private static void exerciseFinance(Fixture f) {
        profile(f);
        OWLReasoner r = new ReasonerFactory().createReasoner(f.o);
        try {
            consistency(r);
            for (String[] pair : new String[][]{{"portfolio","PortfolioSpecification"},
                    {"component","PortfolioComponentSpecification"},{"entry","FinancialNetworkLiabilityEntry"},
                    {"bank","EconomicAgent"},{"counterparty","EconomicAgent"},{"flow","ContractualCashFlow"},
                    {"payoff","PayoffSpecification"},{"valuation","ValuationRecord"},{"return","ReturnSpecification"},
                    {"forecast","EconomicForecastRecord"},{"temporal","IntertemporalRelationSpecification"},
                    {"pricing","PricingMechanismRecord"},{"pricing","EconomicMechanismRecord"},
                    {"estimate","StatisticalEstimate"},{"estimand","StatisticalEstimand"},
                    {"assessment","EvidenceAssessment"},{"defeater","DefeaterAssessment"},{"source","SourceVersion"}}) {
                check(r, f.type(pair[0], pair[1]), true);
            }
            check(r, f.type("forecast","RealisedOutcomeRecord"), false);
            check(r, f.type("payoff","PaymentActivity"), false);
            check(r, f.type("valuation","PriceRecord"), false);
            check(r, f.link("entry","financialNetworkLiabilityEntryDebtor","counterparty"), false);
            check(r, f.link("flow","cashFlowRelatedPayment","payment"), false);
            check(r, f.neg("flow","cashFlowRelatedPayment","payment"), false);
            check(r, f.type("payment","PaymentActivity"), false);
            check(r, f.d.getOWLSameIndividualAxiom(f.ind("estimate"), f.ind("estimand")), false);
            check(r, f.link("report","stance","e:Affirmed"), true);
            check(r, f.link("report2","stance","e:Denied"), true);
            check(r, f.d.getOWLDifferentIndividualsAxiom(f.ind("report"), f.ind("report2")), true);
            check(r, f.link("defeater","defeaterTargetAssessment","other-assessment"), false);
            check(r, f.some("source","hasAvailability","AvailabilityRecord"), false);
            check(r, f.some("unknown","portfolioComponent","PortfolioComponentSpecification"), false);
        } finally { r.dispose(); }
        f.add(f.link("flow","cashFlowRelatedPayment","payment"));
        f.add(f.link("unknown","portfolioComponent","new-component"));
        profile(f);
        OWLReasoner extended = new ReasonerFactory().createReasoner(f.o);
        try {
            consistency(extended);
            check(extended, f.type("payment","PaymentActivity"), true);
            check(extended, f.type("new-component","PortfolioComponentSpecification"), true);
        } finally { extended.dispose(); }
    }
    private static void exerciseEngineering(Fixture f) {
        require(!f.o.getClassesInSignature().contains(f.cls("Market")) &&
                !f.o.getClassesInSignature().contains(f.cls("FinancialInstrument")), "financial vocabulary leaked into non-financial union");
        profile(f);
        OWLReasoner r = new ReasonerFactory().createReasoner(f.o);
        try {
            consistency(r);
            check(r, f.type("relation","IntertemporalRelationSpecification"), true);
            check(r, f.type("relation","InformationContent"), true);
            check(r, f.type("relation","Occurrence"), false);
            check(r, f.type("index","TemporalContext"), false);
            check(r, f.type("estimate","StatisticalEstimate"), true);
            check(r, f.type("assessment","StatisticalEvaluation"), true);
            check(r, f.some("source","hasAvailability","AvailabilityRecord"), false);
            check(r, f.some("unknown","intertemporalTarget","Entity"), false);
            check(r, f.link("relation","intertemporalTarget","later"), false);
            check(r, f.neg("relation","intertemporalTarget","later"), false);
            check(r, f.link("relation","intertemporalTarget","excluded"), false);
            check(r, f.neg("relation","intertemporalTarget","excluded"), false);
        } finally { r.dispose(); }
        f.add(f.link("relation","intertemporalTarget","later"));
        f.add(f.neg("relation","intertemporalTarget","excluded"));
        profile(f);
        OWLReasoner extended = new ReasonerFactory().createReasoner(f.o);
        try {
            consistency(extended);
            check(extended, f.link("relation","intertemporalTarget","later"), true);
            check(extended, f.neg("relation","intertemporalTarget","excluded"), true);
            check(extended, f.link("relation","intertemporalTarget","excluded"), false);
            check(extended, f.some("unknown","intertemporalTarget","Entity"), false);
        } finally { extended.dispose(); }
    }
}
