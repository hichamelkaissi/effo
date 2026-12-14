"""Author-generated contract tests; NEVER independent research gold."""
from __future__ import annotations
import copy
import shutil
from pathlib import Path

import pytest
from scripts import rr6_blind_stack as stack
from scripts import rr6_final_acceptance as rr6


@pytest.fixture
def case(tmp_path,monkeypatch):
    monkeypatch.setattr(stack,'verify_freeze',lambda *a,**kw:{'status':'passed'})
    freeze=tmp_path/'freeze.json'
    rr6.write_json(freeze,{'gate':'RR6','schema_version':1,'label':'authored_test_dummy'})
    source=rr6.ROOT/'tests/fixtures/representation-referent'
    input_paths={
      'data':'rr2_scoped_examples.trig',
      'reviews':'rr4_guarded_mechanisms.ttl',
      'compositions':'rr4_composition_cases.ttl',
      'rr5_dataset':'rr5_partitioned_hypothetical.trig',
      'rr5_contract':'rr5_partition_contract.json',
    }
    filemap={};hashes={}
    for name,filename in input_paths.items():
        dest=tmp_path/'independent_challenges/cases'/filename
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source/filename,dest)
        filemap[name]=dest.relative_to(tmp_path).as_posix()
        hashes[name]=rr6.file_hash(dest)
    manifest={'schema_version':1,'gate':'RR6','mode':'cross_stack_blind_input',
              'freeze_sha256':rr6.file_hash(freeze),'protocol_id':'authored-fixture-not-independent',
              'cases':[{'id':'authored_case_01','source_id':'authored-fixture',
                        'inputs':filemap,'sha256':hashes}]}
    mp=tmp_path/'manifest.json'
    rr6.write_json(mp,manifest)
    return tmp_path,freeze,mp,manifest


def test_blind_stack_checks_real_rr3_rr4_rr5_engines(case):
    root,freeze,mp,_=case
    r=stack.blind_predict(rr6.ROOT,freeze,mp,require_committed=False,challenge_root=root)
    assert r['mode']=='cross_stack_blind_prediction'
    assert r['cases'][0]['rr4_status']=='passed'
    assert r['cases'][0]['rr4_compositions'][0]['status']=='guarded_composition_candidate'
    assert r['cases'][0]['rr5_status']=='passed'
    assert r['cases'][0]['world_assertions_generated']==0
    assert r['real_world_graph_created'] is False


def test_cross_stack_input_hash_change_is_blocked(case):
    root,freeze,mp,manifest=case
    p=root/manifest['cases'][0]['inputs']['reviews']
    p.write_text(p.read_text()+'\n# changed\n')
    with pytest.raises(ValueError,match='fingerprint'):
        stack.check_manifest(manifest,freeze,root,require_committed=False)


def test_cross_stack_missing_input_rejected(case):
    root,freeze,mp,manifest=case
    manifest['cases'][0]['inputs'].pop('data')
    manifest['cases'][0]['sha256'].pop('data')
    with pytest.raises(ValueError,match='incomplete'):
        stack.check_manifest(manifest,freeze,root,require_committed=False)


def test_cross_stack_undeclared_input_rejected(case):
    root,freeze,mp,manifest=case
    manifest['cases'][0]['inputs']['gold']='independent_challenges/cases/gold.json'
    manifest['cases'][0]['sha256']['gold']='0'*64
    with pytest.raises(ValueError,match='signature'):
        stack.check_manifest(manifest,freeze,root,require_committed=False)


def test_cross_stack_path_traversal_rejected(case):
    root,freeze,mp,manifest=case
    manifest['cases'][0]['inputs']['data']='independent_challenges/cases/../../scripts/rr6_final_acceptance.py'
    with pytest.raises(ValueError,match='escaping|Missing'):
        stack.check_manifest(manifest,freeze,root,require_committed=False)


