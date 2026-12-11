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
    assert len(result['owl_pass_entries'])==266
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


def test_e4_evidence_contract_retains_all_legacy_controls_and_fails_closed(tmp_path):
    from hashlib import sha1
    path=ROOT/'docs/validation/owl-pass-contract.json'
    archived=ROOT/'docs/validation/archive/statistics-e4/pre-integration/docs/validation/owl-pass-contract.json.txt'
    raw=archived.read_bytes()
    assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='32455ed4fda2d230c06e2356a17d7d406ede5c5b'
    old=json.loads(raw);new=json.loads(path.read_text())
    assert old['question_controls']==new['question_controls']
    assert old['requirement_controls']==new['requirement_controls']
    entries=new['expected_pass_entries'];legacy=old['expected_pass_entries']
    assert len(legacy)==206 and entries[:206]==legacy
    added=entries[206:217]
    assert len(added)==11 and len(set(entries))==266
    assert sum(x.startswith('E3: ') for x in added)==6
    assert sum(x.startswith('E4: ') for x in added)==5
    assert entries[217:222]==['E5: independent causal identification head', 'E5: independent six-document identification closure', 'E5: causal identification OWL 2 DL profile', 'E5: causal identification consistency', 'E5: causal identification named-class satisfiability']
    assert entries[222:227]==['E6: independent statistical evaluation head', 'E6: independent six-document evaluation closure', 'E6: statistical evaluation OWL 2 DL profile', 'E6: statistical evaluation consistency', 'E6: statistical evaluation named-class satisfiability']
    assert entries[227:234]==['AP2: independent payoff ontology head', 'AP2: independent twelve-document payoff closure', 'AP2: payoff OWL 2 DL profile', 'AP2: payoff consistency and named-class satisfiability', 'AP2: payoff and valuation positive typing', 'AP2: payoff and valuation epistemic non-entailments', 'AP2: incomplete and extended payoff descriptions consistent']
    assert entries[234:242]==['AP3: independent portfolio ontology head', 'AP3: independent fourteen-document portfolio closure', 'AP3: portfolio OWL 2 DL profile', 'AP3: portfolio consistency and named-class satisfiability', 'AP3: portfolio and return positive typing', 'AP3: portfolio and return epistemic non-entailments', 'AP3: incomplete and extended portfolio descriptions consistent', 'AP3: optional payoff and portfolio union consistent and satisfiable in OWL 2 DL']
    assert entries[242:250]==['AP4: independent pricing mechanism ontology head', 'AP4: independent fourteen-document pricing mechanism closure', 'AP4: pricing mechanism OWL 2 DL profile', 'AP4: pricing mechanism consistency and named-class satisfiability', 'AP4: pricing mechanism and conditional result positive typing', 'AP4: pricing mechanism epistemic non-entailments', 'AP4: incomplete and extended pricing accounts consistent', 'AP4: optional pricing payoff and portfolio union consistent and satisfiable in OWL 2 DL']
    assert entries[250:258]==['AP5: independent intertemporal ontology head', 'AP5: independent six-document intertemporal closure', 'AP5: intertemporal OWL 2 DL profile', 'AP5: intertemporal consistency and named-class satisfiability', 'AP5: intertemporal positive typing and symbolic temporal arguments', 'AP5: intertemporal epistemic non-entailments', 'AP5: incomplete and extended intertemporal specifications consistent', 'AP5: optional intertemporal pricing and inference union consistent and satisfiable in OWL 2 DL']
    assert entries[258:262]==['AP6: optional empirical evaluation unions in OWL 2 DL and satisfiable', 'AP6: scoped joint hypothesis and competing evaluation positive entailments', 'AP6: no projection of reported rejection or quoted relations', 'AP6: local defeaters shared evidence and open-world extension']
    assert entries[262:266]==['AP7: financial network valuation and estimation union in OWL 2 DL and satisfiable', 'AP7: non-financial transition and estimation union in OWL 2 DL and satisfiable', 'AP7: cross-domain positive typing and scoped epistemic non-entailments', 'AP7: incomplete descriptions and explicit negative assertions remain distinct']
    report=tmp_path/'owl.txt'
    def emit(items): report.write_text('\n'.join('PASS: '+x for x in items)+'\n[INFO] BUILD SUCCESS\n')
    emit(entries)
    assert read_owl(report,entries)==entries
    # Reproduce E3's extra-pass failure against the stale 206-entry contract.
    emit(legacy+added[:6])
    with pytest.raises(ValueError): read_owl(report,legacy)
    assert read_owl(report,legacy+added[:6])==legacy+added[:6]
    for missing in entries[206:]:
        emit([x for x in entries if x!=missing])
        with pytest.raises(ValueError): read_owl(report,entries)
    emit(entries+[added[-1]])
    with pytest.raises(ValueError): read_owl(report,entries)
    emit(entries+['unreviewed new control'])
    with pytest.raises(ValueError): read_owl(report,entries)
