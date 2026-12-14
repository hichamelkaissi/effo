"""Ensure the faster regression runner retains full-scope evidence checks."""
from pathlib import Path
import ast

from scripts.run_strict_validation import (
    WORKERS,
    configured_workers,
    pytest_collection_command,
    pytest_execution_command,
)


def test_collection_uses_all_tests_and_original_strict_inventory_plugin():
    cmd = pytest_collection_command(Path('validation-results/collection.json'))
    assert '--collect-only' in cmd
    assert 'scripts.validation_collection' in cmd
    assert '--effo-collection-report=validation-results/collection.json' in cmd
    assert '--strict-markers' in cmd
    assert 'xfail_strict=true' in cmd
    assert not any(arg in cmd[3:] for arg in ('-k', '-m', '--ignore', '--deselect'))


def test_parallel_execution_runs_all_tests_with_bounded_workers():
    cmd = pytest_execution_command(Path('validation-results/pytest.xml'))
    assert 2 <= WORKERS <= 8
    assert cmd[cmd.index('-n') + 1] == str(WORKERS)
    assert cmd[cmd.index('--dist') + 1] == 'loadfile'
    assert '--junitxml=validation-results/pytest.xml' in cmd
    assert '--strict-markers' in cmd
    assert 'xfail_strict=true' in cmd
    assert not any(arg in cmd[3:] for arg in ('-k', '-m', '--ignore', '--deselect', '--maxfail'))


def test_full_inventory_and_outcome_gate_remains_after_parallel_run():
    source = Path(__file__).resolve().parents[1] / 'scripts/run_strict_validation.py'
    tree = ast.parse(source.read_text(encoding='utf-8'))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    assert {'check_collection', 'read_junit', 'cases', 'collection'} <= names
    assert any(
        isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        and node.func.id == 'check_collection'
        for node in ast.walk(tree)
    )

def test_bounded_xdist_worker_override_preserves_default_and_fail_closed_policy():
    import pytest
    assert configured_workers('2') == 2
    assert configured_workers('4') == 4
    assert configured_workers('6') == 6
    assert configured_workers('8') == 8
    for bad in ('1', '9', 'auto', '2.5', '02', ''):
        with pytest.raises(ValueError):
            configured_workers(bad)


def test_default_worker_count_and_override_isolation(monkeypatch):
    """Keep CI and local defaults aligned without leaking environment state."""
    monkeypatch.delenv('EFFO_PYTEST_WORKERS', raising=False)
    assert configured_workers() == 4
    monkeypatch.setenv('EFFO_PYTEST_WORKERS', '2')
    assert configured_workers() == 2
    monkeypatch.setenv('EFFO_PYTEST_WORKERS', '8')
    assert configured_workers() == 8
