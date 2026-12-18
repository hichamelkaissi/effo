"""Read-only Alpha 11 distribution check; run from repository root."""
import hashlib
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes
import sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'docs/validation/dependency-lock-alpha11.json'
LIMIT = 2_000_000


def check(url, expected, opener=urlopen):
    result = {'url': url, 'expected_sha256': expected}
    try:
        with opener(Request(url, headers={'Accept': 'text/turtle', 'User-Agent': 'EFFO-distribution-audit/1'}), timeout=15) as response:
            data = response.read(LIMIT + 1)
            result.update(http_status=response.status, final_url=response.geturl(), content_type=response.headers.get('Content-Type'), sha256=hashlib.sha256(data).hexdigest())
            result['status'] = 'match' if len(data) <= LIMIT and response.status == 200 and response.geturl().startswith('https://') and result['sha256'] == expected else 'mismatch'
    except (HTTPError, URLError, TimeoutError, OSError) as error:
        result.update(status='unavailable', error=str(error))
        if isinstance(error, HTTPError):
            result['http_status'] = error.code
    return result


def main():
    lock = json.loads(LOCK.read_text())
    records = []
    for iri, module in sorted(lock['modules'].items()):
        local = hashlib.sha256(historical_bytes(ROOT, module['path'])).hexdigest()
        for kind, url in [('canonical', iri), ('version', module['version'])]:
            records.append(dict(check(url, module['sha256']), kind=kind, local_sha256=local, local_match=local == module['sha256']))
    report = {'ontology_version': '0.1.0-alpha.11', 'endpoints': records, 'byte_checks_pass': all(r['status'] == 'match' and r['local_match'] for r in records), 'immutable_import_closure_certified': False, 'release_ready': False}
    out = ROOT / 'distribution-evidence/public-resolution.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    return 0 if report['byte_checks_pass'] else 1

if __name__ == '__main__':
    sys.exit(main())
