"""Differential tests for the shared, strictly bounded positive RDFS test oracle.

The explicit reference algorithm mirrors legacy MEC/PET finite closure tests.
Matching it is an engineering regression, NOT OWL 2 DL completeness or evidence
of scientific truth in unfamiliar domains.
"""
import random
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

from scripts.testing_rdfs import bounded_positive_closure

ROOT = Path(__file__).resolve().parents[1]
N = Namespace("urn:effo:shared-rdfs:")
DOMAINS = (
    ("mec1", "monetary-economics/monetary-arrangements", 12, False),
    ("mec2", "monetary-economics/monetary-creation-accounts", 12, False),
    ("mec3", "monetary-economics/central-bank-operations", 12, False),
    ("mec4", "monetary-economics/monetary-transmission-assessments", 12, False),
    ("mec5", "monetary-economics/monetary-policy-frameworks", 12, False),
    ("mec6", "monetary-economics/liquidity-support-stability", 12, False),
    ("pet1", "public-economics/public-finance-arrangements", 10, True),
    ("pet2", "public-economics/collective-provision-assessments", 8, True),
    ("pet3", "public-economics/tax-incidence-assessments", 7, True),
    ("pet4", "public-economics/expenditure-distribution-assessments", 8, True),
    ("pet5", "public-economics/fiscal-positions-and-scenarios", 6, False),
    ("pet6", "public-economics/fiscal-governance-policy-evaluation", 6, False),
    ("fir3", "financial-institutions-regulation/regulatory-perimeter-assessment", 5, False),
    ("fir4", "financial-institutions-regulation/supervisory-review", 5, False),
    ("fir5", "financial-institutions-regulation/prudential-assessment", 5, False),
    ("fir6", "financial-institutions-regulation/institutional-information-exchange", 6, False),
)


def _legacy_reference(schema, data, *, max_passes, subproperties):
    """Independent literal reference to the original local test algorithms."""
    result = schema + data
    for _ in range(max_passes):
        before = len(result)
        if subproperties:
            for p, _, parent in list(result.triples((None, RDFS.subPropertyOf, None))):
                for s, _, o in list(result.triples((None, p, None))):
                    result.add((s, parent, o))
        for p, _, cls in list(result.triples((None, RDFS.domain, None))):
            for s in list(result.subjects(p, None)):
                result.add((s, RDF.type, cls))
        for p, _, cls in list(result.triples((None, RDFS.range, None))):
            for obj in list(result.objects(None, p)):
                if isinstance(obj, URIRef):
                    result.add((obj, RDF.type, cls))
        for child, _, parent in list(result.triples((None, RDFS.subClassOf, None))):
            for s in list(result.subjects(RDF.type, child)):
                result.add((s, RDF.type, parent))
        if len(result) == before:
            break
    return result


@pytest.mark.parametrize("name,path,passes,subproperties", DOMAINS, ids=[x[0] for x in DOMAINS])
def test_existing_domain_ontologies_preserve_legacy_local_closure(name, path, passes, subproperties):
    schema = Graph().parse(ROOT / "ontology/domains" / (path + ".ttl"), format="turtle")
    preds = list(schema.subjects(RDFS.domain, None))
    assert preds, (name, path)
    data = Graph()
    data.add((N[name + "-subject"], preds[0], N[name + "-object"]))
    data.add((N[name + "-reported"], preds[0], Literal("not an observed event")))
    s0, d0 = set(schema), set(data)
    result = bounded_positive_closure(schema, data, max_passes=passes, subproperties=subproperties)
    assert set(result) == set(_legacy_reference(schema, data, max_passes=passes, subproperties=subproperties))
    assert set(schema) == s0 and set(data) == d0


def _cross_domain_case(seed):
    rng = random.Random(seed)
    schema, data = Graph(), Graph()
    for idx in range(7):
        p = N["rel" + str(idx)]
        c = N["Concept" + str(idx)]
        if rng.randrange(2):
            schema.add((p, RDFS.subPropertyOf, N["rel" + str(idx+1)]))
        if rng.randrange(2):
            schema.add((p, RDFS.domain, c))
        if rng.randrange(2):
            schema.add((p, RDFS.range, N["Range" + str(idx)]))
        if rng.randrange(2):
            schema.add((c, RDFS.subClassOf, N["Concept" + str(idx+1)]))
    for idx in range(12):
        object_ = N["referent" + str(idx)] if idx % 3 else Literal(idx)
        data.add((N["subject" + str(idx)], N["rel" + str(rng.randrange(8))], object_))
    return schema, data


@pytest.mark.parametrize("seed", [0, 7, 42, 1007, 2026])
@pytest.mark.parametrize("passes,subproperties", [(6, False), (7, True), (8, True), (10, True), (12, False)])
def test_generic_unseen_structures_match_original_finite_oracle(seed, passes, subproperties):
    schema, data = _cross_domain_case(seed)
    assert set(bounded_positive_closure(schema, data, max_passes=passes, subproperties=subproperties)) == set(
        _legacy_reference(schema, data, max_passes=passes, subproperties=subproperties)
    )


def test_unseen_relation_never_creates_world_fact_or_negative_claim():
    schema, data = Graph(), Graph()
    schema.add((N.relation, RDFS.subPropertyOf, N.relatedTo))
    schema.add((N.relatedTo, RDFS.domain, N.RelationalDescription))
    schema.add((N.relatedTo, RDFS.range, N.IdentifiedReferent))
    data.add((N.hypothesis, N.relation, N.proposed))
    data.add((N.another, N.relation, Literal("uncorroborated")))
    before = set(data)
    result = bounded_positive_closure(schema, data, max_passes=8, subproperties=True)
    assert (N.hypothesis, RDF.type, N.RelationalDescription) in result
    assert (N.proposed, RDF.type, N.IdentifiedReferent) in result
    assert (N.another, RDF.type, N.IdentifiedReferent) not in result
    assert (N.hypothesis, RDF.type, N.RealWorldEvent) not in result
    assert not any(result.triples((None, OWL.sameAs, None)))
    assert set(data) == before


@pytest.mark.parametrize("bad", [0, -1, True, "12", None])
def test_invalid_iteration_limit_fails_closed(bad):
    with pytest.raises(ValueError):
        bounded_positive_closure(Graph(), Graph(), max_passes=bad)
