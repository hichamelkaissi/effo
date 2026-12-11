"""Conservative traceability audit; never grants release approval.

JUnit evidence is local evidence, not an authenticated CI attestation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def load(root, path):
    return json.loads((root / path).read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def requirement_rows(root):
    """Load the executable requirement contract without relying on prose documents."""
    payload = load(root, 'docs/specifications/requirements-runtime.json')
    if payload.get('schema_version') != 1 or not isinstance(payload.get('requirements'), list):
        raise ValueError('Invalid machine-readable requirements contract')
    rows = {}
    for record in payload['requirements']:
        if not isinstance(record, dict):
            raise ValueError('Invalid requirement record')
        rid = record.get('id')
        requirement = record.get('requirement')
        acceptance = record.get('acceptance')
        if (not isinstance(rid, str) or not re.fullmatch(r'[A-Z]{2,3}-\\d{2}', rid) or
                not isinstance(requirement, str) or
                not any(token in requirement for token in ('MUST', 'SHOULD', 'MAY')) or
                not isinstance(acceptance, str) or not acceptance):
            raise ValueError('Malformed requirement record: ' + str(rid))
        if rid in rows:
            raise ValueError('Duplicate requirement: ' + rid)
        rows[rid] = {'requirement': requirement, 'acceptance': acceptance}
    return rows


def read_junit(path, *, strict=False):
    tree = ET.parse(path).getroot()
    suites = [tree] if tree.tag == 'testsuite' else list(tree) if tree.tag == 'testsuites' else []
    if not suites or any(s.tag != 'testsuite' for s in suites):
        raise ValueError('Invalid JUnit suite structure')
    results = {}
    for suite in suites:
        counts = dict.fromkeys(('passed', 'skipped', 'failure', 'error'), 0)
        for c in suite.findall('testcase'):
            key = (c.get('classname'), c.get('name'))
            if not all(key) or key in results:
                raise ValueError('Missing or duplicate JUnit case: ' + repr(key))
            states = [child.tag for child in c if child.tag in ('error', 'failure', 'skipped')]
            if len(states) > 1:
                raise ValueError('Conflicting JUnit case outcomes')
            outcome = states[0] if states else 'passed'
            results[key] = outcome
            counts[outcome] += 1
        expected = {'tests': sum(counts.values()), 'errors': counts['error'],
                    'failures': counts['failure'], 'skipped': counts['skipped']}
        for name, count in expected.items():
            if (strict or name in suite.attrib) and suite.get(name) != str(count):
                raise ValueError('JUnit summary mismatch: ' + name)
    if not results or len(results) != len(list(tree.iter('testcase'))):
        raise ValueError('Empty or invalid nested JUnit report')
    return results



def mixed_child_evidence(root, scope, results):
    """Resolve bounded child contracts against exact execution identities.

    Missing execution evidence remains visible; it is never a passing result.
    The original planned child inventory and scope decision are not overwritten.
    """
    contract=load(root, 'docs/specifications/mixed-child-contracts.json')
    rows=contract['children']; plans=scope['mixed_question_child_plans']
    identity=lambda r:(r['id'],r['parent'],r['profile'],r['requirements'])
    if (contract['scope_status']!=scope['status'] or
            len({r['id'] for r in rows})!=len(rows) or
            list(map(identity,rows))!=list(map(identity,plans))):
        raise ValueError('Mixed child contract scope mismatch')
    out=[]; used=set(); deferrals={d['requirement']:d for d in scope['deferrals']}
    for row in rows:
        if row.get('release_certified') is not False or not row.get('residual'):
            raise ValueError('Mixed child contract cannot certify release or omit residuals')
        if row['profile']=='F':
            if row.get('contract_status')!='executable_bounded_partial' or not all(row.get(k) for k in ('test_case','fixture','expected','comparison','entailment_regime')):
                raise ValueError('Missing bounded child contract fields')
            case=row['test_case']; module, sep, name=case.partition('::')
            if (not sep or not name or case in used or not module.startswith('tests.') or
                    not (Path(root)/(module.replace('.','/')+'.py')).is_file()):
                raise ValueError('Invalid or duplicate child execution reference')
            used.add(case)
            out.append({**row,'execution_outcome':results.get((module,name),'not_reported')})
        else:
            if row.get('contract_status')!='later_stage_draft' or row.get('deferral_rationales')!=[d for d in scope['deferrals'] if d['requirement'] in row['requirements']]:
                raise ValueError('Invalid later-stage child deferral')
            out.append({**row,'execution_outcome':'not_applicable_to_foundation'})
    return out


def audit(root, report):
    root = Path(root)
    scope = load(root, 'docs/specifications/scope_decisions.json')
    manifest = load(root, 'docs/specifications/competency_manifest.json')
    ledger = load(root, 'docs/validation/competency-ledger.json')['questions']
    rows = requirement_rows(root)
    profiles = scope['requirements_profile']
    if profiles != manifest['requirements_profile'] or len(profiles['F'] + profiles['L']) != len(set(profiles['F'] + profiles['L'])) or set(rows) != set(profiles['F'] + profiles['L']):
        raise ValueError('Requirement scope mismatch')
    fields = lambda q: (q['id'], q['profile'], q['requirements'])
    if list(map(fields, ledger)) != list(map(fields, manifest['questions'])) or len({q['id'] for q in ledger}) != len(ledger):
        raise ValueError('Question scope mismatch')
    deferred = {d['requirement']: d for d in scope['deferrals']}
    if len(deferred) != len(scope['deferrals']) or set(deferred) != set(profiles['L']) or any(not d['rationale'] or not d['intended_capability'] for d in deferred.values()):
        raise ValueError('Deferral inventory mismatch')
    children = scope['mixed_question_child_plans']
    mixed = {q['id']: q for q in ledger if q['profile'] == 'F+L'}
    if len({c['id'] for c in children}) != len(children) or {c['parent'] for c in children} != set(mixed):
        raise ValueError('Mixed child inventory mismatch')
    for parent, q in mixed.items():
        for profile in ('F', 'L'):
            subset = [c for c in children if c['parent'] == parent and c['profile'] == profile]
            if len(subset) != 1 or set(subset[0]['requirements']) != set(q['requirements']) & set(profiles[profile]):
                raise ValueError('Mixed child scope mismatch: ' + parent)
    results = read_junit(report)
    reverse = {}
    questions = {}
    for q in ledger:
        if not set(q['requirements']) <= set(rows):
            raise ValueError('Unknown requirement in ' + q['id'])
        exact, broad = set(), set()
        def match(file, selector):
            if not (root / file).is_file():
                raise ValueError('Missing test file: ' + file)
            module = file.removesuffix('.py').replace('/', '.')
            hits = [k for k in results if k[0] == module and (k[1] == selector or k[1].startswith(selector + '[') or k[1].endswith('[' + selector + ']'))]
            if not hits:
                broad.add(file + '::' + selector + ' (unresolved)')
            exact.update(hits)
        for case in q['executable_cases']:
            match('tests/test_competency.py', 'test_retrieval_contract[' + case + ']')
        for case in q.get('algorithm_cases', []):
            match(q['algorithm_test'], case)
        for block in q.values():
            if not isinstance(block, dict):
                continue
            file = block.get('file')
            selectors = block.get('tests', []) + block.get('pending_shacl', [])
            if block.get('test'):
                selectors.append(block['test'])
            if file and selectors:
                for selector in selectors:
                    match(file, selector)
            for f in block.get('files', []) + [block[k] for k in ('formal_file', 'python_file', 'test_file') if k in block] + ([file] if file and not selectors else []):
                if not (root / f).is_file():
                    raise ValueError('Missing referenced artefact: ' + f)
                broad.add(f + ' (file-level reference; not execution evidence)')
        evidence = [{'case': '.'.join(k[:1]) + '::' + k[1], 'outcome': results[k]} for k in sorted(exact)]
        for e in evidence:
            reverse.setdefault(e['case'], []).append(q['id'])
        questions[q['id']] = {'profile': q['profile'], 'requirements': q['requirements'], 'evidence': evidence, 'unresolved_references': sorted(broad), 'remaining': q['remaining'], 'status': q['status']}
    for rid, row in rows.items():
        row['profile'] = 'F' if rid in profiles['F'] else 'L'
        row['questions'] = [qid for qid, q in questions.items() if rid in q['requirements']]
        row['linked_passed_cases'] = sorted({e['case'] for qid in row['questions'] for e in questions[qid]['evidence'] if e['outcome'] == 'passed'})
        row['status'] = 'deferred_draft' if row['profile'] == 'L' else ('partial_indirect_evidence' if row['linked_passed_cases'] else 'unverified')
        row['release_certified'] = False
        if rid in deferred:
            row['deferral'] = deferred[rid]
    return {'scope_status': scope['status'], 'input_fingerprints': {str(p.relative_to(root)): digest(p) for folder in ('ontology','constraints','registry','scripts','tests','tools/owl-validation','docs/specifications') for p in sorted((root / folder).rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'target' not in p.parts and p.suffix != '.pyc'} | {f: digest(root/f) for f in ('docs/validation/competency-ledger.json','docs/validation/owl-pass-contract.json','docs/validation/dependency-lock-alpha11.json','docs/validation/ontology-inventory-alpha11.json','docs/validation/alpha11-candidate-manifest.json','requirements-dev.txt','.github/workflows/foundation-validation.yml')}, 'report_sha256': digest(Path(report)), 'outcomes': {s: list(results.values()).count(s) for s in ('passed','skipped','failure','error')}, 'requirements': rows, 'questions': questions, 'reverse_test_question_links': reverse, 'unmapped_cases': sorted(k[0]+'::'+k[1] for k in results if k[0]+'::'+k[1] not in reverse), 'mixed_child_plans': scope['mixed_question_child_plans'], 'mixed_child_contracts': mixed_child_evidence(root, scope, results), 'release_ready': False, 'blockers': ['Scope approval pending', 'Requirement-level acceptance not certified', 'Latest complete SHACL and OWL evidence not established by local JUnit', 'Mixed-scope child contracts require explicit acceptance review']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('junit', type=Path)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--require-release-ready', action='store_true')
    a = p.parse_args()
    result = audit(ROOT, a.junit)
    a.output.write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print('Traceability report written; release readiness NOT established.')
    return 1 if a.require_release_ready else 0


if __name__ == '__main__':
    raise SystemExit(main())
