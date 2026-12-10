"""Regression tests for additive 19-workstream scope amendment v1.1.

This is governance: it does not create a closed OWL taxonomy or validate
particular textbooks, contracts, mathematical theorems or datasets.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from scripts.check_specialised_domain_roadmap import validate
from scripts.check_architecture_baseline import validate as validate_architecture

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = 'registry/governance/locked-specialised-domain-roadmap.json'
ARCH = 'docs/validation/architecture-baseline-lock-v1.json'
NEW = 'registry/governance/specialised-domain-roadmap-v1.1.json'
LOCK = 'docs/validation/specialised-domain-roadmap-lock-v1.1.json'


def read(path, root=ROOT):
    return json.loads((root / path).read_text(encoding='utf-8'))


def save(path, obj, root):
    (root / path).write_text(json.dumps(obj, indent=2) + '\n', encoding='utf-8')


@pytest.fixture
def isolated(tmp_path):
    for path in (ORIGINAL, ARCH, NEW, LOCK):
        dest = tmp_path / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, dest)
    assert validate(tmp_path)['errors'] == []
    return tmp_path


def test_accepted_effective_roadmap_and_historical_lock():
    result = validate(ROOT)
    assert result['errors'] == []
    assert (result['total_workstreams'], result['original_workstreams'],
            result['approved_new_workstreams'], result['scope_expansions']) == (19, 14, 5, 2)
    assert result['reference_folders_routed'] == 15
    assert validate_architecture(ROOT)['errors'] == []


def test_original_14_are_retained_as_history():
    before = read(ORIGINAL)['workstreams']
    now = read(NEW)['workstreams']
    assert [(row['id'], row['priority']) for row in now[:14]] == [
        (row['id'], row['priority']) for row in before]
    assert [row['priority'] for row in now] == list(range(1, 20))
    assert all(row['status'] == 'planned' for row in now[14:])


def test_exact_five_additions_and_overlap_classification():
    road = read(NEW)
    assert [row['id'] for row in road['workstreams'][14:]] == [
        'behavioural-finance', 'econometrics', 'financial-mathematics',
        'financial-networks', 'machine-learning-economics-finance']
    routing = road['reference_library_folder_routes']
    assert routing['CFA']['workstreams'] == []
    assert routing['core_finance']['workstreams'] == []
    assert routing['economics']['workstreams'] == []
    assert routing['actuarial finance']['workstreams'] == ['insurance-pensions']
    assert routing['investments']['workstreams'] == ['asset-pricing-portfolio-theory']


def test_workstream_status_and_explanatory_text_can_evolve(isolated):
    road = read(NEW, isolated)
    road['workstreams'][0]['status'] = 'in-progress'
    road['workstreams'][-1]['status'] = 'implemented'
    road['workstreams'][-1]['coverage'] += ' and new applications'
    save(NEW, road, isolated)
    assert validate(isolated)['errors'] == []


def test_cannot_silently_replace_one_of_original_fourteen(isolated):
    road = read(NEW, isolated)
    road['workstreams'][2]['id'] = 'unrelated-replacement'
    save(NEW, road, isolated)
    assert any('identities and priorities' in e for e in validate(isolated)['errors'])


def test_cannot_silently_drop_a_new_domain(isolated):
    road = read(NEW, isolated)
    road['workstreams'] = road['workstreams'][:-1]
    save(NEW, road, isolated)
    assert any('nineteen' in e for e in validate(isolated)['errors'])


def test_cannot_change_new_domain_priority(isolated):
    road = read(NEW, isolated)
    road['workstreams'][-1]['priority'] = 20
    save(NEW, road, isolated)
    assert any('identities and priorities' in e for e in validate(isolated)['errors'])


def test_cannot_silently_remove_investment_or_actuarial_scope(isolated):
    road = read(NEW, isolated)
    row = road['workstreams'][6]
    row['name'] = 'Asset pricing and portfolio theory'
    row['coverage'] = 'Returns, risk premia and portfolio choice'
    save(NEW, road, isolated)
    assert any('scope' in e.lower() for e in validate(isolated)['errors'])


def test_cannot_invent_a_new_domain_for_cfa_reference_books(isolated):
    road = read(NEW, isolated)
    road['reference_library_folder_routes']['CFA']['workstreams'] = ['financial-mathematics']
    save(NEW, road, isolated)
    assert any('reference-library' in e for e in validate(isolated)['errors'])


def test_cannot_rewrite_architecture_v1_lock(isolated):
    with (isolated / ARCH).open('a', encoding='utf-8') as f:
        f.write(' ')
    assert any('rewritten' in e for e in validate(isolated)['errors'])


def test_cannot_replace_original_roadmap_under_amendment(isolated):
    original = read(ORIGINAL, isolated)
    original['workstreams'][0]['id'] = 'new-accounting-family'
    save(ORIGINAL, original, isolated)
    assert any('Original fourteen' in e for e in validate(isolated)['errors'])


def test_no_ontology_or_default_validator_is_modified_by_roadmap_scope():
    docs = read(NEW)
    assert docs['governance_kind'] == 'versioned-additive-roadmap-amendment'
    assert 'not an exhaustive OWL' in docs['description']
    assert 'FIBO' in docs['rules']['interoperability']
    assert 'novel model' in docs['rules']['model_openness']
