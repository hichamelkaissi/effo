"""LE4 ontology checks: structure, conservative boundaries and safe structural inference.

These tests require RDFLib only; full OWL DL satisfiability must run in repository CI.
"""
from pathlib import Path
import pytest
from rdflib import Graph, RDF, RDFS, OWL, Namespace, URIRef
from rdflib.collection import Collection

E = Namespace("https://w3id.org/effo/")
D = "https://w3id.org/effo/ontology/domains/"
BASE = Path(__file__).resolve().parents[3] / "ontology/domains/labour-economics"
NEW = ["labour-economics-institutions", "labour-economics-inequality",
       "labour-economics-mobility", "labour-economics-technology",
       "labour-economics-structural-change", "labour-economics-le4"]
OLD = ["labour-economics-foundations", "labour-economics-theories", "labour-economics",
       "labour-economics-supply", "labour-economics-demand", "labour-economics-wages",
       "labour-economics-human-capital", "labour-economics-le2",
       "labour-economics-search", "labour-economics-matching",
       "labour-economics-unemployment", "labour-economics-contracts",
       "labour-economics-bargaining", "labour-economics-le3"]

@pytest.fixture(scope="module")
def graphs():
    return {name: Graph().parse(BASE / (name + ".ttl"), format="turtle") for name in NEW}

@pytest.fixture(scope="module")
def all_graph():
    g=Graph()
    for name in NEW + OLD:
        path=BASE / (name + ".ttl")
        if path.exists():g.parse(path, format="turtle")
    return g

def test_every_module_has_ontology_metadata(graphs):
    for name,g in graphs.items():
        iri=URIRef(D+name)
        assert (iri,RDF.type,OWL.Ontology) in g
        assert (iri,OWL.versionIRI,URIRef(D+name+"/0.1.0-alpha.1")) in g
        assert list(g.objects(iri,OWL.imports))

def test_integrated_profile_closure(graphs):
    g=graphs["labour-economics-le4"]
    iri=URIRef(D+"labour-economics-le4")
    assert set(g.objects(iri,OWL.imports)) == {URIRef(D+n) for n in NEW[:-1]}
    assert (URIRef(D+"labour-economics-institutions"),OWL.imports,URIRef(D+"labour-economics-le3")) in graphs["labour-economics-institutions"]

def test_terms_have_definition_and_label(graphs):
    for name,g in graphs.items():
        for kind in (OWL.Class,OWL.ObjectProperty):
            for term in g.subjects(RDF.type,kind):
                assert (term,RDFS.label,None) in g,(name,term)
                assert (term,RDFS.comment,None) in g,(name,term)

def test_no_le4_duplicate_identifiers(graphs):
    seen=set()
    for name,g in graphs.items():
        for kind in (OWL.Class,OWL.ObjectProperty):
            for term in g.subjects(RDF.type,kind):
                assert term not in seen, (name,term)
                seen.add(term)

def test_no_le4_collision_with_earlier_modules(graphs):
    prior=set()
    for name in OLD:
        path=BASE/(name+".ttl")
        if path.exists():
            g=Graph().parse(path,format="turtle")
            for kind in (OWL.Class, OWL.ObjectProperty):prior.update(g.subjects(RDF.type,kind))
    assert prior
    for name,g in graphs.items():
        assert not prior.intersection(set(g.subjects(RDF.type,OWL.Class)) | set(g.subjects(RDF.type,OWL.ObjectProperty))),name

def test_all_le4_imports_resolve_inside_local_domain(graphs):
    existing={p.stem for p in BASE.glob("*.ttl")}
    for name,g in graphs.items():
        for target in g.objects(URIRef(D+name),OWL.imports):
            if str(target).startswith(D):
                assert str(target)[len(D):] in existing,(name,target)

def test_no_global_market_or_policy_truth_axioms(graphs):
    g=Graph()
    for x in graphs.values():g+=x
    for term in (E.LabourDiscriminationHypothesis,E.LabourPolicyInterventionDescription,
                 E.LabourTechnologyEffectHypothesis,E.LabourReallocationMechanismSpecification):
        assert (term,OWL.equivalentClass,None) not in g
        assert (term,RDFS.subClassOf,E.LabourWorkActivity) not in g

