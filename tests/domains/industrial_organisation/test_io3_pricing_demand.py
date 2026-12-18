from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef, BNode

E = Namespace('https://w3id.org/effo/')
BASE = 'https://w3id.org/effo/ontology/domains/'
HERE = Path(__file__).resolve()
ROOT = HERE.parents[3]
MODULE = ROOT / 'ontology/domains/industrial-organisation/industrial-organisation-pricing-demand.ttl'
IO1 = ROOT / 'ontology/domains/industrial-organisation/industrial-organisation-foundations.ttl'
IO2 = ROOT / 'ontology/domains/industrial-organisation/industrial-organisation-market-structure.ttl'

@pytest.fixture(scope='module')
def graph():
    g = Graph()
    g.parse(MODULE, format='turtle')
    return g

@pytest.fixture(scope='module')
def closure():
    g = Graph()
    for p in [IO1, IO2, MODULE]:
        g.parse(p, format='turtle')
    return g

def declared(g,kind):
    return {str(s) for s in g.subjects(RDF.type,kind) if str(s).startswith(str(E))}

@pytest.mark.parametrize('filename', [MODULE, IO1, IO2])
def test_required_files_exist(filename):
    assert filename.is_file(), str(filename)

def test_new_vocabulary_count(graph):
    assert len(declared(graph,OWL.Class)) == 9
    assert len(declared(graph,OWL.ObjectProperty)) == 32
    assert len(declared(graph,OWL.DatatypeProperty)) == 0

def test_metadata_and_import(graph):
    ontology=URIRef(BASE+'industrial-organisation-pricing-demand')
    assert (ontology,RDF.type,OWL.Ontology) in graph
    assert (ontology,OWL.imports,URIRef(BASE+'industrial-organisation-market-structure')) in graph
    assert (ontology,OWL.versionIRI,migrated_version(ROOT, BASE+'industrial-organisation-pricing-demand/0.1.0-alpha.1')) in graph

def test_every_new_term_documented_and_nontrivial(graph):
    for kind in (OWL.Class,OWL.ObjectProperty):
        for item in graph.subjects(RDF.type,kind):
            if not str(item).startswith(str(E)):
                continue
            labels=list(graph.objects(item,RDFS.label))
            descriptions=list(graph.objects(item,RDFS.comment))
            assert labels and all(x.language == 'en' for x in labels)
            assert descriptions and min(len(str(x)) for x in descriptions)>28

def test_new_properties_have_explicit_domains_ranges(graph):
    for p in graph.subjects(RDF.type,OWL.ObjectProperty):
        assert len(list(graph.objects(p,RDFS.domain)))==1
        assert len(list(graph.objects(p,RDFS.range)))==1
        assert not list(graph.objects(p,OWL.propertyChainAxiom))

@pytest.mark.parametrize('term,parent',[
 ('PricingConductAccount','IndustrialConductAccount'),
 ('PricingScenarioComparison','CompetitionScenarioComparison'),
 ('DemandResponseAccount','EconomicMechanismRecord'),
 ('ConsumerSearchFrictionAccount','EconomicMechanismRecord'),
])
def test_reuse_existing_semantics(graph,term,parent):
    assert (E[term],RDFS.subClassOf,E[parent]) in graph

def test_no_unsupported_universal_axioms(graph):
    prohibited={OWL.disjointWith,OWL.equivalentClass,OWL.hasKey,OWL.FunctionalProperty,
                OWL.InverseFunctionalProperty,OWL.TransitiveProperty,OWL.SymmetricProperty,
                OWL.allValuesFrom,OWL.someValuesFrom,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality}
    assert not any(p in prohibited or o in prohibited for s,p,o in graph)
    assert not any(t in graph for t in ((E.substitutionAssessmentFrom,OWL.inverseOf,E.substitutionAssessmentTo),))

def test_no_shadowed_iri(closure,graph):
    for kind in (OWL.Class, OWL.ObjectProperty):
        declared_here=declared(graph,kind)
        for prior in (IO1,IO2):
            prior_graph=Graph().parse(prior,format='turtle')
            assert not (declared_here & declared(prior_graph,kind))

def test_ontology_resolves_class_property_dependencies(closure,graph):
    vocabulary = declared(closure,OWL.Class) | declared(closure,OWL.ObjectProperty)
    known_external={'InformationContent','EconomicMechanismRecord','ModelSpecification','Proposition',
                    'EconomicAgent','GameSpecification','EvidenceItem','Context','DecisionSituation',
                    'MarshallianDemandSpecification'}
    for term in graph.subjects(RDF.type,OWL.Class):
        for parent in graph.objects(term,RDFS.subClassOf):
            assert str(parent) in vocabulary or str(parent) in {str(E[x]) for x in known_external}
    for term in graph.subjects(RDF.type,OWL.ObjectProperty):
        for pred in (RDFS.domain,RDFS.range):
            for obj in graph.objects(term,pred):
                assert str(obj) in vocabulary or str(obj) in {str(E[x]) for x in known_external}

