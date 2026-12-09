"""Apply Phase 3.2d to an existing EFFO tree; reject diverged files."""
from pathlib import Path
import json, hashlib, sys, zipfile

if len(sys.argv) != 2:
    raise SystemExit('Usage: python apply_domain_layout.py /path/to/effo')
root = Path(sys.argv[1]).resolve()
archive = Path(__file__).resolve().parent / 'effo_phase_3_2d_domain_modularisation_patch.zip'
# Supports extraction of archive into empty directory (no nested ZIP required).
manifest = json.loads((Path(__file__).resolve().parent/'REMOVED_PATHS.json').read_text())
files_root=Path(__file__).resolve().parent
if not (root/'ontology/effo.ttl').is_file(): raise SystemExit('Not an EFFO repository root')
# Preflight all changes before mutating anything.
for old, digest in manifest['old_sha256'].items():
    path = root/old
    if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise SystemExit('Changed old module; refusing migration: '+old)
for rel, digest in manifest['expected_previous_versions'].items():
    path=root/rel
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise SystemExit('Unexpected starting version; refusing migration: '+rel)
for rel in manifest['payload_files']:
    src=files_root/rel
    dest=root/rel
    if dest.exists() and rel not in manifest['expected_previous_versions'] and dest.read_bytes()!=src.read_bytes():
        raise SystemExit('Target file already exists with different content: '+rel)
for rel in manifest['payload_files']:
    src=files_root/rel; dest=root/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(src.read_bytes())
for rel in manifest['remove']:
    (root/rel).unlink(missing_ok=True)
print('Migration files installed; old paths deleted. Run Python/SHACL and OWL CI.')
