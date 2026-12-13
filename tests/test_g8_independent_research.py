"""Authored G8 protocol regressions, not an external blind scientific benchmark."""
import json
import shutil
from copy import deepcopy
from pathlib import Path

import pytest
from rdflib import Graph, URIRef
from rdflib.namespace import RDF

from scripts.g8_independent_research import check_manifest, predict, score, digest
from scripts.g6_unseen_evaluation import make_case
from scripts.g5_structural_generalisation import G5
from scripts.g7_assumption_discovery import G7


def workspace(tmp_path):
    from scripts.g8_independent_research import CODE_PATHS
    base = Path(__file__).resolve().parents[1]
    for rel in CODE_PATHS:
        dest=tmp_path/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(base/rel,dest)
    items=[]
    for i,(domain,variant) in enumerate((('banking','baseline'),('unknown_domain','missing'),('clinical_cold_chain','cross_context'))):
        g,meta=make_case(domain,900+i,variant)
        if variant=='missing':
            ns=meta['namespace']
            q=URIRef(ns+'target_question');use=URIRef(ns+'use')
            src=next(iter(g.objects(URIRef(ns+'fact_0'),G5.subject)))
            dst=next(iter(g.objects(URIRef(ns+'fact_2'),G5.object)))
            g.add((q,RDF.type,G7.TargetQuestion));g.add((q,G7.forRuleApplication,use))
            for name,var,val in [('x','variable_x',src),('z','variable_z',dst)]:
                bn=URIRef(ns+'bind_'+name)
                g.add((q,G7.variableBinding,bn));g.add((bn,G7.variable,URIRef(ns+var)));g.add((bn,G7.value,val))
        rdf=f'case_{i}.ttl'
        g.serialize(destination=tmp_path/rdf,format='turtle')
        items.append({'id':f'pilot_{i}', 'source_kind':'unfamiliar_synthetic',
                      'source_id':f'authored:synthetic:{domain}:{i}',
                      'source_url':'https://github.com/hichamelkaissi/effo',
                      'domain_labels':[domain], 'semantics_review':'pending',
                      'formalisation_author_role':'developer',
                      'rdf_path':rdf, 'rdf_sha256':digest(tmp_path/rdf)})
    manifest={'schema_version':1,'gate':'G8','protocol_id':'authored-test-v1',
              'frozen_at_utc':'2026-12-13T00:00:00Z',
              'independence_status':'author_development_example',
              'engine_sha256':{x:digest(tmp_path/x) for x in CODE_PATHS},
              'cases':items}
    mp=tmp_path/'manifest.json'
    mp.write_text(json.dumps(manifest),encoding='utf-8')
    return mp,manifest


def test_end_to_end_three_synthetic_cases(tmp_path):
    mp,manifest=workspace(tmp_path)
    pred=predict(mp,tmp_path,tmp_path/'pred.json')
    assert len(pred['cases'])==3
    assert pred['cases'][0]['candidate_conclusions']
    assert pred['cases'][1]['assumption_hypotheses']
    assert pred['cases'][2]['candidate_conclusions']==[]
    assert pred['cases'][2]['conditional_results']==[]
    assert pred['paper_interpretation']=='not_assessed_by_software'
    assert not (tmp_path/'gold.json').exists()


def test_external_gold_scoring_protocol_not_independence_proof(tmp_path):
    mp,_=workspace(tmp_path)
    prediction=predict(mp,tmp_path,tmp_path/'pred.json')
    gold={'gate':'G8','mode':'independent_gold','manifest_sha256':digest(mp),
          'reviewer_id':'simulated-reviewer-only',
          'annotation_protocol':'tests authored to check scoring protocol',
          'adjudication_status':'independently_adjudicated',
          'cases':[{'id':p['id'],'input_sha256':p['input_sha256'],
                    **{k:deepcopy(p[k]) for k in ('candidate_conclusions','conditional_results','assumption_hypotheses')},
                    'forbidden_conclusions':[]} for p in prediction['cases']]}
    gp=tmp_path/'gold.json';gp.write_text(json.dumps(gold),encoding='utf-8')
    result=score(tmp_path/'pred.json',mp,gp,tmp_path)
    assert result['case_count']==3
    assert result['forbidden_hits']==0
    assert all(row['fp']==row['fn']==0 for row in result['aggregates'].values())
    assert result['independence_status']=='declared_not_independently_verified'


def test_gold_must_be_separately_submitted(tmp_path):
    mp,_=workspace(tmp_path)
    pred=predict(mp,tmp_path,tmp_path/'pred.json')
    with pytest.raises(ValueError):
        score(tmp_path/'pred.json',mp,tmp_path/'pred.json',tmp_path)


def test_changed_engine_rejected(tmp_path):
    mp,_=workspace(tmp_path)
    (tmp_path/'scripts/g7_assumption_discovery.py').write_text('edited',encoding='utf-8')
    with pytest.raises(ValueError,match='Frozen engine changed'): check_manifest(json.loads(mp.read_text()),tmp_path)


def test_changed_input_rejected(tmp_path):
    mp,_=workspace(tmp_path)
    with (tmp_path/'case_0.ttl').open('a') as f:f.write('\n# altered bytes\n')
    with pytest.raises(ValueError,match='Frozen RDF input changed'): predict(mp,tmp_path,tmp_path/'pred.json')


def test_invalid_case_escape_rejected(tmp_path):
    mp,m=workspace(tmp_path)
    m['cases'][0]['rdf_path']='../forbidden.ttl'
    with pytest.raises(ValueError):check_manifest(m,tmp_path)


def test_duplicate_case_rejected(tmp_path):
    mp,m=workspace(tmp_path)
    m['cases'].append(deepcopy(m['cases'][0]))
    with pytest.raises(ValueError,match='duplicate'):check_manifest(m,tmp_path)


def test_independent_status_requires_external_formalisation(tmp_path):
    mp,m=workspace(tmp_path)
    m['independence_status']='independently_adjudicated'
    with pytest.raises(ValueError,match='external formalisation'):check_manifest(m,tmp_path)


def test_reject_forged_gold_hash(tmp_path):
    mp,_=workspace(tmp_path)
    p=predict(mp,tmp_path,tmp_path/'pred.json')
    gold={'gate':'G8','mode':'independent_gold','manifest_sha256':'0'*64,
          'reviewer_id':'reviewer','annotation_protocol':'protocol','adjudication_status':'independently_adjudicated','cases':p['cases']}
    gp=tmp_path/'gold.json';gp.write_text(json.dumps(gold),encoding='utf-8')
    with pytest.raises(ValueError,match='Gold not bound'):score(tmp_path/'pred.json',mp,gp,tmp_path)


def test_no_independent_paper_claim_from_development_data(tmp_path):
    mp,_=workspace(tmp_path)
    p=predict(mp,tmp_path,tmp_path/'pred.json')
    assert p['independence_status']=='author_development_example'
    assert p['epistemic_status']=='conditional_and_hypothetical_only'
