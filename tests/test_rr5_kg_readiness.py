"""RR5 authored adversarial checks: the ontology remains a TBox, not a KG.

These fixture tests are not independent unseen-paper evaluations. They test
named-graph separation, provenance, open-world conservatism, replay and
interop with the existing RR4 and G9 qualification contracts.
"""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path

import pytest
from rdflib import Dataset, Graph, Literal, Namespace, URIRef, BNode
from rdflib.namespace import RDF, RDFS, OWL, SH

from scripts.rr5_kg_readiness import (
    ROOT, E, G9, DEFAULT_CONTRACT, DEFAULT_DATA, PROFILE, SHAPES,
    PROFILE_IRI, audit_dataset, audit_rr4_view, audit_g9_view,
    compare_snapshots, graph_fingerprint, schema_check,
)
from scripts.rr4_mechanism_composition import assess as rr4_assess, qualified_view

F = Namespace('urn:effo:rr5:case:')
P = Namespace('urn:effo:rr5:graph:')
U = Namespace('urn:effo:rr5:test:')


def fresh():
    d = Dataset(default_union=False).parse(ROOT / DEFAULT_DATA, format='trig')
    contract = json.loads((ROOT / DEFAULT_CONTRACT).read_text(encoding='utf-8'))
    return d, contract


def clone(ds):
    output = Dataset(default_union=False)
    for s, p, o, g in ds.quads((None, None, None, None)):
        output.add((s, p, o, g))
    return output


def kinds(ds):
    return set(ds.quads((None, RDF.type, None, None)))


def problems(result):
    return {x['code'] for x in result['issues']}


def test_01_profile_is_import_only_and_versioned():
    assert schema_check() == []
    g = Graph().parse(ROOT / PROFILE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {PROFILE_IRI}
    assert not list(g.subjects(RDF.type, OWL.Class))
    assert not list(g.subjects(RDF.type, OWL.NamedIndividual))


def test_02_rr5_does_not_add_causal_chains_or_new_domain_terms():
    g = Graph().parse(ROOT / PROFILE)
    for p in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
              OWL.propertyChainAxiom, OWL.inverseOf, OWL.hasKey):
        assert not list(g.triples((None, p, None)))
    assert not list(g.subjects(RDF.type, OWL.ObjectProperty))


def test_03_all_review_shapes_and_nested_properties_are_advisory():
    g = Graph().parse(ROOT / SHAPES)
    shapes = list(g.subjects(RDF.type, SH.NodeShape))
    assert len(shapes) == 5
    assert all(g.value(x, SH.severity) == SH.Warning for x in shapes)
    assert all(g.value(y, SH.severity) == SH.Warning for x in shapes for y in g.objects(x, SH.property))


def test_04_original_synthetic_four_graphs_pass_readiness():
    ds, contract = fresh()
    r = audit_dataset(ds, contract)
    assert r['status'] == 'passed', r['issues']
    assert r['counts']['assertion_records'] == 2
    assert r['counts']['interpretations'] == 3
    assert r['counts']['review_dispositions'] == 2
    assert r['counts']['compositions'] == 1
    assert len(r['graphs']) == 4


def test_05_test_fixtures_do_not_enter_ontology_or_trigger_world_assertions():
    ds, contract = fresh()
    r = audit_dataset(ds, contract)
    assert r['world_assertions_generated'] == 0
    assert r['production_tbox_modified'] is False
    assert r['scientific_truth'] == 'not_assessed'
    assert r['independent_unseen_paper_validation'] == 'unassessed'
    assert not any(p == OWL.imports for _,p,_,_ in ds.quads((None,None,None,None)))


def test_06_readiness_audit_is_read_only():
    ds,contract=fresh()
    before=set(ds.quads((None,None,None,None)))
    assert audit_dataset(ds,contract)['source_graphs_unchanged']
    assert before == set(ds.quads((None,None,None,None)))


