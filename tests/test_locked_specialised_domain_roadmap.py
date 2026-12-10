"""The committed fourteen-workstream roadmap is a governance record, not a closed OWL taxonomy."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXPECTED=['accounting-financial-reporting','corporate-finance','banking-financial-intermediation',
'financial-instruments-markets','fixed-income-credit','derivatives','asset-pricing-portfolio-theory',
'risk-management','market-microstructure','financial-institutions-regulation',
'insurance-pensions','payments-financial-infrastructure','international-finance','public-economics-fiscal-policy']

def test_committed_workstream_scope_and_order():
    obj=json.loads((ROOT/'registry/governance/locked-specialised-domain-roadmap.json').read_text())
    entries=obj['workstreams'];assert obj['status']=='scope-locked'
    assert [v['id'] for v in entries]==EXPECTED
    assert [v['priority'] for v in entries]==list(range(1,15))
    assert all(v['coverage'] and v['name'] for v in entries)
    assert entries[0]['status']=='initial-implementation'
    assert all(v['status']=='planned' for v in entries[1:])

def test_roadmap_does_not_impose_closed_model_enumeration():
    text=(ROOT/'docs/roadmap/locked-specialised-domains.md').read_text()
    for label in ('FIBO','IFRS','XBRL','model','competency'):
        assert label in text
    assert 'new workstreams' in text.lower()
