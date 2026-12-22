package org.effo.validation;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;
final class CoreInstrumentChecks {
    private static IRI iri(String s){return IRI.create("https://w3id.org/effo/"+s);}
    private static void check(boolean ok,String label){if(!ok)throw new IllegalStateException("CORE instruments "+label);System.out.println("PASS: CORE instruments "+label);}
    private static Set<IRI> closure(OWLOntology o){Set<IRI> ids=new HashSet<>();for(var imported:o.getImportsClosure())ids.add(imported.getOntologyID().getOntologyIRI().orElseThrow());return ids;}
    static void run(OWLOntologyManager m,Path root,OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/financial-instruments.ttl").toFile());
        var expected=closure(foundation);expected.add(iri("ontology/core/agents"));expected.add(iri("ontology/core/resources"));expected.add(iri("ontology/core/rights-obligations"));expected.add(iri("ontology/core/value-money"));expected.add(iri("ontology/core/activities"));expected.add(iri("ontology/core/financial-instruments"));
        check(expected.size()==11&&closure(core).equals(expected)&&closure(foundation).size()==5,"eleven-module closure");
        check(core.getOntologyID().getVersionIRI().orElseThrow().equals(iri("ontology/core/financial-instruments/0.1.0-alpha.2")),"version identity");
        var profile=new OWL2DLProfile().checkOntology(core);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try{check(r.isConsistent(),"consistency");check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"all named classes satisfiable");}finally{r.dispose();}
        var fixture=m.loadOntologyFromOntologyDocument(root.resolve("validation/examples/core_instruments_positive.ttl").toFile());expected.add(iri("validation/core/instruments"));
        check(closure(fixture).equals(expected),"isolated fixture closure");
        profile=new OWL2DLProfile().checkOntology(fixture);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"fixture OWL 2 DL");
        r=new ReasonerFactory().createReasoner(fixture);
        try{check(r.isConsistent(),"fixture consistency");new CoreInstrumentChecks(m.getOWLDataFactory(),r).controls();}finally{r.dispose();}
    }
    private final OWLDataFactory d;private final OWLReasoner r;
    private CoreInstrumentChecks(OWLDataFactory d,OWLReasoner r){this.d=d;this.r=r;}
    private OWLClass c(String s){return d.getOWLClass(iri(s));}
    private OWLNamedIndividual n(String s){return d.getOWLNamedIndividual(iri("fixture/core/instruments/"+s));}
    private boolean type(String a,String k){return r.isEntailed(d.getOWLClassAssertionAxiom(c(k),n(a)));}
    private boolean link(String p,String a,String b){return r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri(p)),n(a),n(b)));}
    private boolean distinct(String a,String b){return r.isEntailed(d.getOWLDifferentIndividualsAxiom(n(a),n(b)));}
    private void controls(){
        check(type("instrument","FinancialInstrument")&&type("asset","FinancialAssetPosition")&&type("liability","FinancialLiabilityPosition")&&link("positionInstrument","asset","instrument")&&link("positionInstrument","liability","instrument")&&link("positionClaim","asset","claim")&&link("positionObligation","liability","duty"),"agent-relative positions");
        check(link("instrumentTerms","instrument","terms")&&link("cashFlowInstrument","scheduled","instrument")&&link("cashFlowRelatedPayment","scheduled","payment")&&link("valueSubject","valuation","asset")&&distinct("instrument","terms")&&distinct("scheduled","payment")&&distinct("valuation","instrument"),"ECQ-021 terms cash flows payment valuation");
        check(!type("scheduled","PaymentActivity")&&!type("unlinkedSchedule","PaymentActivity")&&!type("contingent","PaymentActivity")&&r.getObjectPropertyValues(n("unlinkedSchedule"),d.getOWLObjectProperty(iri("cashFlowRelatedPayment"))).getFlattened().isEmpty()&&r.getObjectPropertyValues(n("contingent"),d.getOWLObjectProperty(iri("cashFlowRelatedPayment"))).getFlattened().isEmpty(),"ECQ-022 no scheduled payment projection");
        check(link("exposurePosition","exposure","asset")&&link("vulnerabilityTarget","vulnerability","asset")&&link("lossEventPosition","event","asset")&&link("riskExposure","risk","exposure")&&link("uncertaintyTarget","uncertainty","risk")&&link("realisedLossEvent","loss","event")&&distinct("risk","uncertainty")&&distinct("event","loss"),"ECQ-031 exposure vulnerability loss risk uncertainty");
        check(link("exposureAmount","exposure","q100")&&link("potentialLossAmount","potential","q60")&&link("realisedLossAmount","loss","q10")&&link("riskProbability","risk","prob")&&distinct("q100","q60")&&distinct("q60","q10")&&distinct("q10","prob")&&!type("exposure","RealisedLossRecord")&&!type("potential","FinancialLossEvent")&&!type("risk","RealisedLossRecord"),"ECQ-032 monetary exposure loss and probability boundaries");
        check(distinct("instrument","agreement")&&distinct("asset","liability")&&distinct("claim","duty")&&link("instrumentAgreement","instrument","agreement")&&!type("instrument","EconomicAgreement")&&!type("terms","FinancialInstrument")&&!type("payment","ContractualCashFlow"),"agreement position and execution boundaries");
    }
}
