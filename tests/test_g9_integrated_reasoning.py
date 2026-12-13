"""G9 authored adversarial acceptance; no independent scientific ground truth."""
from __future__ import annotations

from pathlib import Path

import pytest
from rdflib import Dataset, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, OWL

from scripts.g9_integrated_reasoning import (
    E, G5, G9, _fingerprint, _statement, compare_snapshots, evaluate_snapshot,
)

F = Path('tests/fixtures/evaluation')
T = Namespace('urn:effo:g9:test:')
G4T = Namespace('urn:effo:g4:test:')
G3T = Namespace('urn:effo:g3:case:')


def read(name):
    return Graph().parse(F / name, format='turtle')


def clone(g):
    return g + Graph()


def view(ds, report, part):
    return ds.graph(URIRef(report['named_graphs'][part]))


def add_structural(g, *, adopted=False, namespace=T, domain='unseen'):
    """A small rule whose variable names are unrelated to the domain."""
    app, model, ctx, rule, use = (namespace[x] for x in ('app','model','ctx','rule','use'))
    g.add((app, RDF.type, E.ModelApplication))
    g.add((app, E.usesSpecification, model))
    g.add((app, E.applicationContext, ctx))
    g.add((rule, RDF.type, G5.StructuralRule))
    g.add((use, RDF.type, G5.StructuralApplication))
    for k, v in [('rule', rule), ('targetApplication', app), ('targetContext', ctx)]:
        g.add((use, G5[k], v))
    g.add((use, G5.status, Literal('adopted' if adopted else 'proposed')))
    for variable in ('x','y','z'):
        g.add((namespace[variable], RDF.type, G5.Variable))
    rows = [(namespace.x, namespace.depends, namespace.y),
            (namespace.y, namespace.depends, namespace.z)]
    for i, triple in enumerate(rows):
        statement = namespace['pattern' + str(i)]
        g.add((rule, G5.premisePattern, statement))
        for pred, value in zip(('subject','predicate','object'), triple):
            g.add((statement, G5[pred], value))
    g.add((rule, G5.conclusionPattern, namespace.conclusion))
    for pred, value in [('subject', namespace.x), ('predicate', namespace.indirect),
                        ('object', namespace.z)]:
        g.add((namespace.conclusion, G5[pred], value))
    vals = [namespace[f'{domain}{i}'] for i in range(3)]
    for i in range(2):
        f = namespace[f'fact{i}']
        for pred, value in [('factApplication', app), ('subject', vals[i]),
                            ('predicate', namespace.depends), ('object', vals[i+1])]:
            g.add((f, G5[pred], value))
        g.add((f, RDF.type, G5.ApplicationFact))
    if adopted:
        w = namespace.warrant
        g.add((use, G5.warrant, w))
        g.add((w, RDF.type, E.GuardianInferenceWarrant))
        g.add((w, E.guardianWarrantDisposition, Literal('supported')))
        g.add((w, E.guardianWarrantContext, namespace.review))
        g.add((w, E.guardianWarrantEvidence, namespace.evidence))
        g.add((w, G5.reviewedRule, rule))
        g.add((w, G5.reviewedApplication, app))
        g.add((w, G5.reviewedTargetContext, ctx))
    return vals, use


def test_g9_multi_model_derived_results_and_graphs():
    g = read('g4_transfer_cases.ttl')
    start = set(g)
    report, ds = evaluate_snapshot(g)
    assert report['status'] == 'qualified_view_evaluated'
    assert report['counts']['scoped'] == 3
    assert report['audits']['g4_activated_bridges'] == 2
    assert set(report['named_graphs']) == {'manifest','attributions','review','conditional','candidates'}
    assert len(list(ds.contexts())) >= 5
    assert set(g) == start
    conditional = view(ds, report, 'conditional')
    assert len(list(conditional.subjects(RDF.type, G9.ReviewedBridgeActivation))) == 2
    assert len(list(conditional.subjects(RDF.type, E.ScientificResult))) == 3


def test_transfer_results_are_not_unqualified_real_world_events():
    g = read('g4_transfer_cases.ttl')
    r, ds = evaluate_snapshot(g)
    all_output = set(q[:3] for q in ds.quads((None,None,None,None)))
    assert (G4T.app3, T.produces, G4T.third_model_consequence) not in all_output
    assert not list(ds.quads((None,RDF.type,E.PaymentActivity,None)))
    assert r['claims_promoted_to_world_facts'] == 0


