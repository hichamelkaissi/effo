package org.effo.validation;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.Set;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.HermiT.ReasonerFactory;
final class CoreDecisionChecks {
    private static IRI iri(String s){return IRI.create("https://w3id.org/effo/"+s);}
    private static void check(boolean ok,String label){if(!ok)throw new IllegalStateException("CORE decisions "+label);System.out.println("PASS: CORE decisions "+label);}
    private static Set<IRI> closure(OWLOntology o){Set<IRI> ids=new HashSet<>();for(var imported:o.getImportsClosure())ids.add(imported.getOntologyID().getOntologyIRI().orElseThrow());return ids;}
    static void run(OWLOntologyManager m,Path root,OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/decisions.ttl").toFile());
        var expected=closure(foundation);expected.add(iri("ontology/core/agents"));expected.add(iri("ontology/core/resources"));expected.add(iri("ontology/core/rights-obligations"));expected.add(iri("ontology/core/value-money"));expected.add(iri("ontology/core/activities"));expected.add(iri("ontology/core/financial-instruments"));expected.add(iri("ontology/core/measurement"));expected.add(iri("ontology/core/decisions"));
        check(expected.size()==13&&closure(core).equals(expected)&&closure(foundation).size()==5,"thirteen-module closure");
        check(core.getOntologyID().getVersionIRI().orElseThrow().equals(iri("ontology/core/decisions/0.1.0-alpha.2")),"version identity");
        var profile=new OWL2DLProfile().checkOntology(core);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try{check(r.isConsistent(),"consistency");check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"all named classes satisfiable");}finally{r.dispose();}
        var fixture=m.loadOntologyFromOntologyDocument(root.resolve("validation/examples/core_decisions_positive.ttl").toFile());expected.add(iri("validation/core/decisions"));
        check(closure(fixture).equals(expected),"isolated fixture closure");
        profile=new OWL2DLProfile().checkOntology(fixture);profile.getViolations().forEach(System.out::println);check(profile.isInProfile(),"fixture OWL 2 DL");
        r=new ReasonerFactory().createReasoner(fixture);
        try{check(r.isConsistent(),"fixture consistency");new CoreDecisionChecks(m.getOWLDataFactory(),r).controls();}finally{r.dispose();}
    }
    private final OWLDataFactory d;private final OWLReasoner r;
    private CoreDecisionChecks(OWLDataFactory d,OWLReasoner r){this.d=d;this.r=r;}
    private OWLClass c(String s){return d.getOWLClass(iri(s));}
    private OWLNamedIndividual n(String s){return d.getOWLNamedIndividual(iri("fixture/core/decisions/"+s));}
    private boolean type(String a,String k){return r.isEntailed(d.getOWLClassAssertionAxiom(c(k),n(a)));}
    private boolean link(String p,String a,String b){return r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri(p)),n(a),n(b)));}
    private boolean distinct(String a,String b){return r.isEntailed(d.getOWLDifferentIndividualsAxiom(n(a),n(b)));}
    private boolean syntheticLink(String p,String a,String b){return r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri("fixture/core/decisions/"+p)),n(a),n(b)));}
    private void controls(){
        check(type("pref","PreferenceRelationRecord")&&type("utility","UtilityRepresentation")&&type("choice","ObservedChoiceRecord")&&distinct("pref","utility")&&distinct("pref","choice")&&distinct("utility","choice")&&link("preferenceSituation","pref","situation")&&link("choiceSituation","choice","situation")&&link("utilityPreference","utility","pref")&&link("utilityFunction","utility","fun"),"ECQ-027 scoped preference utility choice");
        check(link("utilityPreference","utility2","pref")&&distinct("utility","utility2")&&distinct("fun","fun2")&&link("selectedAlternative","choice","c")&&!link("weaklyPreferredAlternative","pair","c")&&!link("weaklyDispreferredAlternative","pair","c")&&!type("choice","PreferenceRelationRecord"),"ECQ-028 no preference completion or unique utility");
        check(type("forecast","EconomicForecastRecord")&&type("outcome","RealisedOutcomeRecord")&&distinct("forecast","outcome")&&link("expectationIssued","forecast","issue")&&link("expectationPeriod","forecast","period")&&link("outcomePeriod","outcome","period")&&link("outcomeObserved","outcome","observed"),"ECQ-029 independent forecast and outcome");
        check(!type("forecast","RealisedOutcomeRecord")&&!type("outcome","EconomicExpectationRecord")&&link("forecastInputSource","forecast","inputSource")&&!link("forecastInputSource","forecast","outcomeSource")&&!r.isSatisfiable(d.getOWLObjectIntersectionOf(c("EconomicExpectationRecord"),c("RealisedOutcomeRecord"))),"ECQ-030 no forecast realisation or input projection");
        check(link("competingMechanism","mechanismA","mechanismB")&&distinct("mechanismA","mechanismB")&&distinct("specA","specB")&&link("mechanismSpecification","mechanismA","specA")&&link("mechanismSpecification","mechanismB","specB")&&link("mechanismAssumption","mechanismA","assumeA")&&link("mechanismAssumption","mechanismB","assumeB")&&link("mechanismEvidence","mechanismA","evidenceA")&&link("mechanismEvidence","mechanismB","evidenceB")&&link("mechanismContext","mechanismA","ctx")&&link("mechanismContext","mechanismB","ctxB")&&link("mechanismAttribution","mechanismA","agent")&&link("mechanismAttribution","mechanismB","authorB"),"ECQ-035 competing mechanisms with contextual evidence");
        check(syntheticLink("associatedWith","indicator","agent")&&!syntheticLink("causes","indicator","agent")&&!type("mechanismA","CausalMechanismHypothesis")&&distinct("pA","pB")&&!r.isEntailed(d.getOWLSameIndividualAxiom(n("pA"),n("pB"))),"ECQ-036 no causal projection or claim identity");
        check(type("behaviour","BehaviouralAssumptionRecord")&&!type("choice","BehaviouralAssumptionRecord")&&!type("agent","BehaviouralAssumptionRecord")&&link("behaviouralModel","behaviour","specA")&&link("incentiveSituation","incentive","situation")&&link("beliefHolder","belief","agent"),"behavioural assumptions incentives and beliefs");
    }
}
