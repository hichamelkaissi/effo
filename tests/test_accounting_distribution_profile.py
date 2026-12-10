"""Standalone accounting import scope and provenance non-promotion controls."""
from hashlib import sha256
import json
from pathlib import Path
import shutil

import pytest
from rdflib import Graph, OWL, RDF, RDFS, URIRef

from scripts.check_accounting_distribution_profile import check, LOCK, ROOT, ENTRY, ACCOUNTING_MODULE


@pytest.fixture
def standalone_copy(tmp_path):
    contract = json.loads((ROOT / LOCK).read_text(encoding='utf-8'))
    files = [*contract['expected_local_import_closure_paths'],
             contract['historical_phase9_profile_path'], LOCK]
    for name in files:
        src = ROOT / name
        dst = tmp_path / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    return tmp_path


def test_standalone_accounting_distribution_exact_scope():
    result = check()
    assert result == {
        'root': ENTRY,
        'closure_documents': 23,
        'accounting_documents': 8,
        'historical_phase9_preserved': True,
        'release_certified': False,
    }


def test_standalone_import_only_no_world_fact_projection():
    profile = Graph().parse(ROOT/'ontology/profiles/effo-accounting.ttl', format='turtle')
    entry = URIRef(ENTRY)
    assert set(profile.objects(entry, OWL.imports)) == {URIRef(ACCOUNTING_MODULE)}
    assert not list(profile.triples((None, OWL.sameAs, None)))
    assert not list(profile.triples((None, OWL.equivalentClass, None)))
    assert not list(profile.triples((None, OWL.equivalentProperty, None)))
    assert not list(profile.triples((None, RDFS.subClassOf, None)))
    assert not list(profile.triples((None, RDF.type, OWL.Class)))


def test_standalone_copy_can_be_validated_independently(standalone_copy):
    assert check(standalone_copy)['closure_documents'] == 23


def test_profile_byte_tampering_rejected(standalone_copy):
    profile = standalone_copy/'ontology/profiles/effo-accounting.ttl'
    profile.write_text(profile.read_text()+'\n# bytes changed\n', encoding='utf-8')
    with pytest.raises(ValueError, match='changed profile bytes'):
        check(standalone_copy)


def test_profile_assertion_cannot_hide_behind_updated_hash(standalone_copy):
    profile = standalone_copy/'ontology/profiles/effo-accounting.ttl'
    g = Graph().parse(profile, format='turtle')
    g.add((URIRef('urn:effo:claim'), OWL.sameAs, URIRef('urn:effo:actual')))
    g.serialize(profile, format='turtle')
    contract = standalone_copy / LOCK
    row = json.loads(contract.read_text())
    row['sha256'] = sha256(profile.read_bytes()).hexdigest()
    contract.write_text(json.dumps(row), encoding='utf-8')
    with pytest.raises(ValueError, match='additional semantic axioms'):
        check(standalone_copy)


def test_importing_other_specialist_is_rejected(standalone_copy):
    source = standalone_copy/'ontology/domains/accounting/accounting-digital-interoperability.ttl'
    g = Graph().parse(source, format='turtle')
    ontology = next(g.subjects(RDF.type, OWL.Ontology))
    macro = URIRef('urn:effo:synthetic:macro')
    g.add((ontology, OWL.imports, macro))
    g.serialize(source, format='turtle')
    # Ensure this is an actual local module, not merely an unresolved IRI.
    path = standalone_copy/'ontology/domains/macroeconomics/synthetic.ttl'
    path.parent.mkdir(parents=True, exist_ok=True)
    mg = Graph()
    mg.add((macro, RDF.type, OWL.Ontology))
    mg.add((macro, OWL.versionIRI, URIRef(str(macro)+'/v1')))
    mg.serialize(path, format='turtle')
    with pytest.raises(ValueError, match='accounting import closure differs'):
        check(standalone_copy)


def test_missing_local_import_is_rejected(standalone_copy):
    (standalone_copy/'ontology/core/agents.ttl').unlink()
    with pytest.raises(ValueError, match='unresolved local import'):
        check(standalone_copy)


def test_historical_phase9_bytes_remain_unchanged(standalone_copy):
    old = standalone_copy/'ontology/profiles/effo-accounting-phase9-closure.ttl'
    old.write_text(old.read_text()+'\n# historical alteration\n', encoding='utf-8')
    with pytest.raises(ValueError, match='historical Phase 9 profile changed'):
        check(standalone_copy)


def test_historical_owl_evidence_contract_not_weakened():
    contract = json.loads((ROOT/'docs/validation/owl-pass-contract.json').read_text())
    assert 'S0: exactly one specialised import-chain head' in contract['expected_pass_entries']
    assert 'S1: complete 55-module specialised import closure' in contract['expected_pass_entries']
    assert len([x for x in contract['expected_pass_entries'] if x.startswith('S1: complete')]) == 1
    assert 'S3: specialised ontology consistency' in contract['expected_pass_entries']
    assert 'S4: specialised named-class satisfiability' in contract['expected_pass_entries']
