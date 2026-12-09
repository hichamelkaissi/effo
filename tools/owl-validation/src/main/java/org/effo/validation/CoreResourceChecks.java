package org.effo.validation;
import java.nio.file.Path;
import java.util.HashSet;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.HermiT.ReasonerFactory;

final class CoreResourceChecks {
    private static IRI iri(String s){return IRI.create("https://w3id.org/effo/"+s);}
    private static void check(boolean ok,String label){
        if(!ok) throw new IllegalStateException("CORE resources "+label);
        System.out.println("PASS: CORE resources "+label);
    }
    static void run(OWLOntologyManager m,Path root,OWLOntology foundation) throws Exception {
        var core=m.loadOntologyFromOntologyDocument(root.resolve("ontology/core/resources.ttl").toFile());
        var expected=new HashSet<IRI>();var actual=new HashSet<IRI>();
        for(var o:foundation.getImportsClosure())expected.add(o.getOntologyID().getOntologyIRI().orElseThrow());
        expected.add(iri("ontology/core/resources"));
        for(var o:core.getImportsClosure())actual.add(o.getOntologyID().getOntologyIRI().orElseThrow());
        check(actual.equals(expected)&&actual.size()==6,"six-module closure");
        check(new OWL2DLProfile().checkOntology(core).isInProfile(),"OWL 2 DL");
        var r=new ReasonerFactory().createReasoner(core);
        try {check(r.isConsistent(),"consistency");check(r.getUnsatisfiableClasses().getEntitiesMinusBottom().isEmpty(),"named classes satisfiable");}finally{r.dispose();}
        var d=m.getOWLDataFactory();var fixture=m.createOntology(iri("validation/core/resources"));
        m.applyChange(new AddImport(fixture,d.getOWLImportsDeclaration(iri("ontology/core/resources"))));
        var machine=d.getOWLNamedIndividual(iri("validation/core/resources/machine"));
        var licence=d.getOWLNamedIndividual(iri("validation/core/resources/licence"));
        var service=d.getOWLNamedIndividual(iri("validation/core/resources/service"));
        var use=d.getOWLNamedIndividual(iri("validation/core/resources/use"));
        var owner=d.getOWLNamedIndividual(iri("validation/core/resources/participant"));
        var own=d.getOWLObjectProperty(iri("validation/core/resources/ownershipProbe"));
        m.addAxiom(fixture,d.getOWLDeclarationAxiom(owner));m.addAxiom(fixture,d.getOWLDeclarationAxiom(own));
        m.addAxiom(fixture,d.getOWLClassAssertionAxiom(d.getOWLClass(iri("ProducedGood")),machine));
        m.addAxiom(fixture,d.getOWLClassAssertionAxiom(d.getOWLClass(iri("ResourceEntitlement")),licence));
        m.addAxiom(fixture,d.getOWLClassAssertionAxiom(d.getOWLClass(iri("ServiceProvision")),service));
        m.addAxiom(fixture,d.getOWLClassAssertionAxiom(d.getOWLClass(iri("ResourceUseRecord")),use));
        var ent=d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri("entitlementResource")),licence,machine);
        var used=d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri("usedResource")),use,machine);
        var occ=d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(iri("resourceUseOccurrence")),use,service);
        m.addAxiom(fixture,ent);m.addAxiom(fixture,used);m.addAxiom(fixture,occ);
        check(new OWL2DLProfile().checkOntology(fixture).isInProfile(),"fixture OWL 2 DL");
        r=new ReasonerFactory().createReasoner(fixture);
        try {
            check(r.isConsistent(),"fixture consistency");
            check(r.isEntailed(ent)&&r.isEntailed(used)&&r.isEntailed(occ)&&r.isEntailed(d.getOWLClassAssertionAxiom(d.getOWLClass(iri("EconomicResource")),machine)),"ECQ-009 separate resource entitlement service");
            check(r.isEntailed(d.getOWLDifferentIndividualsAxiom(machine,licence))&&!r.isEntailed(d.getOWLSameIndividualAxiom(machine,licence)),"ECQ-010 resource distinct from entitlement");
            check(!r.isEntailed(d.getOWLObjectPropertyAssertionAxiom(own,owner,machine)),"ownership probe not entailed");
        }finally{r.dispose();}
    }
}