def test_07_supported_and_challenged_review_states_both_preserved():
    ds,contract=fresh()
    review=ds.graph(P.reviews)
    assert (F.initialReview,E.guardianDispositionStatus,Literal('supported')) in review
    assert (F.revisedReview,E.guardianDispositionStatus,Literal('challenged')) in review
    assert audit_dataset(ds,contract)['status']=='passed'


def test_08_competing_interpretations_remain_distinct():
    ds,contract=fresh()
    r = audit_dataset(ds,contract)
    assert r['status']=='passed' and r['counts']['competing_links']==1
    assert (F.descriptionOfInteraction,E.representationDenotes,F.hypotheticalInteraction) not in ds.graph(P.interpretations)
    assert (F.biologicalInterpretation,OWL.sameAs,F.otherBiologicalInterpretation) not in ds.graph(P.interpretations)


def test_09_unfamiliar_domain_predicate_allowed_without_finance_axioms():
    ds,contract=fresh()
    ds.graph(P.interpretations).add((F.hypotheticalInteraction,U.transducesSignalTo,F.unseenObject))
    r=audit_dataset(ds,contract)
    assert r['status']=='passed', r['issues']
    assert r['world_assertions_generated']==0


def test_10_hypothetical_event_type_does_not_become_observation():
    ds,contract=fresh()
    ds.graph(P.interpretations).add((F.hypotheticalFundingRelation,RDF.type,E.PaymentActivity))
    r=audit_dataset(ds,contract)
    assert r['status']=='passed'  # named-graph qualification is preserved
    assert r['scientific_truth']=='not_assessed'
    assert not list(ds.graph(P.attributions).subjects(RDF.type,E.PaymentActivity))


def test_11_missing_claim_provenance_is_review_not_false():
    ds,contract=fresh()
    ds.graph(P.attributions).remove((F.financialAssertion,E.hasProvenance,F.financeProvenance))
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required'
    assert 'claim_provenance_missing_or_ambiguous' in problems(r)
    assert r['scientific_truth']=='not_assessed'


def test_12_missing_source_version_requires_review():
    ds,contract=fresh()
    ds.graph(P.attributions).remove((F.financeProvenance,E.sourceVersion,F.paperFinanceV1))
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required' and 'source_version_identity_missing' in problems(r)


def test_13_multiple_provenance_sources_are_allowed():
    ds,contract=fresh()
    g=ds.graph(P.attributions)
    g.add((F.financialAssertion,E.hasProvenance,F.otherProvenance))
    g.add((F.otherProvenance,E.sourceVersion,F.otherSourceV2))
    r=audit_dataset(ds,contract)
    assert r['status']=='passed',r['issues']


def test_14_missing_interpretation_referent_requires_review():
    ds,contract=fresh()
    ds.graph(P.interpretations).remove((F.financialInterpretation,E.scopedReferentInterpretationRecordCandidateReferent,F.hypotheticalFundingRelation))
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required'
    assert any('scopedReferentInterpretationRecordCandidateReferent' in x for x in problems(r))


def test_15_ambiguous_interpretation_referent_requires_review_not_identity_inference():
    ds,contract=fresh()
    ds.graph(P.interpretations).add((F.financialInterpretation,E.scopedReferentInterpretationRecordCandidateReferent,F.anotherProposal))
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required'
    assert not list(ds.quads((F.anotherProposal, OWL.sameAs, None, None)))


def test_16_unreviewed_denotation_promotion_is_flagged_not_world_accepted():
    ds,contract=fresh()
    ds.graph(P.interpretations).add((F.descriptionOfFunding,E.representationDenotes,F.hypotheticalFundingRelation))
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required'
    assert 'candidate_denotation_promotion_needs_review' in problems(r)


def test_17_proposed_conditional_cannot_silently_adopt_model_premise():
    ds,contract=fresh()
    ds.graph(P.conditionals).add((F.step,E.applicationPremise,F.financingClaim))
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required'
    assert 'conditional_premise_promoted_to_model_application' in problems(r)


def test_18_wrong_context_requires_explicit_bridge_review():
    ds,contract=fresh()
    ds.graph(P.conditionals).set((F.step,E.conditionalCompositionStepContext,F.otherContext))
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required'
    assert 'cross_context_step_needs_reviewed_bridge' in problems(r)


