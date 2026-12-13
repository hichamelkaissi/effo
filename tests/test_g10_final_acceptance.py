"""G10 authored engineering and protocol tests. NOT independent scientific gold."""
from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

import pytest
from rdflib import Dataset, Graph, URIRef
from rdflib.namespace import RDF

from scripts.g6_unseen_evaluation import make_case
from scripts.g8_independent_research import CODE_PATHS, digest, predict
from scripts.g10_final_acceptance import (
    E, G10, _ensure_distinct, _roundtrip, _required_sources, engineering,
    external, _when, _threshold,
)
from scripts.g9_integrated_reasoning import evaluate_snapshot

ROOT=Path(__file__).resolve().parents[1]
FIXTURES=ROOT/'tests/fixtures/evaluation'


def write(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2)+'\n', encoding='utf-8')


@pytest.fixture(scope='module')
def engineering_report():
    return engineering(ROOT, strict_repository=False)


def test_g10_engineering_explicit_local_scope(engineering_report):
    assert engineering_report['gate']=='G10'
    assert engineering_report['status'] in ('engineering_subset_passed','engineering_passed_full_inventory_present')
    assert engineering_report['scientific_release_decision']=='pending_independent_evidence_and_audit'
    assert engineering_report['independent_unseen_paper_performance']=='unassessed'
    assert engineering_report['authored_stress']['case_count']==80
    assert engineering_report['authored_stress']['passed_cases']==80


def test_g10_three_distinct_epistemic_kg_fixtures(engineering_report):
    cases=engineering_report['contracts']
    for p in ('g3_epistemic_cases.ttl','g4_transfer_cases.ttl','g7_target_question.ttl'):
        assert cases[p]['kg_contract']['exact_quad_roundtrip']
        assert cases[p]['kg_contract']['qualifying_named_graphs']==5
        assert cases[p]['kg_contract']['promoted_factual_triples']==0
    assert cases['g3_epistemic_cases.ttl']['counts']['attributed']==2
    assert cases['g4_transfer_cases.ttl']['counts']['scoped']==3
    assert cases['g7_target_question.ttl']['counts']['abductive_hypothesis'] > 0


def test_g10_revisions_and_noninterference(engineering_report):
    assert engineering_report['contracts']['revision']['no_longer_scoped']>=1
    assert engineering_report['contracts']['revision']['negation_not_inferred']
    assert engineering_report['contracts']['noninterference']['unadopted_source_did_not_activate_premise']


def test_g10_strict_mode_requires_complete_checkout_in_stage():
    if not (ROOT/'ontology').is_dir():
        with pytest.raises(ValueError,match='full-repository mode'):
            engineering(ROOT, strict_repository=True)
    else:
        assert engineering(ROOT, strict_repository=True)['scope']=='full_tree_present'


def test_g10_rejects_invalid_rdf_attribution():
    g=Graph()
    g.add((G10.broken_assertion,RDF.type,E.AssertionRecord))
    with pytest.raises(ValueError,match='G3'):
        evaluate_snapshot(g)


def test_g10_rejects_unqualified_tri_g_promotion():
    g=Graph().parse(FIXTURES/'g7_target_question.ttl',format='turtle')
    result,ds=evaluate_snapshot(g)
    assert _roundtrip(ds,result['named_graphs'])['exact_quad_roundtrip']
    # Tamper with an actual reified statement, representing it as an asserted
    # result in the same or any graph. Auditing must refuse to accept it.
    reified=list(ds.quads((None,RDF.type,RDF.Statement,None)))
    assert reified
    node,_,_,view = reified[0]
    triple=tuple(next(ds.quads((node,p,None,view)))[2] for p in
                 (RDF.subject,RDF.predicate,RDF.object))
    ds.graph(view).add(triple)
    with pytest.raises(AssertionError,match='promoted'):
        _roundtrip(ds,result['named_graphs'])


def test_g10_distinct_output_paths():
    p=Path('shared.json')
    with pytest.raises(ValueError,match='distinct'):
        _ensure_distinct([p,p])


def test_g10_rejects_unscoped_date_and_invalid_threshold():
    with pytest.raises(ValueError,match='timezone-aware'):
        _when('2026-12-13T00:00:00')
    with pytest.raises(ValueError,match='Threshold'):
        _threshold(1.2)
    with pytest.raises(ValueError,match='Threshold'):
        _threshold(True)


