"""Verify scope amendment v1.1 without changing historical architecture locks.

This checker governs development workstreams, not ontology classes, theories,
products or empirical truth. The repository's OWL and SHACL CI remains separate.

Usage: python -m scripts.check_specialised_domain_roadmap --check --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AMENDMENT = 'registry/governance/specialised-domain-roadmap-v1.1.json'
SCOPE_LOCK = 'docs/validation/specialised-domain-roadmap-lock-v1.1.json'
VALID_STATUSES = {'planned', 'initial-implementation', 'in-progress', 'implemented', 'paused'}


class DuplicateKey(ValueError):
    """Reject ambiguous governance JSON."""


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKey(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def read_json(root: Path, relative: str, errors: list[str]) -> dict:
    path = root / relative
    try:
        data = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique_pairs)
        if not isinstance(data, dict):
            raise ValueError('JSON root must be an object')
        return data
    except (OSError, ValueError) as exc:
        errors.append(f'Cannot load {relative}: {exc}')
        return {}


def scoped(items):
    if not isinstance(items, list):
        return []
    try:
        return [{'id': item['id'], 'priority': item['priority']} for item in items]
    except (TypeError, KeyError):
        return []


def validate(root: Path = ROOT) -> dict:
    root = Path(root).resolve()
    errors = []
    lock = read_json(root, SCOPE_LOCK, errors)
    if lock.get('schema_version') != 1 or lock.get('scope_version') != '1.1.0':
        errors.append('Roadmap lock must be version 1.1.0 / schema 1')
    roadmap = read_json(root, lock.get('effective_roadmap', AMENDMENT), errors)
    if roadmap.get('schema_version') != '1.1.0' or roadmap.get('scope_status') != 'committed':
        errors.append('Effective roadmap must be a committed scope 1.1.0 record')
    if roadmap.get('governance_kind') != 'versioned-additive-roadmap-amendment':
        errors.append('Missing explicit additive amendment declaration')

    prior_rel = lock.get('original_roadmap', '')
    arch_rel = lock.get('architecture_lock', {}).get('path', '')
    if prior_rel != 'registry/governance/locked-specialised-domain-roadmap.json':
        errors.append('Historical fourteen-domain roadmap location has changed')
    if arch_rel != 'docs/validation/architecture-baseline-lock-v1.json':
        errors.append('Architecture v1.0.0 lock location has changed')
    prior = read_json(root, prior_rel, errors) if prior_rel else {}
    arch = read_json(root, arch_rel, errors) if arch_rel else {}
    arch_path = root / arch_rel if arch_rel else None
    if arch_path and arch_path.exists():
        current_digest = hashlib.sha256(arch_path.read_bytes()).hexdigest()
        if current_digest != lock.get('architecture_lock', {}).get('sha256'):
            errors.append('Original architecture v1.0.0 lock was rewritten')
    if arch.get('architecture_version') != '1.0.0' or lock.get('architecture_version') != '1.0.0':
        errors.append('Amendment must retain architecture v1.0.0')
    if roadmap.get('architecture_baseline') != arch_rel or roadmap.get('supersedes_roadmap') != prior_rel:
        errors.append('Amendment provenance does not identify the original roadmap and architecture')
    original = scoped(prior.get('workstreams'))
    protected = scoped(lock.get('protected_base_workstreams'))
    arch_protected = scoped(arch.get('baseline', {}).get('locked_domain_workstreams'))
    if len(original) != 14 or original != protected or original != arch_protected:
        errors.append('Original fourteen workstreams or architecture v1.0.0 scope changed')
    rows = roadmap.get('workstreams', [])
    actual = scoped(rows)
    additions = scoped(lock.get('approved_additions'))
    if len(rows) != 19 or len(actual) != 19:
        errors.append('Effective roadmap must contain exactly nineteen workstreams')
    if actual != protected + additions or [row.get('priority') for row in actual] != list(range(1, 20)):
        errors.append('Effective roadmap does not preserve the approved nineteen identities and priorities')
    if len(additions) != 5 or [r['priority'] for r in additions] != [15, 16, 17, 18, 19]:
        errors.append('Amendment must append exactly five distinct workstreams 15–19')
    if len({item['id'] for item in actual}) != len(actual):
        errors.append('Duplicate workstream identity')
    for item in rows if isinstance(rows, list) else []:
        if not isinstance(item, dict):
            errors.append('Workstream entry must be a JSON object')
            continue
        if not isinstance(item.get('name'), str) or not item['name'].strip():
            errors.append('Workstream needs a name')
        if not isinstance(item.get('coverage'), str) or not item['coverage'].strip():
            errors.append('Workstream needs non-empty coverage')
        if item.get('status') not in VALID_STATUSES:
            errors.append('Unexpected implementation status for ' + str(item.get('id')))
    expansions = roadmap.get('scope_expansions', [])
    approval = lock.get('approved_expansions', {})
    if not isinstance(expansions, list) or len(expansions) != 2 or set(approval) != {'asset-pricing-portfolio-theory', 'insurance-pensions'}:
        errors.append('Exactly the two approved scope expansions must be recorded')
    else:
        originals = {item['id']: item for item in prior.get('workstreams', [])}
        effective = {item['id']: item for item in rows}
        if {x.get('id') for x in expansions} != set(approval):
            errors.append('Scope expansion IDs do not match approved expansion set')
        for x in expansions:
            ident = x.get('id')
            if ident not in approval or ident not in originals or ident not in effective:
                errors.append('Unapproved scope expansion: ' + str(ident))
                continue
            if x.get('prior_name') != originals[ident]['name'] or x.get('revised_name') != effective[ident]['name']:
                errors.append('Scope expansion lost its before/after name: ' + ident)
            approved_terms = approval[ident].get('required_scope_phrases', [])
            if x.get('added_scope') != approved_terms:
                errors.append('Approved expansion coverage was changed: ' + ident)
            combined = (effective[ident]['name'] + ' ' + effective[ident]['coverage']).lower()
            if any(phrase.lower() not in combined for phrase in approved_terms):
                errors.append('Expanded scope is no longer covered: ' + ident)
    folder_routes = roadmap.get('reference_library_folder_routes', {})
    expected_routes = lock.get('approved_library_routes', {})
    if folder_routes != expected_routes or len(folder_routes) != 15:
        errors.append('The fifteen reference-library subject routes changed without an amendment')
    known = {row['id'] for row in actual}
    for folder, route in folder_routes.items():
        if not isinstance(route, dict) or any(x not in known for x in route.get('workstreams', [])):
            errors.append('Library folder is mapped to an unknown workstream: ' + folder)
    return {
        'scope_version': lock.get('scope_version'),
        'architecture_version': lock.get('architecture_version'),
        'total_workstreams': len(actual),
        'original_workstreams': len(original),
        'approved_new_workstreams': len(additions),
        'scope_expansions': len(expansions) if isinstance(expansions, list) else 0,
        'reference_folders_routed': len(folder_routes),
        'errors': errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    result = validate(args.root)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f'EFFO specialised-domain roadmap {result["scope_version"]}: '
              f'{result["total_workstreams"]} effective workstreams; {len(result["errors"])} errors')
        for error in result['errors']:
            print('ERROR:', error)
    return 1 if args.check and result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