def test_19_missing_or_two_step_review_routes_requires_review():
    ds,contract=fresh()
    ds.graph(P.conditionals).add((F.step,E.conditionalCompositionStepWarrant,F.otherWarrant))
    assert 'step_ambiguous_or_missing_review_route' in problems(audit_dataset(ds,contract))
    ds.graph(P.conditionals).remove((F.step,E.conditionalCompositionStepWarrant,F.otherWarrant))
    ds.graph(P.conditionals).remove((F.step,E.conditionalCompositionStepGeneralisationAssessment,F.separatelyReviewedAnalogy))
    assert 'step_ambiguous_or_missing_review_route' in problems(audit_dataset(ds,contract))


def test_20_unknown_world_graph_role_is_blocked_by_this_audit_not_owl():
    ds,contract=fresh()
    contract['named_graph_roles'][str(U.world)]='world'
    ds.graph(U.world).add((F.bank,RDF.type,E.Firm))
    r=audit_dataset(ds,contract)
    assert r['status']=='blocked'
    assert any('unsupported_graph_role' in x for x in problems(r))


def test_21_undeclared_named_graph_is_blocked():
    ds,contract=fresh()
    ds.graph(U.unqualified).add((F.bank,U.mightCause,F.crisis))
    r=audit_dataset(ds,contract)
    assert r['status']=='blocked' and 'undeclared_named_graph' in problems(r)


def test_22_default_graph_is_unqualified_not_silently_adopted():
    ds,contract=fresh()
    ds.default_graph.add((F.bank,U.mightCause,F.crisis))
    r=audit_dataset(ds,contract)
    assert r['status']=='blocked'
    assert 'unqualified_default_graph_not_permitted' in problems(r)


def test_23_tbox_axiom_in_application_graph_blocked():
    ds,contract=fresh()
    ds.graph(P.interpretations).add((U.HypotheticalCell,RDFS.subClassOf,E.PaymentActivity))
    r=audit_dataset(ds,contract)
    assert r['status']=='blocked'
    assert 'production_tbox_axioms_in_application_graph' in problems(r)


def test_24_owl_sameas_from_unseen_source_requires_identity_review():
    ds,contract=fresh()
    ds.graph(P.interpretations).add((F.hypotheticalInteraction,OWL.sameAs,F.alternativeHypotheticalInteraction))
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required' and 'explicit_identity_assertion_needs_review' in problems(r)


def test_25_impossible_or_unknown_profile_is_blocked():
    ds,contract=fresh()
    contract['ontology_profile']=str(U.falseProfile)
    assert audit_dataset(ds,contract)['status']=='blocked'
    contract['ontology_profile']=str(PROFILE_IRI)
    contract['contract_version']='rr5-unreleased'
    assert 'contract_version_unrecognised' in problems(audit_dataset(ds,contract))


def test_26_missing_declared_graph_requires_review():
    ds,contract=fresh()
    contract['named_graph_roles'][str(U.missing)]='reviews'
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required'
    assert 'declared_graph_missing_or_empty' in problems(r)


def test_27_unverified_real_dataset_requires_external_review_not_auto_certification():
    ds,contract=fresh()
    contract['dataset_status']='unverified_real_paper_records'
    r=audit_dataset(ds,contract)
    assert r['status']=='review_required'
    assert 'real_dataset_requires_independent_source_review' in problems(r)


def test_28_graph_fingerprint_is_order_and_blank_node_invariant():
    g=Graph()
    g.add((BNode('a'),U.rel,F.one))
    g.add((BNode('a'),U.other,Literal('v')))
    h=Graph()
    h.add((BNode('renamed'),U.other,Literal('v')))
    h.add((BNode('renamed'),U.rel,F.one))
    assert graph_fingerprint(g)==graph_fingerprint(h)


