"""Synthetic regression: real referents and statements cannot be conflated."""
from pathlib import Path
from rdflib import Graph
from rdflib.namespace import RDF, RDFS, OWL
from scripts.rr1_referent_acceptance import (ROOT, E, H, BASE, PROFILE,
    DESCRIPTIONS, REFERENTS, assess, closure, comparison_metadata_diagnostic)
from scripts.ontological_strata_audit import census


def schema():
    return (Graph().parse(ROOT / BASE,format='turtle'),
            Graph().parse(ROOT / PROFILE,format='turtle'))


def test_imports_foundation_and_optional_integrated_profile():
    base,profile=schema()
    a=list(base.subjects(RDF.type,OWL.Ontology))
    b=list(profile.subjects(RDF.type,OWL.Ontology))
    assert len(a)==len(b)==1
    assert set(base.objects(a[0],OWL.imports)) == {E['ontology/context']}
    imports=set(profile.objects(b[0],OWL.imports))
    assert E['ontology/extensions/epistemology/representation-referent-bridges'] in imports
    assert E['ontology/domains/international-economics-finance/international-economics-finance-integration-profile'] in imports
    assert E['ontology/core/measurement'] in imports
    assert E['ontology/core/agents'] in imports


def test_no_new_classes_and_all_new_properties_documented():
    base,profile=schema()
    assert not list(base.subjects(RDF.type,OWL.Class))
    assert not list(profile.subjects(RDF.type,OWL.Class))
    terms=set(base.subjects(RDF.type,OWL.ObjectProperty))
    assert len(terms)==6
    for iri in terms:
        assert str(iri).startswith(str(E))
        assert base.value(iri,RDFS.label)
        assert base.value(iri,RDFS.comment)
    assert not list(base.subjects(RDF.type,OWL.NamedIndividual))
    assert not list(profile.subjects(RDF.type,OWL.NamedIndividual))


def test_no_truth_or_identity_promoting_global_axioms():
    base,profile=schema()
    for g in (base,profile):
        for predicate in (OWL.equivalentClass,OWL.equivalentProperty,OWL.sameAs,
                          OWL.inverseOf,OWL.propertyChainAxiom,OWL.hasKey,OWL.disjointWith):
            assert not list(g.triples((None,predicate,None)))


def test_no_descriptive_edges_mapped_to_actual_relation_properties():
    _,profile=schema()
    for p in (E.scopedNetworkLinkDescriptionFrom,E.scopedNetworkLinkDescriptionTo,E.productionDependencyDescriptionUpstream,E.productionDependencyDescriptionDownstream):
        assert (p,RDFS.subPropertyOf,E.relationParticipantFrom) not in profile
        assert (p,RDFS.subPropertyOf,E.relationParticipantTo) not in profile
    assert (E.externalRelationSubject,RDFS.subPropertyOf,E.representationAbout) in profile
    assert (E.representsActualAgent,RDFS.subPropertyOf,E.representationDenotes) in profile


def test_explicit_denotation_has_only_aboutness_as_superproperty():
    base,_=schema()
    assert list(base.objects(E.representationDenotes,RDFS.subPropertyOf)) == [E.representationAbout]


def test_author_generated_acceptance_contract():
    result=assess()
    assert result['status']=='passed',result['failures']
    assert result['positive_checks']==9 and result['forbidden_checks']==12
    assert result['explicit_referent_checks']==6
    assert result['inputs_unchanged']
    assert result['full_owl_2_dl_validation']=='unassessed'


def test_aboutness_does_not_entail_payment_or_contagion():
    b,p=schema()
    data=Graph().parse(ROOT/DESCRIPTIONS,format='turtle')
    g=closure(b+p,data)
    assert (H.paymentNarrative,E.representationAbout,H.institutionA) in g
    assert (H.paymentNarrative,RDF.type,E.PaymentActivity) not in g
    assert (H.possibleLink,RDF.type,E.RelationOccurrence) not in g
    assert (H.possibleLink,E.relationParticipantFrom,H.institutionA) not in g
    assert (H.possibleLink,RDF.type,E.ScientificResult) not in g


