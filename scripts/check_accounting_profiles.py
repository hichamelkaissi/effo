"""Read-only acceptance of the original accounting profile locks, phases 2-9.

This consolidates historical checker implementations, not their manifests or
underlying ontology. It verifies locked source bytes, additive ownership,
OWL import closure, and the phase-9 competency registry. It neither changes an
ontology nor certifies real-world financial statements or unseen-paper results.

Usage: python -m scripts.check_accounting_profiles --phase 9
       python -m scripts.check_accounting_profiles --all
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://w3id.org/effo/ontology/'
LOCK_DIR = Path('docs/validation')
FIRST_LOCK = 'accounting-ledger-reporting-profile-lock.json'
EXPECTED_TERMS = {2: 16, 3: 14, 4: 13, 5: 8, 6: 22, 7: 41, 8: 35, 9: 0}
DOMAINS = {
    2: ('accounting-period-allocation-measurement', 'accounting-ledger-reporting'),
    3: ('accounting-recognition-presentation', 'accounting-period-allocation-measurement'),
    4: ('accounting-presentation-disclosure', 'accounting-recognition-presentation'),
    5: ('accounting-integrity-reconciliation', 'accounting-presentation-disclosure'),
    6: ('accounting-identities-cashflows', 'accounting-integrity-reconciliation'),
    7: ('accounting-advanced-assessments', 'accounting-identities-cashflows'),
    8: ('accounting-digital-interoperability', 'accounting-advanced-assessments'),
}
TERM_KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)


def _lock_name(phase: int) -> str:
    return f'accounting-phase{phase}-profile-lock.json'


def _read(root: Path, name: str) -> dict:
    payload = json.loads((root / LOCK_DIR / name).read_text(encoding='utf-8'))
    assert isinstance(payload, dict) and isinstance(payload.get('modules'), dict)
    return payload


def _profile(phase: int) -> str:
    return BASE + 'profiles/effo-accounting-phase' + str(phase) + '-closure'


def _previous_iri(phase: int) -> str:
    return _profile(phase - 1) if phase > 2 else BASE + 'profiles/effo-current-domain-closure'


def _module_metadata(root: Path, phase: int) -> tuple[dict, dict]:
    """Reconstruct the same immutable full-lock and delta-lock history."""
    current = _read(root, _lock_name(phase))
    assert current['root'] == _profile(phase)
    assert current['term_count'] == EXPECTED_TERMS[phase]

    if phase <= 5:
        previous_name = FIRST_LOCK if phase == 2 else _lock_name(phase - 1)
        previous = _read(root, previous_name)
        if phase > 2:
            assert current['previous_lock'] == (LOCK_DIR / previous_name).as_posix()
        assert len(previous['modules']) == 38 + 2 * (phase - 1)
        assert len(current['modules']) == 38 + 2 * phase
        assert all(current['modules'].get(iri) == meta for iri, meta in previous['modules'].items()), (
            phase, 'historical published lock changed'
        )
        modules = dict(current['modules'])
    else:
        # Phase 5 is a full 48-document lock; phases 6-9 contain additive deltas.
        base = _read(root, _lock_name(5))
        assert base['root'] == _profile(5) and len(base['modules']) == 48
        assert base['term_count'] == EXPECTED_TERMS[5]
        modules = dict(base['modules'])
        for number in range(6, phase + 1):
            delta = _read(root, _lock_name(number))
            assert delta['root'] == _profile(number)
            assert delta['previous_lock'] == (LOCK_DIR / _lock_name(number - 1)).as_posix()
            assert delta['term_count'] == EXPECTED_TERMS[number]
            domain = BASE + 'domains/' + DOMAINS[number][0] if number < 9 else None
            expected = {_profile(number)} | ({domain} if domain is not None else set())
            assert set(delta['modules']) == expected
            assert not (set(delta['modules']) & set(modules)), ('duplicate locked module', number)
            modules.update(delta['modules'])
            assert len(modules) == (38 + 2 * number if number <= 8 else 55)
        assert set(current['modules']) == ({_profile(phase)} if phase == 9 else {
            _profile(phase), BASE + 'domains/' + DOMAINS[phase][0]
        })
    return current, modules


def _validate_imports(root: Path, phase: int, modules: dict) -> dict[str, set[str]]:
    vocab: dict[str, set[str]] = {}
    imports: dict[str, list[str]] = {}
    for iri, entry in modules.items():
        source = root / entry['path']
        assert source.is_file(), source
        assert hashlib.sha256(historical_bytes(root, entry['path'])).hexdigest() == entry['sha256'], source
        graph = historical_graph(root, entry['path'])
        node = URIRef(iri)
        assert set(graph.subjects(RDF.type, OWL.Ontology)) == {node}, source
        assert str(graph.value(node, OWL.versionIRI)) == entry['version'], source
        assert set(map(str, graph.objects(node, OWL.imports))) == set(entry['imports']), source
        terms = {str(term) for typ in TERM_KINDS for term in graph.subjects(RDF.type, typ)}
        if iri.startswith(BASE + 'profiles/effo-accounting-phase'):
            assert not terms, ('release profile cannot declare domain terms', iri)
        vocab[iri] = terms
        imports[iri] = list(entry['imports'])

    active, visited = set(), set()
    def visit(iri: str) -> None:
        assert iri in imports and iri not in active, ('missing or cyclic ontology import', iri)
        if iri in visited:
            return
        active.add(iri)
        for upstream in imports[iri]:
            visit(upstream)
        active.remove(iri)
        visited.add(iri)
    visit(_profile(phase))
    assert visited == set(modules), ('disconnected locked ontology import', phase)
    return vocab


def check_phase(phase: int, root: Path = ROOT) -> tuple[int, ...]:
    """Return the historical checker result, failing closed on changed locks.

    Earlier phase outputs are (document count, number of new domain terms).
    Phase 9 retains its historical third result: linked competencies.
    """
    if phase not in EXPECTED_TERMS or isinstance(phase, bool):
        raise ValueError('Accounting phase must be an integer from 2 to 9')
    root = Path(root).resolve()
    lock, modules = _module_metadata(root, phase)
    profile = _profile(phase)
    assert profile in modules
    if phase < 9:
        new_domain_name, dependency = DOMAINS[phase]
        new_domain = BASE + 'domains/' + new_domain_name
        upstream = BASE + 'domains/' + dependency
        assert set(modules[profile]['imports']) == {_previous_iri(phase), new_domain}
        assert modules[new_domain]['imports'] == [upstream]
    else:
        assert lock['term_count'] == 0 and len(lock['modules']) == 1
        assert modules[profile]['imports'] == [_previous_iri(9)]

    terms = _validate_imports(root, phase, modules)
    if phase < 9:
        novel = terms[new_domain]
        prior = set().union(*(v for iri, v in terms.items() if iri not in (new_domain, profile)))
        assert novel and novel.isdisjoint(prior), ('non-additive vocabulary', phase)
        assert len(novel) == EXPECTED_TERMS[phase]
        graph = Graph().parse(root / modules[new_domain]['path'], format='turtle')
        for term in novel:
            node = URIRef(term)
            assert graph.value(node, RDFS.label) is not None, term
            assert graph.value(node, RDFS.comment) is not None, term
        return len(modules), len(novel)

    matrix = json.loads((root / LOCK_DIR / 'accounting-competency-matrix.json').read_text(encoding='utf-8'))
    rows = matrix['competencies']
    assert matrix['phase'] == 9 and matrix['status'] == 'proposed_test_coverage_not_certification'
    assert len(rows) >= 20
    assert len({row['id'] for row in rows}) == len(rows)
    for row in rows:
        file = root / row['test_file']
        assert file.is_file(), file
        funcs = {node.name for node in ast.parse(file.read_text(encoding='utf-8')).body
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        assert row['test_function'] in funcs, (file, row['test_function'])
    assert {int(row['origin_phase']) for row in rows} == set(range(1, 10))
    return len(modules), 0, len(rows)


def check_phase2(root=ROOT): return check_phase(2, root)
def check_phase3(root=ROOT): return check_phase(3, root)
def check_phase4(root=ROOT): return check_phase(4, root)
def check_phase5(root=ROOT): return check_phase(5, root)
def check_phase6(root=ROOT): return check_phase(6, root)
def check_phase7(root=ROOT): return check_phase(7, root)
def check_phase8(root=ROOT): return check_phase(8, root)
def check_phase9(root=ROOT): return check_phase(9, root)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    phases = parser.add_mutually_exclusive_group(required=True)
    phases.add_argument('--phase', type=int, choices=sorted(EXPECTED_TERMS))
    phases.add_argument('--all', action='store_true', help='Independently verify every phase')
    parser.add_argument('--repo', type=Path, default=ROOT)
    args = parser.parse_args()
    for phase in sorted(EXPECTED_TERMS) if args.all else (args.phase,):
        print(f'Accounting phase {phase}: {check_phase(phase, args.repo)}')


if __name__ == '__main__':
    main()
