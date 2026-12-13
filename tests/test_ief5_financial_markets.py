"""IEF5 conservative ontological regression and adversarial scenarios."""
from rdflib import Graph, Literal
from rdflib.namespace import RDF, RDFS, OWL, SH
from scripts.ief5_competency import E, H, ROOT, TBOX, DATA, SHAPES, closure, two_step_candidates, assess


def read():
    return Graph().parse(ROOT/TBOX, format='turtle'), Graph().parse(ROOT/DATA, format='turtle')


def test_ontology_and_exact_dependency():
    schema, _ = read()
    ids = list(schema.subjects(RDF.type, OWL.Ontology))
    assert len(ids) == 1
    assert list(schema.objects(ids[0], OWL.imports)) == [E['ontology/domains/international-economics-finance/exchange-rates-parity-arbitrage']]
    assert len(list(schema.objects(ids[0], OWL.versionIRI))) == 1


def test_new_terms_documented():
    schema, _ = read()
    for kind in (OWL.Class, OWL.ObjectProperty):
        terms = set(schema.subjects(RDF.type, kind))
        assert terms
        for t in terms:
            assert str(t).startswith(str(E))
            assert schema.value(t, RDFS.label)
            assert schema.value(t, RDFS.comment)


def test_no_global_equality_chains_or_invented_instances():
    schema, _ = read()
    for p in (OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs, OWL.propertyChainAxiom, OWL.inverseOf):
        assert not list(schema.triples((None, p, None)))
    assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))


def test_evaluation_contract():
    r=assess()
    assert r['status']=='passed', r['failures']
    assert r['expected_checks'] == 9
    assert r['forbidden_checks'] == 10
    assert r['input_unchanged']


def test_nonfinancial_case_reuses_structure_without_financial_flow():
    schema, data=read()
    c=closure(schema,data)
    assert (H.cl1,RDF.type,E.InternationalFinancialFlowDescription) not in c
    assert (H.cl1,RDF.type,E.InformationContent) in c
    assert (H.cl1,RDF.type,E.CrossBorderNetworkLinkDescription) not in c
    assert (H.careView,RDF.type,E.InternationalFinancialNetworkView) not in c


def test_sources_and_risk_claims_not_facts():
    schema, data=read()
    c=closure(schema,data)
    assert (H.funding,RDF.type,E.PaymentActivity) not in c
    assert (H.l1,RDF.type,E.FinancialNetworkStressTransmissionHypothesis) not in c
    assert (H.mismatch,E.applicationPremise,H.premise) not in c


def test_two_independent_views():
    _,data=read()
    results=two_step_candidates(data)
    assert len(results)==2
    assert {x['view'] for x in results}=={str(H.view),str(H.careView)}


def test_path_is_direction_sensitive():
    _,data=read()
    data.set((H.l2,E.ief5LinkFrom,H.other))
    r=two_step_candidates(data)
    assert len(r)==1 and r[0]['view']==str(H.careView)


def test_missing_premise_fails_closed():
    _,data=read()
    data.remove((H.l2,E.ief5LinkTo,H.fundC))
    assert len(two_step_candidates(data))==1


def test_context_leak_prevented():
    _,data=read()
    data.set((H.l2,E.ief5LinkContext,H.careCtx))
    assert len(two_step_candidates(data))==1


def test_ambiguous_direction_fails_closed():
    _,data=read()
    data.add((H.l2,E.ief5LinkFrom,H.alternativeOrigin))
    assert len(two_step_candidates(data))==1


def test_ambiguous_view_context_fails_closed():
    _,data=read()
    data.add((H.view,E.ief5ViewContext,H.careCtx))
    assert len(two_step_candidates(data))==1


def test_reversed_order_is_not_inferred():
    _,data=read()
    rs=two_step_candidates(data)
    assert not any(x['origin']==str(H.fundC) and x['destination']==str(H.bankA) for x in rs)


def test_no_world_links_written():
    _,data=read()
    before=set(data)
    two_step_candidates(data)
    assert before==set(data)


def test_soft_shacl_review_targets_new_classes():
    schema,_=read()
    shapes=Graph().parse(ROOT/SHAPES,format='turtle')
    assert len(list(shapes.subjects(RDF.type,SH.NodeShape)))==3
    classes=set(schema.subjects(RDF.type,OWL.Class))
    for shape in shapes.subjects(RDF.type,SH.NodeShape):
        assert shapes.value(shape,SH.severity)==SH.Warning
        assert shapes.value(shape,SH.targetClass) in classes