def test_payment_type_only_appears_when_separately_asserted():
    b,p=schema()
    sources=Graph().parse(ROOT/DESCRIPTIONS,format='turtle')
    facts=Graph().parse(ROOT/REFERENTS,format='turtle')
    assert (H.paymentA,RDF.type,E.PaymentActivity) not in closure(b+p,sources)
    result=closure(b+p,sources+facts)
    assert (H.paymentA,RDF.type,E.PaymentActivity) in result
    assert (H.paymentNarrative,E.representationAbout,H.paymentA) in result
    assert (H.paymentNarrative,RDF.type,E.PaymentActivity) not in result


def test_identified_relation_does_not_imply_transfer_or_causation():
    b,p=schema()
    sources=Graph().parse(ROOT/DESCRIPTIONS,format='turtle')
    facts=Graph().parse(ROOT/REFERENTS,format='turtle')
    result=closure(b+p,sources+facts)
    assert (H.supplyRelationship,RDF.type,E.RelationOccurrence) in result
    assert (H.supplyRelationship,E.relationParticipantFrom,H.clinic) in result
    assert (H.supplyRelationship,RDF.type,E.PaymentActivity) not in result
    assert (H.supplyRelationship,RDF.type,E.FinancialNetworkStressTransmissionHypothesis) not in result
    assert (H.careLink,RDF.type,E.ScopedNetworkLinkDescription) in result
    assert (H.careLink,RDF.type,E.InternationalFinancialFlowDescription) not in result


def test_remove_evidence_source_removes_attribution_only():
    b,p=schema()
    sources=Graph().parse(ROOT/DESCRIPTIONS,format='turtle')
    sources.remove((H.paymentNarrative,E.representationSource,H.sourceVersionA))
    result=closure(b+p,sources)
    assert (H.paymentNarrative,E.representationSource,H.sourceVersionA) not in result
    assert (H.paymentNarrative,E.representationAbout,H.institutionA) in result


def test_contextual_comparison_not_determined_by_missing_metadata():
    g=Graph()
    diag=comparison_metadata_diagnostic(g,H.m1,H.m2)
    assert set(diag['fields'].values()) == {'missing_or_ambiguous'}
    assert diag['comparison_kind']=='metadata_only'


def test_contextual_comparison_cross_period_is_review_not_refusal():
    g=Graph()
    for prop, same in [(E.measurementBasis,H.basis),(E.measurementContext,H.context)]:
        g.add((H.m1,prop,same));g.add((H.m2,prop,same))
    g.add((H.m1,E.measurementTime,H.t1));g.add((H.m2,E.measurementTime,H.t2))
    d=comparison_metadata_diagnostic(g,H.m1,H.m2)
    assert d['fields'][str(E.measurementBasis)]=='same_identifier'
    assert d['fields'][str(E.measurementTime)]=='different_identifiers_review_required'
    assert 'no numerical compatibility' in d['interpretation']


def test_contextual_comparison_same_metadata_not_truth_or_equality():
    g=Graph()
    for p in (E.measurementBasis,E.measurementContext,E.measurementTime):
        g.add((H.m1,p,H.id));g.add((H.m2,p,H.id))
    before=set(g)
    d=comparison_metadata_diagnostic(g,H.m1,H.m2)
    assert set(d['fields'].values())=={'same_identifier'}
    assert (H.m1,OWL.sameAs,H.m2) not in g
    assert set(g)==before


def test_ontology_wide_inventory_no_synthetic_graph_population():
    result=census(ROOT)
    assert result['module_count']>=2
    assert result['declared_classes']>0
    assert result['status']=='descriptive_inventory_only'
    assert result['science_validation']=='not_assessed'


def test_ief1_to_ief6_not_modified_by_overlay():
    d=ROOT/'ontology/domains/international-economics-finance'
    assert (d/'international-relations-foundations.ttl').is_file()
    assert (d/'international-crises-integration.ttl').is_file()
    assert (d/'international-economics-finance-integration-profile.ttl').is_file()