def test_29_fingerprint_changes_under_provenance_revision():
    ds,contract=fresh()
    g=ds.graph(P.attributions)
    old=graph_fingerprint(g)
    g.set((F.financeProvenance,E.sourceVersion,F.paperFinanceV2))
    assert graph_fingerprint(g)!=old
    assert audit_dataset(ds,contract)['status']=='passed'


def test_30_revision_is_recomputation_not_nonmonotonic_owl_truth_change():
    ds,contract=fresh()
    after=clone(ds)
    after.graph(P.attributions).remove((F.financeProvenance,E.sourceVersion,F.paperFinanceV1))
    delta=compare_snapshots(ds,after,contract)
    assert delta['before_status']=='passed'
    assert delta['after_status']=='review_required'
    assert [x['graph'] for x in delta['changed_graphs']]==[str(P.attributions)]
    assert delta['no_longer_present_is_not_false']
    assert (F.financeProvenance,E.sourceVersion,F.paperFinanceV1) in ds.graph(P.attributions)


def test_31_revision_of_only_one_partition_preserves_other_fingerprints():
    ds,contract=fresh()
    after=clone(ds)
    after.graph(P.reviews).set((F.revisedReview,E.guardianDispositionStatus,Literal('unresolved')))
    delta=compare_snapshots(ds,after,contract)
    assert delta['before_status']==delta['after_status']=='passed'
    assert [x['graph'] for x in delta['changed_graphs']]==[str(P.reviews)]


def test_32_actual_rr4_qualified_view_passes_without_fact_promotion():
    r=rr4_assess()
    assert r['status']=='passed'
    a=audit_rr4_view(r,qualified_view(r))
    assert a['status']=='passed',a
    assert a['world_assertions_generated']==0


def test_33_rr4_export_cannot_introduce_application_premise():
    r=rr4_assess()
    ds=qualified_view(r)
    g=next(g for g in ds.graphs() if len(g))
    g.add((F.model,E.applicationPremise,F.financingClaim))
    assert 'rr4_unqualified_application_premise' in audit_rr4_view(r,ds)['issues']


def test_34_rr4_export_cannot_forge_supported_warrant_disposition():
    r=rr4_assess()
    ds=qualified_view(r)
    g=next(g for g in ds.graphs() if len(g))
    rows=[s for c in r['compositions'] for s in c['steps'] if s.get('warrant') and s.get('recorded_warrant_disposition') is not None]
    assert rows
    row=rows[0]
    g.remove((URIRef(row['warrant']), E.guardianWarrantDisposition,
              Literal(row['recorded_warrant_disposition'])))
    g.add((URIRef(row['warrant']), E.guardianWarrantDisposition, Literal('supported_by_our_exporter')))
    assert 'rr4_warrant_disposition_changed_in_export' in audit_rr4_view(r,ds)['issues']


def test_35_rr4_export_cannot_discard_its_source_attribution():
    r=rr4_assess()
    ds=qualified_view(r)
    g=next(g for g in ds.graphs() if len(g))
    row=r['compositions'][0]
    g.remove((URIRef(row['composition']),E.scopedMechanismCompositionSource,URIRef(row['source'])))
    assert audit_rr4_view(r,ds)['status']=='blocked'


def fake_g9():
    ds=Dataset(default_union=False)
    names={x:'urn:effo:g9:graph:test:'+x for x in
           ('manifest','attributions','review','conditional','candidates')}
    snap=U.snapshot
    m=ds.graph(URIRef(names['manifest']))
    m.add((snap,RDF.type,G9.SnapshotEvaluation))
    m.add((snap,G9.epistemicStatus,Literal('not_truth_adjudication')))
    for n in names.values():m.add((snap,G9.hasNamedGraph,URIRef(n)))
    a=ds.graph(URIRef(names['attributions']))
    a.add((F.biologicalAssertion,RDF.type,E.AssertionRecord))
    a.add((F.biologicalAssertion,E.assertsContent,F.biologicalClaim))
    a.add((F.biologicalAssertion,E.hasProvenance,F.biologyProvenance))
    a.add((F.biologicalAssertion,G9.epistemicKind,Literal('attributed_not_endorsed')))
    v=ds.graph(URIRef(names['review']))
    v.add((F.revisedReview,RDF.type,E.GuardianEpistemicDisposition))
    v.add((F.revisedReview,E.guardianDispositionStatus,Literal('challenged')))
    c=ds.graph(URIRef(names['candidates']))
    c.add((U.statement,RDF.type,RDF.Statement))
    c.add((U.statement,RDF.subject,F.hypotheticalInteraction))
    c.add((U.statement,RDF.predicate,U.signalsTo))
    c.add((U.statement,RDF.object,F.otherHypotheticalInteraction))
    return {'status':'qualified_view_evaluated','named_graphs':names,
            'snapshot':str(snap),'claims_promoted_to_world_facts':0,
            'scientific_truth':'not_assessed'},ds