def test_transferred_premises_not_written_into_any_output_graph():
    r, ds = evaluate_snapshot(read('g4_transfer_cases.ttl'))
    assert not list(ds.quads((G4T.app2,E.applicationPremise,G4T.second_model_input,None)))
    assert not list(ds.quads((G4T.app3,E.applicationPremise,G4T.third_model_input,None)))


def test_source_premise_withdrawal_cascades_only_in_new_snapshot():
    before = read('g4_transfer_cases.ttl')
    after = clone(before)
    after.remove((G4T.app1, E.applicationPremise, G4T.local_event))
    change = compare_snapshots(before, after)
    assert len(change['deltas']['scoped']['no_longer_present']) == 3
    assert not change['deltas']['scoped']['new']
    assert change['no_longer_derivable_is_not_false'] is True
    assert (G4T.app1, E.applicationPremise, G4T.local_event) in before


def test_invalid_bridge_does_not_activate_target():
    g = read('g4_transfer_cases.ttl')
    g.set((G4T.w1,E.guardianWarrantDisposition, Literal('withdrawn')))
    r, _ = evaluate_snapshot(g)
    assert r['counts']['scoped'] == 1
    assert r['audits']['g4_rejected_bridges']


def test_g4_scope_mismatch_cannot_export_consequence():
    g = read('g4_transfer_cases.ttl')
    g.set((G4T.b1,URIRef('urn:effo:g4:targetContext'),T.foreign_context))
    r, _ = evaluate_snapshot(g)
    assert r['counts']['scoped'] == 1


def test_source_claim_attributed_without_entailment_or_adoption():
    g = read('g3_epistemic_cases.ttl')
    r, ds = evaluate_snapshot(g)
    assert r['counts']['attributed'] == 2
    assert r['counts']['scoped'] == 0
    a = view(ds, r, 'attributions')
    assert (G3T.statement_a, E.assertsContent, G3T.claim_a) in a
    assert (G3T.statement_a, G9.epistemicKind, Literal('attributed_not_endorsed')) in a
    assert not list(ds.quads((G3T.claim_a,RDF.type,E.ObservedChoiceRecord,None)))


def test_competing_assessments_and_revision_retained_without_voting():
    g = read('g3_epistemic_cases.ttl')
    r, ds = evaluate_snapshot(g)
    rev = view(ds, r, 'review')
    assert r['counts']['epistemic_review'] == 3
    assert (G3T.disposition_early,E.guardianDispositionStatus,Literal('supported')) in rev
    assert (G3T.disposition_late,E.guardianDispositionStatus,Literal('challenged')) in rev
    assert (G3T.revision_a,E.guardianRevisionEarlier,G3T.disposition_early) in rev
    assert (G3T.revision_a,E.guardianRevisionLater,G3T.disposition_late) in rev
    assert r['scientific_truth'] == 'not_assessed'


def test_explicit_context_binding_links_only_matching_review():
    g = read('g4_transfer_cases.ttl')
    q = T.review
    g.add((q,RDF.type,E.GuardianEpistemicDisposition))
    g.add((q,E.guardianDispositionProposition,G4T.first_model_consequence))
    g.add((q,E.guardianDispositionContext,T.epistemic_context))
    g.add((q,E.guardianDispositionStatus,Literal('unresolved')))
    report, ds = evaluate_snapshot(g)
    assert not list(ds.quads((None,G9.hasRecordedAssessment,q,None)))
    b = T.binding
    g.add((b,RDF.type,G9.EvaluationBinding))
    g.add((b,G9.modelApplication,G4T.app1))
    g.add((b,G9.epistemicContext,T.epistemic_context))
    g.add((b,G9.status,Literal('adopted')))
    report, ds = evaluate_snapshot(g)
    assert len(list(ds.quads((None,G9.hasRecordedAssessment,q,None)))) == 1
    assert report['audits']['explicit_review_bindings'] == 1


