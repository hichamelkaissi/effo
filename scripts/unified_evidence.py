"""Combine same-run evidence; partial coverage never grants release approval."""
import argparse
import json
from pathlib import Path
from scripts.requirement_audit import ROOT, audit, digest, load, read_junit


def read_owl(path, expected):
    lines = Path(path).read_text(encoding='utf-8').splitlines()
    passes = [s[6:] for s in lines if s.startswith('PASS: ')]
    if (not expected or len(expected) != len(set(expected)) or
            len(passes) != len(set(passes)) or set(passes) != set(expected) or
            sum(s.strip() == '[INFO] BUILD SUCCESS' for s in lines) != 1 or
            any(s.startswith(('FAIL:', '[ERROR]')) or 'BUILD FAILURE' in s for s in lines)):
        raise ValueError('Incomplete or unsuccessful OWL execution report')
    return passes


def check_collection(path, cases):
    ids = json.loads(Path(path).read_text(encoding='utf-8'))['nodeids']
    if (not isinstance(ids, list) or not ids or
            any(not isinstance(i, str) or not i for i in ids) or
            len(set(ids)) != len(ids) or len(ids) != len(cases)):
        raise ValueError('Collected and reported test counts differ or inventory invalid')
    # Match pytest's JUnit identity convention for the current suite's Python nodes.
    expected = set()
    for node in ids:
        head, sep, tail = node.partition('[')
        parts = head.split('::')
        if len(parts) < 2 or not parts[0].endswith('.py'):
            raise ValueError('Unsupported collected node identity')
        module = parts[0][:-3].replace('/', '.')
        expected.add(('.'.join([module] + parts[1:-1]), parts[-1] + sep + tail))
    if expected != set(cases):
        raise ValueError('Collected and reported test identities differ')


def combine(root, junit, python_audit, owl, collection):
    root = Path(root)
    check_collection(collection, read_junit(junit, strict=True))
    recorded = json.loads(Path(python_audit).read_text(encoding='utf-8'))
    result = audit(root, junit)
    if recorded != result:
        raise ValueError('Python audit does not match current inputs and JUnit report')
    if not result['outcomes']['passed'] or any(result['outcomes'][k] for k in ('skipped','failure','error')):
        raise ValueError('Python evidence is not strictly passing')
    contract = load(root, 'docs/validation/owl-pass-contract.json')
    passes = read_owl(owl, contract['expected_pass_entries'])
    for qid, controls in contract['question_controls'].items():
        if not controls or not set(controls) <= set(passes):
            raise ValueError('Missing question controls: '+qid)
        q = result['questions'][qid]
        for control in controls:
            case = 'OWL::'+control
            q['evidence'].append({'case':case,'outcome':'passed'})
            result['reverse_test_question_links'].setdefault(case, []).append(qid)
    for rid, row in result['requirements'].items():
        controls = contract['requirement_controls'].get(rid, [])
        if not set(controls) <= set(passes):
            raise ValueError('Missing requirement controls: '+rid)
        row['linked_passed_cases'] = sorted(set(row['linked_passed_cases']) | {'OWL::'+x for x in controls} | {e['case'] for qid in row['questions'] for e in result['questions'][qid]['evidence'] if e['outcome']=='passed'})
        if row['profile']=='F' and row['linked_passed_cases']:
            row['status']='partial_execution_evidence'
    from scripts.core_evidence import agents_evidence, resources_evidence, rights_evidence, value_evidence, activities_evidence, instruments_evidence, measurement_evidence, decisions_evidence
    result['core_agents_contracts'] = agents_evidence(root, read_junit(junit, strict=True), passes)
    result['core_resources_contracts'] = resources_evidence(root, read_junit(junit, strict=True), passes)
    result['core_rights_contracts'] = rights_evidence(root, read_junit(junit, strict=True), passes)
    result['core_value_contracts'] = value_evidence(root, read_junit(junit, strict=True), passes)
    result['core_activities_contracts'] = activities_evidence(root, read_junit(junit, strict=True), passes)
    result['core_instruments_contracts'] = instruments_evidence(root, read_junit(junit, strict=True), passes)
    result['core_measurement_contracts'] = measurement_evidence(root, read_junit(junit, strict=True), passes)
    result['core_decisions_contracts'] = decisions_evidence(root, read_junit(junit, strict=True), passes)
    result['collection_sha256'] = digest(Path(collection))
    result['owl_pass_entries'] = passes
    result['owl_report_sha256'] = digest(Path(owl))
    result['python_audit_sha256'] = digest(Path(python_audit))
    result['owl_contract_sha256'] = digest(root/'docs/validation/owl-pass-contract.json')
    result['blockers'] = ['Scope approval pending','Requirement-level acceptance not certified','Mixed-scope child contracts require explicit acceptance review','Complete G5-G10 acceptance review pending']
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('junit','python_audit','owl','collection','output'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    result=combine(ROOT,a.junit,a.python_audit,a.owl,a.collection)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Unified execution evidence verified; release approval remains blocked.')

if __name__=='__main__':
    main()
