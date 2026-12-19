"""IEF5 conservative ontological regression and adversarial scenarios."""
from rdflib import Graph, Literal
from rdflib.namespace import RDF, RDFS, OWL, SH
from scripts.ief5_competency import E, H, ROOT, TBOX, DATA, SHAPES, closure, two_step_candidates, assess


def read():
    return Graph().parse(ROOT/TBOX, format='turtle'), Graph().parse(ROOT/DATA, format='turtle')



import pytest


@pytest.fixture(scope='module')
def baseline_graphs():
    """Parse immutable source inputs once for this competency suite."""
    return read()


@pytest.fixture
def graphs(baseline_graphs):
    """Each test receives isolated graphs; adversarial mutations never leak."""
    schema, data = baseline_graphs
    schema_copy, data_copy = Graph(), Graph()
    schema_copy += schema
    data_copy += data
    return schema_copy, data_copy


def test_no_global_equality_chains_or_invented_instances(graphs):
    schema, _ = graphs
    for p in (OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs, OWL.propertyChainAxiom, OWL.inverseOf):
        assert not list(schema.triples((None, p, None)))
    assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))


def test_evaluation_contract():
    r=assess()
    assert r['status']=='passed', r['failures']
    assert r['expected_checks'] == 9
    assert r['forbidden_checks'] == 10
    assert r['input_unchanged']


def test_nonfinancial_case_reuses_structure_without_financial_flow(graphs):
    schema, data=graphs
    c=closure(schema,data)
    assert (H.cl1,RDF.type,E.InternationalFinancialFlowDescription) not in c
    assert (H.cl1,RDF.type,E.InformationContent) in c
    assert (H.cl1,RDF.type,E.ScopedNetworkLinkDescription) in c
    assert (H.cl1,RDF.type,E.InternationalEconomicRelationDescription) not in c
    assert (H.careView,RDF.type,E.ScopedNetworkViewDescription) in c
    assert (H.careView,RDF.type,E.FinancialNetworkSnapshot) not in c


def test_sources_and_risk_claims_not_facts(graphs):
    schema, data=graphs
    c=closure(schema,data)
    assert (H.funding,RDF.type,E.PaymentActivity) not in c
    assert (H.l1,RDF.type,E.FinancialNetworkStressTransmissionHypothesis) not in c
    assert (H.mismatch,E.applicationPremise,H.premise) not in c


def test_two_independent_views(graphs):
    _,data=graphs
    results=two_step_candidates(data)
    assert len(results)==2
    assert {x['view'] for x in results}=={str(H.view),str(H.careView)}


def test_path_is_direction_sensitive(graphs):
    _,data=graphs
    data.set((H.l2,E.scopedNetworkLinkDescriptionFrom,H.other))
    r=two_step_candidates(data)
    assert len(r)==1 and r[0]['view']==str(H.careView)


def test_missing_premise_fails_closed(graphs):
    _,data=graphs
    data.remove((H.l2,E.scopedNetworkLinkDescriptionTo,H.fundC))
    assert len(two_step_candidates(data))==1


def test_context_leak_prevented(graphs):
    _,data=graphs
    data.set((H.l2,E.scopedNetworkLinkDescriptionContext,H.careCtx))
    assert len(two_step_candidates(data))==1


def test_ambiguous_direction_fails_closed(graphs):
    _,data=graphs
    data.add((H.l2,E.scopedNetworkLinkDescriptionFrom,H.alternativeOrigin))
    assert len(two_step_candidates(data))==1


def test_ambiguous_view_context_fails_closed(graphs):
    _,data=graphs
    data.add((H.view,E.scopedNetworkViewDescriptionContext,H.careCtx))
    assert len(two_step_candidates(data))==1


def test_reversed_order_is_not_inferred(graphs):
    _,data=graphs
    rs=two_step_candidates(data)
    assert not any(x['origin']==str(H.fundC) and x['destination']==str(H.bankA) for x in rs)


def test_no_world_links_written(graphs):
    _,data=graphs
    before=set(data)
    two_step_candidates(data)
    assert before==set(data)


def test_soft_shacl_review_targets_new_classes(graphs):
    schema,_=graphs
    shapes=Graph().parse(ROOT/SHAPES,format='turtle')
    assert len(list(shapes.subjects(RDF.type,SH.NodeShape)))==3
    classes=set(schema.subjects(RDF.type,OWL.Class))
    for shape in shapes.subjects(RDF.type,SH.NodeShape):
        assert shapes.value(shape,SH.severity)==SH.Warning
        assert shapes.value(shape,SH.targetClass) in classes