def test_same_label_or_context_iri_not_automatic_guardian_link():
    g = read('g4_transfer_cases.ttl')
    q = T.review
    g.add((q,RDF.type,E.GuardianEpistemicDisposition))
    g.add((q,E.guardianDispositionProposition,G4T.first_model_consequence))
    g.add((q,E.guardianDispositionContext,G4T.context1))
    g.add((q,E.guardianDispositionStatus,Literal('supported')))
    _,ds = evaluate_snapshot(g)
    assert not list(ds.quads((None,G9.hasRecordedAssessment,q,None)))


def test_invalid_attributed_assertion_fail_closed():
    g = Graph()
    g.add((T.claim, RDF.type, E.AssertionRecord))
    with pytest.raises(ValueError, match='G3'):
        evaluate_snapshot(g)
    r, ds = evaluate_snapshot(g, strict_audit=False)
    assert r['status'] == 'blocked_epistemic_audit'
    assert len(ds) == 0


def test_malformed_guardian_review_blocks():
    g = Graph()
    g.add((T.review,RDF.type,E.GuardianEpistemicDisposition))
    g.add((T.review,E.guardianDispositionStatus, Literal('supported')))
    with pytest.raises(ValueError, match='G3'):
        evaluate_snapshot(g)


def test_qualifies_g5_proposal_as_reified_rdf_statement():
    g = Graph()
    vals,_ = add_structural(g,domain='supply_system')
    r, ds = evaluate_snapshot(g)
    assert r['counts']['structural_candidate'] == 1
    assert r['counts']['structural_conditional'] == 0
    candidates = view(ds,r,'candidates')
    statement = next(candidates.subjects(RDF.predicate, T.indirect))
    assert (statement,RDF.subject,vals[0]) in candidates
    assert (statement,RDF.object,vals[2]) in candidates
    assert (vals[0],T.indirect,vals[2]) not in candidates


def test_g5_adoption_retains_conditional_not_world_fact():
    g = Graph()
    vals, _ = add_structural(g,adopted=True,domain='unknown_physics')
    r,ds = evaluate_snapshot(g)
    assert r['counts']['structural_conditional'] == 1
    assert r['counts']['structural_candidate'] == 0
    out = view(ds,r,'conditional')
    assert (vals[0],T.indirect,vals[2]) not in out
    assert r['audits']['compatibility']['limited_g5_warrants']
    assert (next(out.subjects(RDF.predicate,T.indirect)), G9.inferentialWarrant,T.warrant) in out


def test_g5_challenged_warrant_cannot_produce_approved_result():
    g = Graph()
    add_structural(g,adopted=True)
    g.add((T.challenge,RDF.type,E.GuardianInferenceChallenge))
    g.add((T.challenge,E.guardianChallengeWarrant,T.warrant))
    r,_ = evaluate_snapshot(g)
    assert r['counts']['structural_conditional'] == 0
    assert r['counts']['structural_candidate'] == 1
    assert r['audits']['compatibility']['limited_g5_challenges']


def test_g5_unknown_domain_does_not_create_new_production_terms():
    g = Graph()
    add_structural(g,domain='new_exoplanet_ontology')
    r,_=evaluate_snapshot(g)
    assert r['new_production_ontology_terms'] == 0


def test_g7_hypotheses_separate_and_never_asserted():
    g = read('g7_target_question.ttl')
    r,ds = evaluate_snapshot(g)
    assert r['counts']['abductive_hypothesis'] > 0
    candidates = view(ds,r,'candidates')
    hyp = list(candidates.subjects(G9.assumptionStatus,Literal('proposed_not_adopted')))
    assert hyp
    assert any(candidates.objects(h,G9.requiresInvestigationOf) for h in hyp)
    for h in hyp:
        s,p,o = (next(candidates.objects(h,v)) for v in (RDF.subject,RDF.predicate,RDF.object))
        assert (s,p,o) not in candidates


def test_g7_missing_fact_not_promoted_into_input_graph():
    g=read('g7_target_question.ttl')
    before = set(g)
    r,_=evaluate_snapshot(g)
    assert r['hypotheses_adopted'] == 0 and set(g) == before


