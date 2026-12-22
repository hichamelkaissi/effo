package org.effo.validation;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;
final class CoreValueChecks {
    private static IRI iri(String s){return IRI.create("https://w3id.org/effo/"+s);}
    private static void check(boolean ok,String label){if(!ok)throw new IllegalStateException("CORE value "+label);System.out.println("PASS: CORE value "+label);}
    private static Set<IRI> closure(OWLOntology o){Set<IRI> ids=new HashSet<>();for(var imported:o.getImportsClosure())ids.add(imported.getOntologyID().getOntologyIRI().orElseThrow());return ids;}
    static void run(OWLOntologyManager m,Path root,OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/value-money.ttl").toFile());
        var expected=closure(foundation);expected.add(iri("ontology/core/agents"));expected.add(iri("ontology/core/resources"));expected.add(iri("ontology/core/value-money"));
        check(expected.size()==8&&closure(core).equals(expected)&&closure(foundation).size()==5,"eight-module closure");
        check(core.getOntologyID().getVersionIRI().orElseThrow().equals(iri("ontology/core/value-money/0.1.0-alpha.2")),"version identity");
        var profile=new OWL2DLProfile().checkOntology(core);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try{check(r.isConsistent(),"consistency");check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"all named classes satisfiable");}finally{r.dispose();}
        var fixture=m.loadOntologyFromOntologyDocument(root.resolve("validation/examples/core_value_positive.ttl").toFile());expected.add(iri("validation/core/value"));
        check(closure(fixture).equals(expected),"isolated fixture closure");
        profile=new OWL2DLProfile().checkOntology(fixture);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"fixture OWL 2 DL");
        r=new ReasonerFactory().createReasoner(fixture);
        try{check(r.isConsistent(),"fixture consistency");new CoreValueChecks(m.getOWLDataFactory(),r).controls();}finally{r.dispose();}
    }
    private final OWLDataFactory d;private final OWLReasoner r;
    private CoreValueChecks(OWLDataFactory d,OWLReasoner r){this.d=d;this.r=r;}
    private OWLClass c(String s){return d.getOWLClass(iri(s));}
    private OWLNamedIndividual n(String s){return d.getOWLNamedIndividual(iri("fixture/core/value/"+s));}
    private boolean type(String a,String k){return r.isEntailed(d.getOWLClassAssertionAxiom(c(k),n(a)));}
    private boolean link(String p,String a,String b){return r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri(p)),n(a),n(b)));}
    private boolean distinct(String a,String b){return r.isEntailed(d.getOWLDifferentIndividualsAxiom(n(a),n(b)));}
    private void controls(){
        check(type("quote","PriceRecord")&&type("trade","PriceRecord")&&type("cost","CostRecord")&&type("utility","ModelUtilityRecord")&&link("monetaryValue","quote","q105")&&link("monetaryValue","trade","q100")&&link("monetaryValue","cost","q80"),"ECQ-017 distinct value records");
        check(!type("utility","MonetaryValueRecord")&&!type("cost","PriceRecord")&&!type("quote","TransactionPriceRecord")&&!link("priceExchangeOccurrence","quote","exchange")&&link("priceExchangeOccurrence","trade","exchange"),"ECQ-018 no monetary utility or price projection");
        check(type("v1","ValuationRecord")&&type("v2","ValuationRecord")&&link("valueSubject","v1","asset")&&link("valueSubject","v2","asset")&&link("valueTime","v1","time")&&link("valueTime","v2","time")&&link("valuationMethod","v1","method1")&&link("valuationMethod","v2","method2")&&link("monetaryValue","v1","q110")&&link("monetaryValue","v2","q95"),"ECQ-019 competing valuations");
        check(distinct("v1","v2")&&distinct("method1","method2")&&!link("valuationMethod","v1","method2")&&!link("monetaryValue","v1","q95"),"ECQ-020 no valuation collapse");
        check(type("opportunity","OpportunityCostRecord")&&!type("opportunity","IncurredCostRecord")&&link("forgoneAlternative","opportunity","alternative"),"opportunity cost not incurred cost");
    }
}
