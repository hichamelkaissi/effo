"""Verify a smaller Guardian export without changing historical OWL or evidence.

Every test executes in strict CI; no conditional skips or historical pass reuse.
"""
import json
from hashlib import sha256
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph

import pytest
from rdflib import Graph, OWL, RDF, RDFS, URIRef
from rdflib.compare import isomorphic

from scripts.build_guardian_focused_distribution import (
    ROOT, LOCK, SOURCE, OUTPUT_NAME, MANIFEST_NAME,
    ORIGINAL_IRI, ORIGINAL_IMPORT, EXPORT_IRI, EXPORT_VERSION,
    REQUIRED_IMPORTS, REQUIRED_PATHS, build, plan, verify,
)

BASE = 'https://w3id.org/effo/'


def _module(root, path, iri, imports=(), classes=()):
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    prefixes = ('@prefix e: <https://w3id.org/effo/> .\n'
                '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n'
                '@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n')
    header = (f'<{iri}> a owl:Ontology ;\n'
              f' owl:versionIRI <{iri}/v1>')
    for dependency in imports:
        header += f' ;\n owl:imports <{dependency}>'
    header += ' .\n'
    vocab = '\n'.join(f'e:{name} a owl:Class .' for name in classes)
    p.write_text(prefixes + '\n' + header + '\n' + vocab + '\n', encoding='utf-8')
    return p


def _synthetic_root(root):
    foundation = {
        'entity': ((), ('InformationContent',)),
        'relation': ((BASE+'ontology/entity',), ()),
        'epistemology': ((BASE+'ontology/relation',), ('Proposition', 'AssertionRecord')),
        'context': ((BASE+'ontology/epistemology',),
                    ('SourceVersion', 'EvidenceItem', 'AssessmentMethod')),
    }
    paths = []
    for name, (imports, classes) in foundation.items():
        paths.append(_module(root, f'ontology/foundations/{name}.ttl',
                             BASE + 'ontology/' + name, imports, classes))
    paths.append(_module(root, 'ontology/effo.ttl', BASE+'ontology/effo',
                         (BASE+'ontology/context',)))
    paths.append(_module(root, 'ontology/core/agents.ttl', BASE+'ontology/core/agents',
                         (BASE+'ontology/effo',), ('EconomicAgent',)))
    paths.append(_module(root, 'ontology/extensions/epistemology/epistemic-evaluation.ttl',
                         BASE+'ontology/epistemic-evaluation',
                         (BASE+'ontology/epistemology',),
                         ('EpistemicEvaluationContext', 'DefeaterAssessment')))
    assert {p.relative_to(root).as_posix() for p in paths} == REQUIRED_PATHS
    guardian = root / SOURCE
    guardian.parent.mkdir(parents=True, exist_ok=True)
    guardian.write_text(
        '@prefix e: <https://w3id.org/effo/> .\n'
        '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n'
        '@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n\n'
        f'<{ORIGINAL_IRI}> a owl:Ontology ;\n'
        f'  owl:versionIRI <{ORIGINAL_IRI}/0.1.0-alpha.1> ;\n'
        f'  owl:imports <{ORIGINAL_IMPORT}> ;\n'
        '  rdfs:label "Original Guardian"@en ;\n'
        '  rdfs:comment "Source record does not assert truth."@en .\n\n'
        'e:GuardianInferenceWarrant a owl:Class ;\n'
        '  rdfs:subClassOf e:InformationContent .\n'
        'e:guardianWarrantContext a owl:ObjectProperty ;\n'
        '  rdfs:domain e:GuardianInferenceWarrant ;\n'
        '  rdfs:range e:EpistemicEvaluationContext .\n'
        'e:guardianWarrantPremise a owl:ObjectProperty ;\n'
        '  rdfs:domain e:GuardianInferenceWarrant ;\n'
        '  rdfs:range e:Proposition .\n'
        'e:guardianAuthSource a owl:ObjectProperty ;\n'
        '  rdfs:range e:SourceVersion .\n',
        encoding='utf-8',
    )
    paths.append(guardian)
    modules = {}
    for p in paths:
        g = Graph().parse(p, format='turtle')
        iri = next(g.subjects(RDF.type, OWL.Ontology))
        modules[str(iri)] = {
            'path': p.relative_to(root).as_posix(),
            'version': str(g.value(iri, OWL.versionIRI)),
            'sha256': sha256(p.read_bytes()).hexdigest(),
            'imports': sorted(str(x) for x in g.objects(iri, OWL.imports)),
        }
    path = root / LOCK
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({'modules': modules}, indent=2), encoding='utf-8')
    return root


def _root(tmp_path):
    # In the actual repository use the real, 34-document historical lock and
    # canonical source. Synthetic mini-fixtures allow execution in isolation.
    return ROOT if (ROOT / SOURCE).is_file() and (ROOT / LOCK).is_file() else _synthetic_root(tmp_path/'source')


def test_focused_export_matches_byte_locked_guardian_and_has_eight_documents(tmp_path):
    root = _root(tmp_path)
    before = (root / SOURCE).read_bytes()
    export = build(tmp_path/'export', root)
    assert (root / SOURCE).read_bytes() == before
    assert export['closure_document_count_including_export'] == 8
    assert set(x['path'] for x in export['import_closure'].values()) == REQUIRED_PATHS
    assert export['historical_source_sha256'] == sha256(historical_bytes(root, SOURCE)).hexdigest()
    assert export['release_ready'] is False
    assert export['assertions_accepted_as_true'] is False
    assert export['previous_test_results_reused'] is False
    assert verify(tmp_path/'export', root) == export


