"""IEF2 targeted ontology and adversarial pattern checks; no claims of empirical truth."""
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, OWL
from scripts.ief2_competency import ROOT, MODULE, BASE, SHAPES, DATA, BRIDGE, E, X, assess
from scripts.ief1_competency import closure, review_warnings, SH
from scripts.g5_structural_generalisation import evaluate, G5

SCHEMA = Graph().parse(ROOT / MODULE, format='turtle')
SHAPES_G = Graph().parse(ROOT / SHAPES,format='turtle')
DATA_G = Graph().parse(ROOT / DATA,format='turtle')


def test_ontology_iri_import_and_version():
    ids=list(SCHEMA.subjects(RDF.type,OWL.Ontology))
    assert len(ids)==1
    assert str(ids[0]).endswith('/trade-production-networks')
    assert list(SCHEMA.objects(ids[0],OWL.imports))==[E['ontology/domains/international-economics-finance/international-relations-foundations']]
    assert len(list(SCHEMA.objects(ids[0],OWL.versionIRI)))==1


def test_every_new_term_documented():
    for kind in [OWL.Class,OWL.ObjectProperty]:
        terms=set(SCHEMA.subjects(RDF.type,kind))
        assert terms
        for term in terms:
            assert str(term).startswith(str(E))
            assert SCHEMA.value(term,RDFS.label)
            assert SCHEMA.value(term,RDFS.comment)


def test_no_hard_coded_trade_model_or_real_world_instances():
    for p in [OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,OWL.propertyChainAxiom,OWL.inverseOf,OWL.hasKey]:
        assert not list(SCHEMA.triples((None,p,None)))
    assert not list(SCHEMA.triples((None,RDF.type,OWL.NamedIndividual)))


def test_schema_declaration_minimal_and_domains():
    assert len(set(SCHEMA.subjects(RDF.type,OWL.Class)))==7
    assert len(set(SCHEMA.subjects(RDF.type,OWL.ObjectProperty)))==18


def test_ief2_rdfs_entailments():
    result=assess(ROOT)
    assert result['status']=='passed', result['failures']
    assert result['positive_checks']==11
    assert result['forbidden_checks']==10


def test_input_data_not_mutated():
    before=set(DATA_G)
    schema=Graph().parse(ROOT/BASE,format='turtle')
    schema+=SCHEMA
    expanded=closure(schema,DATA_G)
    assert set(DATA_G)==before
    assert len(expanded)>len(DATA_G)


def test_nonfinancial_reuse_without_financial_reclassification():
    expanded=closure(SCHEMA, DATA_G)
    assert (X.careNetwork,RDF.type,E.ProductionStructureDescription) in expanded
    assert (X.careNetwork,RDF.type,E.InternationalTradeFlowDescription) not in expanded
    assert (X.careStage,RDF.type,E.EconomicAgent) not in expanded


def test_direction_not_reversed_or_made_transitive():
    expanded=closure(SCHEMA, DATA_G)
    assert (X.dependency,E.iefDependencyUpstream,X.stage1) in expanded
    assert (X.dependency,E.iefDependencyUpstream,X.stage2) not in expanded
    assert (X.stage1,E.iefDependencyDownstream,X.stage2) not in expanded
    assert (X.stage1,X.causes,X.stage2) not in expanded


def test_comparative_advantage_not_inferred_from_item_identity():
    expanded=closure(SCHEMA, DATA_G)
    assert (X.comparison,E.iefComparisonItem,X.areaA) in expanded
    assert (X.comparison,E.iefRelatedProposition,X.comparativeAdvantageEstablished) not in expanded
    assert (X.assessment,RDF.type,E.ScientificResult) not in expanded


def test_optional_shacl_warnings_available_without_closed_world_axioms():
    assert len(set(SHAPES_G.subjects(RDF.type,SH.NodeShape)))==3
    assert review_warnings(SHAPES_G, DATA_G)==[]
    bad=Graph();bad.add((X.unknownDependency,RDF.type,E.ProductionDependencyDescription))
    assert len(review_warnings(SHAPES_G,bad))==2
    assert all(SHAPES_G.value(sh,SH.severity)==SH.Warning for sh in SHAPES_G.subjects(RDF.type,SH.NodeShape))


def test_g5_proposes_for_trade_and_health_without_asserting_world_facts():
    g=Graph().parse(ROOT/BRIDGE,format='turtle'); before=set(g)
    out=evaluate(g)
    assert len(out['candidate_conclusions'])==2
    assert out['conditional_results']==[]
    assert out['derived_world_facts'] is False
    assert set(g)==before


def test_g5_missing_dependency_edge_blocks_only_corresponding_candidate():
    g=Graph().parse(ROOT/BRIDGE,format='turtle')
    g.remove((X.fact4,G5.factApplication,X.app))
    out=evaluate(g)
    assert len(out['candidate_conclusions'])==1
    assert out['candidate_conclusions'][0]['subject']['iri']==str(X.stage1)


def test_g5_no_cross_context_leakage():
    g=Graph().parse(ROOT/BRIDGE,format='turtle')
    g.remove((X.fact4,G5.factApplication,X.app))
    g.add((X.fact4,G5.factApplication,X.otherApp))
    out=evaluate(g)
    assert len(out['candidate_conclusions'])==1


def test_g5_unchallenged_proposal_still_does_not_become_accepted():
    g=Graph().parse(ROOT/BRIDGE,format='turtle')
    g.set((X.ruleApplication,G5.status,Literal('adopted')))
    out=evaluate(g)
    assert not out['conditional_results']
    assert out['rejected_applications']


def test_schema_no_undocumented_opaque_owl_restrictions():
    assert not list(SCHEMA.triples((None,RDF.type,OWL.Restriction)))


def test_missing_outcome_not_equated_with_false():
    g=closure(SCHEMA,DATA_G)
    assert (X.stage1,RDF.type,E.ProductionActivity) not in g
    assert (X.stage1,RDF.type,OWL.Nothing) not in g
