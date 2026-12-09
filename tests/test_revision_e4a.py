"""Bounded historical reconstruction controls (explicit RDF, no truth projection)."""
from pathlib import Path
import pytest
from rdflib import RDF, Namespace, Literal
from scripts.validate_expressions import parse
from scripts.validate_temporal import (E, DATE, INSTANT, TemporalError,
    validate_temporal_graph, local_snapshot, cutoff, read_extent)

ROOT=Path(__file__).resolve().parents[1]
F=Namespace(str(E)+'fixture/temporal/')


def graph():
    return parse(ROOT/'tests/fixtures/temporal_positive.ttl')


def snapshot(g, family, recorded='2025-04-02', effective='2025-03-15', **kw):
    return local_snapshot(g,family,recorded,effective,DATE,**kw)


@pytest.mark.parametrize('triple',[
    (F.original,E.supersedes,F.correction),
    (F.original,E.supersedes,F.original),
    (F.correction,E.supersedes,F.missing),
    (F.missing,E.supersedes,F.original),
    (F.original,E.revisionActivity,F.missing),
    (F.missing,E.revisionEffectiveTime,F.tMar1),
    (F.original,E.revisionActivity,Literal('invalid')),
])
def test_global_revision_integrity(triple):
    g=graph(); g.add(triple)
    with pytest.raises(TemporalError): validate_temporal_graph(g)


@pytest.mark.parametrize('owner,prop',[(F.original,E.recordingTime),(F.revision,E.revisionEffectiveTime)])
def test_interval_cutoff_rejected(owner,prop):
    g=graph(); g.set((owner,prop,F.year))
    with pytest.raises(TemporalError): validate_temporal_graph(g)
    with pytest.raises(TemporalError): snapshot(g,{F.original,F.correction})
    assert cutoff(read_extent(g,F.year),'2025-03-15T00:00:00Z',INSTANT)=='Invalid'


def test_ancestor_closure():
    with pytest.raises(TemporalError,match='Incomplete correction family'):
        snapshot(graph(),{F.correction})


def test_unknown_effective_prevents_descendant_supersession():
    g=graph(); g.remove((F.revision,E.revisionEffectiveTime,None))
    g.add((F.third,RDF.type,E.AssertionRecord)); g.add((F.third,E.recordingTime,F.tApr1))
    g.add((F.third,E.supersedes,F.correction)); g.add((F.third,E.revisionActivity,F.thirdAct))
    g.add((F.thirdAct,RDF.type,E.RevisionActivity)); g.add((F.thirdAct,E.revisionEffectiveTime,F.tMar1))
    before=set(g); validate_temporal_graph(g)
    r=snapshot(g,{F.original,F.correction,F.third})
    assert r=={'selected':{F.original},'uncertain':{F.correction,F.third},'contested':set(),'superseded':set()}
    assert set(g)==before


def test_merge_resolves_contested_branches_without_deleting_records():
    g=graph()
    for n,parents in [(F.alternative,[F.original]),(F.merge,[F.alternative,F.correction])]:
        g.add((n,RDF.type,E.AssertionRecord)); g.add((n,E.recordingTime,F.tApr1)); g.add((n,E.revisionActivity,F.revision))
        for p in parents: g.add((n,E.supersedes,p))
    before=set(g); validate_temporal_graph(g)
    branch=snapshot(g,{F.original,F.alternative,F.correction})
    assert branch['contested']=={F.alternative,F.correction}
    r=snapshot(g,{F.original,F.alternative,F.correction,F.merge})
    assert r=={'selected':{F.merge},'uncertain':set(),'contested':set(),'superseded':{F.original,F.alternative,F.correction}}
    assert set(g)==before


def test_long_revision_chain():
    g=graph(); family={F.original}; parent=F.original
    for i in range(1100):
        n=F['chain'+str(i)]; family.add(n)
        g.add((n,RDF.type,E.AssertionRecord)); g.add((n,E.recordingTime,F.tApr1)); g.add((n,E.supersedes,parent)); g.add((n,E.revisionActivity,F.revision)); parent=n
    before=set(g); validate_temporal_graph(g)
    r=snapshot(g,family)
    assert r['selected']=={parent} and r['superseded']==family-{parent}
    assert not r['uncertain'] and not r['contested'] and set(g)==before


def test_empty_family_invalid_audience():
    with pytest.raises(TemporalError,match='Invalid audience'):
        snapshot(graph(),set(),audience=Literal('public'))


def test_revision_cutoff_equality_and_archive_retention():
    g=graph(); family={F.original,F.correction}; before=set(g)
    assert snapshot(g,family,'2025-03-31','2025-03-01')['selected']=={F.original}
    assert snapshot(g,family,'2025-04-01','2025-02-28')['selected']=={F.original}
    assert snapshot(g,family,'2025-04-01','2025-03-01')['selected']=={F.correction}
    assert set(g)==before