def test_gap_does_not_become_discrimination(graphs):
    g=graphs["labour-economics-inequality"]
    assert (E.LabourDisparityObservation,OWL.disjointWith,E.LabourDiscriminationHypothesis) in g
    assert (E.LabourDisparityObservation,RDFS.subClassOf,E.LabourDiscriminationHypothesis) not in g

def test_mobility_intention_is_not_a_move(graphs):
    g=graphs["labour-economics-mobility"]
    assert (E.LabourMobilityDecisionSpecification,OWL.disjointWith,E.LabourMobilityEpisode) in g
    assert (E.LabourMigrationEpisode,RDFS.subClassOf,E.LabourMobilityEpisode) in g

def test_technology_description_is_not_adoption(graphs):
    g=graphs["labour-economics-technology"]
    assert (E.LabourTechnologyDescription,OWL.disjointWith,E.LabourTechnologyAdoptionEpisode) in g

def test_task_exposure_property_chain_shape(graphs):
    g=graphs["labour-economics-technology"]
    chain=g.value(E.labourExposureEngagement,OWL.propertyChainAxiom)
    assert chain is not None
    assert list(Collection(g,chain))==[E.labourTechnologyAffectedTask,E.labourTaskAssociatedEngagement]

def test_property_chain_positive_and_negative_competencies(graphs):
    # Pure structural entailment of the OWL 2 property chain, independently checked.
    # No unsupported causality or realised unemployment is derived from the chain.
    tech=graphs["labour-economics-technology"]
    chain=tech.value(E.labourExposureEngagement,OWL.propertyChainAxiom)
    p,q=list(Collection(tech,chain))
    data=Graph(); ex=Namespace("https://example.org/le4/")
    data.add((ex.assessment,p,ex.task));data.add((ex.task,q,ex.engagement))
    data.add((ex.other,p,ex.different_task))
    inferred={(s,E.labourExposureEngagement,o) for s,_,mid in data.triples((None,p,None))
              for _,__,o in data.triples((mid,q,None))}
    assert (ex.assessment,E.labourExposureEngagement,ex.engagement) in inferred
    assert not any(s==ex.other for s,_,_ in inferred)
    assert (ex.engagement,RDF.type,E.UnemploymentStatusAssessment) not in inferred
    assert (ex.engagement,RDF.type,E.LabourTechnologyAdoptionEpisode) not in inferred

def test_cross_domain_bridge_does_not_assert_truth(graphs):
    g=graphs["labour-economics-structural-change"]
    assert (E.labourCrossDomainWarrant,RDFS.range,E.Proposition) in g
    assert (E.labourCrossDomainTargetClaim,RDFS.range,E.Proposition) in g
    assert (E.labourCrossDomainSourceClaim,RDFS.range,E.Proposition) in g
    assert not list(g.triples((E.labourCrossDomainSourceClaim,OWL.propertyChainAxiom,None)))

def test_regulatory_status_is_interpretation(graphs):
    g=graphs["labour-economics-institutions"]
    assert (E.labourRegulatoryClaim,RDFS.range,E.Proposition) in g
    assert (E.LabourRegulatoryInterpretation,OWL.disjointWith,E.LabourWorkActivity) in g
    assert (E.labourCoverageRule,RDFS.range,E.InstitutionalRule) in g

def test_observation_is_distinct_from_counterfactual_scenario(graphs):
    g=graphs["labour-economics-structural-change"]
    assert (E.LabourStructuralPolicyScenario,OWL.disjointWith,E.LabourWorkActivity) in g
    assert (E.labourStructuralObservationClaim,RDFS.range,E.Proposition) in g

def test_all_new_properties_have_domains_and_ranges(graphs):
    for name,g in graphs.items():
        for prop in g.subjects(RDF.type,OWL.ObjectProperty):
            assert (prop,RDFS.domain,None) in g,(name,prop)
            assert (prop,RDFS.range,None) in g,(name,prop)
