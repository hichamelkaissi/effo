package org.effo.validation;

import java.util.List;
import java.util.ArrayList;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;

/** Bounded cross-module competencies. No changes to ontology documents or imports. */
final class AssetPricingAP6Checks {
    private static final String NS = "https://w3id.org/effo/";
    private static void require(boolean ok, String message) {
        if (!ok) throw new IllegalStateException("AP6: " + message);
    }
    private static void check(OWLReasoner r, OWLAxiom a, boolean expected) {
        require(r.isEntailed(a) == expected, "Unexpected entailment (expected " + expected + "): " + a);
    }
    private static final class Fixture {
        final OWLOntologyManager m;
        final OWLOntology o;
        final OWLDataFactory d;
        final String prefix;
        Fixture(OWLOntologyManager manager, String name, List<OWLOntology> roots) throws Exception {
            m = manager; d = m.getOWLDataFactory(); prefix = "urn:effo:ap6:" + name + ":";
            o = m.createOntology();
            for (OWLOntology root : roots) {
                for (OWLOntology imported : root.getImportsClosure()) m.addAxioms(o, imported.getAxioms());
            }
        }
        OWLClass cls(String s) { return d.getOWLClass(IRI.create(NS + s)); }
        OWLNamedIndividual ind(String s) { return d.getOWLNamedIndividual(IRI.create(prefix + s)); }
        OWLNamedIndividual named(String s) { return d.getOWLNamedIndividual(IRI.create(NS + s)); }
        OWLObjectProperty prop(String s) { return d.getOWLObjectProperty(IRI.create(NS + s)); }
        void declare(String... names) {
            for (String s : names) m.addAxiom(o, d.getOWLDeclarationAxiom(ind(s)));
        }
        OWLAxiom type(String s, String c) { return d.getOWLClassAssertionAxiom(cls(c), ind(s)); }
        OWLObjectPropertyAssertionAxiom link(String s, String p, String t) {
            return d.getOWLObjectPropertyAssertionAxiom(prop(p), ind(s), ind(t));
        }
        OWLAxiom neg(String s, String p, String t) {
            return d.getOWLNegativeObjectPropertyAssertionAxiom(prop(p), ind(s), ind(t));
        }
        void add(OWLAxiom a) { m.addAxiom(o, a); }
        void links(String[][] rows) { for (String[] row : rows) add(link(row[0], row[1], row[2])); }
        void stance(String s, String t) { add(d.getOWLObjectPropertyAssertionAxiom(prop("stance"), ind(s), named(t))); }
        void quote(String claim, String atom, String designator, String s, String p, String t) {
            add(type(atom, "AtomicContent"));
            links(new String[][]{{claim,"hasExpression",atom},{atom,"subjectResource",s},
                    {atom,"predicateDesignator",designator},{atom,"objectResource",t}});
            add(d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(IRI.create(NS + "predicateIRI")),
                    ind(designator), d.getOWLLiteral(NS + p, d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#anyURI")))));
        }
    }
    static void run(OWLOntologyManager m, OWLOntology evaluation, OWLOntology inference,
            OWLOntology intertemporal, OWLOntology pricing, OWLOntology epistemic) throws Exception {
        require(epistemic != null, "epistemic module missing");
        for (boolean finance : new boolean[]{true, false}) {
            List<OWLOntology> roots = new ArrayList<>(List.of(evaluation, inference, intertemporal, epistemic));
            if (finance) roots.add(pricing);
            Fixture f = new Fixture(m, finance ? "market" : "engineering", roots);
            try { exercise(f, finance); } finally { m.removeOntology(f.o); }
        }
        System.out.println("PASS: AP6: optional empirical evaluation unions in OWL 2 DL and satisfiable");
        System.out.println("PASS: AP6: scoped joint hypothesis and competing evaluation positive entailments");
        System.out.println("PASS: AP6: no projection of reported rejection or quoted relations");
        System.out.println("PASS: AP6: local defeaters shared evidence and open-world extension");
    }
    private static void exercise(Fixture f, boolean finance) {
        f.declare("evaluation-a", "evaluation-b", "joint", "component-a", "component-b", "report-a", "report-b",
                "model-a", "model-b", "role-a", "role-b", "procedure", "result", "dataset", "shared-evidence",
                "source", "provenance-a", "provenance-b", "defeater", "context-a", "context-b", "method",
                "quoted-claim", "quoted-report", "atom", "designator", "reported-run", "unknown-result", "criterion", "relation");
        f.links(new String[][]{
            {"evaluation-a","statisticalEvaluationCondition","component-a"},
            {"evaluation-a","statisticalEvaluationCondition","component-b"},
            {"evaluation-a","assessmentTarget","joint"},
            {"evaluation-a","statisticalEvaluationDataset","dataset"},
            {"evaluation-a","statisticalEvaluationCriterion","criterion"},
            {"evaluation-a","statisticalEvaluationConclusionRecord","report-a"},
            {"evaluation-b","statisticalEvaluationConclusionRecord","report-b"},
            {"evaluation-b","assessmentTarget","joint"},
            {"evaluation-b","statisticalEvaluationReference","model-b"},
            {"evaluation-a","epistemicContext","context-a"},
            {"evaluation-b","epistemicContext","context-b"},
            {"context-a","evaluationModel","model-a"},
            {"context-b","evaluationModel","model-b"},
            {"role-a","roleContent","component-a"},{"role-a","roleContext","model-a"},
            {"role-b","roleContent","component-b"},{"role-b","roleContext","model-a"},
            {"procedure","statisticalInferenceHypothesis","joint"},
            {"result","statisticalInferenceResultProcedure","procedure"},
            {"result","statisticalInferenceResultAssertion","report-a"},
            {"report-a","assertsContent","joint"},{"report-b","assertsContent","joint"},
            {"report-a","hasProvenance","provenance-a"},{"report-b","hasProvenance","provenance-b"},
            {"provenance-a","sourceVersion","source"},{"provenance-b","sourceVersion","source"},
            {"evaluation-a","hasEvidence","shared-evidence"},{"evaluation-b","hasEvidence","shared-evidence"},
            {"shared-evidence","evidenceSource","source"},
            {"defeater","defeaterTargetAssessment","evaluation-a"},
            {"evaluation-a","assessmentMethod","method"},
            {"model-a","specificationComponent","relation"},
            {"relation","intertemporalInformationBasis","source"}
        });
        f.stance("report-a", "Denied"); f.stance("report-b", "Affirmed");
        f.add(f.d.getOWLObjectPropertyAssertionAxiom(f.prop("scientificRole"), f.ind("role-a"), f.named("AssumptionRole")));
        f.add(f.d.getOWLObjectPropertyAssertionAxiom(f.prop("scientificRole"), f.ind("role-b"), f.named("AssumptionRole")));
        f.add(f.type("unknown-result", "StatisticalInferenceResult"));
        f.add(f.d.getOWLDifferentIndividualsAxiom(f.ind("report-a"), f.ind("report-b")));
        // Application-local method class, not a new EFFO term.
        OWLClass novel = f.d.getOWLClass(IRI.create(f.prefix + "NovelMethod"));
        f.add(f.d.getOWLDeclarationAxiom(novel));
        f.add(f.d.getOWLSubClassOfAxiom(novel, f.cls("AssessmentMethod")));
        f.add(f.d.getOWLClassAssertionAxiom(novel, f.ind("method")));
        f.quote("quoted-claim", "atom", "designator", "result", "statisticalInferenceResultApplication", "reported-run");
        f.add(f.link("quoted-report", "assertsContent", "quoted-claim"));
        f.stance("quoted-report", "Denied");
        if (finance) {
            f.declare("pricing-a", "pricing-b", "market", "market-atom", "market-designator", "pricing-expression", "market-claim", "market-report");
            f.links(new String[][]{{"pricing-a","pricingRepresentation","pricing-expression"},
                    {"pricing-a","mechanismSpecification","model-a"},{"pricing-b","mechanismSpecification","model-b"},
                    {"pricing-a","pricingMarket","market"},{"pricing-a","competingMechanism","pricing-b"},
                    {"pricing-a","mechanismAssumption","role-a"},{"pricing-a","mechanismAssumption","role-b"},
                    {"pricing-a","pricingAssessment","evaluation-a"}});
            f.quote("market-claim", "market-atom", "market-designator", "market", "marketEfficiencyAssessment", "component-a");
            f.add(f.link("market-report","assertsContent","market-claim"));
            f.stance("market-report", "Affirmed");
        } else {
            // A non-financial benchmark without any imported market vocabulary.
            f.declare("benchmark", "other-dataset");
            f.links(new String[][]{{"evaluation-b","statisticalEvaluationReference","benchmark"},
                    {"evaluation-b","statisticalEvaluationDataset","other-dataset"}});
        }
        var profile = new OWL2DLProfile().checkOntology(f.o);
        require(profile.isInProfile(), "OWL 2 DL violations: " + profile.getViolations());
        OWLReasoner r = new ReasonerFactory().createReasoner(f.o);
        try {
            require(r.isConsistent() && r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(), "inconsistent fixture or unsatisfiable class");
            check(r, f.type("evaluation-a","StatisticalEvaluation"), true);
            check(r, f.type("evaluation-a","EvidenceAssessment"), true);
            check(r, f.type("evaluation-a","InformationContent"), true);
            check(r, f.type("defeater","DefeaterAssessment"), true);
            check(r, f.type("joint","Proposition"), true);
            check(r, f.type("method","AssessmentMethod"), true);
            check(r, f.type("relation","IntertemporalRelationSpecification"), true);
            check(r, f.link("procedure","statisticalInferenceHypothesis","joint"), true);
            check(r, f.link("report-a","assertsContent","joint"), true);
            check(r, f.link("report-b","assertsContent","joint"), true);
            check(r, f.d.getOWLObjectPropertyAssertionAxiom(f.prop("stance"),f.ind("report-a"),f.named("Denied")), true);
            check(r, f.d.getOWLObjectPropertyAssertionAxiom(f.prop("stance"),f.ind("report-b"),f.named("Affirmed")), true);
            check(r, f.link("evaluation-a","statisticalEvaluationCondition","component-a"), true);
            check(r, f.link("evaluation-a","statisticalEvaluationCondition","component-b"), true);
            for (String c : List.of("component-a", "component-b")) {
                check(r, f.link("report-a","assertsContent",c), false);
                check(r, f.neg("report-a","assertsContent",c), false);
                check(r, f.link("procedure","statisticalInferenceHypothesis",c), false);
            }
            check(r, f.link("role-a","roleContext","model-b"), false);
            check(r, f.link("role-b","roleContext","model-b"), false);
            check(r, f.link("quoted-report","assertsContent","quoted-claim"), true);
            check(r, f.d.getOWLObjectPropertyAssertionAxiom(f.prop("stance"), f.ind("quoted-report"), f.named("Denied")), true);
            check(r, f.link("result","statisticalInferenceResultApplication","reported-run"), false);
            check(r, f.neg("result","statisticalInferenceResultApplication","reported-run"), false);
            check(r, f.type("reported-run","ModelApplication"), false);
            check(r, f.link("defeater","defeaterTargetAssessment","evaluation-a"), true);
            check(r, f.link("defeater","defeaterTargetAssessment","evaluation-b"), false);
            check(r, f.link("evaluation-a","hasEvidence","shared-evidence"), true);
            check(r, f.link("evaluation-b","hasEvidence","shared-evidence"), true);
            check(r, f.d.getOWLSameIndividualAxiom(f.ind("evaluation-a"), f.ind("evaluation-b")), false);
            check(r, f.d.getOWLClassAssertionAxiom(f.d.getOWLObjectSomeValuesFrom(f.prop("statisticalInferenceResultApplication"), f.cls("ModelApplication")),f.ind("unknown-result")), false);
            if (finance) {
                check(r, f.type("pricing-a","PricingMechanismRecord"), true);
                check(r, f.type("pricing-a","EconomicMechanismRecord"), true);
                check(r, f.link("pricing-a","pricingAssessment","evaluation-a"), true);
                check(r, f.link("pricing-b","pricingAssessment","evaluation-a"), false);
                check(r, f.link("market","marketEfficiencyAssessment","component-a"), false);
                check(r, f.neg("market","marketEfficiencyAssessment","component-a"), false);
            } else {
                require(!f.o.getClassesInSignature().contains(f.cls("Market")), "non-financial selection imported market vocabulary");
                check(r, f.link("evaluation-b","statisticalEvaluationReference","benchmark"), true);
                check(r, f.link("evaluation-a","statisticalEvaluationDataset","other-dataset"), false);
            }
        } finally { r.dispose(); }
        // A later explicit report of an application is compatible with the earlier incomplete graph.
        f.add(f.link("result","statisticalInferenceResultApplication","reported-run"));
        OWLReasoner extended = new ReasonerFactory().createReasoner(f.o);
        try {
            require(extended.isConsistent(), "open-world extension inconsistent");
            check(extended, f.type("reported-run","ModelApplication"), true);
            check(extended, f.link("result","statisticalInferenceResultApplication","reported-run"), true);
        } finally { extended.dispose(); }
    }
}
