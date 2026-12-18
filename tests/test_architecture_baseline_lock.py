"""Architecture v1: regression guards with deliberately introduced faults.

No pySHACL fallback is used here: these checks protect structure and governance.
The independent SHACL/HermiT/epistemic test suites remain authoritative for
reasoning behaviour.
"""
import json
import shutil
from pathlib import Path

import pytest
from rdflib import Graph, OWL, RDF, RDFS, Namespace

from scripts.check_architecture_baseline import validate

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
LOCK = 'docs/validation/architecture-baseline-lock-v2.json'


def test_baseline_is_valid_and_preserves_all_legacy_ontology_files():
    result = validate(ROOT)
    assert result['errors'] == [], '\n'.join(result['errors'])
    assert result['architecture_version'] == '1.1.0'
    assert result['frozen_historical_owl_modules'] == 40
    assert result['current_owl_modules'] >= 38
    assert result['rationalisation_decisions'] == 10
    assert result['opt_in_benchmark_profiles'] == 3


def test_all_review_candidates_have_a_final_non_destructive_decision():
    candidates = json.loads((ROOT / 'registry/governance/model-vocabulary-alignment.json').read_text())
    closed = json.loads((ROOT / 'registry/governance/architecture-rationalisation-decisions-v1.json').read_text())
    records = closed['decisions']
    assert len(records) == len(candidates['review_candidates']) == 10
    assert {x['term'] for x in records} == {x['term'] for x in candidates['review_candidates']}
    assert {x['legacy_iri_action'] for x in records} == {'preserve'}
    assert {x['equivalence_asserted'] for x in records} == {False}
    assert all(x['competency_question'] and x['reason'] for x in records)
    assert {x['term'] for x in records if x['decision'] == 'already-subclassed'} == {
        'MacroeconomicModelCase', 'MicroeconomicModelSpecification'}


def test_optional_mapping_is_not_a_source_of_theorem_or_truth_entailments():
    bridge = Graph().parse(ROOT / 'mappings/optional-model-vocabulary-alignment.ttl', format='turtle')
    assert not list(bridge.triples((None, OWL.equivalentClass, None)))
    assert not list(bridge.triples((None, OWL.equivalentProperty, None)))
    assert not list(bridge.triples((None, OWL.sameAs, None)))
    assert (E.macroeconomicModelCaseFamily, RDFS.subPropertyOf, E.memberOfFamily) not in bridge
    assert (E.GameEquilibriumCandidate, RDFS.subClassOf, E.ModelEquilibriumSolution) not in bridge
    assert (E.GuardianInferenceWarrant, RDFS.subClassOf, E.AssertionRecord) not in bridge


@pytest.fixture
def isolated_baseline(tmp_path):
    """Copy exactly the source files used by the architecture checker."""
    spec = json.loads((ROOT / LOCK).read_text())
    files = {
        LOCK, spec['historical_profile_lock']['path'],
        'ontology/foundations/context.ttl',
        'constraints/domains/macroeconomics/macroeconomic-models.ttl',
        'constraints/domains/macroeconomics/macroeconomic-model-evolution.ttl',
        'constraints/extensions/epistemology/epistemic-guardian.ttl',
        'registry/governance/model-vocabulary-alignment.json',
        'registry/governance/architecture-rationalisation-decisions-v1.json',
        'registry/governance/locked-specialised-domain-roadmap.json',
        'mappings/optional-model-vocabulary-alignment.ttl',
        *spec['protected_governance_assets'],
        *spec['baseline']['historic_ontology_sha256'],
    }
    for item in spec['opt_in_benchmarks']:
        files.add(item['default_shapes'])
        files.add(item['benchmark_shapes'])
    for rel in sorted(files):
        destination = tmp_path / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, destination)
    assert validate(tmp_path)['errors'] == []
    return tmp_path


def test_new_unclassified_model_module_is_allowed(isolated_baseline):
    novel = isolated_baseline / 'ontology/domains/financial-innovation/novel-model.ttl'
    novel.parent.mkdir(parents=True, exist_ok=True)
    novel.write_text('''@prefix owl: <http://www.w3.org/2002/07/owl#> .
<https://w3id.org/effo/ontology/domains/financial-innovation/novel-model>
  a owl:Ontology ;
  owl:versionIRI <https://w3id.org/effo/ontology/domains/financial-innovation/novel-model/0.1.0> .
''')
    result = validate(isolated_baseline)
    assert result['errors'] == []
    assert result['current_owl_modules'] == 41
    assert result['frozen_historical_owl_modules'] == 40


