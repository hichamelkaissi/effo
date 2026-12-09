"""Resolve core competency evidence without upgrading a bounded test to acceptance."""
import json
from pathlib import Path


def agents_evidence(root, cases, owl_passes=()):
    root=Path(root)
    source=json.loads((root/'docs/specifications/core/core-manifest.json').read_text())
    manifest=json.loads((root/'docs/specifications/core/agents-evidence-contract.json').read_text())
    planned={r['id']:r for r in source['competency_contracts'] if r['owner']=='agents'}
    rows=manifest['contracts']
    if manifest['release_ready'] is not False or len(rows)!=len(planned) or {r['id'] for r in rows}!=set(planned):
        raise ValueError('Core agents scope mismatch')
    expected_owl=set(json.loads((root/'docs/validation/owl-pass-contract.json').read_text())['expected_pass_entries'])
    out=[]
    for row in rows:
        original=planned[row['id']]
        if any(row[k]!=original[k] for k in ('requirement','commitment','owner','scenario','kind','verification','expected_outcome')):
            raise ValueError('Core contract changes original scenario')
        if row['release_certified'] is not False or not row['bounded_scope'] or not row['python_cases'] or not set(row['owl_controls'])<=expected_owl:
            raise ValueError('Invalid core contract evidence')
        evidence=[]
        for identity in row['python_cases']:
            module,sep,name=identity.partition('::')
            if not sep or module!='tests.test_core_agents' or not name: raise ValueError('Invalid core Python identity')
            evidence.append({'case':identity,'outcome':cases.get((module,name),'not_reported')})
        for control in row['owl_controls']:
            evidence.append({'case':'OWL::'+control,'outcome':'passed' if control in owl_passes else 'not_reported'})
        result='bounded_controls_passed' if all(e['outcome']=='passed' for e in evidence) else 'partial_or_unavailable'
        out.append({'id':row['id'],'requirement':row['requirement'],'bounded_scope':row['bounded_scope'],'status':result,'evidence':evidence,'release_certified':False})
    return out


def resources_evidence(root, cases, owl_passes=()):
    root=Path(root)
    planned={r['id']:r for r in json.loads((root/'docs/specifications/core/core-manifest.json').read_text())['competency_contracts'] if r['owner']=='resources'}
    manifest=json.loads((root/'docs/specifications/core/resources-evidence-contract.json').read_text())
    rows=manifest['contracts']
    if manifest['release_ready'] is not False or len(rows)!=len(planned) or {r['id'] for r in rows}!=set(planned):
        raise ValueError('Core resources scope mismatch')
    expected=set(json.loads((root/'docs/validation/owl-pass-contract.json').read_text())['expected_pass_entries'])
    out=[]
    for row in rows:
        if any(row[k]!=planned[row['id']][k] for k in ('requirement','commitment','owner','scenario','kind','verification','expected_outcome')):
            raise ValueError('Core resources contract changes original scenario')
        if row['release_certified'] is not False or not row['python_cases'] or not set(row['owl_controls'])<=expected:
            raise ValueError('Invalid resources evidence')
        evidence=[]
        for identity in row['python_cases']:
            module,sep,name=identity.partition('::')
            allowed = {'tests.test_core_resources'} | ({'tests.test_core_rights'} if row['id']=='ECQ-010' else set())
            if not sep or module not in allowed or not name:raise ValueError('Invalid resources case identity')
            evidence.append({'case':identity,'outcome':cases.get((module,name),'not_reported')})
        evidence.extend({'case':'OWL::'+c,'outcome':'passed' if c in owl_passes else 'not_reported'} for c in row['owl_controls'])
        out.append({'id':row['id'],'requirement':row['requirement'],'bounded_scope':row['bounded_scope'],'status':'bounded_controls_passed' if all(e['outcome']=='passed' for e in evidence) else 'partial_or_unavailable','evidence':evidence,'release_certified':False,'remaining':row['remaining']})
    return out