def test_focused_export_uses_only_reviewed_imports_and_distinct_ontology_iri(tmp_path):
    root = _root(tmp_path)
    build(tmp_path/'export', root)
    g = Graph().parse(tmp_path/'export'/OUTPUT_NAME, format='turtle')
    export = URIRef(EXPORT_IRI)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {export}
    assert set(map(str, g.objects(export, OWL.imports))) == set(REQUIRED_IMPORTS)
    assert set(g.objects(export, OWL.versionIRI)) == {URIRef(EXPORT_VERSION)}
    assert ORIGINAL_IRI != EXPORT_IRI
    assert ORIGINAL_IMPORT not in set(map(str, g.objects(export, OWL.imports)))
    assert not any(g.triples((None, OWL.sameAs, None)))
    assert not any(g.triples((None, OWL.equivalentClass, None)))
    assert not any(g.triples((None, OWL.equivalentProperty, None)))


def test_focused_export_keeps_every_source_vocabulary_axiom(tmp_path):
    root = _root(tmp_path)
    build(tmp_path/'export', root)
    from scripts.build_guardian_focused_distribution import _ontology_metadata
    original = historical_graph(root, SOURCE)
    derived = Graph().parse(tmp_path/'export'/OUTPUT_NAME, format='turtle')
    a = original - _ontology_metadata(original, URIRef(ORIGINAL_IRI))
    b = derived - _ontology_metadata(derived, URIRef(EXPORT_IRI))
    assert isomorphic(a, b)
    assert len(a) > 0


def test_focused_export_is_byte_deterministic(tmp_path):
    root = _root(tmp_path)
    build(tmp_path/'one', root)
    build(tmp_path/'two', root)
    for name in (OUTPUT_NAME, MANIFEST_NAME):
        assert (tmp_path/'one'/name).read_bytes() == (tmp_path/'two'/name).read_bytes()


def test_focused_export_rejects_modified_historical_guardian(tmp_path):
    root = _synthetic_root(tmp_path/'synthetic')
    path = root / SOURCE
    path.write_text(path.read_text(encoding='utf-8') + '\n# tampered\n', encoding='utf-8')
    with pytest.raises(ValueError, match='fingerprint mismatch'):
        plan(root)


def test_focused_export_rejects_modified_locked_dependency(tmp_path):
    root = _synthetic_root(tmp_path/'synthetic')
    path = root / 'ontology/core/agents.ttl'
    path.write_text(path.read_text(encoding='utf-8') + '\n# changed\n', encoding='utf-8')
    with pytest.raises(ValueError, match='fingerprint mismatch'):
        plan(root)


def test_focused_export_rejects_new_unreviewed_dependency(tmp_path):
    root = _synthetic_root(tmp_path/'synthetic')
    path = root / 'ontology/core/agents.ttl'
    content = path.read_text(encoding='utf-8')
    content = content.replace('owl:imports <https://w3id.org/effo/ontology/effo>',
                              'owl:imports <https://w3id.org/effo/ontology/domains/unknown>')
    path.write_text(content, encoding='utf-8')
    lock = root / LOCK
    obj = json.loads(lock.read_text(encoding='utf-8'))
    key = BASE + 'ontology/core/agents'
    obj['modules'][key]['sha256'] = sha256(path.read_bytes()).hexdigest()
    obj['modules'][key]['imports'] = [BASE+'ontology/domains/unknown']
    lock.write_text(json.dumps(obj), encoding='utf-8')
    with pytest.raises(ValueError, match='Unreviewed Guardian focused dependency'):
        plan(root)


def test_focused_export_rejects_missing_required_class_even_if_relocked(tmp_path):
    root = _synthetic_root(tmp_path/'synthetic')
    path = root / 'ontology/core/agents.ttl'
    path.write_text(path.read_text(encoding='utf-8').replace(
        'e:EconomicAgent a owl:Class .', ''), encoding='utf-8')
    guardian = root / SOURCE
    guardian.write_text(guardian.read_text(encoding='utf-8') +
                        '\ne:guardianReliantAgent a owl:ObjectProperty ; rdfs:range e:EconomicAgent .\n',
                        encoding='utf-8')
    obj = json.loads((root/LOCK).read_text(encoding='utf-8'))
    obj['modules'][BASE+'ontology/core/agents']['sha256'] = sha256(path.read_bytes()).hexdigest()
    obj['modules'][ORIGINAL_IRI]['sha256'] = sha256(guardian.read_bytes()).hexdigest()
    (root/LOCK).write_text(json.dumps(obj), encoding='utf-8')
    with pytest.raises(ValueError, match='lacks a required declaration'):
        plan(root)


def test_focused_export_detects_tampered_materialisation(tmp_path):
    root = _root(tmp_path)
    folder = tmp_path/'export'
    build(folder, root)
    path = folder / OUTPUT_NAME
    path.write_text(path.read_text(encoding='utf-8') + '\n# corrupted\n', encoding='utf-8')
    with pytest.raises(ValueError, match='does not match locked current sources'):
        verify(folder, root)


def test_focused_export_never_writes_inside_canonical_ontology(tmp_path):
    root = _synthetic_root(tmp_path/'synthetic')
    with pytest.raises(ValueError, match='cannot overwrite canonical ontology'):
        build(root/'ontology'/'profiles', root)