def test_source_provenance_revision_does_not_activate_model_rule():
    g = read('g4_transfer_cases.ttl')
    g.add((T.source,RDF.type,E.SourceVersion))
    g.add((T.provenance,RDF.type,E.ProvenanceRecord))
    g.add((T.provenance,E.sourceVersion,T.source))
    g.add((T.record,RDF.type,E.AssertionRecord))
    g.add((T.record,E.assertsContent,G4T.third_model_input))
    g.add((T.record,E.hasProvenance,T.provenance))
    base,_=evaluate_snapshot(g)
    g.add((T.source_v2,RDF.type,E.SourceVersion))
    g.add((T.provenance_v2,RDF.type,E.ProvenanceRecord))
    g.add((T.provenance_v2,E.sourceVersion,T.source_v2))
    g.add((T.record_v2,RDF.type,E.AssertionRecord))
    g.add((T.record_v2,E.assertsContent,G4T.local_event))
    g.add((T.record_v2,E.hasProvenance,T.provenance_v2))
    newer,_=evaluate_snapshot(g)
    assert newer['counts']['scoped'] == base['counts']['scoped']
    assert newer['counts']['attributed'] == 2


def test_snapshot_diff_distinguishes_new_assessments_not_truth_retraction():
    g=read('g3_epistemic_cases.ttl')
    updated=clone(g)
    updated.add((T.new_disposition,RDF.type,E.GuardianEpistemicDisposition))
    updated.add((T.new_disposition,E.guardianDispositionProposition,G3T.claim_a))
    updated.add((T.new_disposition,E.guardianDispositionContext,G3T.ctx_one))
    updated.add((T.new_disposition,E.guardianDispositionStatus,Literal('unresolved')))
    delta=compare_snapshots(g,updated)
    assert len(delta['deltas']['epistemic_review']['new'])==1
    assert not delta['deltas']['epistemic_review']['no_longer_present']


def test_changed_premise_or_rule_changes_proof_support():
    g=read('g4_transfer_cases.ttl')
    newer=clone(g)
    # Additional independent derivation of the same source proposition.
    newer.add((G4T.app1,E.applicationRule,T.rule_alt))
    newer.add((T.rule_alt,RDF.type,E.ScopedInferenceRule))
    newer.add((T.rule_alt,E.ruleSpecification,G4T.model1))
    newer.add((T.rule_alt,E.ruleContext,G4T.context1))
    newer.add((T.rule_alt,E.rulePremise,G4T.local_event))
    newer.add((T.rule_alt,E.ruleConclusion,G4T.first_model_consequence))
    delta=compare_snapshots(g,newer)
    assert delta['deltas']['scoped']['changed_support']
    assert not delta['deltas']['scoped']['no_longer_present']


def test_reproducible_snapshot_fingerprint_without_blank_node_identity():
    g=Graph().parse(data='@prefix x: <urn:x:> . [] x:p x:o .',format='turtle')
    other=Graph().parse(data='@prefix x: <urn:x:> . [] x:p x:o .',format='turtle')
    assert _fingerprint(g) == _fingerprint(other)
    a,da=evaluate_snapshot(g)
    b,db=evaluate_snapshot(other)
    assert a['snapshot']==b['snapshot']


def test_different_domain_names_not_same_candidate_identity():
    g=Graph()
    vals1,_=add_structural(g,domain='market')
    g2=Graph()
    vals2,_=add_structural(g2,domain='health')
    r1,_=evaluate_snapshot(g)
    r2,_=evaluate_snapshot(g2)
    assert set(r1['index']['structural_candidate']) != set(r2['index']['structural_candidate'])


def test_invalid_limits_fail_fast():
    with pytest.raises(ValueError,match='bounds'):
        evaluate_snapshot(Graph(),max_rounds=0)
    with pytest.raises(ValueError,match='bounds'):
        evaluate_snapshot(Graph(),max_matches=0)


def test_no_global_owl_equivalence_or_same_as_introduced():
    g=read('g4_transfer_cases.ttl')
    _,ds=evaluate_snapshot(g)
    assert not list(ds.quads((None,OWL.sameAs,None,None)))
    assert not list(ds.quads((None,OWL.equivalentProperty,None,None)))


def test_invalid_statement_decoding_fails_closed():
    with pytest.raises(ValueError):
        _statement([{'iri':'urn:x:s'}, 'urn:x:p', {'unexpected':'value'}])
    with pytest.raises(ValueError):
        _statement([{'literal':'bad','language':None,'datatype':None}, 'urn:x:p', {'iri':'urn:x:o'}])


