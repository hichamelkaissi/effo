"""Prevent undefined agent types or conflation of actual participants and model agents."""
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL
from tests.domains.microeconomics.test_domain_microeconomics_uncertainty import conforms as uncertainty_conforms, graph as load_graph
from tests.domains.microeconomics.test_domain_microeconomics_general_equilibrium import conforms as equilibrium_conforms
ROOT = Path(__file__).resolve().parents[3]
E = Namespace("https://w3id.org/effo/")
U = Namespace("https://w3id.org/effo/fixture/domains/micro/uncertainty/")
G = Namespace("https://w3id.org/effo/fixture/domains/micro/ge/")
UFILE = ROOT / "tests/fixtures/domains/microeconomics_uncertainty_positive.ttl"
GFILE = ROOT / "tests/fixtures/domains/microeconomics_general_equilibrium_positive.ttl"

def test_ranges_reference_declared_distinct_core_classes():
    core=load_graph(ROOT/"ontology/core/agents.ttl")
    assert (E.EconomicAgent,OWL.disjointWith,E.ModelAgentRepresentation) in core
    for file, actual, modeled in [
        ("microeconomics-uncertainty.ttl", E.uncertaintyBeliefAgent, E.uncertaintyBeliefModelAgent),
        ("microeconomics-general-equilibrium.ttl", E.economyAgentSpecificationIdentity, E.economyAgentSpecificationModelAgentIdentity),
    ]:
        g=load_graph(ROOT/"ontology/domains/microeconomics"/file)
        assert (actual,RDFS.range,E.EconomicAgent) in g
        assert (modeled,RDFS.range,E.ModelAgentRepresentation) in g
        assert (actual,RDFS.range,E.Agent) not in g

def test_uncertainty_actual_and_model_subjects():
    g=load_graph(UFILE)
    assert uncertainty_conforms(g)
    assert (U.agent,RDF.type,E.EconomicAgent) in g
    assert (U.representativeHousehold,RDF.type,E.ModelAgentRepresentation) in g
    assert (U.representativeBeliefs,E.uncertaintyBeliefModelAgent,U.representativeHousehold) in g

@pytest.mark.parametrize("case",["missing","both","wrong-type","model-mismatch"])
def test_uncertainty_negative_attributions(case):
    g=load_graph(UFILE)
    if case=='missing':
        g.remove((U.beliefs,E.uncertaintyBeliefAgent,U.agent))
    elif case=='both':
        g.add((U.beliefs,E.uncertaintyBeliefModelAgent,U.representativeHousehold))
    elif case=='wrong-type':
        g.remove((U.beliefs,E.uncertaintyBeliefAgent,U.agent))
        g.add((U.beliefs,E.uncertaintyBeliefAgent,U.representativeHousehold))
    else:
        g.remove((U.representativeHousehold,E.representedInSpecification,U.euModel))
        g.add((U.representativeHousehold,E.representedInSpecification,U.ambiguousModel))
    assert not uncertainty_conforms(g)

def test_general_equilibrium_actual_and_model_subjects():
    g=load_graph(GFILE)
    assert equilibrium_conforms(g)
    assert (G.person,RDF.type,E.EconomicAgent) in g
    assert (G.representativeParticipant,E.economyAgentSpecificationModelAgentIdentity,G.representativeHousehold) in g

@pytest.mark.parametrize("case",["missing","both","wrong-type","model-mismatch"])
def test_general_equilibrium_negative_attributions(case):
    g=load_graph(GFILE)
    if case=='missing':
        g.remove((G.participant,E.economyAgentSpecificationIdentity,G.person))
    elif case=='both':
        g.add((G.participant,E.economyAgentSpecificationModelAgentIdentity,G.representativeHousehold))
    elif case=='wrong-type':
        g.remove((G.participant,E.economyAgentSpecificationIdentity,G.person))
        g.add((G.participant,E.economyAgentSpecificationIdentity,G.representativeHousehold))
    else:
        g.remove((G.representativeHousehold,E.representedInSpecification,G.model))
        g.add((G.representativeHousehold,E.representedInSpecification,G.countermodel))
    assert not equilibrium_conforms(g)
