"""Run the controlled experiments and compare structured outputs with the published results."""
from pathlib import Path
import argparse
import json
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('checkout', type=Path, help='The pinned EFFO checkout')
root = parser.parse_args().checkout.resolve()
here = Path(__file__).resolve().parent

for script, expected_file, source in [
    ('schema_audit', 'schema_results.json', root / 'effo-complete.ttl'),
    ('model_and_meaning', 'model_and_meaning_results.json', root),
    ('corroboration_control', 'corroboration_results.json', root),
]:
    run = subprocess.run([sys.executable, str(here / (script+'.py')), str(source)],
                         check=True, capture_output=True, text=True)
    expected = json.loads((here / expected_file).read_text())
    if json.loads(run.stdout) != expected:
        raise SystemExit('Unexpected result for '+script)
    print(script, 'matches the reference JSON.', flush=True)
for name in ('systemic','headers','breadth','actuarial','lineage','guardian'):
    subprocess.run([sys.executable, str(here / (name+'_check.py')), str(root)], check=True)
