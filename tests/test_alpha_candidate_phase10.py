"""Phase 10 packaging regressions: no ontology changes or release certification."""
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import pytest
from scripts.build_alpha_candidate import build_candidate, digest, CATALOG_NS, git

ROOT = Path(__file__).resolve().parents[1]
NS = 'urn:effo:packaging-test:'
E = 'https://w3id.org/effo/ontology/'


def module(repo, name, imports=(), version=None):
    path = repo / 'ontology' / (name + '.ttl')
    path.parent.mkdir(parents=True, exist_ok=True)
    iri = NS + name
    text = '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n'
    text += f'<{iri}> a owl:Ontology ; owl:versionIRI <{version or iri + "/v1"}>'
    if imports:
        text += ' ; owl:imports ' + ', '.join(f'<{NS + x}>' for x in imports)
    path.write_text(text + ' .\n', encoding='utf-8')
    return path


def commit(repo):
    subprocess.run(['git', '-C', str(repo), 'add', '.'], check=True, capture_output=True)
    subprocess.run(['git', '-C', str(repo), '-c', 'user.name=EFFO test',
                    '-c', 'user.email=effo-test@example.invalid', '-c', 'commit.gpgsign=false',
                    'commit', '-qm', 'synthetic fixture'], check=True, capture_output=True)
    return git(repo, 'rev-parse', 'HEAD').decode().strip()


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / 'repo'
    root.mkdir()
    subprocess.run(['git', 'init', '-q', str(root)], check=True, capture_output=True)
    (root / 'LICENSE').write_text('Synthetic fixture licence\n')
    module(root, 'core')
    module(root, 'a', ('core',))
    module(root, 'b', ('core',))
    module(root, 'unrelated')
    commit(root)
    return root


def manifest(path):
    with ZipFile(path) as z:
        result = json.loads(z.read('manifest.json'))
        assert z.testzip() is None
        assert set(z.namelist()) == set(result['file_sha256']) | {'manifest.json'}
        for name, checksum in result['file_sha256'].items():
            assert digest(z.read(name)) == checksum
        assert result['release_certified'] is False
        assert result['validation_status'] == 'not_evaluated_by_packager'
        return result


def test_only_selected_committed_bytes_and_local_catalog(repo, tmp_path):
    original = (repo / 'ontology/a.ttl').read_bytes()
    # Neither a dirty edit nor an untracked ontology enters the candidate.
    (repo / 'ontology/a.ttl').write_text('not valid Turtle')
    module(repo, 'untracked')
    out = tmp_path / 'a.zip'
    result = build_candidate(repo, [NS + 'a'], out)
    m = manifest(out)
    assert result['ontology_documents'] == 2
    assert result['sha256'] == digest(out.read_bytes())
    assert [x['iri'] for x in m['load_order']] == [NS + 'core', NS + 'a']
    with ZipFile(out) as z:
        assert z.read('ontology/a.ttl') == original
        assert 'ontology/b.ttl' not in z.namelist()
        assert 'ontology/unrelated.ttl' not in z.namelist()
        assert 'ontology/untracked.ttl' not in z.namelist()
        catalog = ET.fromstring(z.read('catalog-v001.xml'))
        mapping = {x.attrib['name']: x.attrib['uri'] for x in catalog.findall('{' + CATALOG_NS + '}uri')}
        assert mapping == {NS + 'a': 'ontology/a.ttl', NS + 'a/v1': 'ontology/a.ttl',
                           NS + 'core': 'ontology/core.ttl', NS + 'core/v1': 'ontology/core.ttl'}


def test_multiple_roots_deduplicate_and_reproduce_identical_zip(repo, tmp_path):
    first, second = tmp_path / 'first.zip', tmp_path / 'second.zip'
    build_candidate(repo, [NS + 'a', NS + 'b', NS + 'a'], first)
    build_candidate(repo, [NS + 'b', NS + 'a'], second)
    assert first.read_bytes() == second.read_bytes()
    m = manifest(first)
    assert [x['iri'] for x in m['load_order']] == [NS + 'core', NS + 'a', NS + 'b']
    assert m['selected_roots'] == [NS + 'a', NS + 'b']


