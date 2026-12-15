"""Read-only ML1--ML7 acceptance inventory; never declares final release approval.

python -m scripts.ml8_acceptance_audit --output validation-results/ml8-acceptance.json --check

Checks actual files, phase-to-test mapping, vocabulary ownership, import closure and
ABox/TBox boundaries. OWL 2 DL, HermiT, pySHACL, GitHub CI and real-paper transfer
require independent evidence; none are inferred from this report.
"""
from __future__ import annotations

import argparse
import ast
import json
from xml.etree import ElementTree
from pathlib import Path
from rdflib import Graph, OWL, RDF, RDFS
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = Path('docs/specifications/domains')
MODULE_DIR = Path('ontology/domains/machine-learning')
TEST_DIR = Path('tests/fixtures/domains/machine-learning')
SHAPES_DIR = Path('constraints/domains/machine-learning')


def audit(root: Path = ROOT, junit_xml: Path | None = None) -> dict:
    root = Path(root).resolve()
    faults, warnings, stages = [], [], {}
    canonical_owners = {}
    cids = set()
    total_questions = 0
    for n in range(1, 8):
        phase = f'ML{n}'
        spec_path = root / DOMAIN / f'machine-learning-ml{n}-competencies.json'
        test_path = root / 'tests/domains/machine_learning' / f'test_machine_learning_ml{n}.py'
        entry = {'phase': phase, 'competencies': 0, 'tests_defined': 0, 'test_mapping': 'unchecked'}
        stages[phase] = entry
        if not spec_path.is_file():
            faults.append(f'{phase}: missing competency register {spec_path.relative_to(root)}')
            continue
        if not test_path.is_file():
            faults.append(f'{phase}: missing test {test_path.relative_to(root)}')
            continue
        try:
            spec = json.loads(spec_path.read_text(encoding='utf-8'))
            q = spec.get('competency_questions', spec.get('competencies'))
            if not isinstance(q, list) or not q:
                faults.append(f'{phase}: missing competency question array')
                continue
            tree = ast.parse(test_path.read_text(encoding='utf-8'))
            tests = {node.name for node in ast.walk(tree)
                     if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and node.name.startswith('test_')}
            entry.update(competencies=len(q), tests_defined=len(tests))
            total_questions += len(q)
            names = []
            for row in q:
                qid = row.get('id')
                if not isinstance(qid, str) or not qid.startswith(phase + '-'):
                    faults.append(f'{phase}: malformed question ID {qid!r}')
                    continue
                if qid in cids:
                    faults.append(f'Duplicate competency ID {qid}')
                cids.add(qid)
                if not row.get('question'):
                    faults.append(f'{phase}: {qid} missing question')
                if row.get('test'):
                    names.append(row['test'])
                if n > 1 and not (row.get('source_ids') or row.get('references')):
                    faults.append(f'{phase}: {qid} missing reference identifiers')
            absent = sorted(set(names) - tests)
            if absent:
                faults.append(f'{phase}: unimplemented competency tests {absent}')
            entry['test_mapping'] = 'PASS' if not absent else 'FAIL'
            if not names:
                entry['test_mapping'] = 'not_specified'
                warnings.append(f'{phase}: no machine-readable per-competency test links')
        except (OSError, ValueError, SyntaxError, TypeError) as exc:
            faults.append(f'{phase}: malformed competency/test source: {exc}')
    modules = sorted((root / MODULE_DIR).glob('*.ttl'))
    if len(modules) != 5:
        faults.append(f'ML module count is {len(modules)}; expected 5 (ML1,2,3,4,6)')
    ontology_ids = set()
    import_edges = {}
    for path in modules:
        try:
            g = Graph().parse(path, format='turtle')
            ids = set(g.subjects(RDF.type, OWL.Ontology))
            if len(ids) != 1:
                faults.append(f'{path.name}: expected one ontology IRI')
                continue
            iri = next(iter(ids))
            if iri in ontology_ids:
                faults.append(f'Duplicate ML ontology IRI {iri}')
            ontology_ids.add(iri)
            import_edges[str(iri)] = {str(o) for o in g.objects(iri, OWL.imports)}
            for cat in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
                for term in g.subjects(RDF.type, cat):
                    previous = canonical_owners.get(term)
                    if previous and previous != path.name:
                        faults.append(f'Duplicate ML vocabulary term {term} in {previous} and {path.name}')
                    canonical_owners[term] = path.name
                    if not list(g.objects(term, RDFS.label)) or not list(g.objects(term, RDFS.comment)):
                        faults.append(f'Unlabelled/undefined ML term {term}')
            if list(g.subjects(RDF.type, OWL.NamedIndividual)):
                faults.append(f'{path.name} contains canonical named individuals')
            if list(g.triples((None, OWL.sameAs, None))):
                faults.append(f'{path.name} asserts identity')
            if list(g.triples((None, OWL.equivalentClass, None))):
                faults.append(f'{path.name} asserts blanket equivalence')
        except Exception as exc:
            faults.append(f'Unparseable module {path}: {exc}')
    bad_imports = [x for x in import_edges.values() for x in x
                   if not x.startswith('https://w3id.org/effo/ontology/')]
    if bad_imports:
        faults.append(f'Unexpected non-EFFO ML ontology imports: {bad_imports}')
    turtle_counts = {'fixtures': 0, 'optional_reviews': 0}
    for folder, key in [(TEST_DIR, 'fixtures'), (SHAPES_DIR, 'optional_reviews')]:
        for path in sorted((root / folder).glob('*.ttl')):
            try:
                g = Graph().parse(path, format='turtle')
                turtle_counts[key] += 1
                if key == 'fixtures':
                    if list(g.subjects(RDF.type, OWL.Ontology)):
                        faults.append(f'Fixture asserts an ontology: {path}')
                    if any(str(c).startswith('https://w3id.org/effo/') for c in g.subjects(RDF.type, OWL.Class)):
                        faults.append(f'Fixture redeclares a canonical EFFO class: {path}')
                    if list(g.triples((None, OWL.sameAs, None))):
                        faults.append(f'Fixture asserts owl:sameAs: {path}')
                else:
                    if not list(g.subjects(RDF.type, SH.NodeShape)):
                        faults.append(f'Optional review without node shape: {path}')
            except Exception as exc:
                faults.append(f'Unparseable {key} {path}: {exc}')
    if turtle_counts['fixtures'] < 15 or turtle_counts['optional_reviews'] != 7:
        faults.append(f'Expected ML fixtures/reviews incomplete: {turtle_counts}')
    planner = root / 'scripts/inspect_ontology_modules.py'
    full_repository = planner.is_file()
    if full_repository:
        try:
            from scripts.inspect_ontology_modules import inventory, plan
            inventory_ = inventory(root)
            plan(inventory_, inventory_)
            for iri in ontology_ids:
                plan(inventory_, [str(iri)])
            # Check ML terms are not redeclared anywhere else in the live ontology.
            for iri, record in inventory_.items():
                path = root / record['path']
                if path in modules:
                    continue
                g = Graph().parse(path, format='turtle')
                for term in canonical_owners:
                    if (term, RDF.type, OWL.Class) in g or (term, RDF.type, OWL.ObjectProperty) in g or (term, RDF.type, OWL.DatatypeProperty) in g:
                        faults.append(f'Duplicate ML term outside its owner: {term} in {path}')
            import_status = 'PASS'
        except Exception as exc:
            import_status = 'FAIL'
            faults.append(f'Full repository import or global-ownership check failed: {exc}')
    else:
        import_status = 'NOT_RUN_NO_FULL_REPOSITORY'
        warnings.append('Global import closure and cross-domain duplicate ownership require full checkout')
    # Optional JUnit evidence: a skipped check is not quietly counted as success.
    execution = {'status': 'NOT_PROVIDED', 'passed': 0, 'failed': 0, 'errors': 0, 'skipped': 0}
    if junit_xml is not None:
        if not Path(junit_xml).is_file():
            faults.append('Required machine-learning JUnit XML evidence is missing')
            execution['status'] = 'MISSING'
        else:
            try:
                xml = ElementTree.parse(junit_xml)
                cases = list(xml.iter('testcase'))
                execution['passed'] = sum(not any(c.find(x) is not None for x in ('failure','error','skipped')) for c in cases)
                execution['failed'] = sum(c.find('failure') is not None for c in cases)
                execution['errors'] = sum(c.find('error') is not None for c in cases)
                execution['skipped'] = sum(c.find('skipped') is not None for c in cases)
                execution['status'] = 'PASS' if cases and not any(execution[x] for x in ('failed','errors','skipped')) else 'INCOMPLETE'
                if execution['status'] != 'PASS':
                    faults.append('ML1--ML8 JUnit evidence has failures, errors, skips or no testcases')
            except (ElementTree.ParseError, OSError) as exc:
                faults.append(f'Invalid machine-learning JUnit evidence: {exc}')
                execution['status'] = 'INVALID'
    return {
        'audit_stage': 'ML8',
        'workstream': 'machine-learning-economics-finance',
        'audit_scope': 'static ML1--ML7 structure and cross-phase contract checks',
        'local_verdict': 'FAIL' if faults else ('PASS_WITH_UNVERIFIED_EXTERNAL_GATES' if full_repository else 'PARTIAL_STAGING_ONLY'),
        'final_release_approval': 'NOT_CERTIFIED',
        'external_required': ['Foundation validation success on target commit',
                              'Modular competency validation success on target commit',
                              'OWL 2 DL/HermiT consistency and non-entailment checks',
                              'Complete Python and pySHACL validation',
                              'Unified Evidence and release-governance approval',
                              'Independent genuine unseen-paper evaluation'],
        'stages': stages,
        'registered_competencies': total_questions,
        'ml_modules': len(modules),
        'new_ml8_owl_vocabulary': 0,
        'fixture_and_review_files': turtle_counts,
        'import_status': import_status,
        'junit_evidence': execution,
        'errors': faults,
        'warnings': warnings,
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=ROOT)
    p.add_argument('--output', type=Path)
    p.add_argument('--check', action='store_true')
    p.add_argument('--junit-xml', type=Path, help='Require and parse a complete pytest JUnit result')
    args = p.parse_args()
    result = audit(args.repo, args.junit_xml)
    payload = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding='utf-8')
    else:
        print(payload)
    if args.check and result['errors']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
