"""Authored acceptance and adverse-case tests, not independent scientific evaluation."""
from pathlib import Path
from rdflib import Graph, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
from scripts.ief6_competency import ROOT,E,H,TBOX,DATA,SHAPES,assess,evaluate,schema_closure


def load():
    return Graph().parse(ROOT/TBOX,format='turtle'), Graph().parse(ROOT/DATA,format='turtle')

def test_ontology_identity_and_ief5_import():
    schema,_=load();ids=set(schema.subjects(RDF.type,OWL.Ontology))
    assert len(ids)==1
    o=next(iter(ids))
    assert str(o).endswith('/international-crises-integration')
    assert list(schema.objects(o,OWL.imports))==[E['ontology/domains/international-economics-finance/international-financial-markets-exposures']]
    assert len(list(schema.objects(o,OWL.versionIRI)))==1

def test_all_terms_documented():
    schema,_=load()
    assert len(set(schema.subjects(RDF.type,OWL.Class)))==8
    assert len(set(schema.subjects(RDF.type,OWL.ObjectProperty)))==25
    for typ in (OWL.Class,OWL.ObjectProperty):
        for t in set(schema.subjects(RDF.type,typ)):
            assert schema.value(t,RDFS.label) and schema.value(t,RDFS.comment)

def test_no_universal_causal_ontology_axioms():
    schema,_=load()
    for pred in [OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.inverseOf]:
        assert not list(schema.triples((None,pred,None)))
    assert not list(schema.subjects(RDF.type,OWL.NamedIndividual))

def test_selected_semantic_entailments_and_forbidden():
    assert assess()['status']=='passed',assess()
    assert assess()['positive_checks']==6 and assess()['forbidden_checks']==8

def test_two_domain_generalisation_no_world_facts():
    _,g=load();original=set(g)
    result=evaluate(g)
    assert len(result['candidate_paths'])==2
    assert {x['scenario'] for x in result['candidate_paths']}=={str(H.finance),str(H.care)}
    assert result['world_facts_derived'] is False and set(g)==original

def test_ablation_blocks_financial_candidate():
    _,g=load();g.remove((H.fin2,E.ief5LinkTo,H.fund))
    result=evaluate(g)
    assert len(result['candidate_paths'])==1
    assert result['candidate_paths'][0]['scenario']==str(H.care)

def test_reversed_path_blocks_candidate():
    _,g=load();g.set((H.fin2,E.ief5LinkFrom,H.other))
    assert len(evaluate(g)['candidate_paths'])==1

def test_context_isolation_blocks_candidate():
    _,g=load();g.set((H.fin2,E.ief5LinkContext,H.careContext))
    assert len(evaluate(g)['candidate_paths'])==1

def test_view_scope_isolation_blocks_candidate():
    _,g=load();g.set((H.finance,E.ief6ScenarioView,H.careView))
    r=evaluate(g)
    assert len(r['candidate_paths'])==1
    assert any(x['scenario']==str(H.finance) for x in r['rejected_scenarios'])

def test_unknown_model_fails_closed():
    _,g=load();g.remove((H.finance,E.ief6ScenarioModel,H.financeModel))
    r=evaluate(g)
    assert len(r['candidate_paths'])==1
    assert r['rejected_scenarios']

def test_ambiguous_context_fails_closed():
    _,g=load();g.add((H.finance,E.ief6ScenarioContext,H.careContext))
    assert len(evaluate(g)['candidate_paths'])==1

def test_missing_intervention_does_not_affect_structural_candidate():
    _,g=load();g.remove((H.finance,E.ief6ScenarioIntervention,H.facility))
    assert len(evaluate(g)['candidate_paths'])==2

def test_proposed_policy_is_not_verified_success():
    schema,g=load();c=schema_closure(schema,g)
    assert (H.facility,RDF.type,E.PolicyInterventionDescription) in c
    assert (H.facility,RDF.type,E.EconomicActivity) not in c
    assert (H.policyEffect,RDF.type,E.ScientificResult) not in c

def test_no_cross_domain_financial_classification():
    schema,g=load();c=schema_closure(schema,g)
    assert (H.care,RDF.type,E.InternationalCrisisAssessment) not in c
    assert (H.careView,RDF.type,E.InternationalFinancialNetworkView) not in c

def test_shacl_warnings_soft_and_bounded():
    schema,_=load()
    shapes=Graph().parse(ROOT/SHAPES,format='turtle')
    classes=set(schema.subjects(RDF.type,OWL.Class))
    nodes=set(shapes.subjects(RDF.type,SH.NodeShape))
    assert len(nodes)==3
    for n in nodes:
        assert shapes.value(n,SH.severity)==SH.Warning
        assert shapes.value(n,SH.targetClass) in classes

def test_ambiguous_link_direction_fails_closed():
    _,g=load();g.add((H.fin2,E.ief5LinkFrom,H.other))
    assert len(evaluate(g)['candidate_paths'])==1

def test_input_graph_not_changed_when_rejected():
    _,g=load();g.remove((H.finance,E.ief6ScenarioView,H.financeView))
    before=set(g);evaluate(g)
    assert before==set(g)

def test_integration_same_existing_ief5_matcher():
    from scripts.ief5_competency import two_step_candidates
    _,g=load()
    underlying=two_step_candidates(g)
    out=evaluate(g)
    assert len(underlying)==2 and len(out['candidate_paths'])==2
    assert {x['view'] for x in underlying}=={x['view'] for x in out['candidate_paths']}