def test_36_g9_partition_manifest_and_reification_are_interoperable():
    report,ds=fake_g9()
    assert audit_g9_view(report,ds)['status']=='passed'
    assert not list(ds.quads((F.hypotheticalInteraction,U.signalsTo,F.otherHypotheticalInteraction,None)))


def test_37_g9_reified_statement_cannot_be_materialised_as_world_fact():
    report,ds=fake_g9()
    ds.graph(URIRef(report['named_graphs']['candidates'])).add((F.hypotheticalInteraction,U.signalsTo,F.otherHypotheticalInteraction))
    assert 'g9_quoted_statement_materialised_as_unqualified_fact' in audit_g9_view(report,ds)['issues']


def test_38_g9_manifest_cannot_omit_declared_partition():
    report,ds=fake_g9()
    ds.graph(URIRef(report['named_graphs']['manifest'])).remove((U.snapshot,G9.hasNamedGraph,URIRef(report['named_graphs']['review'])))
    assert 'g9_manifest_does_not_name_all_partitions' in audit_g9_view(report,ds)['issues']


def test_39_g9_forged_truth_or_reported_promotion_is_blocked():
    report,ds=fake_g9()
    report['scientific_truth']='established'
    assert 'g9_report_overstates_truth' in audit_g9_view(report,ds)['issues']
    report['scientific_truth']='not_assessed'
    report['claims_promoted_to_world_facts']=1
    assert 'g9_report_indicates_promotion' in audit_g9_view(report,ds)['issues']


def test_40_g9_input_source_claim_fidelity_check():
    report,ds=fake_g9()
    source=Graph()
    source.add((F.biologicalAssertion,RDF.type,E.AssertionRecord))
    source.add((F.biologicalAssertion,E.assertsContent,F.biologicalClaim))
    source.add((F.biologicalAssertion,E.hasProvenance,F.biologyProvenance))
    source.add((F.revisedReview,RDF.type,E.GuardianEpistemicDisposition))
    source.add((F.revisedReview,E.guardianDispositionStatus,Literal('challenged')))
    assert audit_g9_view(report,ds,source)['status']=='passed'
    source.set((F.revisedReview,E.guardianDispositionStatus,Literal('supported')))
    assert 'g9_review_disposition_changed_or_lost' in audit_g9_view(report,ds,source)['issues']


def test_41_g9_unknown_graph_or_qualification_promotion_blocked():
    report,ds=fake_g9()
    ds.graph(U.hidden).add((F.account,U.isTrue,F.claim))
    assert 'g9_undeclared_nonempty_named_graph' in audit_g9_view(report,ds)['issues']
    ds.graph(URIRef(report['named_graphs']['conditional'])).add((F.model,E.applicationPremise,F.claim))
    assert 'g9_unqualified_adoption_in_export' in audit_g9_view(report,ds)['issues']


def test_42_rr5_does_not_require_ief_financial_vocabulary_for_new_domains():
    ds,contract=fresh()
    g=ds.graph(P.interpretations)
    g.add((U.oceanInterpretation,RDF.type,E.ScopedReferentInterpretationRecord))
    for p,o in ((E.scopedReferentInterpretationRecordRepresentation,U.oceanTemperatureHypothesis),
                (E.scopedReferentInterpretationRecordCandidateReferent,U.iceShelfState),
                (E.scopedReferentInterpretationRecordSource,U.scientificReportV3),
                (E.scopedReferentInterpretationRecordContext,U.iceSheetScenario)):
        g.add((U.oceanInterpretation,p,o))
    r=audit_dataset(ds,contract)
    assert r['status']=='passed',r['issues']
    assert r['counts']['interpretations']==4


