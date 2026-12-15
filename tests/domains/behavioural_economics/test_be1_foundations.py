"""BE1 standalone structural and epistemic non-entailment regression (pytest)."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL

E = Namespace('https://w3id.org/effo/')
MODULE = 'https://w3id.org/effo/ontology/domains/behavioural-economics-foundations'
FILE = Path(__file__).resolve().parents[3] / 'ontology/domains/behavioural-economics/behavioural-economics-foundations.ttl'

@pytest.fixture(scope='module')
def graph():
    g=Graph(); g.parse(FILE, format='turtle'); return g

def test_module_parse_and_import(graph):
    from rdflib import URIRef
    assert (URIRef(MODULE), RDF.type, OWL.Ontology) in graph
    assert (URIRef(MODULE), OWL.imports, URIRef('https://w3id.org/effo/ontology/core/decisions')) in graph

@pytest.mark.parametrize('child,parent', [
    ('BehaviouralExplanationRecord','EconomicMechanismRecord'),
    ('ChoiceEnvironmentSpecification','InformationContent'),
    ('BehaviouralModelComparison','InformationContent'),
])
def test_reuse_existing_superclasses(graph, child, parent):
    assert (E[child], RDFS.subClassOf, E[parent]) in graph

@pytest.mark.parametrize('term,domain,range_', [
    ('explainsChoiceRecord','BehaviouralExplanationRecord','ObservedChoiceRecord'),
    ('describesDecisionSituation','ChoiceEnvironmentSpecification','DecisionSituation'),
    ('describesPresentationClaim','ChoiceEnvironmentSpecification','Proposition'),
    ('comparisonModel','BehaviouralModelComparison','ModelSpecification'),
    ('comparisonChoiceRecord','BehaviouralModelComparison','ObservedChoiceRecord'),
    ('comparisonQuestion','BehaviouralModelComparison','Proposition'),
])
def test_scoped_properties(graph,term,domain,range_):
    assert (E[term], RDF.type, OWL.ObjectProperty) in graph
    assert (E[term], RDFS.domain, E[domain]) in graph
    assert (E[term], RDFS.range, E[range_]) in graph

def test_no_unqualified_explanation_entailment(graph):
    # Positive structural metadata must not encode direct promotion to established truth.
    forbidden = {OWL.equivalentClass, OWL.propertyChainAxiom, OWL.hasKey,
                 OWL.disjointUnionOf}
    assert not any(p in forbidden for _,p,_ in graph)
    assert not list(graph.triples((None, RDF.type, OWL.FunctionalProperty)))
    assert not list(graph.triples((None, RDF.type, OWL.InverseFunctionalProperty)))
    assert not list(graph.triples((None, RDF.type, OWL.TransitiveProperty)))

def test_unseen_candidate_compatible_with_two_accounts(graph):
    # New observation, two conflicting interpretations, no automatic endorsement.
    from rdflib import URIRef
    g=Graph(); g += graph
    obs=URIRef('urn:be1:previously-unseen-choice')
    a=URIRef('urn:be1:novel-explanation-a')
    b=URIRef('urn:be1:novel-explanation-b')
    for x in (a,b):
        g.add((x,RDF.type,E.BehaviouralExplanationRecord))
        g.add((x,E.explainsChoiceRecord,obs))
    assert len(list(g.subjects(E.explainsChoiceRecord,obs)))==2
    assert (obs,RDF.type,E.ObservedChoiceRecord) not in g  # no materialised inference by parsing
    assert not list(g.triples((obs,E.mechanismClaim,None)))
