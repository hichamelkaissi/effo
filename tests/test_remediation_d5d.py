"""Traceability bookkeeping, not scientific acceptance certification."""
import json
from pathlib import Path
import subprocess
import sys
import pytest
from scripts.requirement_audit import ROOT, audit, read_junit, requirement_rows


def report(tmp_path, cases):
    p = tmp_path / 'report.xml'
    p.write_text('<testsuites><testsuite>' + cases + '</testsuite></testsuites>', encoding='utf-8')
    return p


def test_requirement_rows_cover_scope():
    rows = requirement_rows(ROOT)
    scope = json.loads((ROOT/'docs/specifications/scope_decisions.json').read_text())
    assert len(rows) == 69
    assert set(rows) == set(scope['requirements_profile']['F'] + scope['requirements_profile']['L'])
    assert all(r['acceptance'] for r in rows.values())


@pytest.mark.parametrize('tag,expected',[('', 'passed'),('<skipped/>','skipped'),('<failure/>','failure'),('<error/>','error')])
def test_outcome_preserved(tmp_path, tag, expected):
    p = report(tmp_path, '<testcase classname="tests.test_competency" name="test_retrieval_contract[CQ-05-Q01]">'+tag+'</testcase>')
    result = audit(ROOT,p)
    assert result['questions']['CQ-05']['evidence'] == [{'case':'tests.test_competency::test_retrieval_contract[CQ-05-Q01]','outcome':expected}]
    assert bool(result['requirements']['SCI-01']['linked_passed_cases']) == (expected == 'passed')
    assert not result['release_ready']
    assert not any(r['release_certified'] for r in result['requirements'].values())
    assert result['reverse_test_question_links']['tests.test_competency::test_retrieval_contract[CQ-05-Q01]'] == ['CQ-05']


@pytest.mark.parametrize('cases',['','<testcase classname="x" name="y"/><testcase classname="x" name="y"/>'])
def test_invalid_report(tmp_path,cases):
    with pytest.raises(ValueError): read_junit(report(tmp_path,cases))


def test_file_level_reference_not_promoted(tmp_path):
    p = report(tmp_path,'<testcase classname="tests.test_competency_batch4" name="unrelated"/>')
    result = audit(ROOT,p)
    assert not result['questions']['CQ-64']['evidence']
    assert result['requirements']['QA-01']['status'] == 'unverified'
    assert result['unmapped_cases'] == ['tests.test_competency_batch4::unrelated']
    assert len(result['mixed_child_plans']) == 26
    assert sum(r['status']=='deferred_draft' for r in result['requirements'].values())==22


def test_release_mode_fails_closed(tmp_path):
    p = report(tmp_path,'<testcase classname="tests.test_competency" name="test_retrieval_contract[CQ-05-Q01]"/>')
    out = tmp_path/'audit.json'
    result = subprocess.run([sys.executable,'-m','scripts.requirement_audit',str(p),'--output',str(out),'--require-release-ready'],cwd=ROOT,capture_output=True)
    assert result.returncode == 1
    assert json.loads(out.read_text())['release_ready'] is False