def test_43_missing_assertion_source_does_not_assert_a_negative_fact():
    ds,contract=fresh()
    ds.graph(P.attributions).remove((F.biologicalAssertion,E.hasProvenance,F.biologyProvenance))
    a=audit_dataset(ds,contract)
    assert a['status']=='review_required'
    assert a['no_longer_derivable_is_not_false']
    assert not list(ds.quads((F.biologicalClaim,OWL.complementOf,None,None)))


def test_44_blank_node_qualification_does_not_change_graph_signature_by_relabelling():
    ds,contract=fresh()
    g=ds.graph(P.reviews)
    a=BNode('local-old')
    g.add((F.initialReview,U.reviewNote,a))
    g.add((a,U.noteText,Literal('under a hypothetical method')))
    first=graph_fingerprint(g)
    g.remove((F.initialReview,U.reviewNote,a))
    g.remove((a,U.noteText,Literal('under a hypothetical method')))
    b=BNode('local-new')
    g.add((F.initialReview,U.reviewNote,b))
    g.add((b,U.noteText,Literal('under a hypothetical method')))
    assert graph_fingerprint(g)==first
    assert audit_dataset(ds,contract)['status']=='passed'


def test_45_rr5_does_not_touch_any_existing_domain_ontology():
    g=Graph().parse(ROOT / PROFILE)
    assert not any(x.startswith(str(E)+'International') for x in map(str,g.subjects(RDF.type,OWL.Class)))
    # Regression acceptance is separate from this test's imported instance fixtures.
    ds,contract=fresh()
    assert all('/ontology/domains/' not in graph_iri for graph_iri in audit_dataset(ds,contract)['graphs'])


def test_46_rr1_rr2_safe_aboutness_entails_only_from_interpretation_record():
    from scripts.rr1_referent_acceptance import closure
    schema = Graph().parse(ROOT/'ontology/extensions/epistemology/representation-referent-bridges.ttl')
    schema += Graph().parse(ROOT/'ontology/extensions/epistemology/scoped-referent-interpretations.ttl')
    ds,_=fresh()
    abox = ds.graph(P.interpretations)
    c=closure(schema,abox)
    assert (F.biologicalInterpretation,E.representationAbout,F.hypotheticalInteraction) in c
    assert (F.descriptionOfInteraction,E.representationDenotes,F.hypotheticalInteraction) not in c
    assert (F.hypotheticalInteraction,RDF.type,E.PaymentActivity) not in c


def test_47_rr4_conditional_step_entails_proposition_reference_not_truth():
    from scripts.rr1_referent_acceptance import closure
    schema = Graph().parse(ROOT/'ontology/extensions/epistemology/representation-referent-bridges.ttl')
    schema += Graph().parse(ROOT/'ontology/extensions/epistemology/scoped-mechanism-composition.ttl')
    ds,_ = fresh()
    c = closure(schema,ds.graph(P.conditionals))
    assert (F.step,E.representationProposition,F.conditionalConclusion) in c
    assert (F.step,RDF.type,E.PaymentActivity) not in c
    assert (F.step,E.representationDenotes,F.conditionalConclusion) not in c
    assert (F.composition,E.representationSource,F.paperFinanceV1) in c


def test_48_no_cross_graph_premise_adoption_under_rdfs_closure():
    from scripts.rr1_referent_acceptance import closure
    schema=Graph().parse(ROOT/'ontology/extensions/epistemology/representation-referent-bridges.ttl')
    schema+=Graph().parse(ROOT/'ontology/extensions/epistemology/scoped-mechanism-composition.ttl')
    ds,_=fresh()
    local=closure(schema,ds.graph(P.conditionals))
    assert (F.step,E.applicationPremise,F.financingClaim) not in local
    assert (F.financialAssertion,E.assertsContent,F.financingClaim) not in local
    assert (F.step,RDF.type,E.ScientificResult) not in local


