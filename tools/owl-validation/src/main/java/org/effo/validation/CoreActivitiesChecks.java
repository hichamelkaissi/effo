package org.effo.validation;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;
final class CoreActivitiesChecks {
    private static IRI iri(String s){return IRI.create("https://w3id.org/effo/"+s);}
    private static void check(boolean ok,String label){if(!ok)throw new IllegalStateException("CORE activities "+label);System.out.println("PASS: CORE activities "+label);}
    private static Set<IRI> closure(OWLOntology o){Set<IRI> ids=new HashSet<>();for(var imported:o.getImportsClosure())ids.add(imported.getOntologyID().getOntologyIRI().orElseThrow());return ids;}
    static void run(OWLOntologyManager m,Path root,OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/activities.ttl").toFile());
        var expected=closure(foundation);expected.add(iri("ontology/core/agents"));expected.add(iri("ontology/core/resources"));expected.add(iri("ontology/core/rights-obligations"));expected.add(iri("ontology/core/value-money"));expected.add(iri("ontology/core/activities"));
        check(expected.size()==10&&closure(core).equals(expected)&&closure(foundation).size()==5,"ten-module closure");
        check(core.getOntologyID().getVersionIRI().orElseThrow().equals(iri("ontology/core/activities/0.1.0-alpha.2")),"version identity");
        var profile=new OWL2DLProfile().checkOntology(core);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try{check(r.isConsistent(),"consistency");check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"all named classes satisfiable");}finally{r.dispose();}
        var fixture=m.loadOntologyFromOntologyDocument(root.resolve("validation/examples/core_activities_positive.ttl").toFile());expected.add(iri("validation/core/activities"));
        check(closure(fixture).equals(expected),"isolated fixture closure");
        profile=new OWL2DLProfile().checkOntology(fixture);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"fixture OWL 2 DL");
        r=new ReasonerFactory().createReasoner(fixture);
        try{check(r.isConsistent(),"fixture consistency");new CoreActivitiesChecks(m.getOWLDataFactory(),r).controls();}finally{r.dispose();}
    }
    private final OWLDataFactory d;private final OWLReasoner r;
    private CoreActivitiesChecks(OWLDataFactory d,OWLReasoner r){this.d=d;this.r=r;}
    private OWLClass c(String s){return d.getOWLClass(iri(s));}
    private OWLNamedIndividual n(String s){return d.getOWLNamedIndividual(iri("fixture/core/activities/"+s));}
    private boolean type(String a,String k){return r.isEntailed(d.getOWLClassAssertionAxiom(c(k),n(a)));}
    private boolean link(String p,String a,String b){return r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri(p)),n(a),n(b)));}
    private boolean distinct(String a,String b){return r.isEntailed(d.getOWLDifferentIndividualsAxiom(n(a),n(b)));}
    private void controls(){
        check(type("production","EconomicActivity")&&type("obs","OutputObservation")&&type("q100","QuantityValue")&&link("outputActivity","obs","production")&&link("outputMagnitude","obs","q100")&&distinct("production","obs")&&distinct("obs","q100"),"ECQ-015 production observation quantity separation");
        check(link("revisesOutputObservation","revision","obs")&&link("outputActivity","revision","production")&&!type("revision","ProductionActivity")&&!type("obs","ProductionActivity"),"ECQ-016 revision not production");
        check(type("solution","ModelEquilibriumSolution")&&link("equilibriumSpecification","solution","spec")&&type("trade","EconomicTransaction")&&link("transactionMarket","trade","market")&&!type("market","ModelEquilibriumSolution"),"ECQ-033 model solution and actual transaction");
        check(!link("marketClearingAssessment","market","solution")&&!link("marketEfficiencyAssessment","market","solution")&&!link("marketNoArbitrageAssessment","market","solution")&&r.getObjectPropertyValues(n("market"),d.getOWLObjectProperty(iri("marketClearingAssessment"))).getFlattened().isEmpty()&&r.getObjectPropertyValues(n("market"),d.getOWLObjectProperty(iri("marketEfficiencyAssessment"))).getFlattened().isEmpty()&&r.getObjectPropertyValues(n("market"),d.getOWLObjectProperty(iri("marketNoArbitrageAssessment"))).getFlattened().isEmpty(),"ECQ-034 no market assessment projection");
        check(type("payment","PaymentActivity")&&link("realisesActivityPlan","payment","plan")&&!type("plan","EconomicActivity")&&!type("payment","SettlementActivity")&&link("paymentRelatedObligation","payment","duty")&&link("settlementPayment","settlement","payment")&&link("transferResource","transfer","good")&&distinct("payment","settlement")&&r.getInstances(c("OwnershipRight"),false).getFlattened().isEmpty(),"payment and plan boundary");
    }
}
