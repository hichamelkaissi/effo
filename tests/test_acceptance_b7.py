"""B7: bounded child contracts, integrated QA-10 and candidate isolation."""
import json
from pathlib import Path
import pytest
from rdflib import Graph, Literal, OWL, RDF, RDFS, URIRef, XSD
from rdflib.compare import isomorphic
from scripts.dependency_lock import verify, HISTORICAL_LOCK
from alpha10_fixture import historical_root
from scripts.stage_annotation_candidate import stage
from scripts.validate_expressions import E, Invalid, validate as expressions
from scripts.validate_provenance import validate as provenance, ProvenanceError
from test_remediation_d2 import source, run, F, P, T, registry
from test_expressions import setup_data
ROOT=Path(__file__).resolve().parents[1]


def test_b7_mixed_child_inventory():
    scope=json.loads((ROOT/'docs/specifications/scope_decisions.json').read_text())
    manifest=json.loads((ROOT/'docs/specifications/mixed-child-contracts.json').read_text())
    rows=manifest['children']; original=scope['mixed_question_child_plans']
    assert len(rows)==len({r['id'] for r in rows})==26
    fields=lambda r:(r['id'],r['parent'],r['profile'],r['requirements'])
    assert list(map(fields,rows))==list(map(fields,original))
    assert manifest['scope_status']==scope['status']
    assert len({r['test_case'] for r in rows if r['profile']=='F'})==13
    for r in rows:
        assert r['release_certified'] is False and r['residual']
        if r['profile']=='F':
            assert all(r[k] for k in ('test_case','fixture','expected','comparison','entailment_regime'))
            assert r['contract_status']=='executable_bounded_partial'
        else:
            assert r['contract_status']=='later_stage_draft' and r['deferral_rationales']
            assert {d['requirement'] for d in r['deferral_rationales']}==set(r['requirements'])


def test_b7_annotation_candidate(tmp_path):
    source_root=historical_root(ROOT,tmp_path/'source'); old=verify(source_root,lock_path=HISTORICAL_LOCK); out=tmp_path/'candidate'; result=stage(source_root,out)
    assert verify(source_root,lock_path=HISTORICAL_LOCK)==old and not result['release_ready']
    assert result['controlled_individual_count']==109
    assert len(result['closure']['modules'])==5
    assert result['added_triples_excluding_version_replacement']==178
    for identifier,entry in old['modules'].items():
        original=Graph().parse(source_root/entry['path']); candidate=Graph().parse(out/entry['path'])
        new=result['closure']['modules'][identifier]
        assert new['version'].endswith('0.1.0-alpha.11') and new['sha256']!=entry['sha256']
        assert new['imports']==entry['imports']
        # Ignore only expected annotations, new named-individual declarations and version metadata.
        for s,p,o in list(candidate):
            if (s,p,o) not in original and (p in (RDFS.label,RDFS.comment,OWL.versionIRI) or (p,o)==(RDF.type,OWL.NamedIndividual)):
                candidate.remove((s,p,o))
        original.remove((URIRef(identifier),OWL.versionIRI,None))
        assert isomorphic(candidate,original)
    for r in json.loads((ROOT/'registry/controlled-individuals-candidate.json').read_text())['individuals']:
        path=next(v['path'] for v in old['modules'].values() if Path(v['path']).stem==r['owning_module'])
        g=Graph().parse(out/path); term=URIRef(r['iri'])
        assert list(g.objects(term,RDFS.label)) and list(g.objects(term,RDFS.comment))
        if r['new_declaration']: assert (term,RDF.type,OWL.NamedIndividual) in g


def test_b7_candidate_refuses_production_path():
    with pytest.raises(ValueError,match='outside the repository'): stage(ROOT,ROOT/'ontology')


@pytest.mark.parametrize('mode',['resource','literal'])
def test_b7_complete_approved_assertion(mode):
    g=source(); r=registry()
    if mode=='literal': setup_data(r,g)
    before=set(g); expressions(r,g,Graph()); provenance(g)
    result=run(g,roots=(P.a1,),r=r); view=result.views[0]
    assert view['status']=='AtomicView' and view['o']==(F.AAA if mode=='resource' else Literal('01',datatype=XSD.integer,normalize=False))
    assert view['tau']==T.year and view['kappa']==F.scope and view['pi']==(P.p1,)
    assert view['epsilon']['stance']==E.Affirmed and set(g)==before


@pytest.mark.parametrize('mode',['resource','literal'])
@pytest.mark.parametrize('defect',['missing_validity','missing_applicability','missing_provenance','wrong_target','unknown_designator','relative_denotation','wrong_mode'])
def test_b7_malformed_approved_assertion(mode,defect):
    g=source(); r=registry()
    if mode=='literal': setup_data(r,g)
    if defect=='missing_validity': g.remove((F.prop,E.hasValidity,None))
    elif defect=='missing_applicability': g.remove((F.prop,E.hasApplicability,None))
    elif defect=='missing_provenance': g.remove((P.a1,E.hasProvenance,None))
    elif defect=='wrong_target': g.set((P.a1,E.assertsContent,F.AAA))
    elif defect=='unknown_designator': g.set((F.atom,E.predicateDesignator,F.unknown))
    elif defect=='relative_denotation': r.set((F.rating,E.predicateIRI,Literal('relative',datatype=XSD.anyURI)))
    elif defect=='wrong_mode': r.set((F.rating,E.predicateMode,E.DataMode if mode=='resource' else E.ObjectMode))
    before=set(g)
    with pytest.raises((Invalid,ProvenanceError)):
        expressions(r,g,Graph()); provenance(g)
    assert set(g)==before


def test_b7_child_execution_missing_not_passed():
    from scripts.requirement_audit import mixed_child_evidence
    scope=json.loads((ROOT/'docs/specifications/scope_decisions.json').read_text())
    child='tests.test_competency_batch6','test_cq01_roles_independent_of_stance'
    rows=mixed_child_evidence(ROOT,scope,{child:'passed'})
    assert sum(r['execution_outcome']=='passed' for r in rows)==1
    assert sum(r['execution_outcome']=='not_reported' for r in rows)==12
    assert sum(r['execution_outcome']=='not_applicable_to_foundation' for r in rows)==13
    assert not any(r['release_certified'] for r in rows)


@pytest.mark.parametrize('defect',['missing_child','duplicate_reference','missing_expected','premature_certification'])
def test_b7_child_contract_rejects_invalid_scope(tmp_path,defect):
    from scripts.requirement_audit import mixed_child_evidence
    import shutil
    scope=json.loads((ROOT/'docs/specifications/scope_decisions.json').read_text())
    manifest=json.loads((ROOT/'docs/specifications/mixed-child-contracts.json').read_text())
    rows=manifest['children']; f=[r for r in rows if r['profile']=='F']
    if defect=='missing_child': rows.pop()
    elif defect=='duplicate_reference': f[1]['test_case']=f[0]['test_case']
    elif defect=='missing_expected': f[0].pop('expected')
    elif defect=='premature_certification': f[0]['release_certified']=True
    folder=tmp_path/'docs/specifications'; folder.mkdir(parents=True)
    (folder/'mixed-child-contracts.json').write_text(json.dumps(manifest))
    shutil.copytree(ROOT/'tests',tmp_path/'tests',ignore=shutil.ignore_patterns('__pycache__'))
    with pytest.raises(ValueError): mixed_child_evidence(tmp_path,scope,{})
