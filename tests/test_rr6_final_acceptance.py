"""RR6 engineering/protocol tests only. NONE is independent unseen-paper gold."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from scripts import rr6_final_acceptance as rr6


def _minimal_root(path: Path) -> Path:
    for rel in rr6.REQUIRED:
        p=path/rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('# authored frozen test fixture: ' + rel + '\n', encoding='utf-8')
    (path/'ontology/domains/example.ttl').parent.mkdir(parents=True, exist_ok=True)
    (path/'ontology/domains/example.ttl').write_text('# synthetic tbox\n',encoding='utf-8')
    (path/'constraints/foundations/review.ttl').parent.mkdir(parents=True, exist_ok=True)
    (path/'constraints/foundations/review.ttl').write_text('# soft shape\n',encoding='utf-8')
    (path/'docs/specifications/evaluation/protocol.md').parent.mkdir(parents=True, exist_ok=True)
    (path/'docs/specifications/evaluation/protocol.md').write_text('synthetic protocol',encoding='utf-8')
    (path/'.github/workflows/check.yml').parent.mkdir(parents=True, exist_ok=True)
    (path/'.github/workflows/check.yml').write_text('name: authored\n',encoding='utf-8')
    return path


@pytest.fixture
def miniature(tmp_path):
    return _minimal_root(tmp_path/'repository')


@pytest.fixture
def freeze(miniature):
    return rr6.create_freeze(miniature, require_committed=False)


def test_freeze_versions_and_coverage(freeze):
    assert freeze['gate']=='RR6' and freeze['schema_version']==1
    assert freeze['snapshot']['file_count']>=len(rr6.REQUIRED)
    assert not freeze['snapshot']['missing_required']
    assert not freeze['scientific_validation']=='validated'


def test_rr5_import_profile_is_frozen(freeze):
    assert 'ontology/profiles/effo-ontology-kg-readiness.ttl' in freeze['snapshot']['files']


def test_freeze_records_g8_and_g10(freeze):
    assert 'scripts/g8_independent_research.py' in freeze['snapshot']['files']
    assert 'scripts/g10_final_acceptance.py' in freeze['snapshot']['files']


def test_hash_stability_on_unchanged_inputs(miniature,freeze):
    assert rr6.verify_freeze(miniature,freeze,require_committed=False)['status']=='passed'


@pytest.mark.parametrize('modified',[
    'ontology/domains/example.ttl','scripts/rr3_guarded_generalisation.py',
    'constraints/foundations/review.ttl','docs/specifications/evaluation/protocol.md',
    '.github/workflows/check.yml','tests/test_rr6_final_acceptance.py',
    'requirements-dev.txt',
])
def test_every_semantic_surface_invalidates_freeze(miniature,freeze,modified):
    with (miniature/modified).open('a',encoding='utf-8') as f: f.write('tampering\n')
    result=rr6.verify_freeze(miniature,freeze,require_committed=False)
    assert result['status']=='blocked'
    assert 'frozen_semantic_files_changed_or_added' in result['errors']


def test_new_ontology_file_invalidates_freeze(miniature,freeze):
    (miniature/'ontology/domains/previously_absent.ttl').write_text('a b c .\n')
    assert rr6.verify_freeze(miniature,freeze,require_committed=False)['status']=='blocked'


def test_deleted_source_invalidates_freeze(miniature,freeze):
    (miniature/'scripts/rr5_kg_readiness.py').unlink()
    assert rr6.verify_freeze(miniature,freeze,require_committed=False)['status']=='blocked'


def test_external_challenges_are_not_semantic_inputs(miniature,freeze):
    outside=miniature/'independent_challenges/papers/new_source.txt'
    outside.parent.mkdir(parents=True)
    outside.write_text('independently selected later')
    assert rr6.verify_freeze(miniature,freeze,require_committed=False)['status']=='passed'


def test_freeze_manifest_cannot_be_silently_modified(miniature,freeze):
    broken=copy.deepcopy(freeze)
    broken['scientific_validation']='independently_proven'
    assert 'freeze_manifest_self_hash_mismatch' in rr6.verify_freeze(miniature,broken,require_committed=False)['errors']


def test_commit_required_for_scientific_freeze(miniature):
    with pytest.raises(ValueError,match='committed'):
        rr6.create_freeze(miniature)


def test_require_full_flag_refuses_partial_engineering():
    assert 'engineering' in rr6.engineering(rr6.ROOT)['mode']
    assert rr6.engineering(rr6.ROOT)['independent_paper_evaluation']=='not_evaluated'


def test_fake_time_without_timezone_rejected():
    with pytest.raises(ValueError,match='Timezone'):
        rr6.timestamp('2026-12-14T01:00:00')


def test_invalid_time_rejected():
    with pytest.raises(ValueError,match='Invalid time'):
        rr6.timestamp('tomorrow')


def test_wilson_precision_boundaries():
    assert rr6.wilson(0,0) is None
    assert rr6.wilson(0,10)[0]==0.0
    assert rr6.wilson(10,10)[1]==1.0
    lo,hi=rr6.wilson(5,10)
    assert lo<0.5<hi


def test_inventory_rejects_symlink(miniature):
    target=miniature/'ontology/domains/example.ttl'
    link=miniature/'ontology/domains/symlink.ttl'
    try: link.symlink_to(target)
    except OSError: pytest.skip('Symlinks not supported')
    with pytest.raises(ValueError,match='Symlink'):
        rr6.inventory(miniature)


def _selection_bundle(root,freeze,mutate=None):
    freeze_path=root/'evaluation-evidence/freeze.json'
    rr6.write_json(freeze_path,freeze)
    created=rr6.timestamp(freeze['created_at_utc'])
    cases=[]; records=[]
    for i,group in enumerate(['economics','economics','finance','finance','nonfinancial','nonfinancial']):
        case_id=f'paper_{i:02d}'
        sid=f'source-{i}'
        p=root/f'independent_challenges/papers/{case_id}.txt'
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text('simulated paper bytes '+sid,encoding='utf-8')
        cases.append({'id':case_id,'source_id':sid,'source_kind':'working_paper',
                      'domain_labels':[group], 'primary_group':group,
                      'source_url':'https://example.org/'+sid})
        records.append({'id':case_id,'source_id':sid,'primary_group':group,
                        'source_sha256':rr6.file_hash(p),
                        'source_path':p.relative_to(root).as_posix(),
                        'source_locator':'Section 1, claim '+str(i),
                        'negative_controls':['reversed_relation']})
    manifest={'protocol_id':'rr6-independent-study-v1',
              'frozen_at_utc':(created+timedelta(days=2)).isoformat(),
              'cases':cases}
    selection={'schema_version':1,'gate':'RR6','protocol_id':manifest['protocol_id'],
               'freeze_file_sha256':rr6.file_hash(freeze_path),
               'selected_at_utc':(created+timedelta(days=1)).isoformat(),
               'external_selector_id':'external-selector',
               'external_formaliser_id':'external-formaliser',
               'external_adjudicators':['external-reviewer-a','external-reviewer-b'],
               'developer_access_before_prediction':False,
               'independence_evidence_location':'external/archive/custody-v1',
               'cases':records}
    if mutate: mutate(selection,manifest)
    return freeze_path,selection,manifest


def test_selection_attestation_passes_authored_structure(miniature,freeze):
    frozen,selection,manifest=_selection_bundle(miniature,freeze)
    value=rr6.validate_selection(selection,manifest,freeze,frozen,miniature)
    assert value['distinct_sources']==6
    assert value['human_independence_cryptographically_verified'] is False


@pytest.mark.parametrize('change',[
    'freeze_hash','too_early','too_late','developer_unblinded','same_adjudicator',
    'same_selector_adjudicator','missing_formaliser','missing_independence_log',
    'fewer_than_six','repeated_source','missing_negative','missing_locator',
    'invalid_source_digest','wrong_source','bad_group','source_traversal',
])
def test_selection_adversarial_contract(miniature,freeze,change):
    frozen,selection,manifest=_selection_bundle(miniature,freeze)
    if change=='freeze_hash':selection['freeze_file_sha256']='0'*64
    elif change=='too_early':selection['selected_at_utc']=freeze['created_at_utc']
    elif change=='too_late':selection['selected_at_utc']=(rr6.timestamp(manifest['frozen_at_utc'])+timedelta(days=1)).isoformat()
    elif change=='developer_unblinded':selection['developer_access_before_prediction']=True
    elif change=='same_adjudicator':selection['external_adjudicators']=['same','same']
    elif change=='same_selector_adjudicator':selection['external_adjudicators'][0]='external-selector'
    elif change=='missing_formaliser':selection.pop('external_formaliser_id')
    elif change=='missing_independence_log':selection['independence_evidence_location']=''
    elif change=='fewer_than_six':selection['cases'].pop();manifest['cases'].pop()
    elif change=='repeated_source':selection['cases'][1]['source_id']=selection['cases'][0]['source_id'];manifest['cases'][1]['source_id']=manifest['cases'][0]['source_id']
    elif change=='missing_negative':selection['cases'][0]['negative_controls']=[]
    elif change=='missing_locator':selection['cases'][0]['source_locator']=''
    elif change=='invalid_source_digest':selection['cases'][0]['source_sha256']='bad'
    elif change=='wrong_source':selection['cases'][0]['source_id']='different'
    elif change=='bad_group':manifest['cases'][0]['primary_group']='finance'
    elif change=='source_traversal':selection['cases'][0]['source_path']='independent_challenges/papers/../../ontology/domains/example.ttl'
    with pytest.raises(ValueError):
        rr6.validate_selection(selection,manifest,freeze,frozen,miniature)


def test_source_bytes_are_verified(miniature,freeze):
    frozen,selection,manifest=_selection_bundle(miniature,freeze)
    source=miniature/selection['cases'][0]['source_path']
    source.write_text('tampered paper',encoding='utf-8')
    with pytest.raises(ValueError,match='source bytes changed'):
        rr6.validate_selection(selection,manifest,freeze,frozen,miniature)


def test_selection_requires_three_domain_groups(miniature,freeze):
    frozen,selection,manifest=_selection_bundle(miniature,freeze)
    for i in (4,5):
        selection['cases'][i]['primary_group']='economics'
        manifest['cases'][i]['primary_group']='economics'
    with pytest.raises(ValueError,match='groups'):
        rr6.validate_selection(selection,manifest,freeze,frozen,miniature)


def test_group_metrics_do_not_hide_nonfinancial_errors():
    manifest={'cases':[{'id':'c1','primary_group':'finance'},
                       {'id':'c2','primary_group':'nonfinancial'}]}
    score={'cases':[{'id':'c1','conditional_results':{'tp':2,'fp':0,'fn':0},
                     'forbidden_hits':0,'coverage':'produced_candidates'},
                    {'id':'c2','conditional_results':{'tp':0,'fp':2,'fn':1},
                     'forbidden_hits':1,'coverage':'abstained'}]}
    groups=rr6.group_metrics(score,manifest)
    assert groups['finance']['conditional_precision']==1.0
    assert groups['nonfinancial']['conditional_precision']==0.0
    assert groups['nonfinancial']['forbidden_hits']==1
    assert groups['nonfinancial']['abstention_fraction']==1.0


def test_partial_checkout_wont_be_credited_with_full_acceptance(miniature):
    result=rr6.engineering(miniature)
    assert result['status']!='engineering_passed_full_inventory'
    assert result['scientific_certification'] is False
    assert result['real_knowledge_graph_created'] is False


def test_external_rejects_changed_frozen_file_before_evaluators(miniature,freeze):
    frozen,selection,manifest=_selection_bundle(miniature,freeze)
    (miniature/'scripts/rr2_scoped_referents.py').write_text('tampered')
    selection_path=miniature/'evaluation-evidence/selection.json'
    manifest_path=miniature/'evaluation-evidence/manifest.json'
    rr6.write_json(selection_path,selection);rr6.write_json(manifest_path,manifest)
    with pytest.raises(ValueError,match='semantic freeze'):
        rr6.external(miniature,frozen,selection_path,manifest_path,miniature/'prediction',
                     miniature/'gold',miniature/'protocol',miniature/'review')


def test_author_generated_fixtures_are_never_accepted_as_independent(miniature,freeze):
    frozen,selection,manifest=_selection_bundle(miniature,freeze)
    manifest['cases'][2]['source_kind']='unfamiliar_synthetic'
    with pytest.raises(ValueError,match='synthetic'):
        rr6.validate_selection(selection,manifest,freeze,frozen,miniature)


def _authored_policy(miniature, *, registered=None):
    policy = {'schema_version':1,'gate':'RR6','mode':'preregistered_scientific_policy',
              'protocol_id':'rr6-independent-study-v1',
              'registered_at_utc':registered or (datetime.now(timezone.utc)-timedelta(days=1)).isoformat(),
              'minimum_unique_sources':6,
              'primary_groups':['economics','finance','nonfinancial'],
              'g10_thresholds':{k:{'minimum_precision':0.8,'minimum_recall':0.7}
                                for k in rr6.G8_FAMILIES},
              'maximum_abstention_fraction':0.4, 'maximum_forbidden_hits':0,
              'cross_stack_limits':{'maximum_wrong':0,'maximum_missing':0,
                                    'maximum_rr5_partition_errors':0},
              'selection_plan':'Independent selector; excluded development cases',
              'baseline_plan':'RDFS-only baseline on same cases',
              'ablation_plan':'Remove scope, warrant and RR5 partition checks separately',
              'human_adjudication_plan':'Two independent reviewers with adjudication'}
    path=miniature/'independent_challenges/rr6-preregistration.json'
    rr6.write_json(path,policy)
    return path,policy


@pytest.mark.parametrize('change', ['remove_family','score_out_of_range','forgot_ablation',
                                     'too_few_groups','forbidden_positive'])
def test_preregistered_scoring_policy_is_rejected_if_unsound(miniature,change):
    _,policy=_authored_policy(miniature)
    if change=='remove_family':policy['g10_thresholds'].pop('assumption_hypotheses')
    elif change=='score_out_of_range':policy['g10_thresholds']['conditional_results']['minimum_precision']=1.2
    elif change=='forgot_ablation':policy['ablation_plan']=''
    elif change=='too_few_groups':policy['primary_groups']=['finance']
    elif change=='forbidden_positive':policy['maximum_forbidden_hits']=1
    with pytest.raises(ValueError):rr6.validate_preregistration(policy)


def test_scientific_freeze_binds_preregistered_policy(miniature):
    pre,policy=_authored_policy(miniature)
    frozen=rr6.create_freeze(miniature,require_committed=False,preregistration=pre)
    assert frozen['purpose']=='scientific_preregistered_semantic_freeze'
    assert frozen['preregistration']['sha256']==rr6.file_hash(pre)
    assert rr6.verify_freeze(miniature,frozen,require_committed=False)['status']=='passed'


def test_freeze_cannot_precede_registered_policy(miniature):
    pre,policy=_authored_policy(miniature, registered=(datetime.now(timezone.utc)+timedelta(days=1)).isoformat())
    with pytest.raises(ValueError,match='before semantic freeze'):
        rr6.create_freeze(miniature,require_committed=False,preregistration=pre)


def test_external_is_documentary_even_with_perfect_mocked_scores(miniature,freeze,monkeypatch):
    # This unit test tests an adapter. It is NOT an independently conducted study.
    fake_git={'commit':'a'*40,'semantic_tree_clean':True,'repository_kind':'git_checkout'}
    monkeypatch.setattr(rr6,'committed_snapshot',lambda root:fake_git)
    prereg,policy=_authored_policy(miniature)
    updated=rr6.create_freeze(miniature,preregistration=prereg)
    frozen,selection,manifest=_selection_bundle(miniature,updated)
    base=miniature/'evaluation-evidence'
    g10_policy={'registered_at_utc':updated['created_at_utc'],
                'protocol_id':policy['protocol_id'], 'thresholds':policy['g10_thresholds'],
                'maximum_abstention_fraction':policy['maximum_abstention_fraction'],
                'maximum_forbidden_hits':policy['maximum_forbidden_hits']}
    for name,value in [('selection',selection),('manifest',manifest),('protocol',g10_policy)]:
        rr6.write_json(base/(name+'.json'),value)
    case_results=[]
    for c in manifest['cases']:
        case_results.append({'id':c['id'],'conditional_results':{'tp':1,'fp':0,'fn':0},
                             'forbidden_hits':0,'coverage':'produced_candidates'})
    fake10=types.ModuleType('scripts.g10_final_acceptance')
    fake10.external=lambda *args:{'all_predeclared_thresholds_met':True}
    fake8=types.ModuleType('scripts.g8_independent_research')
    fake8.score=lambda *args:{'cases':case_results,'forbidden_hits':0,'abstentions':0}
    monkeypatch.setitem(sys.modules,'scripts.g10_final_acceptance',fake10)
    monkeypatch.setitem(sys.modules,'scripts.g8_independent_research',fake8)
    result=rr6.external(miniature,frozen,base/'selection.json',base/'manifest.json',
                        base/'prediction.json',base/'gold.json',base/'protocol.json',
                        base/'review.json',preregistration_path=prereg)
    assert result['status']=='partial_documentary_evidence_g5_g7_only'
    assert result['rr3_rr5_cross_stack']['status']=='not_evaluated'
    assert result['scientific_certification_automatically_granted'] is False
    assert result['actual_kg_created'] is False
    assert set(result['per_domain'])==rr6.EXTERNAL_GROUPS


def test_external_rejects_late_registered_thresholds(miniature,freeze,monkeypatch):
    monkeypatch.setattr(rr6,'committed_snapshot',lambda root:{'commit':'b'*40,
                            'semantic_tree_clean':True,'repository_kind':'git_checkout'})
    prereg,policy=_authored_policy(miniature)
    updated=rr6.create_freeze(miniature,preregistration=prereg)
    frozen,selection,manifest=_selection_bundle(miniature,updated)
    base=miniature/'evaluation-evidence'
    rr6.write_json(base/'selection.json',selection);rr6.write_json(base/'manifest.json',manifest)
    rr6.write_json(base/'protocol.json',{'registered_at_utc':updated['created_at_utc'],
                  'protocol_id':policy['protocol_id'],
                  'thresholds':{'conditional_results':{'minimum_precision':1.0,'minimum_recall':1.0}},
                  'maximum_abstention_fraction':0.4,'maximum_forbidden_hits':0})
    with pytest.raises(ValueError,match='thresholds differ'):
        rr6.external(miniature,frozen,base/'selection.json',base/'manifest.json',
                     base/'prediction.json',base/'gold.json',base/'protocol.json',base/'review.json',
                     preregistration_path=prereg)


def test_failed_strict_gate_preserves_negative_evidence(miniature):
    import subprocess
    output=miniature/'validation-results/strict-failure.json'
    p=subprocess.run([sys.executable,'-m','scripts.rr6_final_acceptance',
                      'engineering','--root',str(miniature),'--strict',
                      '--output',str(output)],cwd=str(rr6.ROOT),
                     capture_output=True,text=True,timeout=30)
    assert p.returncode != 0
    assert output.is_file()
    result=rr6.read_json(output)
    assert result['status'] in ('blocked','engineering_subset_passed')
    assert result['scientific_certification'] is False
    assert result['missing_required'] or result['errors']