@pytest.mark.parametrize('example',[
 ('new-platform-zero-price','two-sided','quality','privacy'),
 ('municipal-water-service','regulated','reliability','distance'),
 ('algorithmic-auction','dynamic','latency','compatibility'),
 ('community-energy-pool','cooperative','access','reliability'),
])
def test_unseen_market_remains_multi_model_and_noncommittal(closure,example):
    market,mechanism,attribute_1,attribute_2=example
    g=Graph()
    for t in closure:
        g.add(t)
    n=Namespace('urn:case:'+market+':')
    for typ,obj in [('Offering',E.ProductOfferingSpecification),('Differentiation',E.ProductDifferentiationSpecification),
                    ('DemandA',E.DemandResponseAccount),('DemandB',E.DemandResponseAccount),
                    ('Pricing',E.PricingStrategySpecification),('ScopeA',E.MarketScopeAssessment),('ScopeB',E.MarketScopeAssessment),
                    ('Choice',E.PricingScenarioComparison),('Substitution',E.SubstitutionAssessment)]:
        g.add((n[typ],RDF.type,obj))
    g.add((n.Differentiation,E.productDifferentiationSpecificationOffering,n.Offering))
    g.add((n.DemandA,E.demandResponseAccountClaim,n['Claim-'+attribute_1]))
    g.add((n.DemandB,E.demandResponseAccountClaim,n['Claim-'+attribute_2]))
    g.add((n.Choice,E.pricingScenarioComparisonDemand,n.DemandA))
    g.add((n.Choice,E.pricingScenarioComparisonDemand,n.DemandB))
    g.add((n.Substitution,E.substitutionAssessmentFrom,n.Offering))
    g.add((n.Substitution,E.substitutionAssessmentTo,n['Alternative-'+mechanism]))
    assert len(set(g.objects(n.Choice,E.pricingScenarioComparisonDemand)))==2
    assert (n['Alternative-'+mechanism],E.substitutionAssessmentFrom,n.Offering) not in g
    assert (n.Pricing,RDF.type,E.MarketPowerAssessment) not in g
    assert (n.Pricing,RDF.type,E.ObservedChoiceRecord) not in g


def test_generic_subclass_entailment_without_promoting_claim_to_fact(closure):
    individual=URIRef('urn:io3:new-scheme')
    g=Graph()
    for t in closure: g.add(t)
    g.add((individual,RDF.type,E.PricingConductAccount))
    # Minimal, sound RDFS subclass forward chaining over actual graph axioms.
    subclasses={}
    for a,b in g.subject_objects(RDFS.subClassOf): subclasses.setdefault(a,set()).add(b)
    inferred=set([E.PricingConductAccount]); agenda=[E.PricingConductAccount]
    while agenda:
        for parent in subclasses.get(agenda.pop(),()):
            if parent not in inferred:inferred.add(parent);agenda.append(parent)
    assert E.IndustrialConductAccount in inferred
    assert E.EconomicMechanismRecord in inferred
    assert E.MarketPowerAssessment not in inferred
    assert E.ObservedChoiceRecord not in inferred


def test_property_ranges_do_not_imply_transaction_or_misconduct(graph):
    for candidate in ('pricingStrategySpecificationTerms','substitutionAssessmentClaim','consumerSearchFrictionAccountClaim'):
        assert (E[candidate],OWL.ObjectProperty,OWL.ObjectProperty) not in graph
    assert not any('noncompliance' in str(x).lower() for x in graph.objects(None,RDFS.comment))


def test_regulatory_provenance_is_non_normative(graph):
    ontology=URIRef(BASE+'industrial-organisation-pricing-demand')
    assert len(list(graph.objects(ontology,RDFS.seeAlso)))>=3
    assert not list(graph.objects(ontology,OWL.equivalentClass))


def test_full_repository_core_has_reused_terms():
    core=ROOT/'ontology/core/decisions.ttl'
    assert core.is_file(), f'Core module is missing: {core}'
    g=Graph().parse(core,format='turtle')
    assert (E.ObservedChoiceRecord,RDF.type,OWL.Class) in g
    assert (E.EconomicMechanismRecord,RDF.type,OWL.Class) in g
