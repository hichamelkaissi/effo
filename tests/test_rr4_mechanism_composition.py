"""RR4: authored, adversarial conditional multi-mechanism composition tests.

No test example is an independently unseen paper or independently verified event.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH

from scripts.rr4_mechanism_composition import (
    ROOT, E, R, MODULE, PROFILE, SHAPES, REVIEWS, COMPOSITIONS,
    schema_check, compose, qualified_view, assess,
)
from scripts.rr3_guarded_generalisation import evaluate as rr3_evaluate
from scripts.rr2_scoped_referents import load_input as load_rr2
from scripts.rr1_referent_acceptance import closure

G = Namespace('urn:effo:rr4:generic:')
GENREV = Path('tests/fixtures/representation-referent/rr4_generic_reviews.ttl')
GENCOMP = Path('tests/fixtures/representation-referent/rr4_generic_compositions.ttl')
GENPAT = Path('tests/fixtures/representation-referent/rr3_general_pattern.ttl')


def inputs():
    return (load_rr2(ROOT), Graph().parse(ROOT / REVIEWS, format='turtle'),
            Graph().parse(ROOT / COMPOSITIONS, format='turtle'))


def evaluate_with(reviews=None, compositions=None, pattern=None):
    data, base_reviews, base_comp = inputs()
    rv = reviews if reviews is not None else base_reviews
    cp = compositions if compositions is not None else base_comp
    return compose(rr3_evaluate(data, rv, pattern_graph=pattern), rv, cp)


def one(report=None):
    return (report or assess(ROOT))['compositions'][0]


def step(name, report=None):
    return next(x for x in one(report)['steps'] if x['step'] == str(R[name]))


def test_rr4_schema_exact_optional_dependency():
    assert schema_check(ROOT) == []
    graph = Graph().parse(ROOT / MODULE, format='turtle')
    iri = E['ontology/extensions/epistemology/scoped-mechanism-composition']
    assert set(graph.objects(iri, OWL.imports)) == {
        E['ontology/extensions/epistemology/guarded-cross-domain-generalisation']}


def test_two_small_information_classes_and_not_referents():
    graph = Graph().parse(ROOT / MODULE, format='turtle')
    assert set(graph.subjects(RDF.type, OWL.Class)) == {
        E.ScopedMechanismComposition, E.ConditionalCompositionStep}
    for cls in (E.ScopedMechanismComposition, E.ConditionalCompositionStep):
        assert (cls, RDFS.subClassOf, E.InformationContent) in graph
        assert (cls, RDFS.subClassOf, E.Occurrence) not in graph
    assert len(set(graph.subjects(RDF.type, OWL.ObjectProperty))) == 15
    assert len(set(graph.subjects(RDF.type, OWL.DatatypeProperty))) == 1


def test_all_terms_documented():
    graph = Graph().parse(ROOT / MODULE, format='turtle')
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        for term in graph.subjects(RDF.type, kind):
            assert graph.value(term, RDFS.label) and graph.value(term, RDFS.comment)


def test_forbidden_global_truth_or_causality_axioms():
    graph = Graph().parse(ROOT / MODULE, format='turtle')
    for forbidden in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
                      OWL.propertyChainAxiom, OWL.inverseOf, OWL.hasKey):
        assert not list(graph.triples((None, forbidden, None)))
    assert not list(graph.subjects(RDF.type, OWL.NamedIndividual))


def test_proposition_only_subproperties_no_denotation():
    graph = Graph().parse(ROOT / MODULE, format='turtle')
    abox = Graph()
    abox.add((R.stepJoint, E.conditionalCompositionStepConclusion, R.conditionalJoint))
    material = closure(graph, abox)
    assert (R.stepJoint, E.representationProposition, R.conditionalJoint) in material
    assert (R.stepJoint, RDF.type, E.ConditionalCompositionStep) in material
    assert (R.stepJoint, E.representationDenotes, R.conditionalJoint) not in material
    assert (R.stepJoint, RDF.type, E.PaymentActivity) not in material
    assert (R.conditionalJoint, RDF.type, E.Occurrence) not in material


def test_review_shapes_are_purely_advisory():
    g = Graph().parse(ROOT / SHAPES, format='turtle')
    shapes = set(g.subjects(RDF.type, SH.NodeShape))
    assert len(shapes) == 2
    for shape in shapes:
        assert g.value(shape, SH.severity) == SH.Warning
        assert g.value(shape, SH.targetClass) in {
            E.ScopedMechanismComposition, E.ConditionalCompositionStep}
        for p in g.objects(shape, SH.property):
            assert g.value(p, SH.severity) == SH.Warning


def test_four_independently_guarded_rr3_analyses():
    data, reviews, _ = inputs()
    rr3 = rr3_evaluate(data, reviews)
    assert rr3['status'] == 'passed'
    assert rr3['states'] == {'guarded_candidate': 4, 'structural_candidate': 0,
                              'review_required': 0}
    assert rr3['g5_adopted_conclusion_count'] == 0
    assert rr3['world_assertions_generated'] == 0


def test_local_success_and_goal():
    report = assess(ROOT)
    assert report['status'] == 'passed', report
    assert report['states'] == {'guarded_composition_candidate': 1,
                                'structural_composition_candidate': 0,
                                'review_required': 0}
    assert one(report)['goal'] == str(R.conditionalFinal)
    assert one(report)['step_count'] == 4
    assert report['adopted_premises'] == report['world_assertions_generated'] == 0


def test_true_conjunctive_and_join():
    row = step('stepJoint')
    assert set(row['premises']) == {str(R.conditionalBio), str(R.conditionalCare)}
    assert set(row['depends_on']) == {str(R.stepBio), str(R.stepCare)}
    assert row['status'] == 'guarded_step_candidate'
    assert step('stepFinal')['depends_on'] == [str(R.stepJoint)]


def test_every_step_retains_separate_source_and_warrant():
    comp = one()
    assert len({s['source'] for s in comp['steps']}) == 4
    assert len({s['warrant'] for s in comp['steps']}) == 4
    assert all(s['warrant_evidence'] and s['g5_source_witness']
               and s['g5_target_witness'] and s['source_rr2_graph']
               and s['target_rr2_graph'] for s in comp['steps'])


def test_original_inputs_unchanged():
    data, reviews, compositions = inputs()
    before = ({str(g.identifier): set(g) for g in data.graphs()},
              set(reviews), set(compositions))
    report = compose(rr3_evaluate(data, reviews), reviews, compositions)
    assert report['source_unchanged']
    assert before == ({str(g.identifier): set(g) for g in data.graphs()},
                      set(reviews), set(compositions))


def test_deterministic_regardless_of_rdf_insertion_order():
    data, reviews, comps = inputs()
    reversed_comp = Graph()
    for triple in reversed(list(comps)):
        reversed_comp.add(triple)
    rr3 = rr3_evaluate(data, reviews)
    assert one(compose(rr3, reviews, comps))['proof_id'] == one(compose(rr3, reviews, reversed_comp))['proof_id']


def test_independent_generic_g5_rule_not_ief5_vocab():
    report = assess(ROOT, reviews=ROOT / GENREV, compositions=ROOT / GENCOMP,
                    pattern_input=ROOT / GENPAT)
    assert report['status'] == 'passed'
    assert report['states']['guarded_composition_candidate'] == 1
    assert one(report)['step_count'] == 2
    assert report['rr3_g5_structural_candidate_count'] == 2


def test_generic_pattern_witnesses_are_not_financial_taxonomy_assertions():
    report = assess(ROOT, reviews=ROOT / GENREV, compositions=ROOT / GENCOMP,
                    pattern_input=ROOT / GENPAT)
    for s in one(report)['steps']:
        preds = [w[1] for name in ('g5_source_witness','g5_target_witness')
                 for w in s[name]['witnesses']]
        assert preds and all('ief5' not in p for p in preds)


def test_missing_explicit_parent_dependency_blocks_join():
    _, _, comps = inputs()
    comps.remove((R.stepJoint, E.conditionalCompositionStepDependsOn, R.stepCare))
    result = evaluate_with(compositions=comps)
    assert one(result)['status'] == 'review_required'
    assert 'unsupported or unlinked antecedent' in step('stepJoint', result)['review_reasons']
    assert step('stepFinal', result)['status'] == 'review_required'


def test_dependency_outside_composition_is_not_adopted():
    _, _, comps = inputs()
    comps.add((R.stepFinal, E.conditionalCompositionStepDependsOn, R.outsider))
    result = evaluate_with(compositions=comps)
    assert 'dependency outside named composition' in step('stepFinal', result)['review_reasons']
    assert one(result)['status'] == 'review_required'


def test_missing_member_step_is_not_inferred_into_composition():
    _, _, comps = inputs()
    comps.remove((R.integratedQuestion, E.scopedMechanismCompositionStep, R.stepBio))
    result = evaluate_with(compositions=comps)
    assert one(result)['status'] == 'review_required'


def test_untyped_step_cannot_be_executed():
    _, _, comps = inputs()
    comps.remove((R.stepCare, RDF.type, E.ConditionalCompositionStep))
    result = evaluate_with(compositions=comps)
    assert 'untyped conditional composition step' in step('stepCare', result)['review_reasons']


def test_missing_goal_blocks():
    _, _, comps = inputs()
    comps.remove((R.integratedQuestion, E.scopedMechanismCompositionGoal, R.conditionalFinal))
    assert one(evaluate_with(compositions=comps))['status'] == 'review_required'


def test_goal_not_derivable_blocks_without_adding_facts():
    _, _, comps = inputs()
    comps.set((R.integratedQuestion, E.scopedMechanismCompositionGoal, R.imaginedGoal))
    row = one(evaluate_with(compositions=comps))
    assert row['status'] == 'review_required'
    assert any('requested conclusion' in x for x in row['review_reasons'])


def test_composition_context_mismatch_blocks():
    _, _, comps = inputs()
    comps.set((R.integratedQuestion, E.scopedMechanismCompositionContext, R.alternativeContext))
    assert one(evaluate_with(compositions=comps))['status'] == 'review_required'


def test_step_context_mismatch_blocks_cross_context_transport():
    _, _, comps = inputs()
    comps.set((R.stepJoint, E.conditionalCompositionStepContext, R.alternativeContext))
    result = evaluate_with(compositions=comps)
    assert step('stepJoint', result)['status'] == 'review_required'
    assert one(result)['status'] == 'review_required'


def test_step_source_revision_must_be_explicitly_revalidated():
    _, _, comps = inputs()
    comps.set((R.stepBio, E.conditionalCompositionStepSource, R.undocumentedSourceV2))
    result = evaluate_with(compositions=comps)
    assert 'step source differs from RR3 review attribution' in step('stepBio', result)['review_reasons']


def test_step_conclusion_must_match_review_exactly():
    _, _, comps = inputs()
    comps.set((R.stepBio, E.conditionalCompositionStepConclusion, R.nearlySameMeaning))
    result = evaluate_with(compositions=comps)
    assert 'step conclusion differs from RR3 proposal' in step('stepBio', result)['review_reasons']
    assert one(result)['status'] == 'review_required'


def test_rr3_and_rr4_premise_sets_must_match():
    _, _, comps = inputs()
    comps.add((R.stepJoint, E.conditionalCompositionStepPremise, R.unreportedAssumption))
    result = evaluate_with(compositions=comps)
    assert 'step antecedents differ from RR3 reviewed premises' in step('stepJoint', result)['review_reasons']


def test_unrecorded_analogy_is_not_a_premise_automatically():
    _, reviews, comps = inputs()
    reviews.add((R.combinedReview, E.scopedGeneralisationAssessmentProposedPremise, R.appearsRelated))
    reviews.add((R.warrantC, E.guardianWarrantPremise, R.appearsRelated))
    comps.add((R.stepJoint, E.conditionalCompositionStepPremise, R.appearsRelated))
    result = evaluate_with(reviews=reviews, compositions=comps)
    assert one(result)['status'] == 'review_required'
    assert 'unsupported or unlinked antecedent' in step('stepJoint', result)['review_reasons']


def test_explicit_seeds_remain_hypothetical_and_allow_conditional_branch():
    _, reviews, comps = inputs()
    reviews.add((R.financeBiologyReview, E.scopedGeneralisationAssessmentProposedPremise, R.explicitHypothesis))
    reviews.add((R.warrantA, E.guardianWarrantPremise, R.explicitHypothesis))
    comps.add((R.stepBio, E.conditionalCompositionStepPremise, R.explicitHypothesis))
    comps.add((R.integratedQuestion, E.scopedMechanismCompositionSeedPremise, R.explicitHypothesis))
    result = evaluate_with(reviews=reviews, compositions=comps)
    assert one(result)['status'] == 'guarded_composition_candidate'
    assert one(result)['hypothetical_seeds'] == [str(R.explicitHypothesis)]
    assert result['adopted_premises'] == 0


def test_removed_explicit_seed_blocks_without_declaring_falsehood():
    _, reviews, comps = inputs()
    reviews.add((R.financeBiologyReview, E.scopedGeneralisationAssessmentProposedPremise, R.explicitHypothesis))
    reviews.add((R.warrantA, E.guardianWarrantPremise, R.explicitHypothesis))
    comps.add((R.stepBio, E.conditionalCompositionStepPremise, R.explicitHypothesis))
    result = evaluate_with(reviews=reviews, compositions=comps)
    assert one(result)['status'] == 'review_required'
    assert result['scientific_truth'] == 'not_assessed'


def test_challenged_guardian_blocks_descendants():
    _, reviews, comps = inputs()
    reviews.add((R.challengeNew, RDF.type, E.GuardianInferenceChallenge))
    reviews.add((R.challengeNew, E.guardianChallengeWarrant, R.warrantA))
    reviews.add((R.challengeNew, E.guardianChallengeEvidence, R.evidenceChallenge))
    result = evaluate_with(reviews=reviews, compositions=comps)
    assert one(result)['status'] == 'review_required'
    assert step('stepBio', result)['status'] == 'review_required'
    assert step('stepJoint', result)['status'] == 'review_required'


def test_warrant_evidence_removed_downgrades_not_truth_negation():
    _, reviews, comps = inputs()
    reviews.remove((R.warrantB, E.guardianWarrantEvidence, R.evidenceB))
    result = evaluate_with(reviews=reviews, compositions=comps)
    assert one(result)['status'] == 'review_required'
    assert 'RR3 assessment is not a guarded candidate' in step('stepCare', result)['review_reasons']


def test_invalid_guardian_record_is_a_gate_failure():
    data, reviews, comps = inputs()
    reviews.remove((R.warrantA, E.guardianWarrantConclusion, R.conditionalBio))
    rr3 = rr3_evaluate(data, reviews)
    result = compose(rr3, reviews, comps)
    assert rr3['g3_problems']
    assert result['status'] == 'failed'


def test_multiple_potential_sources_cannot_merge_ambiguous_proofs():
    _, _, comps = inputs()
    comps.set((R.stepCare, E.conditionalCompositionStepConclusion, R.conditionalBio))
    result = evaluate_with(compositions=comps)
    assert one(result)['status'] == 'review_required'
    assert 'multiple steps propose the same conclusion; provenance ambiguous' in one(result)['review_reasons']


def test_ambiguously_selected_review_is_rejected():
    _, _, comps = inputs()
    comps.add((R.stepBio, E.conditionalCompositionStepGeneralisationAssessment, R.combinedReview))
    result = evaluate_with(compositions=comps)
    assert one(result)['status'] == 'review_required'
    assert 'RR3 source assessment is not uniquely identified' in step('stepBio', result)['review_reasons']


def test_noniri_premise_is_review_required():
    _, _, comps = inputs()
    comps.add((R.stepJoint, E.conditionalCompositionStepPremise, Literal('unknown premise')))
    result = evaluate_with(compositions=comps)
    assert one(result)['status'] == 'review_required'


def test_cycle_is_detected_without_false_fixed_point():
    _, reviews, comps = inputs()
    reviews.add((R.financeBiologyReview, E.scopedGeneralisationAssessmentProposedPremise, R.conditionalJoint))
    reviews.add((R.warrantA, E.guardianWarrantPremise, R.conditionalJoint))
    comps.add((R.stepBio, E.conditionalCompositionStepPremise, R.conditionalJoint))
    comps.add((R.stepBio, E.conditionalCompositionStepDependsOn, R.stepJoint))
    result = evaluate_with(reviews=reviews, compositions=comps)
    assert one(result)['status'] == 'review_required'
    assert step('stepBio', result)['status'] == 'review_required'
    assert any('cyclic' in x for x in step('stepBio', result)['review_reasons'])


def test_competing_explanation_prevents_unqualified_guarded_status():
    _, _, comps = inputs()
    comps.add((R.integratedQuestion, E.scopedMechanismCompositionAlternativeExplanation, R.otherExplanation))
    result = evaluate_with(compositions=comps)
    assert one(result)['status'] == 'structural_composition_candidate'
    assert str(R.otherExplanation) in one(result)['alternatives']


def test_new_evidence_changes_proof_fingerprint_and_requires_recomputation():
    baseline = one()
    _, reviews, comps = inputs()
    reviews.set((R.warrantA, E.guardianWarrantEvidence, R.evidenceRevision))
    changed = one(evaluate_with(reviews=reviews, compositions=comps))
    assert changed['status'] == 'guarded_composition_candidate'
    assert changed['proof_id'] != baseline['proof_id']


def test_qualified_export_is_reified_scoped_kg_only():
    report = assess(ROOT)
    view = qualified_view(report)
    combined = set(t for g in view.graphs() for t in g)
    assert (R.integratedQuestion, RDF.type, E.ScopedMechanismComposition) in combined
    assert (R.stepBio, E.conditionalCompositionStepGeneralisationAssessment, R.financeBiologyReview) in combined
    assert (R.financeBiologyReview, E.scopedGeneralisationAssessmentReviewWarrant, R.warrantA) in combined
    assert (R.warrantA, E.guardianWarrantEvidence, R.evidenceA) in combined
    assert (R.stepBio, E.conditionalCompositionStepSource, R.sourceVersionA) in combined
    assert not any(p in (E.representationDenotes, E.applicationPremise, OWL.sameAs,
                         E.scopedNetworkLinkDescriptionFrom, E.scopedNetworkLinkDescriptionTo) for _,p,_ in combined)
    assert not any(o in (E.PaymentActivity, E.ScientificResult, E.RelationOccurrence)
                   for _,p,o in combined if p == RDF.type)


def test_qualified_export_repeatable_and_scoped():
    report = assess(ROOT)
    a = qualified_view(report)
    b = qualified_view(report)
    assert {str(g.identifier): set(g) for g in a.graphs()} == {
        str(g.identifier): set(g) for g in b.graphs()}
    assert all(str(g.identifier).startswith('urn:effo:rr4:graph:')
               for g in a.graphs() if len(g))


def test_strict_positive_bounds():
    data, reviews, comps = inputs()
    rr3 = rr3_evaluate(data, reviews)
    with pytest.raises(ValueError):
        compose(rr3, reviews, comps, max_steps=2)
    with pytest.raises(ValueError):
        compose(rr3, reviews, comps, max_steps=0)
    with pytest.raises(ValueError):
        compose(rr3, reviews, comps, max_compositions=0)


def test_no_independent_unseen_paper_claim():
    r = assess(ROOT)
    assert r['independent_unseen_papers'] == 'not_assessed'
    assert r['scientific_truth'] == 'not_assessed'
    assert r['owl_2_dl_consistency'] == 'not_assessed'
    assert r['rr3_g3_audit_status'] == 'passed'
    assert r['source_unchanged']


def test_optional_import_profile_has_no_extra_axioms():
    g = Graph().parse(ROOT / PROFILE, format='turtle')
    assert len(set(g.subjects(RDF.type, OWL.Ontology))) == 1
    assert len(set(g.subjects(RDF.type, OWL.Class))) == 0
    assert set(g.objects(E['ontology/profiles/effo-scoped-mechanism-composition-integration'], OWL.imports)) == {
        E['ontology/extensions/epistemology/scoped-mechanism-composition'],
        E['ontology/profiles/effo-guarded-generalisation-integration']}

DIRECT = Path('tests/fixtures/representation-referent/rr4_direct_warrants.ttl')


def direct_case(name, report):
    return next(x for x in report['compositions'] if x['composition'] == str(R[name]))


def direct_inputs():
    data, reviews, _ = inputs()
    comp = Graph().parse(ROOT / DIRECT, format='turtle')
    return data, reviews, comp


def direct_run(reviews=None, compositions=None):
    data, usual, full = direct_inputs()
    reviews = usual if reviews is None else reviews
    compositions = full if compositions is None else compositions
    return compose(rr3_evaluate(data, reviews), reviews, compositions)


def test_direct_and_hybrid_mechanism_routes_are_supported():
    report = direct_run()
    assert report['status'] == 'passed'
    assert report['states']['guarded_composition_candidate'] == 2
    hybrid = direct_case('hybridQuestion', report)
    standalone = direct_case('directQuestion', report)
    assert {x['review_route'] for x in hybrid['steps']} == {'rr3_guarded', 'direct_guardian'}
    assert {x['review_route'] for x in standalone['steps']} == {'direct_guardian'}
    assert all(x['warrant_evidence'] for y in report['compositions'] for x in y['steps'])
    assert report['rr4_g3_audit_status'] == 'passed'


def test_standalone_rule_is_not_an_rr3_analogy():
    report = direct_run()
    standalone = direct_case('directQuestion', report)
    assert standalone['hypothetical_seeds'] == [str(R.assumedCondition)]
    assert all(x['rr3_review'] is None and x['g5_source_witness'] is None
               for x in standalone['steps'])
    assert report['adopted_premises'] == report['world_assertions_generated'] == 0


def test_direct_warrant_conclusion_must_match():
    _, reviews, comp = direct_inputs()
    comp.set((R.rootWarrant, E.guardianWarrantConclusion, R.unrelated))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'
    assert any('direct warrant conclusion differs' in reason for x in direct_case('directQuestion', report)['steps'] for reason in x['review_reasons'])


def test_direct_warrant_premise_must_match_entire_rule():
    _, reviews, comp = direct_inputs()
    comp.add((R.rootWarrant, E.guardianWarrantPremise, R.hiddenUnstatedPremise))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'
    assert any('premises differ' in reason for x in direct_case('directQuestion', report)['steps'] for reason in x['review_reasons'])


def test_direct_warrant_challenge_blocks():
    _, reviews, comp = direct_inputs()
    comp.add((R.directChallenge, RDF.type, E.GuardianInferenceChallenge))
    comp.add((R.directChallenge, E.guardianChallengeWarrant, R.rootWarrant))
    comp.add((R.directChallenge, E.guardianChallengeEvidence, R.newCounterEvidence))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'
    assert any('open challenge' in reason for x in direct_case('directQuestion', report)['steps'] for reason in x['review_reasons'])


def test_direct_warrant_evidence_is_not_optional():
    _, reviews, comp = direct_inputs()
    comp.remove((R.rootWarrant, E.guardianWarrantEvidence, R.directEvidenceA))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'
    assert any('lacks identified evidence' in reason for x in direct_case('directQuestion', report)['steps'] for reason in x['review_reasons'])


def test_direct_warrant_context_is_not_transferable_automatically():
    _, reviews, comp = direct_inputs()
    comp.set((R.rootWarrant, E.guardianWarrantContext, R.alternativeReview))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'


def test_direct_rule_cannot_skip_unasserted_seed():
    _, reviews, comp = direct_inputs()
    comp.remove((R.directQuestion, E.scopedMechanismCompositionSeedPremise, R.assumedCondition))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'
    assert direct_case('hybridQuestion', report)['status'] == 'guarded_composition_candidate'


def test_no_route_or_two_routes_are_rejected():
    _, reviews, comp = direct_inputs()
    comp.add((R.hybridRR3, E.conditionalCompositionStepWarrant, R.rootWarrant))
    comp.remove((R.directChild, E.conditionalCompositionStepWarrant, R.childWarrant))
    report = direct_run(reviews, comp)
    assert direct_case('hybridQuestion', report)['status'] == 'review_required'
    assert direct_case('directQuestion', report)['status'] == 'review_required'


def test_missing_direct_warrant_type_is_rejected():
    _, reviews, comp = direct_inputs()
    comp.remove((R.childWarrant, RDF.type, E.GuardianInferenceWarrant))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'


def test_direct_evidence_revision_changes_proof_identity():
    baseline = direct_case('directQuestion', direct_run())
    _, reviews, comp = direct_inputs()
    comp.set((R.childWarrant, E.guardianWarrantEvidence, R.reassessedEvidence))
    revised = direct_case('directQuestion', direct_run(reviews, comp))
    assert revised['status'] == 'guarded_composition_candidate'
    assert revised['proof_id'] != baseline['proof_id']


def test_qualified_hybrid_kg_keeps_warrant_evidence_and_seeds():
    report = direct_run()
    graph = set(t for g in qualified_view(report).graphs() for t in g)
    assert (R.hybridDirect, E.conditionalCompositionStepWarrant, R.hybridWarrant) in graph
    assert (R.hybridWarrant, E.guardianWarrantEvidence, R.independentEvidence) in graph
    assert (R.directQuestion, E.scopedMechanismCompositionSeedPremise, R.assumedCondition) in graph
    assert (R.rootWarrant, E.guardianWarrantDisposition, Literal('supported')) in graph
    assert not any(p == E.representationDenotes for _, p, _ in graph)


def test_ambiguous_optional_model_is_not_silently_ignored():
    _, reviews, comp = direct_inputs()
    comp.add((R.hybridDirect, E.conditionalCompositionStepModel, R.modelA))
    comp.add((R.hybridDirect, E.conditionalCompositionStepModel, R.modelB))
    comp.add((R.directQuestion, E.scopedMechanismCompositionModel, R.modelA))
    comp.add((R.directQuestion, E.scopedMechanismCompositionModel, R.modelB))
    report = direct_run(reviews, comp)
    assert direct_case('hybridQuestion', report)['status'] == 'review_required'
    assert direct_case('directQuestion', report)['status'] == 'review_required'


def test_direct_g3_invalid_warrant_fails_engineering_not_just_candidate():
    _, reviews, comp = direct_inputs()
    comp.remove((R.rootWarrant, E.guardianWarrantContext, R.directContext))
    report = direct_run(reviews, comp)
    assert report['status'] == 'failed'
    assert report['rr4_g3_problems']


def test_export_does_not_falsely_report_a_withdrawn_warrant_as_supported():
    _, reviews, comp = direct_inputs()
    comp.set((R.childWarrant, E.guardianWarrantDisposition, Literal('withdrawn')))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'
    out = set(t for graph in qualified_view(report).graphs() for t in graph)
    assert (R.childWarrant, E.guardianWarrantDisposition, Literal('withdrawn')) in out
    assert (R.childWarrant, E.guardianWarrantDisposition, Literal('supported')) not in out


def test_export_does_not_forge_warrant_conclusion_from_requested_step():
    _, reviews, comp = direct_inputs()
    comp.set((R.rootWarrant, E.guardianWarrantConclusion, R.unrelated))
    result = direct_run(reviews, comp)
    triples = set(t for g in qualified_view(result).graphs() for t in g)
    assert (R.rootWarrant, E.guardianWarrantConclusion, R.unrelated) in triples
    assert (R.rootWarrant, E.guardianWarrantConclusion, R.intermediateClaim) not in triples


def test_export_keeps_rr3_source_conclusion_on_mismatched_step():
    _, reviews, comps = inputs()
    comps.set((R.stepBio, E.conditionalCompositionStepConclusion, R.forgedTarget))
    result = evaluate_with(reviews=reviews, compositions=comps)
    assert one(result)['status'] == 'review_required'
    triples = set(t for g in qualified_view(result).graphs() for t in g)
    assert (R.financeBiologyReview, E.scopedGeneralisationAssessmentCandidateConclusion, R.conditionalBio) in triples
    assert (R.financeBiologyReview, E.scopedGeneralisationAssessmentCandidateConclusion, R.forgedTarget) not in triples


def test_export_does_not_invent_missing_step_type():
    _, reviews, comps = inputs()
    comps.remove((R.stepBio, RDF.type, E.ConditionalCompositionStep))
    result = evaluate_with(reviews=reviews, compositions=comps)
    triples = set(t for g in qualified_view(result).graphs() for t in g)
    assert (R.stepBio, RDF.type, E.ConditionalCompositionStep) not in triples
    assert one(result)['status'] == 'review_required'


def test_literal_guardian_evidence_does_not_become_a_fake_resource_iri():
    _, reviews, comp = direct_inputs()
    comp.set((R.rootWarrant, E.guardianWarrantEvidence, Literal('alleged evidence')))
    report = direct_run(reviews, comp)
    assert direct_case('directQuestion', report)['status'] == 'review_required'
    root = next(x for x in direct_case('directQuestion', report)['steps'] if x['step']==str(R.directRoot))
    assert 'warrant evidence and premises must use resource IRIs' in root['review_reasons']
    triples = set(t for g in qualified_view(report).graphs() for t in g)
    assert not list(t for t in triples if t[0] == R.rootWarrant and t[1] == E.guardianWarrantEvidence)


def test_strict_engineering_gate_does_not_vacuously_pass_empty_composition_set():
    data, reviews, _ = inputs()
    rr3 = rr3_evaluate(data, reviews)
    empty = compose(rr3, reviews, Graph())
    assert empty['status'] == 'failed'
    assert empty['composition_count'] == 0


# A4.1: evaluator-authored cross-paper composition. The connecting rule is
# a hypothetical synthesis, not a conclusion attributed to either paper.
A4 = Namespace("urn:effo:a41:paper-composition:")


def a41_inputs():
    import json
    manifest = json.loads((ROOT / "docs/specifications/evaluation/a2-paper-benchmark.json").read_text(encoding="utf-8"))
    papers = {p["id"]: p for p in manifest["cases"]}
    # Combine two previously tested paper abstractions with a separately
    # attributed analytical hypothesis about joint scenario assessment.
    rows = [papers["climate_resilience"], papers["debt_bargaining"]]
    _, reviews, _ = inputs()
    g = Graph()
    g.add((A4.composition, RDF.type, E.ScopedMechanismComposition))
    g.add((A4.composition, E.scopedMechanismCompositionContext, A4.context))
    g.add((A4.composition, E.scopedMechanismCompositionSource, A4.synthesis_source))
    g.add((A4.composition, E.scopedMechanismCompositionGoal, A4.joint_assessment_candidate))
    g.add((A4.synthesis_source, RDF.type, E.SourceVersion))
    outputs = []
    for i, paper in enumerate(rows):
        source = A4[paper["id"] + "_source"]
        g.add((source, RDF.type, E.SourceVersion))
        g.add((source, E.sourceIdentifier, Literal("doi:" + paper["doi"])))
        rule = paper["rules"][0]
        premises = [A4[p] for p in rule["premises"]]
        output = A4[rule["conclusion"]]
        outputs.append(output)
        for premise in premises:
            g.add((A4.composition, E.scopedMechanismCompositionSeedPremise, premise))
        _a41_step(g, i, source, premises, output, [])
    # An authored bridge, not an assertion that the two mechanisms coexist
    # in any observed economy. A separate seed makes this condition explicit.
    g.add((A4.composition, E.scopedMechanismCompositionSeedPremise, A4.joint_applicability_assumed))
    _a41_step(g, 2, A4.synthesis_source, outputs + [A4.joint_applicability_assumed],
              A4.joint_assessment_candidate, [A4.step0, A4.step1])
    return reviews, g


def _a41_step(g, i, source, premises, conclusion, parents):
    step, warrant, evidence = (A4[k + str(i)] for k in ("step", "warrant", "evidence"))
    g.add((A4.composition, E.scopedMechanismCompositionStep, step))
    for triple in (
        (step, RDF.type, E.ConditionalCompositionStep),
        (step, E.conditionalCompositionStepWarrant, warrant),
        (step, E.conditionalCompositionStepContext, A4.context),
        (step, E.conditionalCompositionStepSource, source),
        (step, E.conditionalCompositionStepConclusion, conclusion),
        (warrant, RDF.type, E.GuardianInferenceWarrant),
        (warrant, E.guardianWarrantConclusion, conclusion),
        (warrant, E.guardianWarrantContext, A4.context),
        (warrant, E.guardianWarrantDisposition, Literal("supported")),
        (warrant, E.guardianWarrantEvidence, evidence),
        (evidence, RDF.type, E.EvidenceItem),
        (evidence, E.evidenceSource, source),
    ):
        g.add(triple)
    for premise in premises:
        g.add((step, E.conditionalCompositionStepPremise, premise))
        g.add((warrant, E.guardianWarrantPremise, premise))
    for parent in parents:
        g.add((step, E.conditionalCompositionStepDependsOn, parent))


@pytest.mark.parametrize("mutation,expected", [
    ("none", "guarded_composition_candidate"),
    ("missing_bridge_assumption", "review_required"),
    ("missing_dependency", "review_required"),
    ("withdrawn_warrant", "review_required"),
    ("different_context", "review_required"),
    ("competing_explanation", "structural_composition_candidate"),
])
def test_a41_cross_paper_composition(mutation, expected):
    reviews, g = a41_inputs()
    if mutation == "missing_bridge_assumption":
        g.remove((A4.composition, E.scopedMechanismCompositionSeedPremise, A4.joint_applicability_assumed))
    elif mutation == "missing_dependency":
        g.remove((A4.step2, E.conditionalCompositionStepDependsOn, A4.step0))
    elif mutation == "withdrawn_warrant":
        g.set((A4.warrant0, E.guardianWarrantDisposition, Literal("withdrawn")))
    elif mutation == "different_context":
        g.set((A4.step1, E.conditionalCompositionStepContext, A4.other_context))
    elif mutation == "competing_explanation":
        g.add((A4.composition, E.scopedMechanismCompositionAlternativeExplanation, A4.alternative))
    data, _, _ = inputs()
    before = set(g), set(reviews)
    report = compose(rr3_evaluate(data, reviews), reviews, g)
    assert report["status"] == "passed", report
    row = report["compositions"][0]
    assert row["status"] == expected, row
    assert row["goal"] == str(A4.joint_assessment_candidate)
    assert row["step_count"] == 3
    assert len({s["source"] for s in row["steps"]}) == 3
    assert report["adopted_premises"] == report["world_assertions_generated"] == 0
    assert report["scientific_truth"] == "not_assessed"
    assert (set(g), set(reviews)) == before
    kg = {t for graph in qualified_view(report).graphs() for t in graph}
    assert (A4.step2, E.conditionalCompositionStepSource, A4.synthesis_source) in kg
    dependency = (A4.step2, E.conditionalCompositionStepDependsOn, A4.step0)
    assert (dependency in kg) == (dependency in g)
    assert not any(p in (E.applicationPremise, E.representationDenotes, OWL.sameAs) for _, p, _ in kg)
    assert not any(p == RDF.type and o in (E.ScientificResult, E.PaymentActivity) for _, p, o in kg)
