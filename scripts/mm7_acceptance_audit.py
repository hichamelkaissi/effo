"""Read-only MM7 structural and evidence audit; never equates model results to facts.

A green report is a *repository acceptance gate*, not evidence of market truth,
complete scientific coverage, or successful evaluation on genuine held-out papers.
"""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from rdflib import Graph, URIRef
from rdflib.namespace import RDF, OWL, RDFS

ROOT = Path(__file__).resolve().parents[1]
PHASES = tuple(f"MM{i}" for i in range(1, 7))
MODULES = (
    'market-mechanisms.ttl', 'trading-interests.ttl', 'execution-liquidity.ttl'
)
REVIEWS = (
    'market-mechanisms-review.ttl', 'trading-interests-review.ttl',
    'execution-liquidity-review.ttl', 'price-discovery-review.ttl',
    'strategic-trading-review.ttl', 'fragmentation-routing-review.ttl'
)


def audit(root: Path = ROOT, *, junit_xml: Path | None = None) -> dict:
    root = Path(root).resolve()
    errors: list[str] = []
    warnings: list[str] = []
    phases: dict[str, dict] = {}
    seen_ids: set[str] = set()
    total = 0
    for phase in PHASES:
        idx = int(phase[2:])
        specfile = root / f'docs/specifications/domains/market-microstructure-mm{idx}-competencies.json'
        testfile = root / f'tests/domains/market-microstructure/test_market_microstructure_mm{idx}.py'
        row = {'competencies': 0, 'mapped': 0, 'tests': 0}
        phases[phase] = row
        if not specfile.is_file() or not testfile.is_file():
            errors.append(f'{phase}: register or test module missing')
            continue
        try:
            spec = json.loads(specfile.read_text(encoding='utf-8'))
            if spec.get('phase') != phase:
                errors.append(f'{phase}: phase identifier mismatch')
            questions = spec.get('competency_questions')
            if not isinstance(questions, list) or not questions:
                errors.append(f'{phase}: competency_questions missing or empty')
                continue
            funcs = {n.name for n in ast.walk(ast.parse(testfile.read_text(encoding='utf-8')))
                     if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('test_')}
            row['tests'] = len(funcs)
            row['competencies'] = len(questions)
            total += len(questions)
            for q in questions:
                if not isinstance(q, dict):
                    errors.append(f'{phase}: malformed competency item')
                    continue
                ident = q.get('id')
                if not isinstance(ident, str) or not ident.startswith(phase + '-'):
                    errors.append(f'{phase}: invalid competency identifier {ident}')
                    continue
                if ident in seen_ids:
                    errors.append(f'{phase}: duplicate competency identifier {ident}')
                seen_ids.add(ident)
                if not q.get('question'):
                    errors.append(f'{ident}: empty question')
                mapping = q.get('test')
                if not mapping or mapping not in funcs:
                    errors.append(f'{ident}: test mapping missing or points to non-existent test {mapping!r}')
                else:
                    row['mapped'] += 1
                ids = q.get('source_ids')
                if not isinstance(ids, list) or not ids:
                    warnings.append(f'{ident}: no explicit source ids')
            sources = spec.get('sources', {})
            if not isinstance(sources, (dict, list)) or not sources:
                errors.append(f'{phase}: source register absent')
            elif isinstance(sources, dict):
                for q in questions:
                    if isinstance(q, dict):
                        for source_id in q.get('source_ids', []):
                            if source_id not in sources:
                                errors.append(f"{q.get('id')}: unresolved source id {source_id}")
        except (OSError, ValueError, SyntaxError, TypeError) as exc:
            errors.append(f'{phase}: malformed test or register ({exc})')
        for category in ('financial','unseen'):
            path = root / f'tests/fixtures/domains/market-microstructure/mm{idx}_{category}.ttl'
            if not path.is_file():
                errors.append(f'{phase}: missing {category} fixture')
            else:
                try:
                    graph = Graph().parse(path, format='turtle')
                    if not len(graph):
                        errors.append(f'{phase}: empty {category} fixture')
                except Exception as exc:
                    errors.append(f'{phase}: invalid {category} fixture: {exc}')
    moddir = root / 'ontology/domains/market-microstructure'
    ownership: dict[URIRef, str] = {}
    module_iris = set()
    module_imports = {}
    for name in MODULES:
        p = moddir / name
        if not p.is_file():
            errors.append(f'missing canonical module {p.relative_to(root)}')
            continue
        try:
            g = Graph().parse(p, format='turtle')
            ids = set(g.subjects(RDF.type, OWL.Ontology))
            if len(ids) != 1:
                errors.append(f'{name}: expected exactly one ontology IRI')
                continue
            iri = next(iter(ids))
            if iri in module_iris:
                errors.append(f'{name}: duplicate ontology IRI')
            module_iris.add(iri)
            module_imports[str(iri)] = [str(x) for x in g.objects(iri, OWL.imports)]
            if not any(g.objects(iri, OWL.versionIRI)):
                errors.append(f'{name}: no version IRI')
            for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
                for term in g.subjects(RDF.type, kind):
                    if term in ownership:
                        errors.append(f'{term}: duplicate local vocabulary ownership ({name} and {ownership[term]})')
                    ownership[term] = name
                    if not list(g.objects(term, RDFS.label)) or not list(g.objects(term, RDFS.comment)):
                        errors.append(f'{term}: missing label or comment')
            if any(g.subjects(RDF.type, URIRef('https://w3id.org/effo/MarketTransaction'))):
                errors.append(f'{name}: production individuals in TBox (MarketTransaction)')
        except Exception as exc:
            errors.append(f'{name}: cannot parse canonical ontology ({exc})')
    # New phase is validation-only: no artificial cap on *future* modules.
    for name in REVIEWS:
        p = root / 'constraints/domains/market-microstructure' / name
        if not p.is_file():
            errors.append(f'missing SHACL review {name}')
            continue
        try:
            Graph().parse(p, format='turtle')
        except Exception as exc:
            errors.append(f'invalid SHACL review {name}: {exc}')
    for forbidden in ('ontology/tests', 'ontology/docs', 'ontology/constraints', 'ontology/ontology'):
        if (root / forbidden).exists():
            errors.append(f'misplaced nested directory: {forbidden}')
    junit = None
    if junit_xml is not None:
        if not junit_xml.is_file():
            errors.append('JUnit XML missing; cannot certify test execution')
        else:
            try:
                xml = ET.parse(junit_xml).getroot()
                cases = xml.findall('.//testcase')
                counts = {k: len(xml.findall('.//testcase/' + k)) for k in ('failure','error','skipped')}
                junit = {'tests': len(cases), **counts}
                if not cases or any(counts.values()):
                    errors.append(f'JUnit contains no tests or unsuccessful/skipped cases: {junit}')
                ids = [c.get('classname','') + '.' + c.get('name','') for c in cases]
                for i in range(1,8):
                    marker = f'test_market_microstructure_mm{i}'
                    if marker not in ' '.join(ids):
                        errors.append(f'JUnit contains no MM{i} test cases')
            except (OSError, ET.ParseError, ValueError) as exc:
                errors.append(f'JUnit malformed: {exc}')
    return {
        'status': 'PASS' if not errors else 'FAIL',
        'scope': 'MM1–MM7 repository-level evidence gate; not independent scientific validation',
        'competencies': total, 'phases': phases,
        'modules': [str(i) for i in sorted(module_iris, key=str)],
        'module_imports': module_imports, 'new_mm7_owl_terms': 0,
        'junit': junit, 'errors': errors, 'warnings': warnings,
        'external_requirements': [
            'GitHub Foundation OWL 2 DL/HermiT and strict pySHACL evidence',
            'GitHub modular competency and existing domain regression gates',
            'Genuinely unseen scientific paper evaluation with provenance and human review'
        ],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--junit-xml', type=Path)
    ap.add_argument('--output', type=Path)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    report = audit(args.root, junit_xml=args.junit_xml)
    s = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(s + '\n', encoding='utf-8')
    print(s)
    return 1 if args.check and report['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
