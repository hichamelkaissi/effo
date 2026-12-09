#!/usr/bin/env python3
"""Apply this patch at the EFFO repository root (without modifying the Alpha 11 foundation)."""
from pathlib import Path
import shutil
here=Path(__file__).resolve().parent
repo=Path.cwd().resolve()
if not (repo/'ontology/effo.ttl').is_file():
    raise SystemExit('Run from EFFO repository root, with the patch extracted into a separate folder.')
for relative in ['ontology/domains/effo-integrated-epistemic.ttl', 'ontology/domains/epistemic-evaluation.ttl', 'constraints/domains/epistemic-evaluation.ttl', 'tests/test_epistemic_evaluation_extension.py', 'tests/test_integrated_epistemic_profile.py', 'tests/fixtures/epistemology/positive.ttl', 'registry/domains/epistemic-evaluation.json', 'docs/validation/integrated-epistemic-profile-lock.json', 'docs/validation/integrated-epistemic-profile.md', 'scripts/check_integrated_epistemic_profile.py']:
    target=repo/relative
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(here/relative,target)
for relative in ['ontology/foundations/epistemic-evaluation.ttl', 'constraints/foundations/epistemic-evaluation.ttl']:
    target=repo/relative
    if target.exists():target.unlink()
print('Integrated EFFO epistemology fix applied. Verify using python scripts/check_integrated_epistemic_profile.py')