def test_explicit_commit_preserves_previous_version(repo, tmp_path):
    old = git(repo, 'rev-parse', 'HEAD').decode().strip()
    module(repo, 'a', ('core',), version=NS + 'a/v2')
    new = commit(repo)
    assert old != new
    out = tmp_path / 'old.zip'
    build_candidate(repo, [NS + 'a'], out, old)
    m = manifest(out)
    assert m['source_commit'] == old
    assert m['load_order'][-1]['version_iri'] == NS + 'a/v1'


@pytest.mark.parametrize('case', ['missing-root', 'empty-selection', 'missing-import', 'cycle', 'alias-collision', 'symlink'])
def test_invalid_inputs_fail_without_candidate(repo, tmp_path, case):
    roots = [NS + 'a']
    if case == 'missing-root':
        roots = [NS + 'absent']
    elif case == 'empty-selection':
        roots = []
    elif case == 'missing-import':
        module(repo, 'a', ('absent',))
        commit(repo)
    elif case == 'cycle':
        module(repo, 'core', ('a',))
        commit(repo)
    elif case == 'alias-collision':
        module(repo, 'a', ('core',), version=NS + 'core')
        commit(repo)
    elif case == 'symlink':
        (repo / 'ontology/a.ttl').unlink()
        (repo / 'ontology/a.ttl').symlink_to('core.ttl')
        commit(repo)
    out = tmp_path / 'invalid.zip'
    with pytest.raises(ValueError):
        build_candidate(repo, roots, out)
    assert not out.exists()


def test_existing_candidate_not_overwritten(repo, tmp_path):
    out = tmp_path / 'existing.zip'
    out.write_bytes(b'keep me')
    with pytest.raises(FileExistsError):
        build_candidate(repo, [NS + 'a'], out)
    assert out.read_bytes() == b'keep me'


def test_cli_requires_exact_committed_tools(repo, tmp_path):
    for rel in ('scripts/build_alpha_candidate.py', 'scripts/inspect_ontology_modules.py'):
        dest = repo / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((ROOT / rel).read_bytes())
    accepted = commit(repo)
    out = tmp_path / 'cli.zip'
    command = [sys.executable, '-m', 'scripts.build_alpha_candidate', '--repo', str(repo),
               '--select', NS + 'a', '--output', str(out)]
    result = subprocess.run(command + ['--commit', accepted], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['source_commit'] == accepted
    assert manifest(out)['source_commit'] == accepted
    (repo / 'scripts/inspect_ontology_modules.py').write_text('# changed planner\n')
    changed = commit(repo)
    out.unlink()
    result = subprocess.run(command + ['--commit', changed], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode != 0
    assert 'Running tool differs from selected commit' in result.stderr
    assert not out.exists()


def test_missing_licence_fails_without_candidate(repo, tmp_path):
    (repo / 'LICENSE').unlink()
    commit(repo)
    out = tmp_path / 'no-license.zip'
    with pytest.raises(ValueError, match='LICENSE'):
        build_candidate(repo, [NS + 'a'], out)
    assert not out.exists()


@pytest.mark.parametrize('roots,excluded', [
    ((E + 'profiles/effo-financial-networks',),
     (E + 'domains/financial-network-clearing', E + 'domains/financial-network-strategic-repayment',
      E + 'domains/contingent-financial-support', E + 'profiles/effo-accounting')),
    ((E + 'profiles/effo-accounting', E + 'domains/contingent-financial-support'),
     (E + 'domains/financial-network-clearing', E + 'domains/financial-network-strategic-repayment',
      E + 'profiles/effo-financial-networks', E + 'domains/game-theory')),
])
def test_live_repository_selected_candidate(roots, excluded, tmp_path):
    """CI checks actual committed modules; no mocked reasoner or skipped cases."""
    out = tmp_path / 'live.zip'
    build_candidate(ROOT, roots, out)
    m = manifest(out)
    seen = set()
    with ZipFile(out) as z:
        for row in m['load_order']:
            assert row['iri'] not in seen
            assert set(row['imports']) <= seen
            seen.add(row['iri'])
            assert z.read(row['path']) == git(ROOT, 'show', m['source_commit'] + ':' + row['path'])
        assert all(name.startswith('ontology/') or name in {'LICENSE', 'README.txt', 'manifest.json', 'catalog-v001.xml'}
                   for name in z.namelist())
    assert set(roots) <= seen
    assert not set(excluded) & seen
