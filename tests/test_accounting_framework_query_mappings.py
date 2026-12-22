"""Exercise accounting framework queries and preserve the legacy data contract."""

from pathlib import Path

from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
from rdflib import Graph, Namespace, RDF, RDFS
from rdflib.namespace import SH

from scripts.inspect_ontology_modules import inventory, plan

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
EX = Namespace("https://example.org/effo/accounting-framework/")
MAPPING = str(E) + "ontology/extensions/epistemology/accounting-framework-query-mappings"
NATIONAL_ACCOUNTS = str(E) + "ontology/domains/macroeconomics-national-accounts"
REVIEWED = (
    E.accountingFinancialStatementFramework,
    E.accountingFrameworkApplicabilityAssessmentFramework,
    E.accountingJournalEntryFramework,
    E.accountingMeasurementAssessmentFramework,
    E.accountingPeriodAllocationFramework,
    E.accountingPresentationAssessmentFramework,
    E.accountingRecognitionTransitionTransFramework,
    E.accountingReconciliationAssessmentFramework,
    E.accountingStatementIdentityAssessmentFramework,
    E.accountingStockFlowBridgeFramework,
    E.accountingTaxonomyMappingFramework,
)
EXCLUDED = (E.accountingIdentitySpecificationFramework, E.accountingIdentityAssessmentFramework)


def _closure(roots, *, include_mapping=True):
    graph = Graph()
    for item in plan(inventory(ROOT), roots):
        if item["iri"] != MAPPING or include_mapping:
            graph.parse(ROOT / item["path"], format="turtle")
    return graph


def test_common_framework_query_preserves_original_typing_and_excludes_national_accounts():
    baseline = _closure([MAPPING, NATIONAL_ACCOUNTS], include_mapping=False)
    mapped = _closure([MAPPING, NATIONAL_ACCOUNTS])
    for n, predicate in enumerate(REVIEWED + EXCLUDED):
        fact = (EX[f"subject{n}"], predicate, EX[f"framework{n}"])
        for graph in (baseline, mapped):
            graph.add(fact)
    for graph in (baseline, mapped):
        DeductiveClosure(RDFS_Semantics).expand(graph)

    assert set(mapped.subject_objects(E.hasAccountingFramework)) == {
        (EX[f"subject{n}"], EX[f"framework{n}"]) for n in range(len(REVIEWED))
    }
    for n in range(len(REVIEWED + EXCLUDED)):
        for node in (EX[f"subject{n}"], EX[f"framework{n}"]):
            assert set(mapped.objects(node, RDF.type)) == set(baseline.objects(node, RDF.type))
    for n in range(len(REVIEWED), len(REVIEWED + EXCLUDED)):
        assert (EX[f"framework{n}"], RDF.type, E.NationalAccountingFramework) in mapped
        assert (EX[f"framework{n}"], RDF.type, E.AccountingFramework) not in mapped


def test_shared_framework_does_not_replace_required_journal_predicate():
    shapes = Graph().parse(ROOT / "constraints/domains/accounting/accounting-ledger-reporting.ttl")
    data = Graph()
    for fact in (
        (EX.entry, RDF.type, E.AccountingJournalEntry),
        (EX.entry, E.accountingJournalEntrySource, EX.source),
        (EX.entry, E.accountingJournalEntryPosting, EX.posting),
        (EX.source, RDF.type, E.SourceVersion),
        (EX.posting, RDF.type, E.AccountingPosting),
        (EX.posting, E.accountingPostingAccount, EX.account),
        (EX.posting, E.accountingPostingAmount, EX.amount),
        (EX.account, RDF.type, E.AccountingLedgerAccount),
        (EX.amount, RDF.type, E.QuantityValue),
        (EX.framework, RDF.type, E.AccountingFramework),
        (EX.otherFramework, RDF.type, E.AccountingFramework),
    ):
        data.add(fact)
    validation_cases = (
        ([(E.accountingJournalEntryFramework, EX.framework)], True, None),
        ([], False, SH.MinCountConstraintComponent),
        ([(E.accountingJournalEntryFramework, EX.framework),
          (E.accountingJournalEntryFramework, EX.otherFramework)], False, SH.MaxCountConstraintComponent),
        ([(E.hasAccountingFramework, EX.framework)], False, SH.MinCountConstraintComponent),
    )
    for predicates, expected, component in validation_cases:
        case = Graph() + data
        for predicate, framework in predicates:
            case.add((EX.entry, predicate, framework))
        ok, report, _ = validate(case, shacl_graph=shapes, inference="none")
        assert ok == expected
        if component:
            assert any(
                (result, SH.focusNode, EX.entry) in report
                and (result, SH.resultPath, E.accountingJournalEntryFramework) in report
                and (result, SH.sourceConstraintComponent, component) in report
                for result in report.subjects(RDF.type, SH.ValidationResult)
            )