def test_an_old_module_cannot_be_silently_edited(isolated_baseline):
    path = isolated_baseline / 'ontology/foundations/context.ttl'
    path.write_text(path.read_text() + '\n# unauthorised historical change\n')
    errors = validate(isolated_baseline)['errors']
    assert any('Historical OWL module modified: ontology/foundations/context.ttl' in error for error in errors)


def test_new_module_cannot_reuse_an_existing_ontology_iri(isolated_baseline):
    old = Graph().parse(isolated_baseline / 'ontology/foundations/context.ttl', format='turtle')
    name = next(old.subjects(RDF.type, OWL.Ontology))
    file = isolated_baseline / 'ontology/domains/new/duplicate-identity.ttl'
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(f'<{name}> a <{OWL.Ontology}> .\n')
    assert any('Duplicate ontology IRI' in error for error in validate(isolated_baseline)['errors'])


def test_optional_bridge_cannot_acquire_unreviewed_equivalences(isolated_baseline):
    path = isolated_baseline / 'mappings/optional-model-vocabulary-alignment.ttl'
    path.write_text('@prefix owl: <http://www.w3.org/2002/07/owl#> .\n' + path.read_text()
                    + '\ne:GameEquilibriumCandidate owl:equivalentClass e:ModelEquilibriumSolution .\n')
    errors = validate(isolated_baseline)['errors']
    assert any('Governance asset changed' in error for error in errors)
    assert any('unreviewed' in error.lower() or 'Unreviewed' in error for error in errors)


def test_benchmark_completeness_cannot_leak_into_general_constraints(isolated_baseline):
    file = isolated_baseline / 'constraints/domains/macroeconomics/solow-swan-growth.ttl'
    old = 'sh:path e:solowProduction ; sh:class e:SolowProductionFunction'
    assert old in file.read_text()
    file.write_text(file.read_text().replace(old, old + ' ; sh:minCount 1', 1))
    errors = validate(isolated_baseline)['errors']
    assert any('Benchmark-only completeness leaked' in error for error in errors)


def test_guardian_adoption_guard_cannot_disappear_without_review(isolated_baseline):
    file = isolated_baseline / 'constraints/extensions/epistemology/epistemic-guardian.ttl'
    old = 'guardianDispositionWarrant'
    assert old in file.read_text()
    file.write_text(file.read_text().replace(old, 'guardedRelationRemoved', 1))
    errors = validate(isolated_baseline)['errors']
    assert any('Guardian validation guard missing/incomplete' in error for error in errors)


def test_governance_decisions_cannot_be_weakened_without_versioning(isolated_baseline):
    file = isolated_baseline / 'registry/governance/architecture-rationalisation-decisions-v1.json'
    register = json.loads(file.read_text())
    register['decisions'][0]['equivalence_asserted'] = True
    file.write_text(json.dumps(register))
    errors = validate(isolated_baseline)['errors']
    assert any('Governance asset changed' in error for error in errors)
    assert any('Unsupported deletion or equivalence' in error for error in errors)


def test_fourteen_domain_workstreams_are_locked_but_not_a_closed_theory_taxonomy():
    roadmap = json.loads((ROOT / 'registry/governance/locked-specialised-domain-roadmap.json').read_text())
    assert roadmap['status'] == 'scope-locked'
    assert len(roadmap['workstreams']) == 14
    assert [item['priority'] for item in roadmap['workstreams']] == list(range(1, 15))
    assert roadmap['workstreams'][0]['status'] == 'initial-implementation'
    assert any(item['id'] == 'derivatives' for item in roadmap['workstreams'])
    assert 'not a closed ontology taxonomy' in roadmap['rules']['scope']


def test_roadmap_progress_status_can_change_without_architecture_migration(isolated_baseline):
    file = isolated_baseline / 'registry/governance/locked-specialised-domain-roadmap.json'
    roadmap = json.loads(file.read_text())
    roadmap['workstreams'][1]['status'] = 'in-development'
    roadmap['workstreams'][1]['coverage'] += '; novel compatible finance models'
    file.write_text(json.dumps(roadmap))
    assert validate(isolated_baseline)['errors'] == []


def test_roadmap_identities_cannot_be_silently_reordered(isolated_baseline):
    file = isolated_baseline / 'registry/governance/locked-specialised-domain-roadmap.json'
    roadmap = json.loads(file.read_text())
    roadmap['workstreams'][1]['id'] = 'unapproved-replacement'
    file.write_text(json.dumps(roadmap))
    assert any('roadmap identities/order changed' in error
               for error in validate(isolated_baseline)['errors'])
