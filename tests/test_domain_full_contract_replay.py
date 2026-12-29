"""Replay existing independently specified full-record contracts after migration."""
import pytest
from rdflib import Dataset, Graph, RDF, SH
from pyshacl import validate
from scripts import active_constraint_profiles as profiles
from scripts import effo_migrate as migration
from test_shacl_contracts import CONTRACTS, parse_data

def migrate_view(data):
    dataset = Dataset()
    active = migration.graph_at(dataset, migration.DEFAULT)
    active += data
    migration.migrate_workbook(dataset, preserve_exact_roles=True)
    return profiles.exact_role_view(active)

def outcomes(data, shapes):
    ok, report, text = validate(data, shacl_graph=shapes, inference="none", advanced=True)
    signatures = {(report.value(r, SH.focusNode), report.value(r, SH.sourceConstraintComponent),
                   report.value(r, SH.resultPath))
                  for r in report.subjects(RDF.type, SH.ValidationResult)}
    return bool(ok), signatures, text

@pytest.mark.parametrize("name", sorted(CONTRACTS))
@pytest.mark.parametrize("invalid", [False, True])
def test_full_record_migration_equivalence(name, invalid):
    case = CONTRACTS[name]
    shapes = Graph().parse(profiles.ROOT / "constraints" / case.shapes)
    profiles.bind_query_prefixes(shapes)
    data = parse_data(case.valid)
    if invalid:
        data -= parse_data(case.removed)
        data += parse_data(case.added)
    before, original_results, original_report = outcomes(data, shapes)
    after, migrated_results, migrated_report = outcomes(migrate_view(data), shapes)
    assert before == (not invalid), original_report
    assert after == before, migrated_report
    assert migrated_results == original_results
    if invalid:
        assert any(str(focus) == str(case.focus) and component == case.component
                   for focus, component, path in migrated_results), migrated_report