def test_export_round_trip_preserves_named_graphs(tmp_path):
    g=read('g4_transfer_cases.ttl')
    r,ds=evaluate_snapshot(g)
    path=tmp_path/'kg-view.trig'
    ds.serialize(destination=str(path), format='trig')
    parsed=Dataset().parse(path,format='trig')
    assert (G4T.app1,E.applicationPremise,G4T.local_event) not in parsed
    assert len(list(parsed.quads((None,G9.epistemicKind,Literal('conditional_model_result'),None))))==3
    assert len(list(parsed.contexts()))>=2  # Empty named graphs need not serialise.
    assert len(list(parsed.quads((None,G9.hasNamedGraph,None,None)))) == 5


def test_all_four_engines_coexist_without_cross_family_promotion():
    g = read('g4_transfer_cases.ttl') + read('g3_epistemic_cases.ttl')
    g += read('g7_target_question.ttl')
    vals,_=add_structural(g,adopted=True,domain='unseen_astrobiology')
    initial = set(g)
    report,ds = evaluate_snapshot(g)
    assert report['counts']['scoped']==3
    assert report['counts']['attributed']==2
    assert report['counts']['epistemic_review']==3
    assert report['counts']['structural_conditional']==1
    assert report['counts']['abductive_hypothesis']>=1
    assert report['counts']['structural_candidate']>=1
    assert set(g)==initial
    assert not list(ds.quads((vals[0],T.indirect,vals[2],None)))
    assert report['independent_unseen_paper_validation']=='unassessed'


def test_source_revisions_do_not_auto_correct_historical_epistemic_status():
    before = read('g3_epistemic_cases.ttl')
    after = clone(before)
    after.add((T.new_source,RDF.type,E.SourceVersion))
    after.add((T.new_prov,RDF.type,E.ProvenanceRecord))
    after.add((T.new_prov,E.sourceVersion,T.new_source))
    after.add((T.new_record,RDF.type,E.AssertionRecord))
    after.add((T.new_record,E.assertsContent,G3T.claim_b))
    after.add((T.new_record,E.hasProvenance,T.new_prov))
    delta = compare_snapshots(before,after)
    assert len(delta['deltas']['attributed']['new'])==1
    assert not delta['deltas']['epistemic_review']['new']
    assert not delta['deltas']['epistemic_review']['changed_support']


def test_guardian_warrant_change_tracked_without_changing_claims():
    before = read('g3_epistemic_cases.ttl')
    after = clone(before)
    after.set((G3T.warrant_a,E.guardianWarrantDisposition,Literal('challenged')))
    delta=compare_snapshots(before,after)
    assert delta['deltas']['guardian_record']['changed_support']
    assert not delta['deltas']['attributed']['new']
    assert not delta['deltas']['scoped']['new']


def test_review_export_keeps_recorded_evidence_dependence_and_challenges():
    g=read('g3_epistemic_cases.ttl')
    r,ds=evaluate_snapshot(g)
    v=view(ds,r,'review')
    assert (G3T.challenge_a,E.guardianChallengeWarrant,G3T.warrant_a) in v
    assert (G3T.shared_dependence,E.evidenceDependenceMember,G3T.evidence_a) in v
    assert (G3T.shared_dependence,E.evidenceDependenceMember,G3T.evidence_b) in v
    assert (G3T.auth_one,E.guardianAuthStatus,Literal('verified')) in v
    assert r['counts']['guardian_record'] >= 5
    assert (G3T.claim_a,OWL.sameAs,G3T.claim_b) not in v


def test_structural_witnesses_preserve_application_fact_locators():
    g=Graph()
    vals,_=add_structural(g,domain='unknown_plant')
    r,ds=evaluate_snapshot(g)
    v=view(ds,r,'candidates')
    witnesses=set(v.objects(None,G9.hasMatchedWitness))
    assert witnesses
    facts=set()
    for witness in witnesses:
        facts.update(v.objects(witness,G9.inputFactRecord))
    assert facts=={T.fact0,T.fact1}
    assert (vals[0],T.depends,vals[1]) not in v
