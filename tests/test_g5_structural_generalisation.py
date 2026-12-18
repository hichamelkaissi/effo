"""G5 authored challenge suite: structural novelty, adversarial scope, no truth promotion."""
from copy import deepcopy
import pytest
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF
from scripts.g5_structural_generalisation import E, G5, evaluate

T = Namespace('urn:effo:g5:test:')


def scenario(prefix='finance', adopted=False, different=False):
    g = Graph()
    app, model, ctx, rule, ra = [T[x] for x in ('target_app', 'model', 'context', 'mechanism', 'rule_use')]
    g.add((app, RDF.type, E.ModelApplication))
    g.add((app, E.usesSpecification, model))
    g.add((app, E.applicationContext, ctx))
    g.add((rule, RDF.type, G5.StructuralRule))
    g.add((ra, RDF.type, G5.StructuralApplication))
    for p, v in [('rule', rule), ('targetApplication', app), ('targetContext', ctx)]:
        g.add((ra, G5[p], v))
    g.add((ra, G5.status, Literal('adopted' if adopted else 'proposed')))
    x,y,z = T.x,T.y,T.z
    for v in (x,y,z): g.add((v,RDF.type,G5.Variable))
    patterns = [(x,T.depends_on,y),(y,T.depends_on,z)]
    for i,(s,p,o) in enumerate(patterns):
        node=T[f'pattern{i}']
        g.add((rule,G5.premisePattern,node))
        for k,v in [('subject',s),('predicate',p),('object',o)]:g.add((node,G5[k],v))
    g.add((rule,G5.conclusionPattern,T.conclusion))
    for k,v in [('subject',x),('predicate',T.indirectly_depends_on),('object',z)]:
        g.add((T.conclusion,G5[k],v))
    tokens=[T[f'{prefix}_{i}'] for i in range(3)]
    for i in range(2):
        node=T[f'fact{i}']
        p=T.infrastructure_depends_on if different else T.depends_on
        for k,v in [('factApplication',app),('subject',tokens[i]),('predicate',p),('object',tokens[i+1])]:
            g.add((node,G5[k],v))
        g.add((node,RDF.type,G5.ApplicationFact))
    w=T.warrant
    g.add((ra,G5.warrant,w))
    g.add((w,RDF.type,E.GuardianInferenceWarrant))
    g.add((w,E.guardianWarrantDisposition,Literal('supported')))
    g.add((w,E.guardianWarrantContext,T.review_context))
    g.add((w,E.guardianWarrantEvidence,T.evidence))
    g.add((w,G5.reviewedRule,rule))
    g.add((w,G5.reviewedApplication,app))
    g.add((w,G5.reviewedTargetContext,ctx))
    return g


def conclusions(r, field):
    return r[field]


def test_candidate_on_seen_finance_structure():
    g=scenario();before=set(g)
    r=evaluate(g)
    assert len(conclusions(r,'candidate_conclusions'))==1
    assert r['conditional_results']==[] and set(g)==before
    assert r['unseen_paper_generality']=='unassessed'


def test_unseen_names_domain_independent():
    r=evaluate(scenario(prefix='new_biomedical_thing'))
    assert len(r['candidate_conclusions'])==1
    c=r['candidate_conclusions'][0]
    assert c['subject']=={'iri':str(T.new_biomedical_thing_0)}
    assert c['object']=={'iri':str(T.new_biomedical_thing_2)}


def test_proposal_never_becomes_scientific_truth():
    r=evaluate(scenario())
    assert r['derived_world_facts'] is False
    assert not r['conditional_results']


def test_adopted_reviewed_rule_generates_scoped_consequence():
    r=evaluate(scenario(adopted=True))
    assert len(r['conditional_results'])==1
    assert r['candidate_conclusions']==[]
    assert r['conditional_results'][0]['application']==str(T.target_app)
    assert len(r['conditional_results'][0]['witnesses'])==2


