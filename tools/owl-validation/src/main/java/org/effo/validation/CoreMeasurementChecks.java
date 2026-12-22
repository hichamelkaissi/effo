package org.effo.validation;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;
final class CoreMeasurementChecks {
    private static IRI iri(String s){return IRI.create("https://w3id.org/effo/"+s);}
    private static void check(boolean ok,String label){if(!ok)throw new IllegalStateException("CORE measurement "+label);System.out.println("PASS: CORE measurement "+label);}
    private static Set<IRI> closure(OWLOntology o){Set<IRI> ids=new HashSet<>();for(var imported:o.getImportsClosure())ids.add(imported.getOntologyID().getOntologyIRI().orElseThrow());return ids;}
    static void run(OWLOntologyManager m,Path root,OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/measurement.ttl").toFile());
        var expected=closure(foundation);expected.add(iri("ontology/core/agents"));expected.add(iri("ontology/core/resources"));expected.add(iri("ontology/core/rights-obligations"));expected.add(iri("ontology/core/value-money"));expected.add(iri("ontology/core/activities"));expected.add(iri("ontology/core/financial-instruments"));expected.add(iri("ontology/core/measurement"));
        check(expected.size()==12&&closure(core).equals(expected)&&closure(foundation).size()==5,"twelve-module closure");
        check(core.getOntologyID().getVersionIRI().orElseThrow().equals(iri("ontology/core/measurement/0.1.0-alpha.2")),"version identity");
        var profile=new OWL2DLProfile().checkOntology(core);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try{check(r.isConsistent(),"consistency");check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"all named classes satisfiable");}finally{r.dispose();}
        var fixture=m.loadOntologyFromOntologyDocument(root.resolve("validation/examples/core_measurement_positive.ttl").toFile());expected.add(iri("validation/core/measurement"));
        check(closure(fixture).equals(expected),"isolated fixture closure");
        profile=new OWL2DLProfile().checkOntology(fixture);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"fixture OWL 2 DL");
        r=new ReasonerFactory().createReasoner(fixture);
        try{check(r.isConsistent(),"fixture consistency");new CoreMeasurementChecks(m.getOWLDataFactory(),r).controls();}finally{r.dispose();}
    }
    private final OWLDataFactory d;private final OWLReasoner r;
    private CoreMeasurementChecks(OWLDataFactory d,OWLReasoner r){this.d=d;this.r=r;}
    private OWLClass c(String s){return d.getOWLClass(iri(s));}
    private OWLNamedIndividual n(String s){return d.getOWLNamedIndividual(iri("fixture/core/measurement/"+s));}
    private boolean type(String a,String k){return r.isEntailed(d.getOWLClassAssertionAxiom(c(k),n(a)));}
    private boolean link(String p,String a,String b){return r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri(p)),n(a),n(b)));}
    private boolean distinct(String a,String b){return r.isEntailed(d.getOWLDifferentIndividualsAxiom(n(a),n(b)));}
    private void controls(){
        check(type("stock","StockMeasurement")&&type("flow","FlowMeasurement")&&type("rate","RateMeasurement")&&type("ratio","RatioMeasurement")&&distinct("stock","flow")&&distinct("rate","ratio")&&link("rateFlow","rate","flow"),"ECQ-023 distinct stock flow rate ratio");
        check(!r.isSatisfiable(d.getOWLObjectIntersectionOf(c("StockMeasurement"),c("FlowMeasurement")))&&!type("stock","FlowMeasurement")&&!type("flow","StockMeasurement"),"ECQ-024 incompatible stock flow categories");
        check(type("consolidation","AggregationRecord")&&link("aggregationComponent","consolidation","stock")&&link("aggregationComponent","consolidation","stockB")&&link("aggregationResult","consolidation","total")&&link("consolidationElimination","consolidation","elimination")&&link("aggregationScope","consolidation","scope")&&link("aggregationMethod","consolidation","method"),"ECQ-025 explicit consolidation");
        check(!type("group","AggregationRecord")&&!link("aggregationResult","group","total")&&!link("aggregationComponent","consolidation","ratioNum"),"ECQ-026 no implicit aggregation");
        check(link("recognitionSubject","recognitionA","resource")&&link("recognitionSubject","recognitionB","resource")&&link("recognitionFramework","recognitionA","frameworkA")&&link("recognitionFramework","recognitionB","frameworkB")&&distinct("recognitionA","recognitionB")&&distinct("frameworkA","frameworkB"),"ECQ-037 independent accounting frameworks");
        check(!type("resource","OwnershipRight")&&!type("recognitionA","OwnershipRight")&&!type("recognitionB","OwnershipRight")&&r.getInstances(c("OwnershipRight"),false).getFlattened().isEmpty(),"ECQ-038 no ownership projection");
        check(link("reconciliationOpening","reconciliation","stock")&&link("reconciliationClosing","reconciliation","closing")&&link("reconciliationFlow","reconciliation","flow")&&link("reconciliationAdjustment","reconciliation","adjustment")&&distinct("stock","closing"),"stock flow reconciliation links");
        check(!r.isSatisfiable(d.getOWLObjectIntersectionOf(c("NominalMeasurement"),c("RealMeasurement"))),"nominal real category boundary");
    }
}
