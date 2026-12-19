"""Authored acceptance and adverse-case tests, not independent scientific evaluation."""
from pathlib import Path
from rdflib import Graph, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
from scripts.ief6_competency import ROOT,E,H,TBOX,DATA,SHAPES,assess,evaluate,schema_closure


def load():
    return Graph().parse(ROOT/TBOX,format='turtle'), Graph().parse(ROOT/DATA,format='turtle')


import pytest


@pytest.fixture(scope='module')
def baseline_graphs():
    """Parse immutable source inputs once for this competency suite."""
    return load()


@pytest.fixture
def graphs(baseline_graphs):
    """Each test receives isolated graphs; adversarial mutations never leak."""
    schema, data = baseline_graphs
    schema_copy, data_copy = Graph(), Graph()
    schema_copy += schema
    data_copy += data
    return schema_copy, data_copy


def test_selected_semantic_entailments_and_forbidden():
    result = assess()
    assert result['status']=='passed', result
    assert result['positive_checks']==6 and result['forbidden_checks']==8

def test_two_domain_generalisation_no_world_facts(graphs):
    _,g=graphs;original=set(g)
    result=evaluate(g)
    assert len(result['candidate_paths'])==2
    assert {x['scenario'] for x in result['candidate_paths']}=={str(H.finance),str(H.care)}
    assert result['world_facts_derived'] is False and set(g)==original

def test_ablation_blocks_financial_candidate(graphs):
    _,g=graphs;g.remove((H.fin2,E.scopedNetworkLinkDescriptionTo,H.fund))
    result=evaluate(g)
    assert len(result['candidate_paths'])==1
    assert result['candidate_paths'][0]['scenario']==str(H.care)

def test_reversed_path_blocks_candidate(graphs):
    _,g=graphs;g.set((H.fin2,E.scopedNetworkLinkDescriptionFrom,H.other))
    assert len(evaluate(g)['candidate_paths'])==1

def test_context_isolation_blocks_candidate(graphs):
    _,g=graphs;g.set((H.fin2,E.scopedNetworkLinkDescriptionContext,H.careContext))
    assert len(evaluate(g)['candidate_paths'])==1

def test_view_scope_isolation_blocks_candidate(graphs):
    _,g=graphs;g.set((H.finance,E.interdisciplinaryScenarioDescriptionView,H.careView))
    r=evaluate(g)
    assert len(r['candidate_paths'])==1
    assert any(x['scenario']==str(H.finance) for x in r['rejected_scenarios'])

def test_unknown_model_fails_closed(graphs):
    _,g=graphs;g.remove((H.finance,E.interdisciplinaryScenarioDescriptionModel,H.financeModel))
    r=evaluate(g)
    assert len(r['candidate_paths'])==1
    assert r['rejected_scenarios']

def test_ambiguous_context_fails_closed(graphs):
    _,g=graphs;g.add((H.finance,E.interdisciplinaryScenarioDescriptionContext,H.careContext))
    assert len(evaluate(g)['candidate_paths'])==1

def test_missing_intervention_does_not_affect_structural_candidate(graphs):
    _,g=graphs;g.remove((H.finance,E.interdisciplinaryScenarioDescriptionIntervention,H.facility))
    assert len(evaluate(g)['candidate_paths'])==2

def test_proposed_policy_is_not_verified_success(graphs):
    schema,g=graphs;c=schema_closure(schema,g)
    assert (H.facility,RDF.type,E.PolicyInterventionDescription) in c
    assert (H.facility,RDF.type,E.EconomicActivity) not in c
    assert (H.policyEffect,RDF.type,E.ScientificResult) not in c

def test_no_cross_domain_financial_classification(graphs):
    schema,g=graphs;c=schema_closure(schema,g)
    assert (H.care,RDF.type,E.InternationalCrisisAssessment) not in c
    assert (H.careView,RDF.type,E.ScopedNetworkViewDescription) in c
    assert (H.careView,RDF.type,E.FinancialNetworkSnapshot) not in c

def test_shacl_warnings_soft_and_bounded(graphs):
    schema,_=graphs
    shapes=Graph().parse(ROOT/SHAPES,format='turtle')
    classes=set(schema.subjects(RDF.type,OWL.Class))
    nodes=set(shapes.subjects(RDF.type,SH.NodeShape))
    assert len(nodes)==3
    for n in nodes:
        assert shapes.value(n,SH.severity)==SH.Warning
        assert shapes.value(n,SH.targetClass) in classes

def test_ambiguous_link_direction_fails_closed(graphs):
    _,g=graphs;g.add((H.fin2,E.scopedNetworkLinkDescriptionFrom,H.other))
    assert len(evaluate(g)['candidate_paths'])==1

def test_input_graph_not_changed_when_rejected(graphs):
    _,g=graphs;g.remove((H.finance,E.interdisciplinaryScenarioDescriptionView,H.financeView))
    before=set(g);evaluate(g)
    assert before==set(g)

def test_integration_same_existing_ief5_matcher(graphs):
    from scripts.ief5_competency import two_step_candidates
    _,g=graphs
    underlying=two_step_candidates(g)
    out=evaluate(g)
    assert len(underlying)==2 and len(out['candidate_paths'])==2
    assert {x['view'] for x in underlying}=={x['view'] for x in out['candidate_paths']}
