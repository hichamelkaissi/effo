from scripts.release_inventory import foundation_paths
"""Active development candidate integrity, not release authorisation."""
import json
from hashlib import sha256
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes
from rdflib import Graph, URIRef, RDF, RDFS, OWL
from scripts.dependency_lock import verify
from scripts.stage_annotation_candidate import stage
from alpha10_fixture import historical_root

ROOT = Path(__file__).resolve().parents[1]


def test_alpha11_exact_staged_bytes(tmp_path):
    source = historical_root(ROOT, tmp_path/'source')
    destination = tmp_path/'candidate'
    regenerated = stage(source, destination)
    manifest = ROOT/'docs/validation/alpha11-candidate-manifest.json'
    approval = json.loads((ROOT/'docs/specifications/maintainer-approval-draft.json').read_text())
    assert sha256(manifest.read_bytes()).hexdigest() == approval['candidate_manifest_sha256']
    assert regenerated == json.loads(manifest.read_text())
    assert verify(ROOT)['modules'] == regenerated['closure']['modules']
    for entry in regenerated['closure']['modules'].values():
        assert historical_bytes(ROOT, entry['path']) == (destination/entry['path']).read_bytes()


def test_alpha11_controlled_individual_annotation_ownership():
    graphs = {p.stem: Graph().parse(p) for p in foundation_paths(ROOT)}
    registry = json.loads((ROOT/'registry/controlled-individuals-candidate.json').read_text())
    rows = registry['individuals']
    actual = {s: name for name,g in graphs.items() for s,t in g.subject_objects(RDF.type)
              if isinstance(s,URIRef) and str(s).startswith('https://w3id.org/effo/')
              and (t==OWL.NamedIndividual or str(t).startswith('https://w3id.org/effo/'))}
    assert len(rows)==len(actual)==109
    assert {URIRef(r['iri']):r['owning_module'] for r in rows}==actual
    for row in rows:
        term=URIRef(row['iri']); graph=graphs[row['owning_module']]
        assert row['label'] in {str(x) for x in graph.objects(term,RDFS.label)}
        assert row['definition'] in {str(x) for x in graph.objects(term,RDFS.comment)}
        if row['new_declaration']:
            assert (term,RDF.type,OWL.NamedIndividual) in graph


def test_alpha11_approval_not_inferred():
    approval = json.loads((ROOT/'docs/specifications/maintainer-approval-draft.json').read_text())
    for path,digest in approval['reviewed_input_sha256'].items():
        assert sha256(historical_bytes(ROOT, path)).hexdigest()==digest
    assert approval['approved_by'] is None and approval['approved_at'] is None
    assert not approval['release_ready']
    assert all(row['status'] in ('pending','blocked') for row in approval['decisions'])
