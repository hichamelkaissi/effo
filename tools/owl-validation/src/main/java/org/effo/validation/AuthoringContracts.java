package org.effo.validation;

import org.semanticweb.owlapi.model.IRI;
import org.semanticweb.owlapi.model.OWLClass;
import org.semanticweb.owlapi.model.OWLDataFactory;
import org.semanticweb.owlapi.model.OWLNamedIndividual;
import org.semanticweb.owlapi.model.OWLObjectProperty;
import org.semanticweb.owlapi.model.OWLOntology;
import org.semanticweb.owlapi.reasoner.OWLReasoner;

/** Competency cases for the complete active authoring closure. The fixtures exist only in memory. */
final class AuthoringContracts {
    private static final String E = "https://w3id.org/effo/";
    private final OWLOntology ontology;
    private final OWLDataFactory factory;

    AuthoringContracts(OWLOntology ontology) {
        this.ontology = ontology;
        this.factory = ontology.getOWLOntologyManager().getOWLDataFactory();
    }

    private OWLClass cls(String local) {
        return factory.getOWLClass(IRI.create(E + local));
    }

    private OWLObjectProperty property(String local) {
        return factory.getOWLObjectProperty(IRI.create(E + local));
    }

    private OWLNamedIndividual fixture(String local) {
        return factory.getOWLNamedIndividual(IRI.create("urn:effo:test:authoring:" + local));
    }

    private void addEdge(String subject, String relation, OWLNamedIndividual object) {
        ontology.getOWLOntologyManager().addAxiom(ontology,
            factory.getOWLObjectPropertyAssertionAxiom(property(relation), fixture(subject), object));
    }

    private void facet(String qualifier, String relation, String concept) {
        addEdge(qualifier, relation, factory.getOWLNamedIndividual(IRI.create(E + "vocabulary/" + concept)));
    }

    void addCases() {
        addEdge("index", "indexesStatementRecord", fixture("statement"));
        addEdge("statement", "indexedStatementProposition", fixture("claim"));
        addEdge("statement", "indexedStatementSource", fixture("source"));
        addEdge("index", "indexesQualificationAssessment", fixture("review"));
        addEdge("review", "qualificationDefeater", fixture("objection"));
        ontology.getOWLOntologyManager().addAxiom(ontology, factory.getOWLDataPropertyAssertionAxiom(
            factory.getOWLDataProperty(IRI.create(E + "ramseyBoundaryText")), fixture("condition"), "limiting value"));
        for (String item : new String[]{"vector", "mixed"}) {
            ontology.getOWLOntologyManager().addAxiom(ontology, factory.getOWLClassAssertionAxiom(cls("CandidateDescription"), fixture(item)));
        }
        // Freshly authored classifications need no historical IRI or migration ledger.
        addEdge("vector", "hasClassification", fixture("full"));
        facet("full", "classificationScope", "family/eisenberg-noe");
        facet("full", "classificationTopic", "topic/payment-vector");
        facet("full", "classificationForm", "form/CandidateDescription");
        // These facets belong to different qualifications on the same record.
        addEdge("mixed", "hasClassification", fixture("one"));
        addEdge("mixed", "hasClassification", fixture("two"));
        facet("one", "classificationScope", "family/eisenberg-noe");
        facet("two", "classificationTopic", "topic/payment-vector");
        facet("two", "classificationForm", "form/CandidateDescription");
    }

    private void edge(OWLReasoner reasoner, String relation, String object, boolean expected) {
        boolean actual = reasoner.isEntailed(factory.getOWLObjectPropertyAssertionAxiom(
            property(relation), fixture("index"), fixture(object)));
        if (actual != expected) throw new IllegalStateException("Unexpected entailment for index " + relation + " " + object);
    }

    void verify(OWLReasoner reasoner) {
        edge(reasoner, "referencesProposition", "claim", true);
        edge(reasoner, "indexesSourceVersion", "source", true);
        edge(reasoner, "indexesDefeater", "objection", true);
        edge(reasoner, "hasDocumentarySource", "source", false);
        edge(reasoner, "indexedStatementProposition", "claim", false);
        if (!reasoner.isEntailed(factory.getOWLClassAssertionAxiom(cls("ModelOptimalityCondition"), fixture("condition"))))
            throw new IllegalStateException("Lost model component entailment from a retained data property");
        var notPayment = factory.getOWLObjectComplementOf(cls("PaymentActivity"));
        if (!reasoner.isEntailed(factory.getOWLClassAssertionAxiom(notPayment, fixture("vector"))))
            throw new IllegalStateException("A qualified clearing candidate must remain disjoint from payment");
        var candidateModel = factory.getOWLObjectSomeValuesFrom(property("financialNetworkENCandidateModel"), factory.getOWLThing());
        if (!reasoner.isEntailed(factory.getOWLClassAssertionAxiom(candidateModel, fixture("vector"))))
            throw new IllegalStateException("Missing candidate's existential model requirement");
        if (reasoner.isEntailed(factory.getOWLClassAssertionAxiom(candidateModel, fixture("mixed"))))
            throw new IllegalStateException("Mixed qualifiers incorrectly activate a model-specific axiom");
    }
}