def rights_evidence(root, cases, owl_passes=()):
    root=Path(root)
    planned={r['id']:r for r in json.loads((root/'docs/specifications/core/core-manifest.json').read_text())['competency_contracts'] if r['owner']=='rights-obligations'}
    manifest=json.loads((root/'docs/specifications/core/rights-obligations-evidence-contract.json').read_text())
    rows=manifest['contracts']
    if manifest['release_ready'] is not False or len(rows)!=len(planned) or {r['id'] for r in rows}!=set(planned):
        raise ValueError('Core rights scope mismatch')
    expected=set(json.loads((root/'docs/validation/owl-pass-contract.json').read_text())['expected_pass_entries'])
    out=[]
    for row in rows:
        if any(row[k]!=planned[row['id']][k] for k in ('requirement','commitment','owner','scenario','kind','verification','expected_outcome')):
            raise ValueError('Core rights contract changes original scenario')
        if row['release_certified'] is not False or not row['bounded_scope'] or not row['python_cases'] or not row['owl_controls'] or not set(row['owl_controls'])<=expected:
            raise ValueError('Invalid rights evidence')
        evidence=[]
        for identity in row['python_cases']:
            module,sep,name=identity.partition('::')
            if not sep or module!='tests.test_core_rights' or not name:raise ValueError('Invalid rights case identity')
            evidence.append({'case':identity,'outcome':cases.get((module,name),'not_reported')})
        evidence.extend({'case':'OWL::'+c,'outcome':'passed' if c in owl_passes else 'not_reported'} for c in row['owl_controls'])
        out.append({'id':row['id'],'requirement':row['requirement'],'bounded_scope':row['bounded_scope'],'status':'bounded_controls_passed' if all(e['outcome']=='passed' for e in evidence) else 'partial_or_unavailable','evidence':evidence,'release_certified':False,'remaining':row['remaining']})
    return out


def value_evidence(root, cases, owl_passes=()):
    root=Path(root)
    planned={r['id']:r for r in json.loads((root/'docs/specifications/core/core-manifest.json').read_text())['competency_contracts'] if r['owner']=='value-money'}
    manifest=json.loads((root/'docs/specifications/core/value-money-evidence-contract.json').read_text())
    rows=manifest['contracts']
    if manifest['release_ready'] is not False or len(rows)!=len(planned) or {r['id'] for r in rows}!=set(planned):
        raise ValueError('Core value scope mismatch')
    expected=set(json.loads((root/'docs/validation/owl-pass-contract.json').read_text())['expected_pass_entries'])
    out=[]
    for row in rows:
        if any(row[k]!=planned[row['id']][k] for k in ('requirement','commitment','owner','scenario','kind','verification','expected_outcome')):
            raise ValueError('Core value contract changes original scenario')
        if row['release_certified'] is not False or not row['bounded_scope'] or not row['python_cases'] or not row['owl_controls'] or not set(row['owl_controls'])<=expected:
            raise ValueError('Invalid value evidence')
        evidence=[]
        for identity in row['python_cases']:
            module,sep,name=identity.partition('::')
            if not sep or module!='tests.test_core_value' or not name:raise ValueError('Invalid value case identity')
            evidence.append({'case':identity,'outcome':cases.get((module,name),'not_reported')})
        evidence.extend({'case':'OWL::'+c,'outcome':'passed' if c in owl_passes else 'not_reported'} for c in row['owl_controls'])
        out.append({'id':row['id'],'requirement':row['requirement'],'bounded_scope':row['bounded_scope'],'status':'bounded_controls_passed' if all(e['outcome']=='passed' for e in evidence) else 'partial_or_unavailable','evidence':evidence,'release_certified':False,'remaining':row['remaining']})
    return out