def test_wrong_direction_not_matched():
    g=scenario()
    g.set((T.fact1,G5.subject,T.finance_2))
    g.set((T.fact1,G5.object,T.finance_1))
    assert not evaluate(g)['candidate_conclusions']


def test_missing_fact_is_unknown_not_false():
    g=scenario()
    g.remove((T.fact1,RDF.type,G5.ApplicationFact))
    assert not evaluate(g)['candidate_conclusions']


def test_no_cross_application_fact_leak():
    g=scenario()
    g.set((T.fact1,G5.factApplication,T.other_app))
    assert not evaluate(g)['candidate_conclusions']


def test_ambiguous_model_fails_closed():
    g=scenario()
    g.add((T.target_app,E.usesSpecification,T.another_model))
    assert not evaluate(g)['candidate_conclusions']
    assert evaluate(g)['rejected_applications']


def test_challenged_guardian_warrant_blocks_adoption():
    g=scenario(adopted=True)
    g.add((T.challenge,RDF.type,E.GuardianInferenceChallenge))
    g.add((T.challenge,E.guardianChallengeWarrant,T.warrant))
    r=evaluate(g)
    assert len(r['candidate_conclusions'])==1 and not r['conditional_results']
    assert r['rejected_applications']


def test_unsupported_guardian_warrant_blocks_adoption():
    g=scenario(adopted=True)
    g.set((T.warrant,E.guardianWarrantDisposition,Literal('unresolved')))
    assert not evaluate(g)['conditional_results']


def test_warrant_must_name_specific_application():
    g=scenario(adopted=True)
    g.set((T.warrant,G5.reviewedApplication,T.unrelated_app))
    assert not evaluate(g)['conditional_results']


def test_mismatched_target_context_fails_closed():
    g=scenario(adopted=True)
    g.set((T.rule_use,G5.targetContext,T.other_context))
    assert not evaluate(g)['conditional_results']


def add_alignment(g):
    a,w=T.alignment,T.mapping_warrant
    g.add((a,RDF.type,G5.PredicateAlignment))
    g.add((a,G5.sourcePredicate,T.depends_on))
    g.add((a,G5.targetPredicate,T.infrastructure_depends_on))
    g.add((a,G5.status,Literal('adopted')))
    g.add((a,G5.warrant,w))
    g.add((a,G5.targetApplication,T.target_app))
    g.add((a,G5.targetContext,T.context))
    g.add((w,RDF.type,E.GuardianInferenceWarrant))
    g.add((w,E.guardianWarrantDisposition,Literal('supported')))
    g.add((w,E.guardianWarrantContext,T.alignment_review))
    g.add((w,E.guardianWarrantEvidence,T.mapping_evidence))
    g.add((w,G5.reviewedSourcePredicate,T.depends_on))
    g.add((w,G5.reviewedTargetPredicate,T.infrastructure_depends_on))
    g.add((w,G5.reviewedApplication,T.target_app))
    g.add((w,G5.reviewedTargetContext,T.context))


def test_cross_domain_renamed_relation_requires_alignment():
    g=scenario(prefix='hospital',different=True)
    assert not evaluate(g)['candidate_conclusions']
    add_alignment(g)
    assert len(evaluate(g)['candidate_conclusions'])==1


def test_unreviewed_alignment_does_not_licence_mapping():
    g=scenario(prefix='supply_chain',different=True)
    add_alignment(g)
    g.remove((T.mapping_warrant,E.guardianWarrantEvidence,T.mapping_evidence))
    assert not evaluate(g)['candidate_conclusions']


def test_rule_missing_conclusion_variable_rejected():
    g=scenario()
    g.set((T.conclusion,G5.object,T.unbound))
    g.add((T.unbound,RDF.type,G5.Variable))
    r=evaluate(g)
    assert r['rejected_applications'] and not r['candidate_conclusions']


def test_fact_not_claim_by_assertion():
    g=scenario()
    g.remove((T.fact1,RDF.type,G5.ApplicationFact))
    g.add((T.quote,RDF.type,E.AssertionRecord))
    g.add((T.quote,E.assertsContent,T.finance_1))
    assert not evaluate(g)['candidate_conclusions']


