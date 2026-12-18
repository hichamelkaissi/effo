"""Verify EFFO architecture v1 without freezing future domain modules.

This is a structural governance check, not an OWL reasoner or SHACL evaluator.
The full strict GitHub Actions pipeline remains the acceptance gate.

Usage: python -m scripts.check_architecture_baseline --check --json
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, canonical_iri

from rdflib import Graph, Namespace, OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
LOCK = 'docs/validation/architecture-baseline-lock-v2.json'


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def historical_sha256(root, relative):
    try:
        return hashlib.sha256(historical_bytes(root, relative)).hexdigest()
    except (OSError, ValueError):
        return None


def read_graph(root: Path, rel: str, errors: list[str]) -> Graph:
    graph = Graph()
    path = root / rel
    if not path.is_file():
        errors.append('Required RDF file missing: ' + rel)
        return graph
    try:
        graph.parse(path, format='turtle')
    except Exception as exc:
        errors.append(f'Invalid RDF file {rel}: {exc}')
    return graph


def min_count_paths(graph: Graph, target) -> set:
    paths = set()
    for shape in graph.subjects(SH.targetClass, target):
        for prop in graph.objects(shape, SH.property):
            minimum = graph.value(prop, SH.minCount)
            if minimum is not None and int(minimum) > 0:
                paths.add(graph.value(prop, SH.path))
    return paths


def query_texts(graph: Graph, shape) -> list[str]:
    return [str(select) for sparql in graph.objects(shape, SH.sparql)
            for select in graph.objects(sparql, SH.select)]


def validate(root: Path = ROOT) -> dict:
    root = Path(root).resolve()
    errors: list[str] = []
    path = root / LOCK
    if not path.is_file():
        return {'architecture_version': None, 'errors': ['Missing architecture lock: ' + LOCK]}
    try:
        spec = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        return {'architecture_version': None, 'errors': [f'Invalid architecture lock: {exc}']}
    if spec.get('schema_version') != 1 or spec.get('architecture_version') != '1.1.0':
        errors.append('Unexpected architecture baseline schema/version: explicit versioned migration required')
    baseline = spec.get('baseline', {})
    expected = baseline.get('historic_ontology_sha256', {})
    if len(expected) != 40:
        errors.append('Architecture v1 must pin exactly 40 published OWL modules')
    history = spec.get('historical_profile_lock', {})
    lock_path = history.get('path', '')
    current = root / lock_path if lock_path else root / 'nonexistent'
    if not current.is_file():
        errors.append('Missing historical OWL lock: ' + lock_path)
        old = {}
    else:
        if sha256(current) != history.get('sha256'):
            errors.append('Historical OWL lock changed without a versioned migration')
        try:
            old = json.loads(current.read_text(encoding='utf-8')).get('modules', {})
        except (OSError, ValueError) as exc:
            errors.append(f'Historical OWL lock unreadable: {exc}')
            old = {}
    old_paths = {item['path']: item.get('sha256') for item in old.values()
                 if isinstance(item, dict) and 'path' in item}
    if expected != old_paths:
        errors.append('Architecture baseline and historical OWL profile have different protected modules')
    for rel, digest in sorted(expected.items()):
        target = root / rel
        if not target.is_file():
            errors.append('Historical OWL module missing: ' + rel)
        elif historical_sha256(root, rel) != digest:
            errors.append('Historical OWL module modified: ' + rel)
    for rel, digest in sorted(spec.get('protected_governance_assets', {}).items()):
        target = root / rel
        if not target.is_file():
            errors.append('Governance asset missing: ' + rel)
        elif historical_sha256(root, rel) != digest:
            errors.append('Governance asset changed without architecture version bump: ' + rel)

    # All fourteen agreed specialist workstreams are an independently governed,
    # versioned scope commitment, not a closed class or theory enumeration.
    roadmap_file = root / 'registry/governance/locked-specialised-domain-roadmap.json'
    if roadmap_file.is_file():
        try:
            roadmap = json.loads(roadmap_file.read_text(encoding='utf-8'))
            workstreams = roadmap['workstreams']
            if roadmap.get('status') != 'scope-locked' or len(workstreams) != 14:
                errors.append('The published fourteen-workstream roadmap has been changed')
            # Freeze workstream identity and order, not progress/status. A
            # domain becoming implemented must not require a new architecture.
            actual_scope = [{'id': row['id'], 'priority': row['priority']} for row in workstreams]
            locked_scope = baseline.get('locked_domain_workstreams', [])
            if len(locked_scope) != 14 or actual_scope != locked_scope:
                errors.append('Specialist-domain roadmap identities/order changed without scope revision')
            if len({row['id'] for row in workstreams}) != 14:
                errors.append('Duplicate specialist-domain roadmap IDs')
        except (ValueError, KeyError, TypeError) as exc:
            errors.append(f'Specialist-domain roadmap invalid: {exc}')
    else:
        errors.append('Locked specialist-domain roadmap registry is missing')

    # Existing IRIs cannot be silently reused by a newly added ontology file.
    files = sorted((root / 'ontology').rglob('*.ttl'))
    ids = {}
    for file in files:
        rel = file.relative_to(root).as_posix()
        graph = read_graph(root, rel, errors)
        names = list(graph.subjects(RDF.type, OWL.Ontology))
        if len(names) != 1:
            errors.append(f'Each OWL module needs exactly one ontology IRI: {rel}')
        for iri in names:
            previous = ids.get(str(iri))
            if previous and previous != rel:
                errors.append(f'Duplicate ontology IRI {iri}: {previous}, {rel}')
            ids[str(iri)] = rel

    # Existing vocabulary governance must continue to work in the expanded tree.
    try:
        from scripts.audit_model_vocabulary import validate as audit
        for error in audit(root).get('errors', []):
            errors.append('Vocabulary audit: ' + error)
    except Exception as exc:
        errors.append(f'Vocabulary audit cannot run: {exc}')

    registry = root / 'registry/governance/model-vocabulary-alignment.json'
    rationalisation = root / 'registry/governance/architecture-rationalisation-decisions-v1.json'
    if registry.is_file() and rationalisation.is_file():
        try:
            old_review = json.loads(registry.read_text(encoding='utf-8'))['review_candidates']
            decisions = json.loads(rationalisation.read_text(encoding='utf-8'))
            terms = [x['term'] for x in decisions['decisions']]
            if len(terms) != len(set(terms)):
                errors.append('Duplicate vocabulary rationalisation decisions')
            if set(terms) != {x['term'] for x in old_review}:
                errors.append('V1 rationalisation must dispose of exactly the ten Phase 2 review candidates')
            if decisions.get('architecture_version') != '1.0.0':
                errors.append('Rationalisation register does not match architecture version')
            for decision in decisions['decisions']:
                if decision.get('legacy_iri_action') != 'preserve' or decision.get('equivalence_asserted') is not False:
                    errors.append('Unsupported deletion or equivalence of reviewed term: ' + decision['term'])
                if not decision.get('reason') or not decision.get('competency_question'):
                    errors.append('Missing rationale/competency question: ' + decision['term'])
        except (ValueError, KeyError, TypeError) as exc:
            errors.append(f'Rationalisation decisions invalid: {exc}')

    base = read_graph(root, 'ontology/foundations/context.ttl', errors)
    if (E.ScientificModel, OWL.disjointWith, E.ModelSpecification) not in base:
        errors.append('ScientificModel / ModelSpecification distinction removed')
    optional = read_graph(root, 'mappings/optional-model-vocabulary-alignment.ttl', errors)
    if list(optional.triples((None, OWL.equivalentClass, None))) or list(optional.triples((None, OWL.sameAs, None))):
        errors.append('Optional vocabulary bridge has an unreviewed identity/equivalence assertion')
    if (E.macroeconomicModelCaseFamily, RDFS.subPropertyOf, E.memberOfFamily) in optional:
        errors.append('Disjointness-breaking macroeconomicModelCaseFamily mapping introduced')

    # Benchmark completeness must not leak back into default domain SHACL.
    # Protect the model-level *benchmark components*, not every legitimate
    # instance-level provenance field.
    benchmark = spec.get('opt_in_benchmarks', [])
    for profile in benchmark:
        default = read_graph(root, profile['default_shapes'], errors)
        opt_in = read_graph(root, profile['benchmark_shapes'], errors)
        target = E[profile['target']]
        canonical = {canonical_iri(root, E[name]) for name in profile['required_only_when_opted_in']}
        leaked = min_count_paths(default, target) & canonical
        if leaked:
            errors.append(f'Benchmark-only completeness leaked into {profile["default_shapes"]}: '
                          + ', '.join(sorted(str(x) for x in leaked)))
        if not canonical <= min_count_paths(opt_in, target):
            errors.append('Benchmark profile no longer enforces its declared textbook components: '
                          + profile['benchmark_shapes'])
    generic = read_graph(root, 'constraints/domains/macroeconomics/macroeconomic-models.ttl', errors)
    if E.macroeconomicModelCaseFamily in min_count_paths(generic, E.MacroeconomicModelCase):
        errors.append('A macroeconomic model must be allowed to have no known family')
    guardian = read_graph(root, 'constraints/extensions/epistemology/epistemic-guardian.ttl', errors)
    for shape_name, required in (
        ('GuardianCurrentDispositionSupport', ('guardianDispositionWarrant', 'guardianWarrantConclusion', 'guardianWarrantContext', 'evidenceSource')),
        ('GuardianSupportedWarrantEvidenceType', ('guardianWarrantEvidence', 'evidenceSource')),
        ('GuardianBeliefRevisionShape', ('guardianRevisionEarlier', 'guardianRevisionLater')),
        ('GuardianRecordAuthenticationShape', ('guardianAuthSource', 'guardianScopeSource')),
    ):
        texts = '\n'.join(query_texts(guardian, E[shape_name]))
        if not texts or any(fragment not in texts for fragment in required):
            errors.append('Essential Guardian validation guard missing/incomplete: ' + shape_name)
    evolution = read_graph(root, 'constraints/domains/macroeconomics/macroeconomic-model-evolution.ttl', errors)
    for shape_name, required in (
        ('EvolutionAssumptionChangeShape', ('economicAssumptionChangeBefore', 'economicAssumptionChangeAfter')),
        ('EvolutionEquationChangeShape', ('economicEquationChangeBefore', 'economicEquationChangeAfter')),
    ):
        texts = '\n'.join(query_texts(evolution, E[shape_name]))
        if not texts or any(fragment not in texts for fragment in required):
            errors.append('Essential model-change validation guard missing: ' + shape_name)

    return {
        'architecture_version': spec.get('architecture_version'),
        'baseline_commit': baseline.get('commit'),
        'frozen_historical_owl_modules': len(expected),
        'current_owl_modules': len(files),
        'opt_in_benchmark_profiles': len(benchmark),
        'rationalisation_decisions': len(json.loads(rationalisation.read_text())['decisions']) if rationalisation.exists() else 0,
        'errors': errors,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()
    summary = validate(args.root)
    if args.json:
        print(json.dumps(summary, indent=2, sort_keys=True))
    else:
        print(f'EFFO architecture {summary["architecture_version"]}: '
              f'{summary.get("frozen_historical_owl_modules", 0)} historical OWL modules, '
              f'{summary.get("current_owl_modules", 0)} current modules, '
              f'{len(summary["errors"])} errors')
        for error in summary['errors']:
            print('ERROR:', error)
    if args.check and summary['errors']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