def test_cross_stack_duplicate_id_rejected(case):
    root,freeze,mp,manifest=case
    manifest['cases'].append(copy.deepcopy(manifest['cases'][0]))
    with pytest.raises(ValueError,match='Duplicate'):
        stack.check_manifest(manifest,freeze,root,require_committed=False)


def test_cross_stack_wrong_freeze_rejected(case):
    root,freeze,mp,manifest=case
    manifest['freeze_sha256']='1'*64
    with pytest.raises(ValueError,match='different freeze'):
        stack.check_manifest(manifest,freeze,root,require_committed=False)


def _example_gold(case):
    root,freeze,mp,manifest=case
    pred=stack.blind_predict(rr6.ROOT,freeze,mp,require_committed=False,challenge_root=root)
    prediction=root/'prediction.json'
    rr6.write_json(prediction,pred)
    c=pred['cases'][0]
    gold={'schema_version':1,'gate':'RR6','mode':'independent_cross_stack_gold',
          'manifest_sha256':rr6.file_hash(mp),'freeze_sha256':rr6.file_hash(freeze),
          'adjudication_status':'independently_adjudicated',
          'reviewer_id':'fictional-reviewer-for-unit-test-only',
          'annotation_protocol':'author-generated-contract-test',
          'cases':[{'id':c['id'],'source_id':c['source_id'],
                    'expected_compositions':{x['composition']:x['status'] for x in c['rr4_compositions']},
                    'expected_rr5_status':c['rr5_status'],
                    'semantic_fidelity':'not_evaluable'}]}
    gold_path=root/'gold.json';rr6.write_json(gold_path,gold)
    return prediction,gold_path,gold


def test_separate_gold_scoring_is_not_scientific_certification(case):
    root,freeze,mp,_=case
    prediction,gold_path,gold=_example_gold(case)
    res=stack.score(prediction,gold_path,mp,freeze,rr6.ROOT,require_committed=False,challenge_root=root)
    assert res['metrics']['matched']==1
    assert res['metrics']['wrong']==0
    assert res['scientific_certification'] is False
    assert res['source_independence']=='reviewer_declared_not_verified_by_software'


def test_scoring_does_not_silently_correct_wrong_expectation(case):
    root,freeze,mp,_=case
    prediction,gold_path,gold=_example_gold(case)
    gold['cases'][0]['expected_compositions']['urn:effo:rr4:example:integratedQuestion']='review_required'
    rr6.write_json(gold_path,gold)
    res=stack.score(prediction,gold_path,mp,freeze,rr6.ROOT,require_committed=False,challenge_root=root)
    assert res['metrics']['wrong']==1
    assert res['metrics']['matched']==0


def test_scoring_mismatched_manifest_is_rejected(case):
    root,freeze,mp,_=case
    prediction,gold_path,gold=_example_gold(case)
    gold['manifest_sha256']='0'*64
    rr6.write_json(gold_path,gold)
    with pytest.raises(ValueError,match='Gold'):
        stack.score(prediction,gold_path,mp,freeze,rr6.ROOT,require_committed=False,challenge_root=root)


def test_scoring_requires_explicit_semantic_fidelity(case):
    root,freeze,mp,_=case
    prediction,gold_path,gold=_example_gold(case)
    gold['cases'][0].pop('semantic_fidelity')
    rr6.write_json(gold_path,gold)
    with pytest.raises(ValueError,match='semantic-fidelity'):
        stack.score(prediction,gold_path,mp,freeze,rr6.ROOT,require_committed=False,challenge_root=root)


def test_scoring_denies_source_identity_mismatch(case):
    root,freeze,mp,_=case
    prediction,gold_path,gold=_example_gold(case)
    gold['cases'][0]['source_id']='not-original-source'
    rr6.write_json(gold_path,gold)
    with pytest.raises(ValueError,match='source bindings'):
        stack.score(prediction,gold_path,mp,freeze,rr6.ROOT,require_committed=False,challenge_root=root)
