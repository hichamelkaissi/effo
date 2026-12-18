"""ML4: open-world sequential learning, policy update and dynamic decision competencies.

Uses synthetic test ABoxes only; separates RDF retrieval, bounded RDFS typing,
optional evidence reviews and actual OWL/HermiT reasoning. Missing facts are
unknown rather than false. Warnings are not methodological verdicts.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, URIRef, Variable, XSD
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))  # established EFFO scripts are repository modules
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:ml4:finance:')
U = Namespace('urn:effo:ml4:unseen:')
A = Namespace('urn:effo:ml4:ambiguous:')
ONTOLOGY = E['ontology/domains/machine-learning-sequential-decisions']
TASKS = E['ontology/domains/machine-learning-tasks']
DECISIONS = E['ontology/core/decisions']
FILES = {
    'ml1': 'ontology/domains/machine-learning/learning-activity.ttl',
    'ml2': 'ontology/domains/machine-learning/learning-tasks.ttl',
    'ml3': 'ontology/domains/machine-learning/validation-and-generalisation.ttl',
    'ml4': 'ontology/domains/machine-learning/sequential-decision-learning.ttl',
    'shapes': 'constraints/domains/machine-learning/sequential-decision-review.ttl',
    'finance': 'tests/fixtures/domains/machine-learning/ml4_financial_policy_updates.ttl',
    'unseen': 'tests/fixtures/domains/machine-learning/ml4_unseen_science_decisions.ttl',
    'ambiguous': 'tests/fixtures/domains/machine-learning/ml4_ambiguous_online_feedback.ttl',
}
COMPETENCIES = ROOT / 'docs/specifications/domains/machine-learning-ml4-competencies.json'
SOURCES = ROOT / 'docs/specifications/domains/machine-learning-ml4-source-map.json'
PROPERTIES = {
    'interactionTask': (E.LearningInteractionRecord, E.LearningTaskSpecification),
    'interactionInformation': (E.LearningInteractionRecord, E.Entity),
    'interactionProposedAlternative': (E.LearningInteractionRecord, E.DecisionAlternative),
    'interactionRecordedChoice': (E.LearningInteractionRecord, E.ObservedChoiceRecord),
    'interactionFeedback': (E.LearningInteractionRecord, E.Entity),
    'interactionBehaviourPolicy': (E.LearningInteractionRecord, E.ModelSpecification),
    'interactionTargetPolicy': (E.LearningInteractionRecord, E.ModelSpecification),
    'interactionNext': (E.LearningInteractionRecord, E.LearningInteractionRecord),
    'interactionContext': (E.LearningInteractionRecord, E.Context),
    'interactionTime': (E.LearningInteractionRecord, E.TemporalContext),
    'interactionSource': (E.LearningInteractionRecord, E.SourceVersion),
    'interactionAssumption': (E.LearningInteractionRecord, E.Proposition),
    'policyRevisionOf': (E.ModelSpecification, E.ModelSpecification),
}


def graph(name):
    return Graph().parse(ROOT / FILES[name], format='turtle')


def copy_graph(data):
    result = Graph()
    result += data
    return result


def inferred_types(data, schema):
    """Bounded explicit RDFS domain/range/class ancestry; not OWL DL proof."""
    out = copy_graph(data)
    out += schema
    for _ in range(8):
        old = len(out)
        for subject, predicate, obj in list(out):
            for domain in schema.objects(predicate, RDFS.domain):
                out.add((subject, RDF.type, domain))
            if isinstance(obj, URIRef):
                for rng in schema.objects(predicate, RDFS.range):
                    out.add((obj, RDF.type, rng))
            if predicate == RDF.type:
                for superclass in schema.objects(obj, RDFS.subClassOf):
                    out.add((subject, RDF.type, superclass))
        if len(out) == old:
            return out
    raise AssertionError('RDFS closure exceeded bounded local test iterations')


def review_queries():
    shapes = graph('shapes')
    queries = {}
    for shape in [E.ML4InteractionReview, E.ML4PolicyRevisionReview]:
        for item in shapes.objects(shape, SH.sparql):
            message = str(shapes.value(item, SH.message))
            text = str(shapes.value(item, SH.select))
            for key, needle in [('offpolicy', 'Behaviour and evaluation policies'),
                                ('override', 'Proposed and recorded'),
                                ('chronology', 'recorded successor'),
                                ('revisioncycle', 'revision relation contains')]:
                if needle in message:
                    assert key not in queries
                    queries[key] = text
    assert set(queries) == {'offpolicy', 'override', 'chronology', 'revisioncycle'}
    return queries


def warnings(data, subject):
    return {k: set(map(tuple, data.query(q, initBindings={Variable('this'): subject})))
            for k, q in review_queries().items()}


def warning_kinds(data, subject):
    return {k for k, rows in warnings(data, subject).items() if rows}


@pytest.fixture(scope='module')
def ontology(): return graph('ml4')


@pytest.fixture(scope='module')
def finance(): return graph('finance')


@pytest.fixture(scope='module')
def unseen(): return graph('unseen')


@pytest.fixture(scope='module')
def ambiguous(): return graph('ambiguous')


@pytest.mark.parametrize('name', sorted(FILES))
def test_all_ml4_and_prior_ml_turtle_parses(name):
    assert len(graph(name)) >= 17


@pytest.mark.parametrize('path', [COMPETENCIES, SOURCES])
def test_json_specifications_parse(path):
    assert json.loads(path.read_text(encoding='utf-8'))


def test_exact_one_reusable_class(ontology):
    assert set(ontology.subjects(RDF.type, OWL.Class)) == {E.LearningInteractionRecord}
    assert (E.LearningInteractionRecord, RDFS.subClassOf, E.InformationContent) in ontology


def test_no_domain_instances_in_tbox(ontology):
    assert not list(ontology.subjects(RDF.type, OWL.NamedIndividual))
    assert not list(ontology.subjects(RDF.type, E.LearningInteractionRecord))


def test_exact_reused_class_link_contract(ontology):
    assert set(ontology.subjects(RDF.type, OWL.ObjectProperty)) == {E[k] for k in PROPERTIES}
    assert not list(ontology.subjects(RDF.type, OWL.DatatypeProperty))


@pytest.mark.parametrize('property_name', sorted(PROPERTIES))
def test_all_domain_and_range_axioms(ontology, property_name):
    p = E[property_name]
    dom, rng = PROPERTIES[property_name]
    assert set(ontology.objects(p, RDFS.domain)) == {dom}
    assert set(ontology.objects(p, RDFS.range)) == {rng}
    assert (p, RDFS.label, None) in ontology
    assert (p, RDFS.comment, None) in ontology


def test_only_two_optional_imports(ontology):
    assert set(ontology.subjects(RDF.type, OWL.Ontology)) == {ONTOLOGY}
    assert set(ontology.objects(ONTOLOGY, OWL.imports)) == {TASKS, DECISIONS}
    assert (ONTOLOGY, OWL.versionIRI,
            E['ontology/domains/machine-learning-sequential-decisions/0.1.0-alpha.1']) in ontology


def test_new_module_does_not_override_prior_terms(ontology):
    previous = graph('ml1') + graph('ml2') + graph('ml3')
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual):
        assert not set(ontology.subjects(RDF.type, kind)) & set(previous.subjects(RDF.type, kind))


def test_no_universal_markov_optimality_or_closed_paradigm(ontology):
    for forbidden in [OWL.disjointWith, OWL.equivalentClass, OWL.sameAs,
                      OWL.propertyChainAxiom, OWL.oneOf, OWL.allValuesFrom,
                      OWL.someValuesFrom, OWL.maxCardinality, OWL.minCardinality]:
        assert not list(ontology.triples((None, forbidden, None)))


def test_one_successor_link_is_not_transitive_by_owl(ontology):
    assert (E.interactionNext, RDF.type, OWL.TransitiveProperty) not in ontology
    assert (E.interactionNext, RDF.type, OWL.FunctionalProperty) not in ontology


def test_bounded_rdfs_inferrs_record_as_information_content(ontology, ambiguous):
    data = copy_graph(ambiguous)
    data.remove((A.step, RDF.type, E.LearningInteractionRecord))
    types = inferred_types(data, ontology)
    assert (A.step, RDF.type, E.LearningInteractionRecord) in types
    assert (A.step, RDF.type, E.InformationContent) in types


def test_bounded_rdfs_inferrs_target_policy_class(ontology, ambiguous):
    data = copy_graph(ambiguous)
    data.remove((A.policy2, RDF.type, E.ModelSpecification))
    types = inferred_types(data, ontology)
    assert (A.policy2, RDF.type, E.ModelSpecification) in types


def test_record_vs_learning_activity_not_conflated(ontology, finance):
    facts = inferred_types(finance, ontology)
    assert (F.step1, RDF.type, E.InformationContent) in facts
    assert (F.step1, RDF.type, E.MachineLearningActivity) not in facts
    assert (F.learningUpdate, RDF.type, E.MachineLearningActivity) in finance
    assert F.step1 != F.learningUpdate


def test_proposed_action_is_not_an_observed_choice_record(finance):
    assert (F.step1, E.interactionProposedAlternative, F.alternativeHold) in finance
    assert (F.step1, E.interactionRecordedChoice, F.choice1) in finance
    assert (F.choice1, E.selectedAlternative, F.alternativeReduce) in finance
    assert F.alternativeHold != F.alternativeReduce


def test_financial_policy_revision_linked_to_update_activity(finance):
    assert (F.policyV2, E.policyRevisionOf, F.policyV1) in finance
    assert (F.learningUpdate, E.learningInput, F.step1) in finance
    assert (F.learningUpdate, E.learningOutput, F.policyV2) in finance
    assert (F.learningUpdate, E.learningTask, F.task) in finance


def test_financial_policy_revision_chain_query(finance):
    rows = finance.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?new ?old WHERE { ?new e:policyRevisionOf+ ?old . }''')
    assert {(row.new, row.old) for row in rows} == {(F.policyV2, F.policyV1)}


def test_multi_step_join_links_task_learning_update_and_observations(finance):
    q = '''PREFIX e: <https://w3id.org/effo/>
    SELECT ?step ?next ?policy ?feedback WHERE {
      ?learning e:learningInput ?step ; e:learningOutput ?policy ; e:learningTask ?task .
      ?step e:interactionTask ?task ; e:interactionNext ?next ; e:interactionFeedback ?feedback .
    }'''
    assert set(map(tuple, finance.query(q))) == {(F.step1, F.step2, F.policyV2, F.feedback1)}


def test_two_policies_can_differ_in_same_record(finance):
    assert (F.step1, E.interactionBehaviourPolicy, F.policyV1) in finance
    assert (F.step1, E.interactionTargetPolicy, F.policyV2) in finance
    assert F.policyV1 != F.policyV2


def test_same_policy_can_be_used_for_behaviour_and_target(finance):
    assert (F.step2, E.interactionBehaviourPolicy, F.policyV2) in finance
    assert (F.step2, E.interactionTargetPolicy, F.policyV2) in finance


def test_sources_feedback_and_times_remain_separate(finance):
    assert (F.step1, E.interactionSource, F.source1) in finance
    assert (F.feedback1, E.statisticalDatumSource, F.source1) in finance
    assert (F.step1, E.interactionTime, F.period1) in finance
    assert (F.step2, E.interactionTime, F.period2) in finance
    assert F.source1 != F.feedback1 != F.period1


def test_learning_output_not_asserted_profitable_or_actual_trade(finance):
    assert (F.performanceClaim, RDF.type, E.Proposition) in finance
    assert (F.reportedClaim, E.assertsContent, F.performanceClaim) in finance
    for cls in [E.PaymentActivity, E.MarketTransaction, E.FinancialLossEvent]:
        assert not list(finance.subjects(RDF.type, cls))
    assert (F.policyV2, RDF.type, E.ModelSpecification) in finance
    assert (F.policyV2, RDF.type, E.MarketTransaction) not in finance


def test_reported_success_separate_from_evaluated_evidence(finance):
    assert (F.evaluation, E.assessmentConclusion, E.Inconclusive) in finance
    assert (F.evaluation, E.assessmentTarget, F.policyV2) in finance
    assert (F.evaluation, E.hasEvidence, F.evidence1) in finance
    assert (F.reportedClaim, E.stance, E.Questioned) in finance


def test_financial_explicit_assumption_not_verification(finance):
    assert (F.step1, E.interactionAssumption, F.stableExecutionCosts) in finance
    assert (F.stableExecutionCosts, RDF.type, E.Proposition) in finance
    assert (F.stableExecutionCosts, RDF.type, E.ScientificResult) not in finance


def test_financial_source_and_assessment_join(finance):
    q = '''PREFIX e: <https://w3id.org/effo/>
      SELECT ?source ?policy ?conclusion WHERE {
        ?step e:interactionSource ?source ; e:interactionTargetPolicy ?policy .
        ?assessment e:assessmentTarget ?policy ; e:assessmentConclusion ?conclusion .
      }'''
    assert (F.source1, F.policyV2, E.Inconclusive) in set(map(tuple, finance.query(q)))


def test_optional_reviews_are_warning_only_open_shapes():
    g = graph('shapes')
    assert set(g.subjects(RDF.type, SH.NodeShape)) == {
        E.ML4InteractionReview, E.ML4PolicyRevisionReview}
    assert set(g.objects(None, SH.severity)) == {SH.Warning}
    for forbidden in (SH.closed, SH.minCount, SH.maxCount, SH['in'], SH.rule):
        assert not list(g.triples((None, forbidden, None)))
    assert (E.ML4PolicyRevisionReview, SH.targetSubjectsOf, E.policyRevisionOf) in g


def test_shape_has_all_optional_paths():
    g = graph('shapes')
    for p in PROPERTIES:
        assert any(g.value(item, SH.path) == E[p]
                   for _, item in g.subject_objects(SH.property)), p


def test_all_four_review_queries_execute():
    queries = review_queries()
    for q in queries.values():
        assert 'SELECT $this' in q
        list(graph('finance').query(q, initBindings={Variable('this'): F.step1}))


def test_financial_offpolicy_and_override_flagged_not_rejected(finance):
    assert warning_kinds(finance, F.step1) == {'offpolicy', 'override'}


def test_financial_second_step_has_no_recorded_warning(finance):
    assert not warning_kinds(finance, F.step2)


def test_missing_behaviour_policy_is_unknown_not_invalid(ambiguous):
    assert not warning_kinds(ambiguous, A.step)
    assert (A.step, E.interactionTargetPolicy, A.policy2) in ambiguous


def test_missing_feedback_does_not_imply_zero_or_failure(ambiguous):
    assert not list(ambiguous.objects(A.step, E.interactionFeedback))
    assert (A.step, E.interactionFeedback, Literal('0', datatype=XSD.decimal)) not in ambiguous
    assert not list(ambiguous.subjects(RDF.type, E.PaymentActivity))


def test_added_target_without_behaviour_still_not_an_offpolicy_verdict(ambiguous):
    candidate = copy_graph(ambiguous)
    candidate.add((A.step, E.interactionTargetPolicy, A.policy1))
    assert not warning_kinds(candidate, A.step)


def test_offpolicy_warning_disappears_when_target_equals_behaviour(finance):
    data = copy_graph(finance)
    data.remove((F.step1, E.interactionTargetPolicy, F.policyV2))
    data.add((F.step1, E.interactionTargetPolicy, F.policyV1))
    assert 'offpolicy' not in warning_kinds(data, F.step1)


def test_override_warning_disappears_when_alternatives_match(finance):
    data = copy_graph(finance)
    data.remove((F.choice1, E.selectedAlternative, F.alternativeReduce))
    data.add((F.choice1, E.selectedAlternative, F.alternativeHold))
    assert 'override' not in warning_kinds(data, F.step1)


def test_earlier_exact_successor_time_triggers_review(finance):
    data = copy_graph(finance)
    data.remove((F.instant2, E.endpointValue, Literal('2026-02-10T09:01:00Z', datatype=XSD.dateTime)))
    data.add((F.instant2, E.endpointValue, Literal('2026-02-10T08:59:00Z', datatype=XSD.dateTime)))
    assert 'chronology' in warning_kinds(data, F.step1)


def test_incomparable_time_domains_do_not_trigger_false_comparison(finance):
    data = copy_graph(finance)
    data.remove((F.period2, E.temporalDomain, E.OffsetInstant))
    data.add((F.period2, E.temporalDomain, E.CivilDate))
    data.remove((F.instant2, E.endpointValue, Literal('2026-02-10T09:01:00Z', datatype=XSD.dateTime)))
    data.add((F.instant2, E.endpointValue, Literal('2026-02-10T08:59:00Z', datatype=XSD.dateTime)))
    assert 'chronology' not in warning_kinds(data, F.step1)


def test_missing_exact_time_does_not_trigger_review(finance):
    data = copy_graph(finance)
    data.remove((F.instant2, E.endpointMode, E.Exact))
    data.add((F.instant2, E.endpointMode, E.Imprecise))
    assert 'chronology' not in warning_kinds(data, F.step1)


def test_revision_chain_does_not_trigger_cycle_warning(ambiguous):
    assert not warning_kinds(ambiguous, A.policy1)
    assert not warning_kinds(ambiguous, A.policy2)


def test_explicit_cycle_in_policy_revisions_triggers_review(ambiguous):
    data = copy_graph(ambiguous)
    data.add((A.policy0, E.policyRevisionOf, A.policy2))
    assert 'revisioncycle' in warning_kinds(data, A.policy0)
    assert 'revisioncycle' in warning_kinds(data, A.policy1)
    assert 'revisioncycle' in warning_kinds(data, A.policy2)


def test_revision_cycle_is_not_an_owl_identity_axiom(ontology, ambiguous):
    data = copy_graph(ambiguous)
    data.add((A.policy0, E.policyRevisionOf, A.policy2))
    assert not list(data.triples((None, OWL.sameAs, None)))
    assert (E.policyRevisionOf, RDF.type, OWL.TransitiveProperty) not in ontology


def test_nonfinancial_science_reuses_exact_same_schema(unseen):
    assert (U.stepA, RDF.type, E.LearningInteractionRecord) in unseen
    assert (U.stepB, RDF.type, E.LearningInteractionRecord) in unseen
    assert (U.task, RDF.type, E.LearningTaskSpecification) in unseen
    assert (U.policyB, E.policyRevisionOf, U.policyA) in unseen
    for cls in [E.FinancialInstrument, E.MarketTransaction, E.PaymentActivity]:
        assert not list(unseen.subjects(RDF.type, cls))


def test_unseen_cross_domain_join_policy_updated_from_observation(unseen):
    q = '''PREFIX e: <https://w3id.org/effo/>
      SELECT ?observation ?updatedPolicy WHERE {
        ?run e:learningInput ?step ; e:learningOutput ?updatedPolicy .
        ?step e:interactionInformation ?observation .
      }'''
    assert set(map(tuple, unseen.query(q))) == {(U.observation, U.policyB)}


def test_unseen_multiple_methods_without_closed_taxonomy(unseen):
    assert set(unseen.objects(U.task, E.taskApproach)) == {
        U.uncertaintyGuidedSampling, U.humanAssistedAdaptation}
    assert not any(p == OWL.disjointWith for _, p, _ in unseen)


def test_unseen_reports_competing_source_versions_not_truth(unseen):
    assert (U.newStatement, E.supersedes, U.oldStatement) in unseen
    assert (U.newStatement, E.assertsContent, U.claim) in unseen
    assert (U.assessment, E.assessmentConclusion, E.Inconclusive) in unseen
    assert (U.measurement, E.evidenceSource, U.laterNotebook) in unseen


def test_unseen_policy_not_financial_contract(unseen):
    assert (U.policyB, RDF.type, E.ModelSpecification) in unseen
    assert (U.policyB, RDF.type, E.FinancialInstrument) not in unseen
    assert (U.stepA, RDF.type, E.PaymentActivity) not in unseen


def test_unseen_no_offpolicy_warning_when_not_recorded(unseen):
    assert not warning_kinds(unseen, U.stepA)
    assert not warning_kinds(unseen, U.stepB)


def test_ambiguous_online_case_requires_no_rewards_or_markov_model(ambiguous):
    assert (A.step, RDF.type, E.LearningInteractionRecord) in ambiguous
    assert not list(ambiguous.objects(A.step, E.interactionFeedback))
    assert not list(ambiguous.objects(A.step, E.interactionRecordedChoice))
    assert not list(ambiguous.subjects(RDF.type, E.GameSpecification))


def test_policy_lineage_three_abstract_versions(ambiguous):
    q = '''PREFIX e: <https://w3id.org/effo/>
      SELECT ?ancestor WHERE { <urn:effo:ml4:ambiguous:policy2> e:policyRevisionOf+ ?ancestor . }'''
    assert {row.ancestor for row in ambiguous.query(q)} == {A.policy1, A.policy0}


def test_structured_claims_not_promoted_to_truth(unseen, finance):
    for data in [unseen, finance]:
        assert not list(data.triples((None, E.isTrue, None)))
        assert not list(data.triples((None, OWL.sameAs, None)))


def test_new_ontology_can_type_an_unseen_subclass_dynamically(ontology, unseen):
    data = copy_graph(unseen)
    subclass = U.NovelInteractiveRecord
    data.add((subclass, RDF.type, OWL.Class))
    data.add((subclass, RDFS.subClassOf, E.LearningInteractionRecord))
    data.add((U.stepA, RDF.type, subclass))
    inferred = inferred_types(data, ontology + data)
    assert (U.stepA, RDF.type, E.InformationContent) in inferred


def test_review_queries_do_not_change_the_fixture(finance):
    before = set(finance)
    warnings(finance, F.step1)
    assert set(finance) == before


def test_unseen_cases_do_not_create_canonical_tbox_definitions(unseen, ambiguous, finance):
    for data in [unseen, ambiguous, finance]:
        assert not list(data.subjects(RDF.type, OWL.Ontology))
        assert not list(data.subjects(RDF.type, OWL.ObjectProperty))


def test_competency_register_maps_every_cq_to_existing_test():
    spec = json.loads(COMPETENCIES.read_text(encoding='utf8'))
    assert spec['phase'] == 'ML4'
    qs = spec['competency_questions']
    assert len(qs) == 36
    assert {x['id'] for x in qs} == {f'ML4-CQ-{i:02d}' for i in range(1, 37)}
    implemented = globals()
    assert all(x['test'] in implemented and callable(implemented[x['test']]) for x in qs)
    assert all(x.get('source_ids') for x in qs)


def test_reference_map_covers_every_attached_reference():
    sources = json.loads(SOURCES.read_text(encoding='utf8'))
    assert sources['phase'] == 'ML4'
    ids = {x['id'] for x in sources['references']}
    assert ids == {'GYORFI_2012', 'LOPEZ_DE_PRADO_2018', 'CAPPONI_LEHALLE_2023',
                   'LAI_XING_2025', 'DIXON_HALPERIN_BILOKON_2020', 'LIU_2023',
                   'NAGEL', 'GODFREY_SMITH'}
    for ref in sources['references']:
        assert ref['located_section'] and ref['supports'] and ref['does_not_justify']


def test_source_map_does_not_overstate_rl_content():
    sources = json.loads(SOURCES.read_text(encoding='utf8'))
    for ref in sources['references']:
        assert ref['id'] and ref['located_section']
    noted = {r['id']: r for r in sources['references']}
    assert 'not an RL textbook' in noted['LOPEZ_DE_PRADO_2018']['does_not_justify']
    assert 'not an RL textbook' in noted['LIU_2023']['does_not_justify']




def model_conclusions(data, application):
    """Opt-in conditional deductions only; never automatic world-level facts."""
    from scripts.scoped_conditional_reasoning import derive_model_results
    derived = derive_model_results(data)
    return {v for result in derived.subjects(E.resultApplication, application)
            for v in derived.objects(result, E.resultContent)}


def test_financial_explicit_scoped_rule_derives_two_conditional_consequences(finance):
    assert model_conclusions(finance, F.modelApplication) == {
        F.proposedActionFeasible, F.conditionalHedgeImprovement}


def test_model_mismatch_prevents_unwarranted_policy_conclusion(finance):
    assert model_conclusions(finance, F.otherApplication) == set()


def test_missing_assumed_premise_prevents_policy_conclusion(finance):
    data = copy_graph(finance)
    data.remove((F.modelApplication, E.applicationPremise, F.accessFeasible))
    assert model_conclusions(data, F.modelApplication) == set()


def test_model_application_requires_explicit_context(finance):
    data = copy_graph(finance)
    data.remove((F.modelApplication, E.applicationContext, F.context))
    assert model_conclusions(data, F.modelApplication) == set()


def test_conditional_consequences_not_realised_market_actions(finance):
    from scripts.scoped_conditional_reasoning import derive_model_results
    out = derive_model_results(finance)
    assert all(cls == E.ScientificResult for _, _, cls in out.triples((None, RDF.type, None)))
    assert not list(out.triples((None, RDF.type, E.MarketTransaction)))
    assert not list(out.triples((None, E.isTrue, None)))


def test_evidence_assessment_does_not_automatically_disable_model_assumption(finance):
    assert (F.assumptionReview, E.assessmentConclusion, E.Inconclusive) in finance
    assert F.conditionalHedgeImprovement in model_conclusions(finance, F.modelApplication)


def test_unseen_scientific_rules_use_same_reasoning_engine(unseen):
    assert model_conclusions(unseen, U.scienceApplication) == {
        U.surveyFeasible, U.conditionalThermalMapping}


def test_unseen_missing_premise_blocks_scientific_conclusion(unseen):
    data = copy_graph(unseen)
    data.remove((U.scienceApplication, E.applicationPremise, U.permitAssumed))
    assert model_conclusions(data, U.scienceApplication) == set()


def test_scoped_inference_does_not_mutate_records(finance):
    before = set(finance)
    model_conclusions(finance, F.modelApplication)
    assert set(finance) == before


def test_staged_reuse_of_ml3_keeps_validation_separate(ontology):
    assert E.LearningValidationPlan not in set(ontology.subjects(RDF.type, OWL.Class))
    assert not list(ontology.subjects(RDF.type, E.LearningValidationPlan))


def test_optional_pyshacl_warning_profile_if_available(finance):
    pyshacl = pytest.importorskip('pyshacl')
    _, report, _ = pyshacl.validate(data_graph=finance, shacl_graph=graph('shapes'),
                                    inference='none', advanced=False,
                                    allow_warnings=True, meta_shacl=False)
    # At least one review note is reported for the synthetic off-policy record;
    # allow_warnings prevents treating reviews as an acceptance failure.
    assert (None, SH.resultSeverity, SH.Warning) in report


def test_full_repository_module_planner_if_present():
    script = ROOT / 'scripts/inspect_ontology_modules.py'
    if not script.exists():
        pytest.skip('Requires full repository to verify all transitive OWL imports')
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    selected = {x['iri'] for x in plan(modules, [str(ONTOLOGY)])}
    assert {str(ONTOLOGY), str(TASKS), str(DECISIONS)} <= selected
    assert str(E['ontology/domains/machine-learning-validation']) not in selected


def test_full_repository_vocabulary_contract_if_present():
    script = ROOT / 'scripts/inspect_ontology_modules.py'
    if not script.exists():
        pytest.skip('Requires full repository to verify reused domain and range classes')
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    g = Graph()
    for entry in plan(modules, [str(ONTOLOGY)]):
        g.parse(ROOT / entry['path'], format='turtle')
    for dom, rng in PROPERTIES.values():
        assert (dom, RDF.type, OWL.Class) in g
        assert (rng, RDF.type, OWL.Class) in g