def activities_evidence(root, cases, owl_passes=()):
    root=Path(root)
    planned={r['id']:r for r in json.loads((root/'docs/specifications/core/core-manifest.json').read_text())['competency_contracts'] if r['owner']=='activities'}
    manifest=json.loads((root/'docs/specifications/core/activities-evidence-contract.json').read_text())
    rows=manifest['contracts']
    if manifest['release_ready'] is not False or len(rows)!=len(planned) or {r['id'] for r in rows}!=set(planned):
        raise ValueError('Core activities scope mismatch')
    expected=set(json.loads((root/'docs/validation/owl-pass-contract.json').read_text())['expected_pass_entries'])
    out=[]
    for row in rows:
        if any(row[k]!=planned[row['id']][k] for k in ('requirement','commitment','owner','scenario','kind','verification','expected_outcome')):
            raise ValueError('Core activities contract changes original scenario')
        if row['release_certified'] is not False or not row['bounded_scope'] or not row['python_cases'] or not row['owl_controls'] or not set(row['owl_controls'])<=expected:
            raise ValueError('Invalid activities evidence')
        evidence=[]
        for identity in row['python_cases']:
            module,sep,name=identity.partition('::')
            if not sep or module!='tests.test_core_activities' or not name:raise ValueError('Invalid activities case identity')
            evidence.append({'case':identity,'outcome':cases.get((module,name),'not_reported')})
        evidence.extend({'case':'OWL::'+c,'outcome':'passed' if c in owl_passes else 'not_reported'} for c in row['owl_controls'])
        out.append({'id':row['id'],'requirement':row['requirement'],'bounded_scope':row['bounded_scope'],'status':'bounded_controls_passed' if all(e['outcome']=='passed' for e in evidence) else 'partial_or_unavailable','evidence':evidence,'release_certified':False,'remaining':row['remaining']})
    return out


def instruments_evidence(root, cases, owl_passes=()):
    root=Path(root)
    planned={r['id']:r for r in json.loads((root/'docs/specifications/core/core-manifest.json').read_text())['competency_contracts'] if r['owner']=='financial-instruments'}
    manifest=json.loads((root/'docs/specifications/core/financial-instruments-evidence-contract.json').read_text())
    rows=manifest['contracts']
    if manifest['release_ready'] is not False or len(rows)!=len(planned) or {r['id'] for r in rows}!=set(planned):
        raise ValueError('Core instruments scope mismatch')
    expected=set(json.loads((root/'docs/validation/owl-pass-contract.json').read_text())['expected_pass_entries'])
    out=[]
    for row in rows:
        if any(row[k]!=planned[row['id']][k] for k in ('requirement','commitment','owner','scenario','kind','verification','expected_outcome')):
            raise ValueError('Core instruments contract changes original scenario')
        if row['release_certified'] is not False or not row['bounded_scope'] or not row['python_cases'] or not row['owl_controls'] or not set(row['owl_controls'])<=expected:
            raise ValueError('Invalid instruments evidence')
        evidence=[]
        for identity in row['python_cases']:
            module,sep,name=identity.partition('::')
            if not sep or module!='tests.test_core_instruments' or not name:raise ValueError('Invalid instruments case identity')
            evidence.append({'case':identity,'outcome':cases.get((module,name),'not_reported')})
        evidence.extend({'case':'OWL::'+c,'outcome':'passed' if c in owl_passes else 'not_reported'} for c in row['owl_controls'])
        out.append({'id':row['id'],'requirement':row['requirement'],'bounded_scope':row['bounded_scope'],'status':'bounded_controls_passed' if all(e['outcome']=='passed' for e in evidence) else 'partial_or_unavailable','evidence':evidence,'release_certified':False,'remaining':row['remaining']})
    return out


def measurement_evidence(root, cases, owl_passes=()):
    root=Path(root)
    planned={r['id']:r for r in json.loads((root/'docs/specifications/core/core-manifest.json').read_text())['competency_contracts'] if r['owner']=='measurement'}
    manifest=json.loads((root/'docs/specifications/core/measurement-evidence-contract.json').read_text())
    rows=manifest['contracts']
    if manifest['release_ready'] is not False or len(rows)!=len(planned) or {r['id'] for r in rows}!=set(planned):
        raise ValueError('Core measurement scope mismatch')
    expected=set(json.loads((root/'docs/validation/owl-pass-contract.json').read_text())['expected_pass_entries'])
    out=[]
    for row in rows:
        if any(row[k]!=planned[row['id']][k] for k in ('requirement','commitment','owner','scenario','kind','verification','expected_outcome')):
            raise ValueError('Core measurement contract changes original scenario')
        if row['release_certified'] is not False or not row['bounded_scope'] or not row['python_cases'] or not row['owl_controls'] or not set(row['owl_controls'])<=expected:
            raise ValueError('Invalid measurement evidence')
        evidence=[]
        for identity in row['python_cases']:
            module,sep,name=identity.partition('::')
            if not sep or module!='tests.test_core_measurement' or not name:raise ValueError('Invalid measurement case identity')
            evidence.append({'case':identity,'outcome':cases.get((module,name),'not_reported')})
        evidence.extend({'case':'OWL::'+c,'outcome':'passed' if c in owl_passes else 'not_reported'} for c in row['owl_controls'])
        out.append({'id':row['id'],'requirement':row['requirement'],'bounded_scope':row['bounded_scope'],'status':'bounded_controls_passed' if all(e['outcome']=='passed' for e in evidence) else 'partial_or_unavailable','evidence':evidence,'release_certified':False,'remaining':row['remaining']})
    return out


