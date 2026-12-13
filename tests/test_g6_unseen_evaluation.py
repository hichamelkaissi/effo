"""Authored G6 tests; do not report as external independent generalisation."""
import json
from copy import deepcopy
from pathlib import Path

import pytest
from rdflib import Literal

from scripts.g5_structural_generalisation import G5, evaluate
from scripts.g6_unseen_evaluation import make_case, run_case, evaluate_suite, DOMAIN_LABELS
from scripts.g6_blind_challenge import predict, score, normalize


@pytest.mark.parametrize('domain',DOMAIN_LABELS)
def test_domain_independent_structural_reasoning(domain):
    for variant in ('baseline','renamed','reversed','missing','split_application','unmapped','cross_context'):
        c=run_case(domain,20261213,variant)
        assert c['matched'],(domain,variant,c)


@pytest.mark.parametrize('domain',DOMAIN_LABELS)
def test_warrant_separates_licensed_inference_from_candidate(domain):
    for witness in ('supported','challenged','missing_evidence'):
        assert run_case(domain,20261213,adoption='adopted',witness=witness)['matched']


def test_aggregated_reproducible_and_no_fabricated_gold():
    a=evaluate_suite();b=evaluate_suite()
    assert a==b
    assert a['case_count']==80 and a['passed_cases']==80
    assert a['new_ontology_terms']==0
    assert a['blinded_unseen_problem_performance']=='not_assessed'
    assert a['false_positive']==a['false_negative']==0


def test_seed_and_domain_renaming_do_not_alter_finite_logic():
    for seed in (0,1,87,99034):
        assert evaluate_suite(seed,('unfamiliar_1','alien_system_2'))['all_cases_passed']


def test_unjustified_automatic_adoption_is_not_allowed():
    g,meta=make_case('unknown_domain',777,adoption='adopted',witness='challenged')
    r=evaluate(g)
    assert not r['conditional_results']
    assert r['candidate_conclusions']
    assert r['rejected_applications']


def test_missing_assumption_is_not_interpreted_as_false():
    g,meta=make_case('new_domain',888,'missing')
    r=evaluate(g)
    assert r['epistemic_truth']=='not_assessed'
    assert run_case('new_domain',888,'missing')['matched']


def test_staged_external_prediction_is_read_only_and_gold_free(tmp_path):
    g,_=make_case('fresh_unknown_domain',101)
    path=tmp_path/'input.ttl';g.serialize(destination=path,format='turtle')
    out=tmp_path/'predictions.json'
    doc=predict(path,out,source_id='independent_test_fixture',preregistration_sha256='f'*64)
    assert doc['candidate_conclusions'] and not doc['conditional_results']
    assert doc['semantic_fidelity']=='requires_independent_human_review'
    assert not (tmp_path/'gold.json').exists()


def test_gold_scoring_requires_bound_input_and_independent_protocol(tmp_path):
    g,_=make_case('science',123)
    inp=tmp_path/'paper.ttl';g.serialize(destination=inp,format='turtle')
    prediction=tmp_path/'prediction.json'
    pred=predict(inp,prediction,source_id='s1',preregistration_sha256='e'*64)
    gold=tmp_path/'gold.json'
    gold.write_text(json.dumps({
        'schema_version':1,'mode':'independent_gold','reviewer_id':'test_reviewer',
        'annotation_protocol':'test-only protocol','adjudication_status':'independently_adjudicated',
        'source_id':'s1','input_sha256':pred['input_sha256'],
        'preregistration_sha256':pred['preregistration_sha256'],
        'candidate_conclusions':pred['candidate_conclusions'],
        'conditional_results':[], 'forbidden_conclusions':[],
        'human_semantic_fidelity':'not_assessed'}))
    s=score(prediction,gold,expected_input_hash=pred['input_sha256'],
            expected_preregistration_hash=pred['preregistration_sha256'])
    assert s['candidate_conclusions']['false_positive']==0
    assert s['independence_claim'].startswith('declared_')
    with pytest.raises(ValueError,match='mismatch'):
        score(prediction,gold,expected_input_hash='a'*64,
              expected_preregistration_hash=pred['preregistration_sha256'])
    j=json.loads(gold.read_text());j['adjudication_status']='pending';gold.write_text(json.dumps(j))
    with pytest.raises(ValueError,match='independent adjudication'):
        score(prediction,gold,expected_input_hash=pred['input_sha256'],
              expected_preregistration_hash=pred['preregistration_sha256'])


def test_invalid_gold_duplicates_and_value_types_rejected():
    row=dict(application='a',predicate='p',subject='s',object='o')
    with pytest.raises(ValueError,match='Duplicate'):
        normalize([row,row])
    with pytest.raises(ValueError,match='invalid'):
        normalize([dict(row,object='')])
