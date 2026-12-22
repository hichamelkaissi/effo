package org.effo.validation;

import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;

/** Aggregate import closure and joint synthetic ABox; no release certification. */
final class CoreIntegratedChecks {
    private static final String NS="https://w3id.org/effo/";
    private static IRI iri(String s){return IRI.create(NS+s);}
    private static void check(boolean ok,String label){
        if(!ok)throw new IllegalStateException("CORE integrated "+label);
        System.out.println("PASS: CORE integrated "+label);
    }
    private static Set<IRI> closure(OWLOntology o){
        Set<IRI> ids=new HashSet<>();
        for(var x:o.getImportsClosure())ids.add(x.getOntologyID().getOntologyIRI().orElseThrow());
        return ids;
    }
    static void run(OWLOntologyManager m,Path root,OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/economic-financial-core.ttl").toFile());
        Set<IRI> expected=closure(foundation), direct=new HashSet<>();
        for(String x:new String[]{"agents","resources","rights-obligations","value-money","activities","financial-instruments","measurement","decisions"})direct.add(iri("ontology/core/"+x));
        expected.addAll(direct);expected.add(iri("ontology/core/economic-financial-core"));
        Set<IRI> actualDirect=new HashSet<>();core.getImportsDeclarations().forEach(x->actualDirect.add(x.getIRI()));
        check(expected.size()==14&&closure(core).equals(expected)&&direct.equals(actualDirect)&&closure(foundation).size()==5,"fourteen-module closure and eight direct imports");
        check(core.getOntologyID().getVersionIRI().orElseThrow().equals(iri("ontology/core/economic-financial-core/0.1.0-alpha.1"))&&core.getAxiomCount()==0,"versioned aggregation without domain axioms");
        var p=new OWL2DLProfile().checkOntology(core);p.getViolations().forEach(System.out::println);check(p.isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try{check(r.isConsistent(),"consistency");check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"all named classes satisfiable");}finally{r.dispose();}
        var fixture=m.loadOntologyFromOntologyDocument(root.resolve("validation/examples/core_integrated_positive.ttl").toFile());
        for(String x:new String[]{"rights","value","activities","instruments","measurement","decisions","integrated"})expected.add(iri("validation/core/"+x));
        check(closure(fixture).equals(expected)&&expected.size()==21,"joint fixture import closure");
        p=new OWL2DLProfile().checkOntology(fixture);p.getViolations().forEach(System.out::println);check(p.isInProfile(),"joint fixture OWL 2 DL");
        r=new ReasonerFactory().createReasoner(fixture);
        try{
            check(r.isConsistent(),"joint fixture consistency");
            new CoreIntegratedChecks(m.getOWLDataFactory(),r).controls();
        }finally{r.dispose();}
    }
    private final OWLDataFactory d;private final OWLReasoner r;
    private CoreIntegratedChecks(OWLDataFactory d,OWLReasoner r){this.d=d;this.r=r;}
    private OWLClass c(String s){return d.getOWLClass(iri(s));}
    private OWLNamedIndividual n(String s){return d.getOWLNamedIndividual(iri("fixture/core/"+s));}
    private boolean type(String a,String k){return r.isEntailed(d.getOWLClassAssertionAxiom(c(k),n(a)));}
    private boolean link(String p,String a,String b){return r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri(p)),n(a),n(b)));}
    private boolean distinct(String a,String b){return r.isEntailed(d.getOWLDifferentIndividualsAxiom(n(a),n(b)));}
    private void controls(){
        check(type("instruments/borrower","EconomicAgent")&&type("instruments/instrument","FinancialInstrument")&&type("instruments/payment","EconomicActivity")&&link("positionClaim","instruments/asset","instruments/claim")&&link("correspondingObligation","instruments/claim","instruments/duty")&&link("paymentRelatedObligation","instruments/payment","instruments/duty")&&link("cashFlowRelatedPayment","instruments/scheduled","instruments/payment")&&distinct("instruments/scheduled","instruments/payment")&&!type("instruments/scheduled","PaymentActivity"),"agent claim obligation scheduled flow and payment chain");
        check(link("valueSubject","instruments/valuation","instruments/asset")&&link("measurementSubject","integrated/stock","instruments/asset")&&link("recognitionSubject","integrated/recognition","instruments/asset")&&distinct("integrated/stock","instruments/valuation")&&distinct("integrated/recognition","instruments/asset")&&!type("integrated/recognition","OwnershipRight")&&!type("instruments/asset","OwnershipRight")&&!link("monetaryValue","instruments/valuation","instruments/q100"),"valuation measurement and accounting remain distinct");
        check(link("decisionMaker","integrated/situation","instruments/borrower")&&link("choiceOccurrence","integrated/choice","instruments/payment")&&link("choiceSituation","integrated/choice","integrated/situation")&&distinct("integrated/choice","instruments/payment")&&!type("integrated/choice","PaymentActivity")&&!type("integrated/choice","UtilityRepresentation")&&!type("instruments/payment","BehaviouralAssumptionRecord"),"observed choice and payment without behavioural inference");
    }
}
