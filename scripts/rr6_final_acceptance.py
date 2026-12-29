"""RR6: frozen, read-only scientific-evaluation acceptance of EFFO.

RR6 does NOT add ontology terms, create a populated KG, parse papers, prove
scientific truth, or declare independent research success from authored fixtures.
It freezes the full semantic execution surface and reuses G8 blind prediction,
G10 external replay/scoring and RR5 epistemic interoperability. Manual audit
is required even when all documentary criteria are met.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from rdflib import Dataset, Graph, URIRef
from rdflib.namespace import OWL, RDF

ROOT = Path(__file__).resolve().parents[1]
VERSION = 'rr6-alpha.1'
HEX64 = re.compile(r'^[0-9a-f]{64}$')
HEX40 = re.compile(r'^[0-9a-f]{40}$')
PINNED_PREFIXES = ('ontology/', 'constraints/', 'scripts/', 'tests/', 'validation/examples/',
                   'docs/specifications/', '.github/workflows/', 'tools/owl-validation/')
REQUIRED = (
    'ontology/profiles/effo-ontology-kg-readiness.ttl',
    'ontology/extensions/epistemology/representation-referent-bridges.ttl',
    'ontology/extensions/epistemology/scoped-referent-interpretations.ttl',
    'ontology/extensions/epistemology/guarded-cross-domain-generalisation.ttl',
    'ontology/extensions/epistemology/scoped-mechanism-composition.ttl',
    'scripts/rr1_referent_acceptance.py', 'scripts/rr2_scoped_referents.py',
    'scripts/rr3_guarded_generalisation.py', 'scripts/rr4_mechanism_composition.py',
    'scripts/rr5_kg_readiness.py', 'scripts/rr6_final_acceptance.py',
    'scripts/rr6_blind_stack.py', 'tests/test_reasoning_pipeline.py',
    'scripts/g5_structural_generalisation.py', 'scripts/g7_assumption_discovery.py',
    'scripts/g8_independent_research.py', 'scripts/g9_integrated_reasoning.py',
    'scripts/g10_final_acceptance.py',
    'requirements-dev.txt',
)
EXTERNAL_GROUPS = frozenset({'economics', 'finance', 'nonfinancial'})
G8_FAMILIES = frozenset({'candidate_conclusions','conditional_results','assumption_hypotheses'})


def canon(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def read_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError('Expected JSON object: ' + str(path))
    return data


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + '\n', encoding='utf-8')


def timestamp(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError('Expected ISO 8601 time with timezone')
    try:
        d = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as ex:
        raise ValueError('Invalid time: ' + value) from ex
    if d.tzinfo is None or d.utcoffset() is None:
        raise ValueError('Timezone is required')
    return d


def _git(root: Path, *args: str) -> str | None:
    try:
        p = subprocess.run(['git', '-C', str(root), *args], capture_output=True,
                           text=True, timeout=12, check=False)
        return p.stdout.strip() if p.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def committed_snapshot(root: Path) -> dict:
    head = _git(root, 'rev-parse', '--verify', 'HEAD')
    if not head or not HEX40.fullmatch(head):
        return {'commit': None, 'semantic_tree_clean': False,
                'repository_kind': 'workspace_without_verified_git_commit'}
    dirty = _git(root, 'status', '--porcelain', '--untracked-files=all', '--',
                 'ontology', 'constraints', 'scripts', 'tests', 'validation/examples', 'docs/specifications',
                 '.github/workflows', 'tools/owl-validation', 'requirements-dev.txt')
    # Running pytest/imports on checkouts without a .gitignore may create
    # untracked interpreter caches; those are not semantic source changes.
    # Never ignore edits to real .py/.ttl/.yml source or new source files.
    changed = [line for line in (dirty or '').splitlines()
               if '__pycache__/' not in line and '/.pytest_cache/' not in line
               and not line.endswith(('.pyc', '.pyo'))]
    return {'commit': head, 'semantic_tree_clean': dirty is not None and not changed,
            'repository_kind': 'git_checkout'}


def inventory(root: Path) -> dict[str, str]:
    """Content-address all executable/semantic inputs; NOT external challenge files.

    A different set of source files, including added files, changes the root
    fingerprint. Gold and blind challenge inputs must be stored outside these
    dirs (e.g. independent_challenges/) and never preloaded into CI.
    """
    root = Path(root).resolve()
    files: dict[str, str] = {}
    for prefix in PINNED_PREFIXES:
        directory = root / prefix
        if not directory.is_dir():
            continue
        if directory.is_symlink():
            raise ValueError('Semantic directory is symlinked: ' + prefix)
        for path in sorted(directory.rglob('*')):
            if not path.is_file():
                continue
            if path.is_symlink():
                raise ValueError('Symlink in frozen execution surface: ' + str(path))
            if '__pycache__' in path.parts or '.pytest_cache' in path.parts:
                continue
            if path.suffix not in {'.ttl', '.trig', '.json', '.py', '.md', '.yml', '.yaml',
                                   '.xml', '.java', '.properties', '.txt'}:
                continue
            rel = path.relative_to(root).as_posix()
            # Exclude local Python test-result caches, never submitted as ontology.
            files[rel] = file_hash(path)
    for rel in ('requirements-dev.txt',):
        p = root / rel
        if p.exists():
            files[rel] = file_hash(p)
    if not files:
        raise ValueError('No ontology/software inputs found')
    return dict(sorted(files.items()))


def snapshot(root: Path) -> dict:
    files = inventory(root)
    missing = sorted(set(REQUIRED) - set(files))
    return {'version': VERSION, 'file_count': len(files),
            'semantic_root_sha256': digest_bytes(canon(files)), 'files': files,
            'missing_required': missing, 'git': committed_snapshot(root)}


def validate_preregistration(policy: dict) -> None:
    """Validate study-level thresholds BEFORE selecting or formalising papers.

    This is a content-addressed documentary contract, not an external timestamp
    or independent-research certification. Case-specific G10 policy may later
    bind the chosen manifest, but cannot silently change these thresholds.
    """
    if (policy.get('gate') != 'RR6' or policy.get('schema_version') != 1 or
            policy.get('mode') != 'preregistered_scientific_policy'):
        raise ValueError('Unsupported RR6 preregistration')
    if not isinstance(policy.get('protocol_id'), str) or not policy['protocol_id'].strip() or 'REPLACE' in policy['protocol_id']:
        raise ValueError('Scientific protocol must have a stable identifier')
    timestamp(policy.get('registered_at_utc'))
    if policy.get('minimum_unique_sources') != 6 or set(policy.get('primary_groups', [])) != EXTERNAL_GROUPS:
        raise ValueError('RR6 six-paper three-group preregistration missing')
    thresholds = policy.get('g10_thresholds')
    if not isinstance(thresholds, dict) or set(thresholds) != G8_FAMILIES:
        raise ValueError('Preregister all three G8/G10 output families')
    for family, limits in thresholds.items():
        if not isinstance(limits, dict) or set(limits) != {'minimum_precision','minimum_recall'}:
            raise ValueError('Missing G10 precision/recall for '+family)
        for limit in limits.values():
            if limit is not None and (isinstance(limit, bool) or not isinstance(limit, (int,float)) or not 0 <= limit <= 1):
                raise ValueError('Invalid preregistered score threshold')
        if all(x is None for x in limits.values()):
            raise ValueError('A score family may not be deliberately unassessed')
    a = policy.get('maximum_abstention_fraction')
    if a is not None and (isinstance(a,bool) or not isinstance(a,(int,float)) or not 0 <= a <= 1):
        raise ValueError('Invalid preregistered abstention limit')
    if policy.get('maximum_forbidden_hits') != 0:
        raise ValueError('Unjustified world-level promotion may not be permitted')
    cross = policy.get('cross_stack_limits')
    if not isinstance(cross,dict) or set(cross) != {'maximum_wrong','maximum_missing','maximum_rr5_partition_errors'}:
        raise ValueError('Cross-stack limits must be preregistered')
    if any(not isinstance(v,int) or isinstance(v,bool) or v<0 for v in cross.values()):
        raise ValueError('Invalid cross-stack count threshold')
    for field in ('selection_plan','baseline_plan','ablation_plan','human_adjudication_plan'):
        if not isinstance(policy.get(field),str) or not policy[field].strip() or 'REPLACE' in policy[field]:
            raise ValueError('Missing preregistered '+field)


def _freeze_body(root: Path, created_at: str) -> dict:
    body = {'gate': 'RR6', 'schema_version': 1, 'purpose': 'preselection_semantic_freeze',
            'created_at_utc': created_at, 'snapshot': snapshot(root),
            'does_not_include': 'heldout_papers_gold_predictions_external_challenges',
            'scientific_validation': 'not_performed', 'source_authentication': 'not_performed'}
    body['manifest_sha256'] = digest_bytes(canon(body))
    return body


def create_freeze(root: Path, *, require_committed: bool = True,
                  preregistration: Path | None = None) -> dict:
    body = _freeze_body(root, datetime.now(timezone.utc).isoformat())
    if preregistration is not None:
        preregistration = Path(preregistration)
        policy = read_json(preregistration)
        validate_preregistration(policy)
        if timestamp(policy['registered_at_utc']) > timestamp(body['created_at_utc']):
            raise ValueError('Scoring policy must be registered before semantic freeze')
        body['purpose'] = 'scientific_preregistered_semantic_freeze'
        body['preregistration'] = {
            'sha256': file_hash(preregistration), 'protocol_id': policy['protocol_id'],
            'registered_at_utc': policy['registered_at_utc']}
        body['manifest_sha256'] = digest_bytes(canon({k:v for k,v in body.items() if k!='manifest_sha256'}))
    s = body['snapshot']
    if s['missing_required']:
        raise ValueError('Missing RR/G8/G10 prerequisites: ' + ', '.join(s['missing_required']))
    if require_committed and (s['git']['commit'] is None or not s['git']['semantic_tree_clean']):
        raise ValueError('External-science freeze requires a committed, clean semantic checkout')
    return body


def verify_freeze(root: Path, freeze: dict, *, require_committed: bool = True) -> dict:
    """Independent local recomputation. Hashes are integrity, NOT author signatures."""
    errors: list[str] = []
    if freeze.get('schema_version') != 1 or freeze.get('gate') != 'RR6':
        errors.append('invalid_rr6_freeze_schema')
    stamp = freeze.get('created_at_utc')
    try:
        timestamp(stamp)
    except ValueError:
        errors.append('invalid_freeze_timestamp')
    seal = freeze.get('manifest_sha256')
    raw = {k: v for k, v in freeze.items() if k != 'manifest_sha256'}
    if not isinstance(seal, str) or not HEX64.fullmatch(seal) or digest_bytes(canon(raw)) != seal:
        errors.append('freeze_manifest_self_hash_mismatch')
    recorded = freeze.get('snapshot', {})
    if not isinstance(recorded, dict):
        recorded = {}
    live = snapshot(root)
    if recorded.get('file_count') != live['file_count'] or recorded.get('files') != live['files']:
        errors.append('frozen_semantic_files_changed_or_added')
    if recorded.get('semantic_root_sha256') != live['semantic_root_sha256']:
        errors.append('semantic_root_fingerprint_mismatch')
    if live['missing_required']:
        errors.append('required_rr_engine_missing:' + ','.join(live['missing_required']))
    if recorded.get('git', {}).get('commit') != live['git']['commit']:
        errors.append('repository_revision_mismatch')
    if require_committed and (live['git']['commit'] is None or not live['git']['semantic_tree_clean']):
        errors.append('semantic_checkout_not_committed_and_clean')
    return {'gate': 'RR6', 'mode': 'verify_freeze',
            'status': 'passed' if not errors else 'blocked', 'errors': sorted(errors),
            'semantic_root_sha256': live['semantic_root_sha256'],
            'file_count': live['file_count'], 'commit': live['git']['commit'],
            'source_independence': 'not_assessed', 'scientific_performance': 'not_evaluated'}


def _import_closure(root: Path) -> dict:
    """Offline RR5 import profile closure, no retrieval or inference service."""
    entry = 'https://w3id.org/effo/ontology/profiles/effo-ontology-kg-readiness'
    iris: dict[str, Graph] = {}
    malformed: list[str] = []
    for path in (root / 'ontology').rglob('*.ttl'):
        try:
            graph = Graph().parse(path, format='turtle')
        except Exception:
            malformed.append(path.relative_to(root).as_posix())
            continue
        for node in graph.subjects(RDF.type, OWL.Ontology):
            iris[str(node)] = graph
    reached, todo, unresolved = set(), [entry], set()
    while todo:
        iri = todo.pop()
        if iri in reached:
            continue
        reached.add(iri)
        if iri not in iris:
            unresolved.add(iri)
            continue
        todo.extend(str(o) for o in iris[iri].objects(URIRef(iri), OWL.imports))
    return {'entry_iri': entry, 'closure_ontology_count': len(reached),
            'unresolved_imports': sorted(unresolved), 'malformed_ontology_files': sorted(malformed)}


def engineering(root: Path) -> dict:
    """Pass on a complete checkout; partial workspaces are labelled *subset*."""
    root = Path(root)
    snap = snapshot(root)
    errors = []
    checked = []
    try:
        from scripts.rr5_kg_readiness import (schema_check, audit_dataset,
                                               DEFAULT_DATA, DEFAULT_CONTRACT)
        from rdflib import Dataset
        bad_schema = schema_check(root)
        if bad_schema:
            errors += ['rr5_profile:' + x for x in bad_schema]
        else:
            checked.append('rr5_import_only_profile_and_advisory_shapes')
        data = Dataset(default_union=False).parse(root / DEFAULT_DATA, format='trig')
        contract = read_json(root / DEFAULT_CONTRACT)
        audit = audit_dataset(data, contract)
        if audit['status'] != 'passed':
            errors.append('rr5_application_partition_contract_not_passed')
        elif audit['world_assertions_generated'] != 0 or not audit['source_graphs_unchanged']:
            errors.append('rr5_unqualified_world_claim_or_mutation')
        else:
            checked.append('rr5_read_only_qualified_application_contract')
    except (ImportError, OSError, ValueError, KeyError) as exc:
        errors.append('rr5_contract_unavailable:' + type(exc).__name__)
    closure = _import_closure(root)
    if not closure['unresolved_imports'] and not closure['malformed_ontology_files']:
        checked.append('offline_rr5_owl_import_iri_closure')
    elif not snap['missing_required']:
        errors.append('rr5_ontology_import_closure_not_complete')
    full = not snap['missing_required']
    status = ('blocked' if errors else 'engineering_passed_full_inventory' if full
              else 'engineering_subset_passed')
    return {'gate': 'RR6', 'mode': 'engineering', 'status': status,
            'missing_required': snap['missing_required'], 'errors': sorted(errors),
            'checks': checked, 'rr5_import_closure': closure,
            'semantic_root_sha256': snap['semantic_root_sha256'],
            'semantic_file_count': snap['file_count'], 'git': snap['git'],
            'test_suite_execution': 'must_run_separately_in_CI',
            'independent_owl_2_dl_reasoner': 'not_run_by_this_tool',
            'independent_paper_evaluation': 'not_evaluated',
            'production_ontology_modified_by_rr6': False,
            'real_knowledge_graph_created': False,
            'scientific_certification': False}


def wilson(success: int, total: int, z: float = 1.96):
    """Approximate 95% Wilson interval; descriptive uncertainty, not independence proof."""
    if total <= 0:
        return None
    ph = success / total
    d = 1 + z*z / total
    centre = (ph + z*z / (2*total)) / d
    half = z * ((ph*(1-ph)/total + z*z/(4*total*total))**0.5) / d
    return [max(0.0, round(centre-half, 6)), min(1.0, round(centre+half, 6))]


def group_metrics(scored: dict, manifest: dict) -> dict:
    """Diagnostic, not a causal or semantic metric. Each paper has one primary group."""
    metadata = {x['id']: x for x in manifest['cases']}
    groups: dict[str, dict] = {}
    for row in scored['cases']:
        group = metadata[row['id']]['primary_group']
        m = groups.setdefault(group, {'cases': 0, 'tp': 0, 'fp': 0, 'fn': 0,
                                      'forbidden_hits': 0, 'abstentions': 0})
        m['cases'] += 1
        for k in ('tp', 'fp', 'fn'):
            m[k] += row['conditional_results'][k]
        m['forbidden_hits'] += row['forbidden_hits']
        m['abstentions'] += int(row['coverage'] == 'abstained')
    for group, m in groups.items():
        tp, fp, fn = m['tp'], m['fp'], m['fn']
        m['conditional_precision'] = tp/(tp+fp) if tp+fp else None
        m['conditional_recall'] = tp/(tp+fn) if tp+fn else None
        m['precision_ci95_wilson'] = wilson(tp, tp+fp)
        m['recall_ci95_wilson'] = wilson(tp, tp+fn)
        m['abstention_fraction'] = m['abstentions']/m['cases']
    return dict(sorted(groups.items()))


def validate_selection(selection: dict, manifest: dict, freeze: dict, freeze_file: Path, root: Path) -> dict:
    """Validate recorded provenance and chronology, NOT actual human independence."""
    if selection.get('gate') != 'RR6' or selection.get('schema_version') != 1:
        raise ValueError('Invalid RR6 independent-selection attestation')
    if selection.get('freeze_file_sha256') != file_hash(freeze_file):
        raise ValueError('Selection declaration not bound to freeze bytes')
    if selection.get('protocol_id') != manifest.get('protocol_id'):
        raise ValueError('Different preregistered protocol')
    selected_at = timestamp(selection.get('selected_at_utc'))
    if selected_at <= timestamp(freeze['created_at_utc']):
        raise ValueError('Paper selection must follow the semantic freeze')
    if selected_at > timestamp(manifest.get('frozen_at_utc')):
        raise ValueError('Paper selection cannot follow case-input freeze')
    selector = selection.get('external_selector_id')
    reviewers = selection.get('external_adjudicators')
    if not isinstance(selector, str) or not selector.strip():
        raise ValueError('Independent selector identity missing')
    if not isinstance(reviewers, list) or len(set(reviewers)) < 2 or any(not isinstance(x, str) or not x for x in reviewers):
        raise ValueError('Two separately declared external adjudicators required')
    formaliser = selection.get('external_formaliser_id')
    if not isinstance(formaliser, str) or not formaliser.strip():
        raise ValueError('Independent case formaliser identity missing')
    if selector in reviewers or formaliser in reviewers or formaliser == selector:
        raise ValueError('Selectors, formalisers and adjudicators must be distinct')
    if selection.get('developer_access_before_prediction') is not False:
        raise ValueError('Unblinding and developer access must be explicitly reviewed')
    records = selection.get('cases')
    if not isinstance(records, list) or len(records) < 6:
        raise ValueError('RR6 requires at least six externally selected works for its release protocol')
    by_id = {x.get('id'): x for x in records}
    by_manifest = {x['id']: x for x in manifest['cases']}
    if len(by_id) != len(records) or set(by_id) != set(by_manifest):
        raise ValueError('Selection cases and manifest cases differ')
    sources = set()
    unique_paper_hashes = set()
    for ident, x in by_id.items():
        case = by_manifest[ident]
        if x.get('source_id') != case['source_id']:
            raise ValueError('Case source identity changed after selection')
        if case['source_kind'] == 'unfamiliar_synthetic':
            raise ValueError('Developer-authored synthetic cases are not independent papers')
        if not HEX64.fullmatch(str(x.get('source_sha256', ''))):
            raise ValueError('Immutable research source fingerprint missing')
        # The challenge corpus is intentionally OUTSIDE the frozen semantic
        # directories: papers are selected later. Verify real source bytes.
        relative_source = x.get('source_path')
        if not isinstance(relative_source, str) or not relative_source.startswith('independent_challenges/papers/'):
            raise ValueError('Source snapshot must be in independent_challenges/papers/')
        raw_source = Path(root) / relative_source
        if raw_source.is_symlink():
            raise ValueError('Symlinked external source not allowed')
        source = raw_source.resolve()
        authorised = (Path(root) / 'independent_challenges' / 'papers').resolve()
        if not source.is_relative_to(authorised) or not source.is_file() or source.is_symlink():
            raise ValueError('Missing or escaping independent source snapshot')
        if file_hash(source) != x['source_sha256']:
            raise ValueError('Independent research source bytes changed')
        if x['source_sha256'] in unique_paper_hashes:
            raise ValueError('Repeated research source bytes under different identifiers')
        unique_paper_hashes.add(x['source_sha256'])
        if not isinstance(x.get('source_locator'), str) or not x['source_locator'].strip():
            raise ValueError('Source passage locator missing')
        if case.get('primary_group') not in EXTERNAL_GROUPS or x.get('primary_group') != case['primary_group']:
            raise ValueError('Invalid or inconsistent domain grouping')
        if not isinstance(x.get('negative_controls'), list) or not x['negative_controls']:
            raise ValueError('No independently identified negative control')
        sources.add(case['source_id'])
    groups={x['primary_group'] for x in manifest['cases']}
    if groups != EXTERNAL_GROUPS or len(sources) < 6:
        raise ValueError('Six distinct sources across economics, finance, nonfinancial groups required')
    if selection.get('independence_evidence_location') in (None, ''):
        raise ValueError('External independence audit trail not identified')
    return {'distinct_sources': len(sources), 'primary_groups': sorted(groups),
            'external_adjudicators_recorded': len(set(reviewers)),
            'human_independence_cryptographically_verified': False}


def external(root: Path, freeze_path: Path, selection_path: Path,
             manifest_path: Path, prediction_path: Path, gold_path: Path,
             protocol_path: Path, review_path: Path,
             stack_manifest_path: Path | None = None,
             stack_prediction_path: Path | None = None,
             stack_gold_path: Path | None = None,
             challenge_root: Path | None = None,
             preregistration_path: Path | None = None) -> dict:
    """No auto-certification: G10 replay + independent documentary conditions."""
    freeze = read_json(freeze_path)
    frozen = verify_freeze(root, freeze, require_committed=True)
    if frozen['status'] != 'passed':
        raise ValueError('RR6 semantic freeze failed verification: ' + str(frozen['errors']))
    if freeze.get('purpose') != 'scientific_preregistered_semantic_freeze' or preregistration_path is None:
        raise ValueError('Scientific external evaluation requires an RR6 preregistered semantic freeze')
    study = read_json(preregistration_path)
    validate_preregistration(study)
    frozen_policy = freeze.get('preregistration', {})
    if (frozen_policy.get('sha256') != file_hash(preregistration_path) or
            frozen_policy.get('protocol_id') != study['protocol_id']):
        raise ValueError('RR6 preregistered scoring policy was changed after freeze')
    manifest = read_json(manifest_path)
    selection = read_json(selection_path)
    if manifest.get('protocol_id') != study['protocol_id']:
        raise ValueError('Challenge protocol does not match preregistered study')
    detail = validate_selection(selection, manifest, freeze, freeze_path, root)
    protocol = read_json(protocol_path)
    # The G10 case-specific policy is bound to the *later selected* manifest,
    # whereas the RR6 master thresholds were frozen before selection.
    if (protocol.get('thresholds') != study['g10_thresholds'] or
            protocol.get('maximum_abstention_fraction') != study['maximum_abstention_fraction'] or
            protocol.get('maximum_forbidden_hits') != study['maximum_forbidden_hits'] or
            protocol.get('protocol_id') != study['protocol_id']):
        raise ValueError('Post-selection G10 thresholds differ from preregistered RR6 policy')
    try:
        from scripts.g10_final_acceptance import external as g10_external
        from scripts.g8_independent_research import score as g8_score
    except ImportError as exc:
        raise ValueError('Full G8/G10 checkout required for external evaluation') from exc
    judgement = g10_external(root, manifest_path, prediction_path, gold_path,
                             protocol_path, review_path)
    scored = g8_score(prediction_path, manifest_path, gold_path, root)
    metrics = group_metrics(scored, manifest)
    evidence_ok = judgement['all_predeclared_thresholds_met'] and scored['forbidden_hits'] == 0
    stack_documents = (stack_manifest_path, stack_prediction_path, stack_gold_path)
    if any(p is not None for p in stack_documents) and not all(p is not None for p in stack_documents):
        raise ValueError('RR3-RR5 cross-stack evidence must contain manifest, prediction and gold together')
    stack_evidence = {'status': 'not_evaluated', 'full_rr3_rr5_transfer_coverage': False}
    if all(p is not None for p in stack_documents):
        from scripts.rr6_blind_stack import score as stack_score, blind_predict as stack_predict
        stack_manifest = read_json(stack_manifest_path)
        paper_index = {x['id']: x['source_id'] for x in manifest['cases']}
        stack_index = {x['id']: x['source_id'] for x in stack_manifest.get('cases', [])}
        if len(stack_index) != len(stack_manifest.get('cases', [])) or stack_index != paper_index:
            raise ValueError('Cross-stack evaluation uses a different paper/source selection')
        stack_root = challenge_root if challenge_root is not None else root
        replay = stack_predict(root, freeze_path, stack_manifest_path, challenge_root=stack_root)
        submitted = read_json(stack_prediction_path)
        if replay != submitted:
            raise ValueError('Cross-stack blind prediction does not reproduce from frozen inputs')
        stack_result = stack_score(stack_prediction_path, stack_gold_path, stack_manifest_path,
                                   freeze_path, root, challenge_root=stack_root)
        metrics = stack_result['metrics']
        fidelity = {x['semantic_fidelity'] for x in stack_result['cases']}
        limits = study['cross_stack_limits']
        stack_pass = (metrics['wrong'] <= limits['maximum_wrong'] and
                      metrics['missing'] <= limits['maximum_missing'] and
                      metrics['rr5_partition_errors'] <= limits['maximum_rr5_partition_errors'] and
                      metrics['unreviewed_world_promotion'] == 0 and
                      fidelity == {'verified_by_external_review'})
        stack_evidence = {'status': 'documentary_thresholds_met_manual_audit_required' if stack_pass
                          else 'insufficient_cross_stack_documentary_evidence',
                          'metrics': metrics, 'semantic_fidelity_labels': sorted(fidelity),
                          'full_rr3_rr5_transfer_coverage': False,
                          'source_independence': 'declared_not_proven_by_software'}
        evidence_ok = evidence_ok and stack_pass
    # Still no automatic scientific release: fairness, blinded timestamps,
    # semantic fidelity, identity/independence and baseline need external audit.
    return {'gate': 'RR6', 'schema_version': 1, 'mode': 'external_evidence_review',
            'status': ('documentary_thresholds_met_manual_audit_required' if evidence_ok and stack_evidence['status'] != 'not_evaluated'
                       else 'partial_documentary_evidence_g5_g7_only' if evidence_ok
                       else 'documentary_evidence_below_preregistered_thresholds'),
            'scientific_certification_automatically_granted': False,
            'semantic_root_sha256': frozen['semantic_root_sha256'],
            'source_selection': detail, 'g10': judgement, 'per_domain': metrics,
            'preregistered_policy_sha256': frozen_policy['sha256'],
            'rr3_rr5_cross_stack': stack_evidence,
            'abstentions': scored['abstentions'], 'forbidden_hits': scored['forbidden_hits'],
            'engineering_is_not_scientific_validation': True,
            'source_authenticity': 'requires_independent_custody_review',
            'manual_fidelity_and_independence_audit': 'outstanding',
            'baseline_and_ablation_study': 'separate_predeclared_requirement_not_run_here',
            'paper_extraction_capability': 'not_tested_by_formalised_rdf_only',
            'world_truth_and_causal_identification': 'not_adjudicated',
            'actual_kg_created': False}


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest='mode', required=True)
    eng = sub.add_parser('engineering')
    eng.add_argument('--root', type=Path, default=ROOT)
    eng.add_argument('--output', type=Path)
    eng.add_argument('--strict', action='store_true', help='Require a full, complete repository')
    freeze_cli = sub.add_parser('freeze')
    freeze_cli.add_argument('--root', type=Path, default=ROOT)
    freeze_cli.add_argument('--preregistration', type=Path,
                            help='Study policy frozen before independent paper selection')
    freeze_cli.add_argument('--output', type=Path, required=True)
    verify_cli = sub.add_parser('verify')
    verify_cli.add_argument('--root', type=Path, default=ROOT)
    verify_cli.add_argument('--freeze', type=Path, required=True)
    verify_cli.add_argument('--output', type=Path)
    ext = sub.add_parser('external')
    ext.add_argument('--root', type=Path, default=ROOT)
    ext.add_argument('--rr6-preregistration', type=Path, required=True)
    for name in ('freeze', 'selection', 'manifest', 'prediction', 'gold', 'protocol', 'review'):
        ext.add_argument('--' + name, type=Path, required=True)
    for name in ('stack-manifest', 'stack-prediction', 'stack-gold', 'challenge-root'):
        ext.add_argument('--' + name, type=Path)
    ext.add_argument('--output', type=Path, required=True)
    a = cli.parse_args()
    failed = False
    if a.mode == 'engineering':
        result = engineering(a.root)
        failed = bool(a.strict and result['status'] != 'engineering_passed_full_inventory')
    elif a.mode == 'freeze':
        result = create_freeze(a.root, preregistration=a.preregistration)
    elif a.mode == 'verify':
        result = verify_freeze(a.root, read_json(a.freeze))
        failed = result['status'] != 'passed'
    else:
        result = external(a.root, a.freeze, a.selection, a.manifest, a.prediction,
                          a.gold, a.protocol, a.review,
                          a.stack_manifest, a.stack_prediction, a.stack_gold,
                          a.challenge_root, a.rr6_preregistration)
        failed = result['status'] != 'documentary_thresholds_met_manual_audit_required'
    # Preserve negative results and limitations even when CI must fail closed.
    if getattr(a, 'output', None):
        write_json(a.output, result)
    print(json.dumps({'gate': 'RR6', 'mode': a.mode, 'status': result.get('status', 'created'),
                      'scientific_certification': False}, sort_keys=True))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
