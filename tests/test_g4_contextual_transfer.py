"""G4 adversarial structural transfer tests; use actual G1 reasoner in repository CI."""
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF
from scripts.g4_contextual_transfer import E, G4, evaluate

T = Namespace('urn:effo:g4:test:')


def scenario():
    g = Graph()
    for i in (1, 2, 3):
        a = T[f'app{i}']
        model, ctx = T[f'model{i}'], T[f'context{i}']
        g.add((a, RDF.type, E.ModelApplication))
        g.add((a, E.usesSpecification, model))
        g.add((a, E.applicationContext, ctx))
    def rule(i, name, inputs, result):
        r, app = T[name], T[f'app{i}']
        g.add((app, E.applicationRule, r))
        g.add((r, RDF.type, E.ScopedInferenceRule))
        g.add((r, E.ruleSpecification, T[f'model{i}']))
        g.add((r, E.ruleContext, T[f'context{i}']))
        g.add((r, E.ruleConclusion, T[result]))
        for x in inputs:
            g.add((r, E.rulePremise, T[x]))
    g.add((T.app1, E.applicationPremise, T.local_event))
    g.add((T.app2, E.applicationPremise, T.local_condition))
    rule(1, 'r1', ['local_event'], 'first_model_consequence')
    rule(2, 'r2', ['local_condition', 'second_model_input'], 'second_model_consequence')
    rule(3, 'r3', ['third_model_input'], 'third_model_consequence')
    def bridge(i, src_app, src, dst_app, dst):
        b, w = T[f'b{i}'], T[f'w{i}']
        g.add((b, RDF.type, G4.ContextualTransferBridge))
        for property_, value in (
            ('sourceApplication', T[src_app]), ('sourceProposition', T[src]),
            ('targetApplication', T[dst_app]), ('targetPremise', T[dst]),
            ('sourceContext', T[f'context{src_app[-1]}']),
            ('targetContext', T[f'context{dst_app[-1]}']), ('warrant', w)):
            g.add((b, G4[property_], value))
        g.add((b, G4.status, Literal('adopted')))
        g.add((w, RDF.type, E.GuardianInferenceWarrant))
        g.add((w, E.guardianWarrantPremise, T[src]))
        g.add((w, E.guardianWarrantConclusion, T[dst]))
        g.add((w, E.guardianWarrantContext, T[f'evaluation{i}']))
        g.add((w, E.guardianWarrantDisposition, Literal('supported')))
        g.add((w, E.guardianWarrantEvidence, T[f'evidence{i}']))
    bridge(1, 'app1', 'first_model_consequence', 'app2', 'second_model_input')
    bridge(2, 'app2', 'second_model_consequence', 'app3', 'third_model_input')
    return g


def outcomes(g):
    return evaluate(g)


def names(report):
    return {x['proposition'] for x in report['new_conditional_consequences']}


def test_three_different_model_contexts_new_consequence_and_no_input_mutation():
    g = scenario()
    before = set(g)
    r = outcomes(g)
    assert len(r['activated_bridges']) == 2
    assert names(r) == {str(T.second_model_consequence), str(T.third_model_consequence)}
    assert set(g) == before
    assert r['scientific_truth'] == 'not_assessed' and r['new_ontology_terms'] == 0
    assert all(x['source_witnesses'] for x in r['activated_bridges'])


def test_unadopted_bridge_never_auto_transfers():
    g = scenario()
    g.set((T.b1, G4.status, Literal('proposed')))
    r = outcomes(g)
    assert not r['activated_bridges']
    assert names(r) == set()


def test_a_quoted_statement_is_not_automatically_a_derived_premise():
    g = scenario()
    g.remove((T.app1, E.applicationPremise, T.local_event))
    g.add((T.quote, RDF.type, E.AssertionRecord))
    g.add((T.quote, E.assertsContent, T.first_model_consequence))
    assert names(outcomes(g)) == set()


def test_source_retraction_cuts_whole_chain():
    g = scenario()
    g.remove((T.app1, E.applicationPremise, T.local_event))
    assert names(outcomes(g)) == set()


def test_mismatched_target_context_fails_closed():
    g = scenario()
    g.set((T.b1, G4.targetContext, T.wrong_context))
    r = outcomes(g)
    assert not r['activated_bridges']
    assert r['rejected_bridges'][0]['reason'] == 'context mismatch'


def test_open_guardian_challenge_blocks_transfer_without_overriding_review():
    g = scenario()
    g.add((T.challenge, RDF.type, E.GuardianInferenceChallenge))
    g.add((T.challenge, E.guardianChallengeWarrant, T.w1))
    assert names(outcomes(g)) == set()


def test_warrant_cannot_claim_a_different_conclusion():
    g = scenario()
    g.set((T.w1, E.guardianWarrantConclusion, T.unrelated))
    assert names(outcomes(g)) == set()


def test_missing_evidence_does_not_activate_transfer():
    g = scenario()
    g.remove((T.w1, E.guardianWarrantEvidence, T.evidence1))
    assert names(outcomes(g)) == set()


def test_unknown_source_knowledge_is_not_inferred_from_bridge():
    g = scenario()
    g.set((T.b1, G4.sourceProposition, T.unknown))
    assert names(outcomes(g)) == set()


def test_incomplete_second_bridge_retains_local_first_transfer_only():
    g = scenario()
    g.remove((T.b2, G4.warrant, T.w2))
    r = outcomes(g)
    assert len(r['activated_bridges']) == 1
    assert names(r) == {str(T.second_model_consequence)}


def test_no_unqualified_factual_world_claim_is_created():
    g = scenario()
    r = outcomes(g)
    assert all(item['application'].startswith('urn:effo:g4:test:app')
               for item in r['new_conditional_consequences'])
    assert not list(g.subjects(RDF.type, E.ObservedChoiceRecord))


def test_domain_neutral_under_new_names():
    # Mechanism depends on roles and contracts, never financial vocabulary.
    g = scenario()
    assert str(T.third_model_consequence) in names(outcomes(g))
