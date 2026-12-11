import json
import pytest
from scripts.requirement_audit import ROOT, audit
from scripts.unified_evidence import combine, read_owl, require_integrated_acceptance

@pytest.mark.parametrize('body', ['PASS: a\n', 'PASS: a\nPASS: a\n[INFO] BUILD SUCCESS', 'PASS: b\n[INFO] BUILD SUCCESS', 'PASS: a\n[ERROR] failed\n[INFO] BUILD SUCCESS'])
def test_reject_bad_owl(tmp_path,body):
    p=tmp_path/'owl.txt';p.write_text(body)
    with pytest.raises(ValueError): read_owl(p,['a'])

def fixture(tmp_path):
    junit=tmp_path/'pytest.xml';junit.write_text('<testsuites><testsuite tests="1" errors="0" failures="0" skipped="0"><testcase classname="tests.test_competency" name="test_retrieval_contract[CQ-05-Q01]"/></testsuite></testsuites>')
    a=tmp_path/'audit.json';a.write_text(json.dumps(audit(ROOT,junit)))
    owl=tmp_path/'owl.txt';contract=json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text());owl.write_text('\n'.join('PASS: '+x for x in contract['expected_pass_entries'])+'\n[INFO] BUILD SUCCESS\n')
    collection=tmp_path/'collection.json';collection.write_text(json.dumps({'nodeids':['tests/test_competency.py::test_retrieval_contract[CQ-05-Q01]']}))
    return junit,a,owl,collection

def test_combined_mapping(tmp_path):
    result=combine(ROOT,*fixture(tmp_path))
    assert len(result['owl_pass_entries'])==206
    assert result['requirements']['QA-01']['linked_passed_cases']
    assert result['requirements']['QA-02']['linked_passed_cases']
    assert result['questions']['CQ-24']['evidence']
    assert {r['id'] for r in result['core_instruments_contracts']}=={'ECQ-021','ECQ-022','ECQ-031','ECQ-032'}
    assert all(r['status']=='partial_or_unavailable' and not r['release_certified'] for r in result['core_instruments_contracts'])
    assert {r['id'] for r in result['core_measurement_contracts']}=={'ECQ-023','ECQ-024','ECQ-025','ECQ-026','ECQ-037','ECQ-038'}
    assert all(r['status']=='partial_or_unavailable' and not r['release_certified'] for r in result['core_measurement_contracts'])
    assert {r['id'] for r in result['core_decisions_contracts']}=={'ECQ-027','ECQ-028','ECQ-029','ECQ-030','ECQ-035','ECQ-036'}
    assert all(r['status']=='partial_or_unavailable' and not r['release_certified'] for r in result['core_decisions_contracts'])
    assert len(result['core_requirement_summary'])==20
    assert all(not row['release_certified'] for row in result['core_requirement_summary'])
    assert result['core_integration']['status']=='partial_or_unavailable'
    assert not result['core_integration']['release_certified']
    with pytest.raises(ValueError,match='Integrated core bounded execution evidence incomplete'):
        require_integrated_acceptance(result)
    result['core_integration']['status']='bounded_controls_passed'
    require_integrated_acceptance(result)
    assert not result['release_ready']
    assert not any(r['release_certified'] for r in result['requirements'].values())

def test_stale_audit_rejected(tmp_path):
    junit,a,owl,collection=fixture(tmp_path);d=json.loads(a.read_text());d['report_sha256']='wrong';a.write_text(json.dumps(d))
    with pytest.raises(ValueError): combine(ROOT,junit,a,owl,collection)


def test_unified_evidence_without_site_packages(tmp_path):
    import subprocess
    import sys
    paths = fixture(tmp_path)
    code = (
        "import sys; from pathlib import Path; "
        "from scripts.unified_evidence import combine; "
        "r=combine(Path.cwd(), *map(Path, sys.argv[1:])); "
        "assert r['core_integration']['status']=='partial_or_unavailable'; "
        "assert len(r['core_requirement_summary'])==20; "
        "assert not r['release_ready']; assert 'rdflib' not in sys.modules"
    )
    subprocess.run([sys.executable, '-S', '-c', code, *map(str, paths)],
                   cwd=ROOT, check=True, capture_output=True, text=True)
