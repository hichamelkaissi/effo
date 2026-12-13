"""IEF4 conservative competency suite: synthetic fixtures, not market evidence."""
from pathlib import Path
from decimal import Decimal
from rdflib import Graph, Literal
from rdflib.namespace import RDF, RDFS, OWL
from scripts.ief4_competency import E,H,ROOT,TBOX,FIXTURE,SHAPES,assess,quotation,conditional_assessment,ordered_path,lightweight_closure

S=Graph().parse(ROOT/TBOX,format='turtle')
D=Graph().parse(ROOT/FIXTURE,format='turtle')

def copy_graph():
    g=Graph();g+=D;return g

def test_ontology_identity():
    ont=list(S.subjects(RDF.type,OWL.Ontology));assert len(ont)==1
    assert list(S.objects(ont[0],OWL.imports))==[E['ontology/domains/international-economics-finance/external-accounts-positions-valuation']]

def test_version_iri():
    ont=next(S.subjects(RDF.type,OWL.Ontology));assert len(list(S.objects(ont,OWL.versionIRI)))==1

def test_labelled_and_defined():
    for t in (*S.subjects(RDF.type,OWL.Class),*S.subjects(RDF.type,OWL.ObjectProperty),*S.subjects(RDF.type,OWL.DatatypeProperty)):
        assert S.value(t,RDFS.label) and S.value(t,RDFS.comment)

def test_no_global_equivalences_or_chains():
    for p in (OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,OWL.propertyChainAxiom,OWL.inverseOf):
        assert not list(S.triples((None,p,None)))

def test_no_world_facts_in_tbox():
    assert not list(S.triples((None,RDF.type,OWL.NamedIndividual)))

def test_rdfs_positive_and_negative_contract():
    assert assess()['status']=='passed'

def test_forward_is_not_transaction():
    g=lightweight_closure(S,D)
    assert (H.forward,RDF.type,E.ExchangeQuotationDescription) in g
    assert (H.forward,RDF.type,E.TransactionPriceRecord) not in g

def test_expected_is_not_forward():
    g=lightweight_closure(S,D)
    assert (H.expectation,RDF.type,E.ExchangeQuotationDescription) in g
    assert (H.expectation,RDF.type,E.ForwardExchangeQuotationDescription) not in g

def test_nonfinancial_ratio_is_not_trade_event():
    g=lightweight_closure(S,D)
    assert (H.nonFinancialQuote,RDF.type,E.InternationalTradeFlowDescription) not in g

def test_covered_parity_is_conditional():
    r=conditional_assessment(D,H.covered)
    assert r['status']=='evaluated_conditional' and r['zero_residual']
    assert r['market_fact'] is False

def test_uncovered_not_automatically_true():
    r=conditional_assessment(D,H.uncovered)
    assert r['zero_residual'] is False
    assert r['scientific_truth']=='not_assessed'

def test_missing_model_condition_abstains():
    g=copy_graph();g.remove((H.covered,E.ief4ModelCondition,None))
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_misordered_quote_direction_abstains():
    g=copy_graph();g.set((H.forward,E.ief4BaseUnit,H.B))
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_mismatched_quote_context_abstains():
    g=copy_graph();g.set((H.forward,E.ief4QuoteContext,H.otherContext))
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_mismatched_quote_time_abstains():
    g=copy_graph();g.set((H.forward,E.ief4QuoteTime,H.otherTime))
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_nonpositive_rate_abstains():
    g=copy_graph();g.set((H.forward,E.ief4NumericRate,Literal(Decimal(0))))
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_duplicate_rate_abstains():
    g=copy_graph();g.add((H.forward,E.ief4NumericRate,Literal(Decimal('3'))))
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_unknown_aggregate_rate_abstains():
    g=copy_graph();g.remove((H.covered,E.ief4ComparableRatio,None))
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_ppp_requires_comparable_basket():
    g=copy_graph();g.set((H.priceParity,E.ief4ModelCondition,Literal('different-baskets')))
    assert conditional_assessment(g,H.priceParity)['status']=='not_evaluable'

def test_ordered_closed_path_is_hypothetical():
    r=ordered_path(D,[H.leg1,H.leg2,H.leg3],context=H.context,time=H.time)
    assert r['path_factor']=='1.02' and r['closed_cycle']
    assert not r['executable_arbitrage'] and not r['market_fact']

def test_broken_direction_path_abstains():
    assert ordered_path(D,[H.leg2,H.leg1,H.leg3],context=H.context,time=H.time)['status']=='not_evaluable'

def test_unordered_rdf_path_alone_abstains():
    assert conditional_assessment(D,H.path)['status']=='not_evaluable'

def test_temporary_tenor_mismatch_abstains():
    g=copy_graph();g.set((H.forward,E.ief4SettlementHorizon,Literal('two-period')))
    assert quotation(g,H.forward)['horizon']=='two-period'
    assert conditional_assessment(g,H.covered)['status']=='not_evaluable'

def test_graph_is_unchanged():
    g=copy_graph();b=set(g)
    conditional_assessment(g,H.covered);ordered_path(g,[H.leg1,H.leg2,H.leg3],context=H.context,time=H.time)
    assert set(g)==b

def test_shapes_parse():
    g=Graph().parse(ROOT/SHAPES,format='turtle')
    from rdflib import Namespace
    SH=Namespace('http://www.w3.org/ns/shacl#')
    assert len(set(g.subjects(RDF.type,SH.NodeShape)))==2
    assert set(g.objects(None,SH.severity))=={SH.Warning}