def decisions_evidence(root, cases, owl_passes=()):
    root=Path(root)
    planned={r['id']:r for r in json.loads((root/'docs/specifications/core/core-manifest.json').read_text())['competency_contracts'] if r['owner']=='decisions'}
    manifest=json.loads((root/'docs/specifications/core/decisions-evidence-contract.json').read_text())
    rows=manifest['contracts']
    if manifest['release_ready'] is not False or len(rows)!=len(planned) or {r['id'] for r in rows}!=set(planned):
        raise ValueError('Core decisions scope mismatch')
    expected=set(json.loads((root/'docs/validation/owl-pass-contract.json').read_text())['expected_pass_entries'])
    out=[]
    for row in rows:
        if any(row[k]!=planned[row['id']][k] for k in ('requirement','commitment','owner','scenario','kind','verification','expected_outcome')):
            raise ValueError('Core decisions contract changes original scenario')
        if row['release_certified'] is not False or not row['bounded_scope'] or not row['python_cases'] or not row['owl_controls'] or not set(row['owl_controls'])<=expected:
            raise ValueError('Invalid decisions evidence')
        evidence=[]
        for identity in row['python_cases']:
            module,sep,name=identity.partition('::')
            if not sep or module!='tests.test_core_decisions' or not name:raise ValueError('Invalid decisions case identity')
            evidence.append({'case':identity,'outcome':cases.get((module,name),'not_reported')})
        evidence.extend({'case':'OWL::'+c,'outcome':'passed' if c in owl_passes else 'not_reported'} for c in row['owl_controls'])
        out.append({'id':row['id'],'requirement':row['requirement'],'bounded_scope':row['bounded_scope'],'status':'bounded_controls_passed' if all(e['outcome']=='passed' for e in evidence) else 'partial_or_unavailable','evidence':evidence,'release_certified':False,'remaining':row['remaining']})
    return out


def _require_summary(ok, message):
    if not ok:
        raise ValueError(message)

def requirement_summary(root, contracts):
    """Reconcile exactly 20 original requirements with their 40 child contracts."""
    manifest=json.loads((Path(root)/'docs/specifications/core/core-manifest.json').read_text())
    planned={r['id']:r for r in manifest['competency_contracts']}
    actual={r['id']:r for r in contracts}
    _require_summary(len(planned)==40 and len(contracts)==len(actual)==40 and set(planned)==set(actual), 'Core competency inventory mismatch')
    out=[]; covered=[]
    for row in manifest['requirements']:
        ids=row['acceptance']; covered.extend(ids)
        _require_summary(ids and all(planned[i]['requirement']==row['id']==actual[i]['requirement'] for i in ids), 'Core requirement mapping mismatch')
        _require_summary(all(actual[i]['release_certified'] is False for i in ids), 'Unexpected release certification')
        _require_summary(all(actual[i]['status'] in ('bounded_controls_passed','partial_or_unavailable') for i in ids), 'Invalid child status')
        out.append({'id':row['id'],'contracts':ids,'parent_requirements':row['parent_requirements'],
                    'status':'bounded_controls_passed' if all(actual[i]['status']=='bounded_controls_passed' for i in ids) else 'partial_or_unavailable',
                    'release_certified':False})
    _require_summary(len(out)==len({r['id'] for r in out})==20 and len(covered)==len(set(covered))==40 and set(covered)==set(planned),'Incomplete requirement mapping')
    return out
