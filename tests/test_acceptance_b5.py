"""Negative evidence controls; these do not execute an OWL reasoner."""
import json
import pytest
from scripts.requirement_audit import read_junit, ROOT
from scripts.unified_evidence import check_collection, combine
from test_unified_evidence import fixture


@pytest.mark.parametrize('summary,body', [
    ('tests="2" errors="0" failures="0" skipped="0"', ''),
    ('tests="1" errors="0" failures="0" skipped="0"', '<failure/>'),
    ('tests="1" errors="0" failures="0" skipped="1"', '<skipped/><failure/>'),
    ('', ''),
])
def test_b5_invalid_summary(tmp_path, summary, body):
    path = tmp_path/'report.xml'
    path.write_text(f'<testsuites><testsuite {summary}><testcase classname="tests.x" name="test_x">{body}</testcase></testsuite></testsuites>')
    with pytest.raises(ValueError): read_junit(path, strict=True)


@pytest.mark.parametrize('nodes', [[], ['tests/test_competency.py::other'], ['tests/test_competency.py::test_retrieval_contract[CQ-05-Q01]']*2])
def test_b5_collection_mismatch(tmp_path, nodes):
    junit,a,owl,collection = fixture(tmp_path)
    collection.write_text(json.dumps({'nodeids': nodes}))
    with pytest.raises(ValueError): combine(ROOT,junit,a,owl,collection)


def test_b5_collection_identity(tmp_path):
    junit,a,owl,collection = fixture(tmp_path)
    check_collection(collection, read_junit(junit, strict=True))
    result = combine(ROOT,junit,a,owl,collection)
    assert result['collection_sha256'] and not result['release_ready']
