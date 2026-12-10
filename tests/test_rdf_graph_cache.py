"""Cached parsing must preserve semantics, invalidation and instance isolation."""
from pathlib import Path
from rdflib import BNode, Graph, Literal, URIRef
from rdflib.compare import isomorphic
from scripts.rdf_graph_cache import cache_info, clear_cache, parse_turtle


def test_content_addressed_reuse_with_fresh_mutable_graph(tmp_path):
    clear_cache()
    p = tmp_path / 'sample.ttl'
    p.write_text('@prefix e: <urn:example:> . e:s e:p e:o .\n')
    a = parse_turtle(p)
    b = parse_turtle(p)
    assert cache_info().hits == 1
    assert a is not b and isomorphic(a, b)
    a.add((URIRef('urn:tamper'), URIRef('urn:example:p'), Literal('unsafe')))
    assert len(parse_turtle(p)) == 1


def test_changed_source_bytes_invalidate_cache(tmp_path):
    clear_cache()
    p = tmp_path / 'change.ttl'
    p.write_text('<urn:s> <urn:p> <urn:original> .\n')
    assert (URIRef('urn:s'), URIRef('urn:p'), URIRef('urn:original')) in parse_turtle(p)
    p.write_text('<urn:s> <urn:p> <urn:changed> .\n')
    g = parse_turtle(p)
    assert (URIRef('urn:s'), URIRef('urn:p'), URIRef('urn:changed')) in g
    assert (URIRef('urn:s'), URIRef('urn:p'), URIRef('urn:original')) not in g
    assert cache_info().misses == 2


def test_blank_nodes_do_not_alias_between_reads(tmp_path):
    clear_cache()
    p = tmp_path / 'blank.ttl'
    p.write_text('@prefix e: <urn:example:> . [] e:p [ e:q e:o ] .\n')
    a,b = parse_turtle(p), parse_turtle(p)
    assert isomorphic(a,b)
    assert set(a.all_nodes()) & set(b.all_nodes()) <= {URIRef('urn:example:p'),URIRef('urn:example:q'),URIRef('urn:example:o')}
    assert {x for x in a.all_nodes() if isinstance(x,BNode)}.isdisjoint({x for x in b.all_nodes() if isinstance(x,BNode)})


def test_parser_base_iri_and_lexical_decimal_preserved(tmp_path):
    clear_cache()
    p = tmp_path / 'relative.ttl'
    p.write_text('@prefix xsd: <http://www.w3.org/2001/XMLSchema#> . <item> <value> "01.00"^^xsd:decimal .\n')
    from scripts.rdf_graph_cache import _parse_template
    g = parse_turtle(p)
    assert len(g) == 1
    assert _parse_template.cache_info().misses == 1
    assert str(next(g.objects(None,URIRef(p.resolve().as_uri().replace('relative.ttl','value'))))) == '01.00'
