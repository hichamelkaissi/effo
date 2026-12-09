"""Run regression tests with no silent skip/xfail allowance."""
import importlib.metadata as md
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.requirement_audit import read_junit
from scripts.unified_evidence import check_collection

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
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'scripts.validation_collection', f'--effo-collection-report={collection}', '--strict-markers', '-o', 'xfail_strict=true', f'--junitxml={report}'], cwd=ROOT)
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
        print('Strict validation failed: skip, xfail or failure.')
        return 1
    print(f'Strict validation passed: {len(cases)} executed test cases.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