# A4.3: multiple source partitions can share referents but must not silently
# collapse incompatible record identities.
def _a43_copy_partition(ds, contract, role, source):
    target = U["additional_" + role]
    contract["named_graph_roles"][str(target)] = role
    out = ds.graph(target)
    for triple in ds.graph(source):
        out.add(triple)
    return out


@pytest.mark.parametrize("role,source,record,field,new_value", [
    ("attributions", P.attributions, F.financialAssertion, E.assertsContent, U.other_claim),
    ("interpretations", P.interpretations, F.financialInterpretation,
     E.scopedReferentInterpretationRecordCandidateReferent, U.other_referent),
    ("reviews", P.reviews, F.initialReview, E.guardianDispositionStatus, Literal("withdrawn")),
    ("conditionals", P.conditionals, F.step, E.conditionalCompositionStepConclusion, U.other_conclusion),
])
def test_a43_cross_partition_conflicting_record_identity(role, source, record, field, new_value):
    ds, contract = fresh()
    other = _a43_copy_partition(ds, contract, role, source)
    assert audit_dataset(ds, contract)["status"] == "passed"
    other.set((record, field, new_value))
    before = set(ds.quads((None, None, None, None)))
    result = audit_dataset(ds, contract)
    assert result["status"] == "review_required"
    conflicts = [i for i in result["issues"] if i["code"] ==
                 "cross_partition_record_field_conflict:" + str(field)]
    assert {i["graph"] for i in conflicts} == {str(source), str(other.identifier)}
    assert all(i["subject"] == str(record) for i in conflicts)
    assert result["scientific_truth"] == "not_assessed"
    assert set(ds.quads((None, None, None, None))) == before


def test_a43_distinct_sources_can_share_proposition_and_disagree():
    ds, contract = fresh()
    target = U.second_source
    contract["named_graph_roles"][str(target)] = "attributions"
    g = ds.graph(target)
    for triple in (
        (U.independent_assertion, RDF.type, E.AssertionRecord),
        (U.independent_assertion, E.assertsContent, F.financingClaim),
        (U.independent_assertion, E.hasProvenance, U.provenance),
        (U.provenance, E.sourceVersion, U.source_version),
    ):
        g.add(triple)
    review_graph = ds.graph(U.second_review)
    contract["named_graph_roles"][str(U.second_review)] = "reviews"
    for triple in (
        (U.independent_review, RDF.type, E.GuardianEpistemicDisposition),
        (U.independent_review, E.guardianDispositionProposition, F.biologicalClaim),
        (U.independent_review, E.guardianDispositionContext, F.reviewContext),
        (U.independent_review, E.guardianDispositionStatus, Literal("withdrawn")),
    ):
        review_graph.add(triple)
    report = audit_dataset(ds, contract)
    assert report["status"] == "passed", report["issues"]
    assert report["counts"]["assertion_records"] == 3
    assert report["counts"]["review_dispositions"] == 3
    assert not list(ds.quads((None, OWL.sameAs, None, None)))
    assert report["world_assertions_generated"] == 0


def test_a43_conflicting_partition_revision_preserves_original_snapshot():
    ds, contract = fresh()
    _a43_copy_partition(ds, contract, "reviews", P.reviews)
    revised = clone(ds)
    revised.graph(U.additional_reviews).set(
        (F.initialReview, E.guardianDispositionStatus, Literal("withdrawn")))
    result = compare_snapshots(ds, revised, contract)
    assert result["before_status"] == "passed"
    assert result["after_status"] == "review_required"
    assert [x["graph"] for x in result["changed_graphs"]] == [str(U.additional_reviews)]
    assert (F.initialReview, E.guardianDispositionStatus, Literal("supported")) in ds.graph(U.additional_reviews)
    assert result["no_longer_present_is_not_false"]
