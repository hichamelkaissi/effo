"""Require CI-only tooling to be installed without rewriting historical release inputs.

CI can use pytest-xdist, but foundation distribution dependencies are
version-locked and must remain unchanged. Fail before running SHACL when
the workflow and the strict runner disagree on dependency installation.
"""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_python_shacl_workflow_installs_all_required_ci_dependencies():
    workflow = (ROOT / '.github/workflows/foundation-validation.yml').read_text(encoding='utf-8')
    assert 'run: python -m pip install -r requirements-ci.txt' in workflow
    assert 'cache-dependency-path: |\n            requirements-dev.txt\n            requirements-ci.txt' in workflow
    assert 'run: python scripts/run_strict_validation.py' in workflow
    assert 'needs: [python-shacl, owl]' in workflow
    assert 'python -m scripts.unified_evidence ' in workflow


def test_parallel_ci_requirements_preserve_historical_distribution_lock():
    base = (ROOT / 'requirements-dev.txt').read_bytes()
    ci = (ROOT / 'requirements-ci.txt').read_text(encoding='utf-8').splitlines()
    assert ci == ['-r requirements-dev.txt', 'pytest-xdist==3.8.0']
    distribution = json.loads((ROOT / 'docs/specifications/foundation-distribution-alpha11.json').read_text(encoding='utf-8'))
    assert sha256(base).hexdigest() == distribution['fingerprints']['requirements-dev.txt']
    assert base.decode('utf-8').splitlines() == distribution['python_direct_requirements']
