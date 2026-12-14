"""Execute the complete regression suite in parallel with strict inventory evidence.

The serial collection phase creates an independent manifest.  The parallel
execution phase must produce exactly the same JUnit test identities, with no
skips, xfails, missing cases, duplicates, or weakened SHACL constraints.
"""
import importlib.metadata as md
import json
from time import perf_counter
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.requirement_audit import read_junit
from scripts.unified_evidence import check_collection

def configured_workers(value=None):
    """Explicit bounded xdist setting; two remains the conservative CI default."""
    raw = os.environ.get('EFFO_PYTEST_WORKERS', '2') if value is None else value
    try:
        count = int(raw)
    except (ValueError, TypeError) as exc:
        raise ValueError('EFFO_PYTEST_WORKERS must be an integer from 2 to 8') from exc
    if not 2 <= count <= 8 or str(raw).strip() != str(count):
        raise ValueError('EFFO_PYTEST_WORKERS must be an integer from 2 to 8')
    return count


WORKERS = configured_workers()


def pytest_collection_command(collection):
    return [
        sys.executable, '-m', 'pytest', '--collect-only', '-q',
        '-p', 'scripts.validation_collection',
        f'--effo-collection-report={collection}',
        '--strict-markers', '-o', 'xfail_strict=true',
    ]


def pytest_execution_command(report):
    return [
        sys.executable, '-m', 'pytest', '-q',
        '-n', str(WORKERS), '--dist', 'loadfile',
        '--strict-markers', '-o', 'xfail_strict=true',
        '--durations=15', f'--junitxml={report}',
    ]


def main():
    out = ROOT / 'validation-results'
    out.mkdir(exist_ok=True)
    report = out / 'pytest.xml'
    report.unlink(missing_ok=True)
    trace = out / 'requirement-audit.json'
    trace.unlink(missing_ok=True)
    collection = out / 'collection.json'
    collection.unlink(missing_ok=True)
    pinned = dict(line.split('==') for line in (ROOT / 'requirements-dev.txt').read_text().splitlines() if line.strip())
    ci_dependencies = (ROOT / 'requirements-ci.txt').read_text(encoding='utf-8').splitlines()
    if ci_dependencies != ['-r requirements-dev.txt', 'pytest-xdist==3.8.0']:
        print('Unexpected CI-only validation dependency contract', file=sys.stderr)
        return 1
    pinned['pytest-xdist'] = '3.8.0'
    with (out / 'environment.txt').open('w', encoding='utf-8') as f:
        f.write(sys.version + '\n')
        invalid = False
        for name in pinned:
            try:
                version = md.version(name)
                f.write(f'{name}=={version}\n')
                if version != pinned[name]:
                    print(f'Unexpected version: {name}=={version}', file=sys.stderr)
                    invalid = True
            except md.PackageNotFoundError:
                f.write(f'{name}: MISSING\n')
                print(f'Required dependency missing: {name}', file=sys.stderr)
                invalid = True
        if invalid:
            return 1

    # xdist's controller does not expose a conventional session.items list.
    # Collect independently with the original strict collection plugin, then
    # audit every executed case against that inventory after the parallel run.
    collection_started = perf_counter()
    discovery = subprocess.run(
        pytest_collection_command(collection), cwd=ROOT,
        capture_output=True, text=True,
    )
    collection_seconds = perf_counter() - collection_started
    if discovery.returncode or not collection.is_file():
        print('Strict test collection failed:', file=sys.stderr)
        print(discovery.stdout[-5000:], file=sys.stderr)
        print(discovery.stderr[-5000:], file=sys.stderr)
        return 1

    execution_started = perf_counter()
    result = subprocess.run(pytest_execution_command(report), cwd=ROOT)
    execution_seconds = perf_counter() - execution_started
    (out / 'pytest-timings.json').write_text(
        json.dumps({
            'schema_version': 1,
            'workers': WORKERS,
            'distribution': 'loadfile',
            'collection_seconds': round(collection_seconds, 4),
            'execution_seconds': round(execution_seconds, 4),
            'pytest_return_code': result.returncode,
            'status': 'diagnostic_not_acceptance',
        }, indent=2, sort_keys=True) + '\n',
        encoding='utf-8',
    )
    if report.is_file():
        audit = subprocess.run([sys.executable, '-m', 'scripts.requirement_audit', str(report), '--output', str(trace)], cwd=ROOT)
        if audit.returncode:
            return 1
    if result.returncode or not report.is_file():
        return 1
    try:
        cases = read_junit(report, strict=True)
        check_collection(collection, cases)
    except (ValueError, OSError) as exc:
        print(f'Strict validation failed: {exc}', file=sys.stderr)
        return 1
    if any(status != 'passed' for status in cases.values()):
        print('Strict validation failed: skip, xfail or failure.', file=sys.stderr)
        return 1
    print(f'Strict validation passed: {len(cases)} executed test cases across {WORKERS} workers.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