def test_withdrawal_removes_derived_consequence_in_fresh_snapshot():
    g=scenario(adopted=True)
    assert evaluate(g)['conditional_results']
    g.remove((T.fact1,RDF.type,G5.ApplicationFact))
    assert not evaluate(g)['conditional_results']


def test_multi_rule_fixed_point_stays_application_local():
    g=scenario(adopted=True)
    # A second structural rule consumes the newly derived triple and another fact.
    rule, use=T.second_rule,T.second_use
    g.add((rule,RDF.type,G5.StructuralRule))
    g.add((use,RDF.type,G5.StructuralApplication))
    for p,v in [('rule',rule),('targetApplication',T.target_app),('targetContext',T.context),('warrant',T.warrant2)]:
        g.add((use,G5[p],v))
    g.add((use,G5.status,Literal('adopted')))
    x,z=T.x,T.z
    g.add((rule,G5.premisePattern,T.second_premise))
    for k,v in [('subject',x),('predicate',T.indirectly_depends_on),('object',z)]:
        g.add((T.second_premise,G5[k],v))
    g.add((rule,G5.conclusionPattern,T.second_conclusion))
    for k,v in [('subject',x),('predicate',T.exposed_to),('object',z)]:
        g.add((T.second_conclusion,G5[k],v))
    w=T.warrant2
    g.add((w,RDF.type,E.GuardianInferenceWarrant))
    g.add((w,E.guardianWarrantDisposition,Literal('supported')))
    g.add((w,E.guardianWarrantContext,T.review2))
    g.add((w,E.guardianWarrantEvidence,T.evidence2))
    for k,v in [('reviewedRule',rule),('reviewedApplication',T.target_app),('reviewedTargetContext',T.context)]:g.add((w,G5[k],v))
    r=evaluate(g)
    assert len(r['conditional_results'])==2
    assert {x['predicate'] for x in r['conditional_results']}=={str(T.exposed_to),str(T.indirectly_depends_on)}


def test_repeated_run_deterministic():
    g=scenario(adopted=True)
    assert evaluate(g)==evaluate(g)


def test_cycle_converges():
    g=scenario(adopted=True)
    # One directed rule is not symmetric and should not explode in a cycle.
    g.add((T.fact2,RDF.type,G5.ApplicationFact))
    for p,v in [('factApplication',T.target_app),('subject',T.finance_2),('predicate',T.depends_on),('object',T.finance_0)]:g.add((T.fact2,G5[p],v))
    assert 1 <= len(evaluate(g)['conditional_results']) <= 6


def test_match_bound_fails_explicitly():
    with pytest.raises(ValueError,match='positive'):
        evaluate(scenario(),max_matches=0)


def test_mapped_predicate_does_not_leak_to_other_context():
    g=scenario(prefix='power',different=True)
    add_alignment(g)
    g.set((T.alignment,G5.targetContext,T.foreign_context))
    assert not evaluate(g)['candidate_conclusions']


def test_mapped_predicate_does_not_leak_to_other_model_application():
    g=scenario(prefix='power',different=True)
    add_alignment(g)
    g.set((T.alignment,G5.targetApplication,T.foreign_application))
    assert not evaluate(g)['candidate_conclusions']


def test_ambiguous_fact_scope_not_transferred():
    g=scenario()
    g.add((T.fact1,G5.factApplication,T.other_application))
    assert not evaluate(g)['candidate_conclusions']


@pytest.mark.parametrize('domain', ['bank', 'hospital', 'satellite', 'ecology', 'housing', 'supplychain', 'software', 'laboratory'])
def test_reusable_pattern_across_unfamiliar_names(domain):
    r=evaluate(scenario(prefix='unseen_'+domain))
    assert len(r['candidate_conclusions'])==1
    assert r['candidate_conclusions'][0]['subject']['iri'].endswith('unseen_'+domain+'_0')


