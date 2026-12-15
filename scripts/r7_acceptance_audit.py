"""R7 read-only risk-management acceptance inventory. Does not certify release.

Run `python -m scripts.r7_acceptance_audit --output validation-results/r7-audit.json --check`.
Independent full-repo OWL 2 DL, SHACL, CI, Unified Evidence and truly held-out
research evaluation remain necessary. RDF absence != OWL non-entailment.
"""
from __future__ import annotations
import argparse
import ast
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from rdflib import Graph
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
MOD = Path('ontology/domains/risk-management')
SPECS = Path('docs/specifications/domains')
FIX = Path('tests/fixtures/domains/risk-management')
REVIEWS = Path('constraints/domains/risk-management')
EXPECTED_MODULES = {'risk-situations.ttl', 'risk-measurement.ttl', 'risk-aggregation.ttl', 'stress-analysis.ttl'}


def audit(root: Path = ROOT, *, junit_xml: Path | None = None) -> dict:
    root = Path(root).resolve()
    errors, warnings, phases = [], [], {}
    question_ids = set()
    competency_total = 0
    for phase_no in range(1, 7):
        phase = f'R{phase_no}'
        register = root / SPECS / f'risk-management-r{phase_no}-competencies.json'
        test = root / 'tests/domains/risk_management' / f'test_risk_management_r{phase_no}.py'
        row = {'competencies': 0, 'test_functions': 0, 'mapped_to_tests': 0,
               'register': str(register.relative_to(root))}
        phases[phase] = row
        if not register.is_file():
            errors.append(f'{phase}: missing register {register.relative_to(root)}')
            continue
        if not test.is_file():
            errors.append(f'{phase}: missing test module {test.relative_to(root)}')
            continue
        try:
            spec = json.loads(register.read_text(encoding='utf-8'))
            questions = spec.get('competency_questions')
            if not isinstance(questions, list) or not questions:
                errors.append(f'{phase}: no competency question array')
                continue
            tests_ast = ast.parse(test.read_text(encoding='utf-8'))
            testnames = {node.name for node in ast.walk(tests_ast)
                         if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                         and node.name.startswith('test_')}
            row['test_functions'] = len(testnames)
            row['competencies'] = len(questions)
            competency_total += len(questions)
            for q in questions:
                qid = q.get('id', '') if isinstance(q, dict) else ''
                if not isinstance(qid, str) or not qid.startswith(phase + '-CQ'):
                    errors.append(f'{phase}: invalid question identifier {qid!r}')
                    continue
                if qid in question_ids:
                    errors.append(f'{phase}: duplicate competency {qid}')
                question_ids.add(qid)
                if not q.get('question'):
                    errors.append(f'{phase}: empty question {qid}')
                match = q.get('test')
                if match:
                    if match not in testnames:
                        errors.append(f'{phase}: missing named test {match} for {qid}')
                    else:
                        row['mapped_to_tests'] += 1
            if row['mapped_to_tests'] != row['competencies']:
                warnings.append(f"{phase}: {row['mapped_to_tests']}/{row['competencies']} questions have explicit test links; unmapped coverage is not individually certified")
        except (OSError, SyntaxError, ValueError, TypeError) as exc:
            errors.append(f'{phase}: malformed register or tests: {exc}')
    module_files = sorted((root / MOD).glob('*.ttl'))
    seen_modules, vocabulary_owners, imports = set(), {}, {}
    if set(p.name for p in module_files) != EXPECTED_MODULES:
        errors.append(f'Canonical risk module filenames mismatch: {[p.name for p in module_files]}')
    for path in module_files:
        try:
            g = Graph().parse(path, format='turtle')
            ontology_ids = set(g.subjects(RDF.type, OWL.Ontology))
            if len(ontology_ids) != 1:
                errors.append(f'{path.name}: expected one ontology identity')
                continue
            iri = next(iter(ontology_ids))
            if iri in seen_modules:
                errors.append(f'Duplicate ontology identity: {iri}')
            seen_modules.add(iri)
            imports[str(iri)] = [str(o) for o in g.objects(iri, OWL.imports)]
            for item in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
                for term in g.subjects(RDF.type, item):
                    if term in vocabulary_owners:
                        errors.append(f'Duplicate canonical term {term} in {path.name} and {vocabulary_owners[term]}')
                    vocabulary_owners[term] = path.name
                    if not list(g.objects(term, RDFS.label)) or not list(g.objects(term, RDFS.comment)):
                        errors.append(f'Missing label/comment for {term}')
            if list(g.subjects(RDF.type, OWL.NamedIndividual)):
                errors.append(f'{path.name}: canonical named individuals')
            for forbidden in (OWL.sameAs, OWL.equivalentClass):
                if list(g.triples((None, forbidden, None))):
                    errors.append(f'{path.name}: potentially unsafe OWL identity/equivalence')
        except Exception as exc:
            errors.append(f'{path.name}: cannot parse module: {exc}')
    if len(seen_modules) == 4:
        heads = [s for s in seen_modules if not any(str(s) in deps for deps in imports.values())]
        if len(heads) != 1:
            errors.append(f'Risk module import graph has {len(heads)} heads rather than 1')
        if any(not dep.startswith('https://w3id.org/effo/ontology/') for deps in imports.values() for dep in deps):
            errors.append('Non-EFFO import URI found')
    for n in range(1, 7):
        for name in (f'r{n}_financial.ttl', f'r{n}_unseen.ttl'):
            path = root / FIX / name
            if not path.is_file():
                errors.append(f'Missing synthetic fixture {path.relative_to(root)}')
                continue
            try: Graph().parse(path, format='turtle')
            except Exception as exc: errors.append(f'Invalid fixture {name}: {exc}')
    for p in sorted((root / REVIEWS).glob('*.ttl')):
        try: Graph().parse(p, format='turtle')
        except Exception as exc: errors.append(f'Invalid optional review {p.name}: {exc}')
    if (root / MOD / 'r7.ttl').exists():
        errors.append('R7 must not introduce canonical ontology vocabulary')
    junit = None
    if junit_xml is not None:
        path = Path(junit_xml)
        if not path.is_absolute(): path = root / path
        if not path.exists():
            errors.append(f'Missing JUnit result {path}')
        else:
            try:
                tree = ET.parse(path)
                cases = tree.findall('.//testcase')
                fails = sum(len(c.findall('failure')) for c in cases)
                errs = sum(len(c.findall('error')) for c in cases)
                skips = sum(len(c.findall('skipped')) for c in cases)
                junit = {'tests': len(cases), 'failures': fails, 'errors': errs, 'skipped': skips}
                if len(cases) == 0 or fails or errs or skips:
                    errors.append(f'JUnit incomplete or unsuccessful: {junit}')
                for n in range(1, 8):
                    marker = f'test_risk_management_r{n}'
                    if not any(marker in (c.attrib.get('classname','') + ' ' + c.attrib.get('name','')) for c in cases):
                        errors.append(f'JUnit missing R{n} tests')
            except (ET.ParseError, OSError) as exc:
                errors.append(f'Invalid JUnit XML: {exc}')
    return {
        'audit_stage': 'R7', 'scope': 'R1-R6 integrated risk management',
        'phase_count': 6, 'stages': phases, 'competency_count': competency_total,
        'canonical_owl_classes_or_properties_added_by_r7': 0,
        'canonical_risk_modules': len(module_files),
        'canonical_module_iris': sorted(map(str, seen_modules)),
        'import_graph': imports, 'vocabulary_term_count': len(vocabulary_owners),
        'junit': junit, 'errors': errors, 'warnings': warnings,
        'local_structural_status': 'PASS' if not errors else 'FAIL',
        'final_release_approval': 'NOT_CERTIFIED',
        'required_independent_evidence': [
            'R7 full-repository CI with no skipped tests',
            'Foundation OWL 2 DL/HermiT and Python/SHACL validation on R7 commit',
            'Modular competency validation on R7 commit',
            'Unified Evidence and release-governance requirements where applicable',
            'Independent truly unseen papers and out-of-domain transfer assessment',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--junit-xml', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    report = audit(args.repo, junit_xml=args.junit_xml)
    encoded = json.dumps(report, indent=2, sort_keys=True) + '\n'
    if args.output:
        target = args.output if args.output.is_absolute() else args.repo / args.output
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(encoded, encoding='utf-8')
    print(encoded)
    if args.check and report['errors']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