@pytest.fixture()
def draft_external(tmp_path):
    # A *synthetic* protocol test. Marking case fields as externally formalised
    # is test data; no claim of actual external review follows from this test.
    for rel in CODE_PATHS:
        dst=tmp_path/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/rel,dst)
    specs=[]
    inputs=[('pilot_first','paper_one',['banking','statistics'],
             make_case('banking',450,'baseline',adoption='proposed')[0]),
            ('pilot_second','paper_two',['infrastructure','public-health'],
             make_case('unknown_domain',451,'baseline',adoption='adopted')[0]),
            ('pilot_third','paper_three',['finance','nonfinancial'],
             Graph().parse(FIXTURES/'g7_target_question.ttl',format='turtle'))]
    for ident,src,labels,g in inputs:
        p=tmp_path/(ident+'.ttl')
        g.serialize(destination=p,format='turtle')
        specs.append({'id':ident,'source_kind':'working_paper',
                      'source_id': 'mock-paper:'+src,
                      'source_url':'https://example.org/mock-only',
                      'domain_labels':labels,'semantics_review':'completed',
                      'formalisation_author_role':'external_annotator',
                      'rdf_path':p.name,'rdf_sha256':digest(p)})
    m={'schema_version':1,'gate':'G8','protocol_id':'g10-authored-integration-test',
       'frozen_at_utc':'2026-12-13T12:00:00+00:00',
       'independence_status':'independently_adjudicated',
       'engine_sha256':{rel:digest(tmp_path/rel) for rel in CODE_PATHS},
       'cases':specs}
    mp=tmp_path/'manifest.json';write(mp,m)
    pp=tmp_path/'prediction.json';prediction=predict(mp,tmp_path,pp)
    gold={'gate':'G8','mode':'independent_gold','manifest_sha256':digest(mp),
          'reviewer_id':'mock_secondary','annotation_protocol':'synthetic scoring protocol test',
          'adjudication_status':'independently_adjudicated',
          'cases':[{'id':row['id'],'input_sha256':row['input_sha256'],
                    **{k:copy.deepcopy(row[k]) for k in ('candidate_conclusions','conditional_results','assumption_hypotheses')},
                    'forbidden_conclusions':[]} for row in prediction['cases']]}
    gp=tmp_path/'gold.json';write(gp,gold)
    policy={'gate':'G10','schema_version':1,
            'protocol_id':m['protocol_id'],'manifest_sha256':digest(mp),
            'registered_at_utc':'2026-12-13T11:00:00Z',
            'thresholds':{k:{'minimum_precision':1.0,'minimum_recall':1.0} for k in
                          ('candidate_conclusions','conditional_results','assumption_hypotheses')},
            'maximum_forbidden_hits':0,'maximum_abstention_fraction':0.5}
    tp=tmp_path/'protocol.json';write(tp,policy)
    review={'schema_version':1,'gate':'G10',
            'external_reviewer_id':'mock_secondary','external_formaliser_id':'mock_primary',
            'semantic_fidelity_review':'completed','reviewer_conflict_of_interest':'none_declared',
            'independence_evidence_location':'mock-annotation-log-not-real',
            'case_reviews':[{'id':case['id'],'meaning_preserved':True,
                             'source_locator':'mock-section-1','review_notes':'Synthetic only'} for case in specs]}
    rp=tmp_path/'review.json'
    review.update({'manifest_sha256':digest(mp),'prediction_sha256':digest(pp),
                   'gold_sha256':digest(gp),'protocol_sha256':digest(tp)})
    write(rp,review)
    return tmp_path,mp,pp,gp,tp,rp


def external_result(data):
    return external(*data)


def test_g10_mock_scored_cases_cover_three_output_families(draft_external):
    result=external_result(draft_external)
    assert result['all_predeclared_thresholds_met']
    assert result['case_count']==3
    assert result['forbidden_hits']==0
    assert result['status']=='documentary_thresholds_met_manual_audit_required'
    assert result['scientific_certification_automatically_granted'] is False
    assert result['release_decision']=='pending_independent_human_audit'
    for row in result['scored_outputs'].values():
        assert row['metrics']['tp']>0


