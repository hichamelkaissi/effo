"""Frozen historical import-closure validation for the first accounting domain module."""
from pathlib import Path
from scripts.ontology_consolidation_v1 import historical_bytes, historical_graph
from hashlib import sha256
import json
from rdflib import Graph, RDF, RDFS, OWL, URIRef

ROOT=Path(__file__).resolve().parents[1]
NAME="accounting-ledger-reporting"
ROOT_IRI="https://w3id.org/effo/ontology/profiles/effo-current-domain-closure"
ACCOUNTING_IRI="https://w3id.org/effo/ontology/domains/accounting-ledger-reporting"
CORE_IRI="https://w3id.org/effo/ontology/core/economic-financial-core"


def check():
    previous=json.loads((ROOT/"docs/validation/diamond-overlapping-generations-growth-profile-lock.json").read_text())
    current=json.loads((ROOT/"docs/validation"/(NAME+"-profile-lock.json")).read_text())
    assert current["root"]==ROOT_IRI
    modules=current["modules"]
    assert len(previous["modules"])==38 and len(modules)==40
    assert all(modules[k]==v for k,v in previous["modules"].items())
    assert set(modules[ROOT_IRI]["imports"])=={previous["root"],ACCOUNTING_IRI}
    assert modules[ACCOUNTING_IRI]["imports"]==[CORE_IRI]
    prior=set(); fresh=set(); edges={}
    for uri,meta in modules.items():
        path=ROOT/meta["path"]
        assert path.is_file() and sha256(historical_bytes(ROOT, meta["path"])).hexdigest()==meta["sha256"],path
        g=historical_graph(ROOT, meta["path"])
        node=URIRef(uri)
        assert list(g.subjects(RDF.type,OWL.Ontology))==[node]
        assert str(g.value(node,OWL.versionIRI))==meta["version"]
        assert set(map(str,g.objects(node,OWL.imports)))==set(meta["imports"])
        terms={str(s) for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty) for s in g.subjects(RDF.type,typ)}
        if uri==ACCOUNTING_IRI:
            fresh=terms
            assert all(g.value(URIRef(t),RDFS.label) and g.value(URIRef(t),RDFS.comment) for t in fresh)
        elif uri==ROOT_IRI:
            assert not terms, "The aggregation profile must be pure imports"
        else:
            prior.update(terms)
        edges[uri]=meta["imports"]
    assert fresh and fresh.isdisjoint(prior)
    seen=set();active=set()
    def visit(uri):
        assert uri in edges and uri not in active
        if uri in seen:return
        active.add(uri)
        for child in edges[uri]:visit(child)
        active.remove(uri);seen.add(uri)
    visit(ROOT_IRI)
    assert seen==set(edges)
    assert len(list((ROOT/"ontology").rglob("*.ttl")))>=40
    reg=json.loads(historical_bytes(ROOT, "registry/domains/accounting/"+NAME+".json").decode("utf-8"))
    assert current["term_count"]==reg["term_count"]==len(fresh)
    assert {v["iri"] for v in reg["terms"]}==fresh
    return 40,len(fresh)

if __name__=="__main__":print(check())
