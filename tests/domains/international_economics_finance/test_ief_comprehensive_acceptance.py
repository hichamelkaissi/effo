"""Integrated acceptance tests for the IEF1--6 engineering repair."""
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH
from scripts.ief_comprehensive_acceptance import ROOT, DIR, REVIEW, E, PROFILE, assess, _read, _import_closure, _rdfs_entailments


def test_all_six_in_one_import_profile():
    index=_read(ROOT)
    iri='https://w3id.org/effo/ontology/domains/international-economics-finance/'+PROFILE
    included=_import_closure(index,iri)
    assert len(included)==7
    assert any(x.endswith('/trade-production-networks') for x in included)
    assert any(x.endswith('/international-crises-integration') for x in included)


def test_profile_has_no_new_vocab_or_individuals():
    graph=Graph().parse(ROOT/DIR/(PROFILE+'.ttl'))
    for k in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual):
        assert not list(graph.subjects(RDF.type,k))
    assert len(list(graph.triples((None,OWL.imports,None))))==2


def test_all_review_properties_are_genuinely_warnings():
    files=list((ROOT/REVIEW).glob('*.ttl'))
    assert len(files)==6
    total=0
    for path in files:
        graph=Graph().parse(path)
        for shape in graph.subjects(RDF.type,SH.NodeShape):
            assert graph.value(shape,SH.severity)==SH.Warning
            for p in graph.objects(shape,SH.property):
                total+=1
                assert graph.value(p,SH.severity)==SH.Warning
                assert graph.value(p,SH.path)
    assert total==41


def test_complete_cross_module_assessment():
    r=assess(ROOT)
    assert r['status']=='engineering_passed_local_ief_scope',r
    assert r['authored_structural_candidates']=={'ief5':4,'ief6':2}
    assert r['independent_unseen_paper_reasoning']=='not_assessed'


def test_cross_module_rdfs_infers_ief2_and_ief6_types():
    index=_read(ROOT)
    schema=Graph()
    for g,p in index.values():schema+=g
    example=Namespace('urn:effo:ief2:fixture:')
    other=Namespace('urn:effo:ief6:fixture:')
    data=Graph().parse(ROOT/'tests/fixtures/international-economics-finance/ief2_hypothetical_cases.ttl')
    data+=Graph().parse(ROOT/'tests/fixtures/international-economics-finance/ief6_hypothetical_cases.ttl')
    closure=_rdfs_entailments(schema,data)
    assert any(o==E.ProductionStructureDescription for s,p,o in closure if p==RDF.type)
    assert any(o==E.InterdisciplinaryScenarioDescription for s,p,o in closure if p==RDF.type)
    assert not any(o==E.ScientificResult for s,p,o in closure if p==RDF.type)


def test_unknown_external_import_fails_closed():
    index=_read(ROOT)
    g=Graph()
    iri=URIRef('urn:test:bad')
    g.add((iri,RDF.type,OWL.Ontology))
    g.add((iri,OWL.imports,URIRef('urn:test:not-in-repository')))
    index[str(iri)]=(g,None)
    import pytest
    with pytest.raises(ValueError,match='unexpected_external_import'):
        _import_closure(index,str(iri))


def test_cross_module_data_not_promoted_to_payment():
    r=assess(ROOT)
    assert r['failures']==[]
    assert r['full_repository_owl_dl_reasoning']=='not_assessed'