def test_existing_explicit_fact_not_counted_as_novel_inference():
    g=scenario(adopted=True)
    g.add((T.fact_existing,RDF.type,G5.ApplicationFact))
    for k,v in [('factApplication',T.target_app),('subject',T.finance_0),('predicate',T.indirectly_depends_on),('object',T.finance_2)]:
        g.add((T.fact_existing,G5[k],v))
    assert evaluate(g)['conditional_results']==[]


# A4.2: a heterogeneous conjunctive join, not merely renamed entities.
@pytest.mark.parametrize("mutation", ["none", "wrong_join", "unreviewed_mapping", "foreign_fact", "reverse_edge"])
def test_a42_heterogeneous_structure_with_opaque_predicates(mutation):
    # The two relations have distinct meanings and opaque target names.
    # Only explicitly reviewed, one-way local alignments permit matching.
    g = scenario(prefix="opaque", adopted=True, different=True)
    add_alignment(g)
    u = Namespace("urn:effo:a42:opaque:")
    g.set((T.pattern1, G5.predicate, u.source_relation_2))
    g.set((T.fact0, G5.predicate, u.p17))
    g.set((T.fact1, G5.predicate, u.p83))
    g.set((T.alignment, G5.targetPredicate, u.p17))
    g.set((T.mapping_warrant, G5.reviewedTargetPredicate, u.p17))
    for p, v in [
        (RDF.type, G5.PredicateAlignment),
        (G5.sourcePredicate, u.source_relation_2),
        (G5.targetPredicate, u.p83),
        (G5.status, Literal("adopted")),
        (G5.warrant, u.warrant),
        (G5.targetApplication, T.target_app),
        (G5.targetContext, T.context),
    ]:
        g.add((u.alignment, p, v))
    for p, v in [
        (RDF.type, E.GuardianInferenceWarrant),
        (E.guardianWarrantDisposition, Literal("supported")),
        (E.guardianWarrantContext, T.alignment_review),
        (E.guardianWarrantEvidence, u.mapping_evidence),
        (G5.reviewedSourcePredicate, u.source_relation_2),
        (G5.reviewedTargetPredicate, u.p83),
        (G5.reviewedApplication, T.target_app),
        (G5.reviewedTargetContext, T.context),
    ]:
        g.add((u.warrant, p, v))
    # Add a genuinely different third conjunct that constrains the shared
    # intermediate node. A decoy with a similar name must not satisfy it.
    g.add((T.mechanism, G5.premisePattern, u.condition_pattern))
    for p, v in [(G5.subject, T.y), (G5.predicate, u.p42), (G5.object, u.condition)]:
        g.add((u.condition_pattern, p, v))
    for node, subject, predicate, obj in [
        (u.condition_fact, T.opaque_1, u.p42, u.condition),
        (u.decoy, T.opaque_2, u.p42, u.condition),
    ]:
        for p, v in [(RDF.type, G5.ApplicationFact), (G5.factApplication, T.target_app),
                     (G5.subject, subject), (G5.predicate, predicate), (G5.object, obj)]:
            g.add((node, p, v))
    if mutation == "wrong_join":
        g.set((u.condition_fact, G5.subject, u.unrelated))
    elif mutation == "unreviewed_mapping":
        g.remove((u.warrant, E.guardianWarrantEvidence, u.mapping_evidence))
    elif mutation == "foreign_fact":
        g.set((T.fact1, G5.factApplication, u.foreign_app))
    elif mutation == "reverse_edge":
        g.set((T.fact1, G5.subject, T.opaque_2))
        g.set((T.fact1, G5.object, T.opaque_1))
    before = set(g)
    result = evaluate(g)
    assert result["derived_world_facts"] is False
    assert set(g) == before
    if mutation == "none":
        assert len(result["conditional_results"]) == 1
        row = result["conditional_results"][0]
        assert row["subject"] == {"iri": str(T.opaque_0)}
        assert row["object"] == {"iri": str(T.opaque_2)}
        assert {w[1] for w in row["witnesses"]} == {str(u.p17), str(u.p83), str(u.p42)}
    else:
        assert not result["conditional_results"]
