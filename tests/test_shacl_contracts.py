from dataclasses import dataclass

import pytest
from pyshacl import validate
from rdflib import Dataset, Graph, Namespace, RDF, SH

from scripts.effo_migrate import migrate
from scripts.shacl_profiles import EXACT, NATIVE, ROOT, references, validate_profile


EFFO = Namespace("https://w3id.org/effo/")
CASE = Namespace("urn:effo:shape-competency:")
BANK = Namespace("urn:effo:banking-b2:review:")
PREFIXES = """
@prefix e: <https://w3id.org/effo/> .
@prefix ex: <urn:effo:shape-competency:> .
@prefix bank: <urn:effo:banking-b2:review:> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
"""


@dataclass(frozen=True)
class Contract:
    shapes: str
    valid: str
    removed: str
    added: str
    focus: str
    component: str
    path: str | None = None


CONTRACTS = {
    "quantity-requires-a-decimal": Contract(
        "quantities.ttl",
        "ex:amount a e:QuantityValue; e:quantityKind ex:kind; e:quantityUnit ex:unit; e:quantityNumber 17.25 . "
        "ex:kind a e:QuantityKind . ex:unit a e:QuantityUnit .",
        "ex:amount e:quantityNumber 17.25 .",
        'ex:amount e:quantityNumber "17.25" .',
        CASE.amount,
        SH.DatatypeConstraintComponent,
        EFFO.quantityNumber,
    ),
    "temporal-interval-requires-an-end": Contract(
        "temporal.ttl",
        "ex:period a e:TemporalContext; e:qualificationState e:Specified; e:temporalDomain e:CivilDate; "
        "e:temporalKind e:Interval; e:startEndpoint ex:start; e:endEndpoint ex:end . "
        'ex:start a e:TemporalEndpoint; e:endpointMode e:Exact; e:endpointValue "2031-01-01"^^xsd:date . '
        'ex:end a e:TemporalEndpoint; e:endpointMode e:Exact; e:endpointValue "2031-12-31"^^xsd:date .',
        "ex:period e:endEndpoint ex:end .",
        "",
        CASE.period,
        SH.XoneConstraintComponent,
    ),
    "ledger-requires-one-framework": Contract(
        "domains/accounting/accounting-ledger-reporting.ttl",
        "ex:entry a e:AccountingJournalEntry; e:accountingJournalEntryFramework ex:standard; "
        "e:accountingJournalEntrySource ex:extract; e:accountingJournalEntryPosting ex:posting . "
        "ex:standard a e:AccountingFramework . ex:extract a e:SourceVersion . "
        "ex:posting a e:AccountingPosting; e:accountingPostingAccount ex:account; e:accountingPostingAmount ex:amount . "
        "ex:account a e:AccountingLedgerAccount . ex:amount a e:QuantityValue .",
        "",
        "ex:entry e:accountingJournalEntryFramework ex:second . ex:second a e:AccountingFramework .",
        CASE.entry,
        SH.MaxCountConstraintComponent,
        EFFO.accountingJournalEntryFramework,
    ),
    "bank-review-must-reference-the-arrangement-context": Contract(
        "domains/banking/banking-intermediation-review.ttl",
        "ex:review a bank:ReadyForIntermediationReview; bank:arrangement ex:deal; bank:context ex:context; bank:source ex:filing . "
        "ex:deal a e:IntermediationArrangementSpecification; e:intermediationContext ex:context; e:intermediationSource ex:filing . "
        "ex:context a e:Context . ex:alternate a e:Context . ex:filing a e:SourceVersion .",
        "ex:deal e:intermediationContext ex:context .",
        "ex:deal e:intermediationContext ex:alternate .",
        CASE.review,
        SH.SPARQLConstraintComponent,
    ),
}


def parse_data(body):
    return Graph().parse(data=PREFIXES + body, format="turtle")


def check_profile(data, case):
    shapes = Graph().parse(ROOT / "constraints" / case.shapes)
    focus = Dataset()
    local = focus.default_context
    local += data
    migrate(focus)
    return validate_profile(focus, shapes, EXACT if references(shapes) else NATIVE)


def results(report):
    return {(report.value(result, SH.focusNode), report.value(result, SH.resultPath),
             report.value(result, SH.sourceConstraintComponent), report.value(result, SH.resultSeverity))
            for result in report.subjects(RDF.type, SH.ValidationResult)}


@pytest.mark.parametrize("name", CONTRACTS)
def test_valid_record_and_single_semantic_mutation(name, repository_root):
    case = CONTRACTS[name]
    shapes = Graph().parse(repository_root / "constraints" / case.shapes, format="turtle")
    data = parse_data(case.valid)
    conforms, report, text = validate(data, shacl_graph=shapes, inference="none", advanced=True)
    assert conforms, text
    assert not set(report.subjects(RDF.type, SH.ValidationResult))
    migrated, active_report, details = check_profile(data, case)
    assert migrated and results(active_report) == results(report), details

    removed, added = parse_data(case.removed), parse_data(case.added)
    assert set(removed) <= set(data)
    assert set(added).isdisjoint(data)
    assert len(removed) or len(added)
    data -= removed
    data += added
    conforms, report, text = validate(data, shacl_graph=shapes, inference="none", advanced=True)
    assert not conforms, text
    violations = set(report.subjects(RDF.type, SH.ValidationResult))
    assert len(violations) == 1, text
    result = violations.pop()
    assert (result, SH.focusNode, case.focus) in report, text
    assert (result, SH.sourceConstraintComponent, case.component) in report, text
    assert (result, SH.resultSeverity, SH.Violation) in report, text
    if case.path:
        assert (result, SH.resultPath, case.path) in report, text
    migrated, active_report, details = check_profile(data, case)
    assert not migrated and results(active_report) == results(report), details


def test_monetary_policy_advisories_distinguish_warning_from_violation(repository_root):
    shapes = Graph().parse(
        repository_root / "constraints/domains/monetary-economics/monetary-policy-framework-review.ttl",
        format="turtle",
    )
    data = parse_data(
        "ex:policy a e:MonetaryPolicyFrameworkAssessmentSpecification; e:policyFrameworkContext ex:context; "
        "e:policyFrameworkSource ex:filing; e:policyFrameworkEvidenceAssessment ex:assessment; e:policyFrameworkMandate ex:mandate ."
    )
    assert validate(data, shacl_graph=shapes, inference="none", advanced=True)[0]
    data.remove((CASE.policy, EFFO.policyFrameworkEvidenceAssessment, CASE.assessment))
    for allow_warnings in (False, True):
        conforms, report, text = validate(data, shacl_graph=shapes, inference="none", allow_warnings=allow_warnings, advanced=True)
        assert conforms is allow_warnings, text
        results = set(report.subjects(RDF.type, SH.ValidationResult))
        assert len(results) == 1, text
        result = results.pop()
        assert (result, SH.focusNode, CASE.policy) in report, text
        assert (result, SH.resultSeverity, SH.Warning) in report, text
