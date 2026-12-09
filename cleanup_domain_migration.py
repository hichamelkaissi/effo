#!/usr/bin/env python3
"""Delete obsolete migration copies after verifying expected destinations and hashes."""
from pathlib import Path
import hashlib,json
root=Path.cwd()
assert (root/'ontology/effo.ttl').is_file(), 'Run from EFFO repository root'
m=json.loads((root/'docs/architecture/domain-layout-paths.json').read_text())
for old,new in m['moves'].items():
 a,b=root/old,root/new
 assert b.is_file(), f'Missing canonical destination: {new}'
 if a.is_file():
  expected=json.loads((root/'REMOVED_PATHS.json').read_text())['old_sha256'][old] if (root/'REMOVED_PATHS.json').is_file() else None
  assert expected and hashlib.sha256(a.read_bytes()).hexdigest()==expected, f'Unexpected contents: {old}'
  if a.suffix=='.ttl': assert a.read_bytes()==b.read_bytes(), f'Content differs: {old}'
for old in m['moves']:
 a=root/old
 if a.is_file(): a.unlink();print('Removed',old)
for old in ['INSTALL.md','PATCH_README.md','REMOVED_PATHS.json','apply_domain_layout.py','apply_patch.py']:
 a=root/old
 if a.is_file(): a.unlink();print('Removed patch helper',old)
print('Migration cleanup done; run python -m scripts.check_domain_layout')