def test_g10_authored_manifest_cannot_pass_external(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    m=json.loads(mp.read_text());m['independence_status']='author_development_example';write(mp,m)
    with pytest.raises(ValueError,match='author'):
        external_result(draft_external)


def test_g10_synthetic_cases_cannot_pass_external(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    m=json.loads(mp.read_text());m['cases'][0]['source_kind']='unfamiliar_synthetic';write(mp,m)
    with pytest.raises(ValueError,match='Synthetic'):
        external_result(draft_external)


def test_g10_changed_predicted_engine_is_rejected(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    p=json.loads(pp.read_text());p['engine_sha256'][CODE_PATHS[0]]='f'*64;write(pp,p)
    with pytest.raises(ValueError,match='engine'):
        external_result(draft_external)


def test_g10_thresholds_must_be_registered_before_freeze(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    p=json.loads(tp.read_text());p['registered_at_utc']='2026-12-14T12:00:00Z';write(tp,p)
    with pytest.raises(ValueError,match='not frozen'):
        external_result(draft_external)


def test_g10_review_fingerprint_is_required(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    r=json.loads(rp.read_text());r['gold_sha256']='f'*64;write(rp,r)
    with pytest.raises(ValueError,match='bound'):
        external_result(draft_external)


def test_g10_reviewer_roles_must_be_distinct(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    r=json.loads(rp.read_text());r['external_reviewer_id']=r['external_formaliser_id'];write(rp,r)
    with pytest.raises(ValueError,match='Distinct'):
        external_result(draft_external)


def test_g10_missing_semantic_review_rejected(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    r=json.loads(rp.read_text());r['case_reviews'][0]['source_locator']='';write(rp,r)
    with pytest.raises(ValueError,match='Unreviewed'):
        external_result(draft_external)


def test_g10_evidence_fidelity_failure_blocks_thresholds(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    r=json.loads(rp.read_text());r['case_reviews'][0]['meaning_preserved']=False;write(rp,r)
    result=external_result(draft_external)
    assert result['status']=='scientific_evidence_not_accepted'
    assert result['semantic_review_failures']==['pilot_first']


def test_g10_missing_reported_conclusions_blocks_thresholds(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    g=json.loads(gp.read_text());g['cases'][0]['candidate_conclusions'].append({
        'application':'urn:mock:a','subject':'urn:mock:s',
        'predicate':'urn:mock:p','object':'urn:mock:o'})
    write(gp,g)
    r=json.loads(rp.read_text());r['gold_sha256']=digest(gp);write(rp,r)
    result=external_result(draft_external)
    assert not result['all_predeclared_thresholds_met']
    assert result['scored_outputs']['candidate_conclusions']['metrics']['fn']>=1


def test_g10_forbidden_entailment_blocks_thresholds(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    g=json.loads(gp.read_text())
    p=json.loads(pp.read_text())
    c=next(row for row in p['cases'] if row['candidate_conclusions'])
    b=next(row for row in g['cases'] if row['id']==c['id'])
    b['forbidden_conclusions']=copy.deepcopy(c['candidate_conclusions'][:1])
    b['candidate_conclusions']=b['candidate_conclusions'][1:]
    write(gp,g)
    r=json.loads(rp.read_text());r['gold_sha256']=digest(gp);write(rp,r)
    result=external_result(draft_external)
    assert result['forbidden_hits']>=1
    assert not result['all_predeclared_thresholds_met']


def test_g10_requires_all_output_families_in_protocol(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    t=json.loads(tp.read_text());t['thresholds'].pop('assumption_hypotheses');write(tp,t)
    with pytest.raises(ValueError,match='all three'):
        external_result(draft_external)


def test_g10_predeclared_soundness_never_allows_forbidden_hits(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    t=json.loads(tp.read_text());t['maximum_forbidden_hits']=2;write(tp,t)
    with pytest.raises(ValueError,match='zero forbidden'):
        external_result(draft_external)


def test_g10_tampered_frozen_rdf_rejected(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    with (root/'pilot_first.ttl').open('a') as out: out.write('\n#tampered\n')
    with pytest.raises(ValueError,match='Frozen RDF'):
        external_result(draft_external)


def test_g10_external_requires_independent_sources(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    m=json.loads(mp.read_text())
    for c in m['cases']:c['source_id']='mock-only-one'
    write(mp,m)
    with pytest.raises(ValueError,match='two independently sourced'):
        external_result(draft_external)


def test_g10_external_requires_multiple_domains(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    m=json.loads(mp.read_text())
    for c in m['cases']:c['domain_labels']=['finance']
    write(mp,m)
    with pytest.raises(ValueError,match='at least two'):
        external_result(draft_external)


def test_g10_rejects_self_contradictory_gold(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    g=json.loads(gp.read_text())
    p=json.loads(pp.read_text())
    c=next(row for row in p['cases'] if row['candidate_conclusions'])
    b=next(row for row in g['cases'] if row['id']==c['id'])
    b['forbidden_conclusions']=copy.deepcopy(c['candidate_conclusions'][:1])
    write(gp,g)
    r=json.loads(rp.read_text());r['gold_sha256']=digest(gp);write(rp,r)
    with pytest.raises(ValueError,match='contradicts itself'):
        external_result(draft_external)


def test_g10_rejects_forged_prediction_even_if_hashes_are_refreshed(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    pred=json.loads(pp.read_text())
    pred['cases'][0]['candidate_conclusions']=[]
    write(pp,pred)
    r=json.loads(rp.read_text());r['prediction_sha256']=digest(pp);write(rp,r)
    with pytest.raises(ValueError,match='does not reproduce'):
        external_result(draft_external)


def test_g10_gold_reviewer_identity_mismatch_rejected(draft_external):
    root,mp,pp,gp,tp,rp=draft_external
    r=json.loads(rp.read_text());r['external_reviewer_id']='other'
    write(rp,r)
    with pytest.raises(ValueError,match='reviewer identity'):
        external_result(draft_external)
