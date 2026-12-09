"""Run regression tests with no silent skip/xfail allowance."""
import importlib.metadata as md
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

def main():
    out = ROOT / 'validation-results'
    out.mkdir(exist_ok=True)
    report = out / 'pytest.xml'
    report.unlink(missing_ok=True)
    trace = out / 'requirement-audit.json'
    trace.unlink(missing_ok=True)
    with (out / 'environment.txt').open('w', encoding='utf-8') as f:
        f.write(sys.version + '\n')
        for name in ('rdflib', 'pytest', 'pyshacl'):
            try:
                f.write(f'{name}=={md.version(name)}\n')
            except md.PackageNotFoundError:
                f.write(f'{name}: MISSING\n')
                print(f'Required dependency missing: {name}', file=sys.stderr)
                return 1
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '--strict-markers', '-o', 'xfail_strict=true', f'--junitxml={report}'], cwd=ROOT)
    if report.is_file():
        audit = subprocess.run([sys.executable, '-m', 'scripts.requirement_audit', str(report), '--output', str(trace)], cwd=ROOT)
        if audit.returncode:
            return 1
    if result.returncode or not report.is_file():
        return 1
    tree = ET.parse(report)
    cases = list(tree.iter('testcase'))
    if not cases or any(c.find(tag) is not None for c in cases for tag in ('skipped', 'failure', 'error')):
        print('Strict validation failed: empty suite, skip, xfail or failure.')
        return 1
    print(f'Strict validation passed: {len(cases)} executed test cases.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
