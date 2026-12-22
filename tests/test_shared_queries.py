import pytest
from owlrl import DeductiveClosure, RDFS_Semantics
from rdflib import Graph, Namespace, RDFS


EFFO = Namespace("https://w3id.org/effo/")
RECORD = Namespace("urn:effo:multi-domain-query:")
MAPPING_ROOT = "ontology/extensions/epistemology/"

SHARED_ROLES = {
    "hasScopeContext": (
        ("core-scope-proposition-mappings.ttl", "transfer-review-scope-mapping.ttl"),
        ("regulatoryAssessmentContext", "resourceUseContext", "transferReviewContext"),
    ),
    "referencesProposition": (
        ("core-scope-proposition-mappings.ttl",),
        ("mechanismClaim", "regulatoryAssessmentClaim"),
    ),
    "hasAccountingFramework": (
        ("accounting-framework-query-mappings.ttl",),
        (
            "accountingFinancialStatementFramework", "accountingFrameworkApplicabilityAssessmentFramework",
            "accountingJournalEntryFramework", "accountingMeasurementAssessmentFramework",
            "accountingPeriodAllocationFramework", "accountingPresentationAssessmentFramework",
            "accountingRecognitionTransitionTransFramework", "accountingReconciliationAssessmentFramework",
            "accountingStatementIdentityAssessmentFramework", "accountingStockFlowBridgeFramework",
            "accountingTaxonomyMappingFramework",
        ),
    ),
}


@pytest.mark.parametrize("role", SHARED_ROLES)
def test_generic_queries_retrieve_each_supported_role_without_reverse_mapping(role, schema_for):
    roots, slots = SHARED_ROLES[role]
    schema = schema_for(*(MAPPING_ROOT + root for root in roots))
    common = EFFO[role]
    data = Graph()
    expected = {RECORD.genericOnly}
    for slot in slots:
        node, specialised = RECORD[slot], EFFO[slot]
        expected.add(node)
        data.add((node, specialised, RECORD.value))
        for predicate in (RDFS.subPropertyOf, RDFS.domain, RDFS.range):
            data += schema.triples((specialised, predicate, None))
    data.add((RECORD.genericOnly, common, RECORD.value))
    data += schema.triples((common, RDFS.subPropertyOf, None))

    DeductiveClosure(RDFS_Semantics).expand(data)

    actual = {
        result.record
        for result in data.query("SELECT ?record WHERE { ?record ?role ?value }",
                                 initBindings={"role": common, "value": RECORD.value})
    }
    assert actual == expected
    assert all((RECORD.genericOnly, EFFO[slot], RECORD.value) not in data for slot in slots)


def test_directional_transfer_roles_do_not_supply_review_scope(schema_for):
    schema = schema_for(MAPPING_ROOT + "transfer-review-scope-mapping.ttl")
    roles = (EFFO.transferReviewContext, EFFO.transferSourceContext, EFFO.transferTargetContext)
    data = Graph()
    for predicate, place in zip(roles, (RECORD.review, RECORD.original, RECORD.destination), strict=True):
        data.add((RECORD.transfer, predicate, place))
        for subproperty in schema.transitive_objects(predicate, RDFS.subPropertyOf):
            data += schema.triples((subproperty, RDFS.subPropertyOf, None))
    DeductiveClosure(RDFS_Semantics).expand(data)
    assert set(data.objects(RECORD.transfer, EFFO.hasScopeContext)) == {RECORD.review}
