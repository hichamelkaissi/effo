import pytest
from pyshacl import validate
from rdflib import Graph, Namespace, OWL, RDF, RDFS, SH, URIRef


EFFO = Namespace("https://w3id.org/effo/")
RECORD = Namespace("urn:effo:multi-domain-query:")
MAPPING_ROOT = "ontology/extensions/epistemology/"
NATIONAL_ACCOUNTS = "ontology/domains/macroeconomics/national-accounts-foundations.ttl"
ROLE_RANGES = {
    "hasScopeContext": "Context",
    "referencesProposition": "Proposition",
    "hasDocumentarySource": "SourceVersion",
    "hasSubjectMatter": "Entity",
    "hasAccountingFramework": "AccountingFramework",
}

SHARED_ROLES = {
    "hasScopeContext": (
        ("core-scope-proposition-mappings.ttl", "transfer-review-scope-mapping.ttl"),
        ("regulatoryAssessmentContext", "resourceUseContext", "transferReviewContext"),
    ),
    "referencesProposition": (
        ("core-scope-proposition-mappings.ttl",),
        ("mechanismClaim", "regulatoryAssessmentClaim"),
    ),
    "hasDocumentarySource": (
        ("shared-property-query-mappings.ttl",),
        ("representationSource", "actuarialFinancialValuationInquirySource"),
    ),
    "hasSubjectMatter": (
        ("shared-property-query-mappings.ttl",),
        ("representationAbout", "actuarialFinancialValuationInquirySubject"),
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


def named_effo_types(graph, node):
    return {t for t in graph.objects(node, RDF.type) if isinstance(t, URIRef) and str(t).startswith(str(EFFO))}


@pytest.mark.parametrize("role,range_name", ROLE_RANGES.items())
def test_shared_role_has_a_range_and_preserves_subject_neutrality(
    role, range_name, ontology_graph, materialise_roles,
):
    common = EFFO[role]
    assert (common, RDF.type, OWL.ObjectProperty) in ontology_graph
    assert set(ontology_graph.objects(common, RDFS.range)) == {EFFO[range_name]}
    assert not set(ontology_graph.objects(common, RDFS.domain))
    result = materialise_roles(ontology_graph, [(RECORD.genericOnly, common, RECORD.value)])
    assert named_effo_types(result, RECORD.genericOnly) == set()
    assert (RECORD.value, RDF.type, EFFO[range_name]) in result


@pytest.mark.parametrize("role", SHARED_ROLES)
def test_generic_query_preserves_named_endpoint_types_and_role_direction(role, schema_for, materialise_roles):
    roots, slots = SHARED_ROLES[role]
    schema = schema_for(*(MAPPING_ROOT + root for root in roots))
    common = EFFO[role]
    roles = [EFFO[slot] for slot in slots]
    assertion_only = (RECORD.genericOnly, common, RECORD.genericValue)
    authoring = [(RECORD[slot], EFFO[slot], RECORD[slot + "Value"]) for slot in slots]
    baseline = schema + Graph()
    for prop in roles:
        assert (prop, RDFS.subPropertyOf, common) in schema
        baseline.remove((prop, RDFS.subPropertyOf, common))
    before = materialise_roles(baseline, [assertion_only, *authoring])
    after = materialise_roles(schema, [assertion_only, *authoring])

    query = "SELECT ?record ?value WHERE { ?record ?role ?value }"
    actual = {(row.record, row.value) for row in after.query(query, initBindings={"role": common})}
    assert actual == {(s, o) for s, _, o in [assertion_only, *authoring]}
    for subject, prop, obj in authoring:
        assert (subject, common, obj) not in before
        assert (subject, prop, obj) in after
        assert named_effo_types(after, subject) == named_effo_types(before, subject)
        assert named_effo_types(after, obj) == named_effo_types(before, obj)
    assert named_effo_types(after, RECORD.genericOnly) == set()
    assert all((RECORD.genericOnly, prop, RECORD.genericValue) not in after for prop in roles)


def test_national_framework_links_keep_their_distinct_range(schema_for, materialise_roles):
    schema = schema_for(MAPPING_ROOT + "accounting-framework-query-mappings.ttl", NATIONAL_ACCOUNTS)
    common = EFFO.hasAccountingFramework
    national_roles = (EFFO.nationalAccountFramework, EFFO.accountingIdentitySpecificationFramework)
    assertions = [(RECORD.national, prop, RECORD.nationalFramework) for prop in national_roles]
    inferred = materialise_roles(schema, assertions)
    assert (RECORD.nationalFramework, RDF.type, EFFO.NationalAccountingFramework) in inferred
    assert (RECORD.nationalFramework, RDF.type, EFFO.AccountingFramework) not in inferred
    assert (RECORD.national, common, RECORD.nationalFramework) not in inferred


def test_generic_framework_does_not_satisfy_the_authored_journal_path(repository_root):
    shapes = Graph().parse(repository_root / "constraints/domains/accounting/accounting-ledger-reporting.ttl")
    journal = Graph().parse(data="""
        @prefix e: <https://w3id.org/effo/> .
        @prefix ex: <urn:effo:multi-domain-query:> .
        ex:journal a e:AccountingJournalEntry;
            e:accountingJournalEntryFramework ex:framework;
            e:accountingJournalEntrySource ex:edition;
            e:accountingJournalEntryPosting ex:posting .
        ex:framework a e:AccountingFramework . ex:edition a e:SourceVersion .
        ex:posting a e:AccountingPosting;
            e:accountingPostingAccount ex:account;
            e:accountingPostingAmount ex:amount .
        ex:account a e:AccountingLedgerAccount . ex:amount a e:QuantityValue .
    """, format="turtle")
    assert validate(journal, shacl_graph=shapes, inference="none")[0]
    journal.remove((RECORD.journal, EFFO.accountingJournalEntryFramework, RECORD.framework))
    journal.add((RECORD.journal, EFFO.hasAccountingFramework, RECORD.framework))
    conforms, report, description = validate(journal, shacl_graph=shapes, inference="none")
    assert not conforms, description
    assert any(
        (result, SH.focusNode, RECORD.journal) in report
        and (result, SH.resultPath, EFFO.accountingJournalEntryFramework) in report
        and (result, SH.sourceConstraintComponent, SH.MinCountConstraintComponent) in report
        for result in report.subjects(RDF.type, SH.ValidationResult)
    ), description


def test_directional_transfer_roles_do_not_supply_review_scope(schema_for, materialise_roles):
    schema = schema_for(MAPPING_ROOT + "transfer-review-scope-mapping.ttl")
    roles = (EFFO.transferReviewContext, EFFO.transferSourceContext, EFFO.transferTargetContext)
    places = (RECORD.review, RECORD.original, RECORD.destination)
    assertions = [(RECORD.transfer, predicate, place) for predicate, place in zip(roles, places, strict=True)]
    data = materialise_roles(schema, assertions)
    assert set(data.objects(RECORD.transfer, EFFO.hasScopeContext)) == {RECORD.review}
    assert all(set(data.objects(RECORD.transfer, role)) == {place} for role, place in zip(roles, places, strict=True))


def test_rewriting_systemic_measurement_requires_preserving_the_specialist_type(ontology_graph, materialise_roles):
    narrow = EFFO.systemicRiskMeasurementCondition
    broad = EFFO.riskMeasurementCondition
    before = materialise_roles(ontology_graph, [(RECORD.measurement, narrow, RECORD.condition)])
    rewritten = [(RECORD.measurement, broad, RECORD.condition)]
    after = materialise_roles(ontology_graph, rewritten)
    assert (RECORD.measurement, broad, RECORD.condition) in before
    assert named_effo_types(before, RECORD.measurement) - named_effo_types(after, RECORD.measurement) == {
        EFFO.SystemicRiskMeasurementSpecification,
    }
    rewritten.append((RECORD.measurement, RDF.type, EFFO.SystemicRiskMeasurementSpecification))
    repaired = materialise_roles(ontology_graph, rewritten)
    for node in (RECORD.measurement, RECORD.condition):
        assert named_effo_types(repaired, node) == named_effo_types(before, node)


@pytest.mark.parametrize(
    "slot,endpoint,unintended_type",
    [
        ("actuarialCandidateKGStatementEvidence", RECORD.evidenceRecord, "EvidenceAssessment"),
        ("financialAITransferEvidence", RECORD.evidenceContent, "EvidenceItem"),
    ],
)
def test_evidence_role_reuse_preserves_the_endpoint_type(
    slot, endpoint, unintended_type, ontology_graph, materialise_roles,
):
    specialist, assessment = EFFO[slot], EFFO.hasEvidence
    assertions = [(RECORD.evidenceRecord, specialist, RECORD.evidenceContent)]
    original = materialise_roles(ontology_graph, assertions)
    assert EFFO[unintended_type] not in named_effo_types(original, endpoint)

    hypothetical_mapping = ontology_graph + Graph()
    hypothetical_mapping.add((specialist, RDFS.subPropertyOf, assessment))
    result = materialise_roles(hypothetical_mapping, assertions)
    assert named_effo_types(result, endpoint) - named_effo_types(original, endpoint) == {EFFO[unintended_type]}
