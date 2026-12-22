"""Exercise opt-in shared retrieval while preserving local meanings and shapes."""

from functools import lru_cache
from pathlib import Path

from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
from rdflib import Graph, Namespace, RDF

from scripts.inspect_ontology_modules import inventory, plan

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
EX = Namespace("https://example.org/core-transfer-query/")
EXTENSION = str(E) + "ontology/extensions/epistemology/"
CORE_MAPPING = EXTENSION + "core-scope-proposition-mappings"
TRANSFER_MAPPING = EXTENSION + "transfer-review-scope-mapping"


@lru_cache(maxsize=1)
def modules():
    return inventory(ROOT)


def load_closure(root, *, include_mapping=True):
    graph = Graph()
    for item in plan(modules(), [root]):
        if item["iri"] != root or include_mapping:
            graph.parse(ROOT / item["path"], format="turtle")
    return graph


def materialise(graph, pairs):
    for triple in pairs:
        graph.add(triple)
    DeductiveClosure(RDFS_Semantics).expand(graph)
    return graph


def assert_preserved_types(before, after, terms):
    for term in terms:
        assert set(after.objects(term, RDF.type)) == set(before.objects(term, RDF.type)), term


def test_core_mapping_connects_qualified_scope_and_content():
    records = (
        (EX.mechanism, E.mechanismClaim, EX.mechanismHypothesis, E.referencesProposition),
        (EX.review, E.regulatoryAssessmentClaim, EX.applicabilityClaim, E.referencesProposition),
        (EX.review, E.regulatoryAssessmentContext, EX.jurisdiction, E.hasScopeContext),
        (EX.resourceUse, E.resourceUseContext, EX.resourceSetting, E.hasScopeContext),
    )
    facts = [(subject, specialised, value) for subject, specialised, value, _ in records]
    facts.extend((
        (EX.agreement, E.agreementClaim, EX.entitlement),
        (EX.newRecord, E.hasScopeContext, EX.newScope),
        (EX.newRecord, E.referencesProposition, EX.newProposition),
    ))
    before = materialise(load_closure(CORE_MAPPING, include_mapping=False), facts)
    after = materialise(load_closure(CORE_MAPPING), facts)
    assert_preserved_types(before, after, {term for s, _, o in facts for term in (s, o)})

    for subject, specialised, value, broader in records:
        assert (subject, broader, value) not in before
        assert (subject, broader, value) in after
        assert (subject, specialised, value) in after
        assert (None, E.assertsContent, value) not in after
        assert (EX.newRecord, specialised, None) not in after
    assert (EX.agreement, E.referencesProposition, EX.entitlement) not in after
    assert (EX.entitlement, RDF.type, E.Proposition) not in after


def test_shared_scope_does_not_replace_resource_use_context_constraint():
    facts = (
        (EX.resourceUse, E.usedResource, EX.resource),
        (EX.resourceUse, E.resourceUseOccurrence, EX.useOccurrence),
        (EX.resourceUse, E.resourceUseKind, E.ProductiveCapitalUse),
        (EX.resourceUse, E.resourceUseValidity, EX.validity),
    )
    specialised = materialise(load_closure(CORE_MAPPING), (*facts, (
        EX.resourceUse, E.resourceUseContext, EX.site
    )))
    generic = materialise(load_closure(CORE_MAPPING), (*facts, (
        EX.resourceUse, E.hasScopeContext, EX.site
    )))
    shapes = Graph().parse(ROOT / "constraints/core/resources.ttl", format="turtle")
    assert validate(specialised, shacl_graph=shapes, inference="none")[0]
    assert (EX.resourceUse, E.resourceUseContext, EX.site) not in generic
    assert not validate(generic, shacl_graph=shapes, inference="none")[0]


def test_transfer_scope_query_excludes_directional_settings():
    records = (
        (EX.transfer, E.transferSourceContext, EX.origin),
        (EX.transfer, E.transferTargetContext, EX.destination),
        (EX.transfer, E.transferReviewContext, EX.reviewSetting),
        (EX.transfer, E.epistemicContext, EX.warrantEvaluation),
        (EX.newTransfer, E.hasScopeContext, EX.newScope),
    )
    before = materialise(load_closure(TRANSFER_MAPPING, include_mapping=False), records)
    after = materialise(load_closure(TRANSFER_MAPPING), records)

    assert_preserved_types(before, after, {term for s, _, o in records for term in (s, o)})
    assert not set(before.objects(EX.transfer, E.hasScopeContext))
    assert set(after.objects(EX.transfer, E.hasScopeContext)) == {EX.reviewSetting}
    assert set(after.objects(EX.transfer, E.transferSourceContext)) == {EX.origin}
    assert set(after.objects(EX.transfer, E.transferTargetContext)) == {EX.destination}
    assert (EX.newTransfer, E.transferReviewContext, EX.newScope) not in after
