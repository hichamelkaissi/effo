"""Review two liquidity-transmission papers against a pinned EFFO checkout."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import sys

from rdflib import Graph, Literal, Namespace, RDF, URIRef

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("checkout", type=Path, help="EFFO checkout with the gate and answer X-ray")
parser.add_argument("case", type=Path, nargs="?", default=Path(__file__).with_name("risk_case.ttl"))
parser.add_argument("--active", action="store_true", help="Check the active decisions on the original case")
parser.add_argument("--output", type=Path)
args = parser.parse_args()
sys.path.insert(0, str(args.checkout.resolve()))
from scripts.answer_xray import audit
from scripts.epistemic_gate import decide

graph = Graph().parse(args.case, format="turtle")
e = Namespace("https://w3id.org/effo/")
g = Namespace("urn:effo:gate:")
x = Namespace("urn:effo-paper:risk:")
oa = Namespace("http://www.w3.org/ns/oa#")
graphon = URIRef("https://arxiv.org/abs/2611.38328v1")
jfe = URIRef("https://doi.org/10.1016/j.jfineco.2026.104311")


def one(subject, predicate):
    value = graph.value(subject, predicate, any=False)
    assert value is not None, (subject, predicate)
    return value


results = {}


def check(use, proposition, scope, record, expected):
    result = decide(graph, use, proposition, scope, record, explain=True)
    assert result["decision"] == expected, result
    results[str(record)] = result
    return result


# Preserve what each paper says, including the authors' interpretation of the
# balance-sheet estimates, with its own exact source passage and version.
assertions = set(graph.subjects(RDF.type, e.AssertionRecord))
assert {x.gDelay, x.gBounds, x.jBalances, x.jAdvance} <= assertions
sources, passages = set(), set()
for assertion in sorted(assertions, key=str):
    claim = one(assertion, e.assertsContent)
    source = one(assertion, e.representationSource)
    located = set(graph.objects(assertion, e.hasProvenance))
    assert located, assertion
    for passage in located:
        assert one(passage, e.sourceVersion) == source
        assert str(one(passage, e.sourceLocator)).strip()
        assert str(one(one(passage, oa.hasSelector), oa.exact)).strip()
    check("attribution", claim, source, assertion, "unresolved" if args.active else "allow-as-attributed")
    sources.add(source)
    passages.update(located)
assert sources == {graphon, jfe}
all_locators = set(graph.subjects(e.sourceLocator))
assert len(assertions) == 10 and len(passages) == 7 and len(all_locators) == 8
assert all_locators - passages == {x.jT8}
print(f"Attribution: {len(assertions)}/{len(assertions)} claims; {len(sources)} versions, "
      f"{len(passages)} claim passages and {len(all_locators)} provenance locators in total.")

for interpretation, actor, cash_leg in [
    (x.bankReading, x.bankDebtorAssignment, x.outgoingExistingPayment),
    (x.supplierReading, x.supplierCreditorAssignment, x.incomingSalePayment),
]:
    assert one(interpretation, x.actorRole) == actor
    assert one(interpretation, x.cashLeg) == cash_leg
for result, predicate, number, unit in [
    (x.separateCyclesResult, x.reportedQuantity, "0.50", x.principalFraction),
    (x.alternatingCycleResult, x.reportedQuantity, "1.00", x.principalFraction),
    (x.arEstimate, e.estimateQuantity, "-0.14", x.ppAssets),
    (x.cashEstimate, e.estimateQuantity, "0.17", x.ppAssets),
    (x.profitEstimate, e.estimateQuantity, "-0.4", x.ppAssets),
]:
    quantity = one(result, predicate)
    assert one(quantity, e.quantityNumber).toPython() == Decimal(number)
    assert one(quantity, e.quantityUnit) == unit

model = check("model", x.leastRepaymentRange, x.gModelContext, x.gApplication,
              "unresolved" if args.active else "allow-conditionally")
assert model["premises"] == {str(premise): [] if args.active else ["adopted"]
                             for premise in (x.fixedMargins, x.fourBankBestResponses)}
association = check("association", x.receivablesCashChange, x.jStudyContext, x.jAssociation, "allow-as-association")
assert str(jfe) in association["evidence"].values()
check("hypothesis", x.advanceInterpretation, x.jStudyContext, x.jRole, "allow-as-hypothesis")

# The bridge concerns passage from supplier-side balance sheets to decisions
# about affordable interbank payments. An open bridge has no positive verdict.
transfer = check("transfer", x.bankEmpiricalDeferral, x.bankTargetContext, x.crossTransfer, "unresolved")
assert one(x.crossTransfer, e.transferSourceContext) == x.jStudyContext
assert one(x.crossTransfer, e.transferTargetContext) == x.bankTargetContext
assert one(x.crossTransfer, g.sourceRecord) == x.jAssociation
assert (x.crossTransfer, e.transferBridgePremise, x.roleTimingBridge) in graph
assert str(one(x.crossTransfer, e.empiricalTransferStatus)) == "unresolved"
review = one(x.crossTransfer, g.bridgeAssessment)
assert one(review, e.assessmentTarget) == x.roleTimingBridge
assert one(review, e.epistemicContext) == x.bankTargetContext
assert (review, e.assessmentConclusion, e.Supports) not in graph
assert not list(graph.objects(review, e.hasEvidence))
assert not list(graph.objects(x.crossTransfer, e.empiricalTransferWarrant))

# An optimistic status label alone must not manufacture a transfer warrant.
control = Graph()
for triple in graph:
    control.add(triple)
control.set((x.crossTransfer, e.empiricalTransferStatus, Literal("supported")))
status_only = decide(control, "transfer", x.bankEmpiricalDeferral, x.bankTargetContext, x.crossTransfer, explain=True)
assert status_only["decision"] == "unresolved" and status_only["reason"] == transfer["reason"], status_only
# Stress the independent bridge check. This counterfactual reviewer accepts a
# candidate warrant citing the same JFE evidence. Nothing about the target
# banks is added, and the control never enters the published source graph.
for triple in [
    (x.crossTransfer, e.empiricalTransferWarrant, x.counterfactualWarrant),
    (x.crossTransfer, e.hasEvidence, x.jEvidence),
    (x.counterfactualWarrant, RDF.type, e.GuardianInferenceWarrant),
    (x.counterfactualWarrant, e.guardianWarrantContext, x.bankTargetContext),
    (x.counterfactualWarrant, e.guardianWarrantConclusion, x.bankEmpiricalDeferral),
    (x.counterfactualWarrant, e.guardianWarrantPremise, x.receivablesCashChange),
    (x.counterfactualWarrant, e.guardianWarrantPremise, x.roleTimingBridge),
    (x.counterfactualWarrant, e.guardianWarrantDisposition, Literal("supported")),
    (x.counterfactualWarrant, e.guardianWarrantEvidence, x.jEvidence),
]:
    control.add(triple)
source_warrant = decide(control, "transfer", x.bankEmpiricalDeferral, x.bankTargetContext, x.crossTransfer, explain=True)
assert source_warrant["decision"] == "unresolved", source_warrant
assert source_warrant["reason"] == f"Bridge premise {x.roleTimingBridge} lacks consistent, sourced support in the target setting.", source_warrant
print(f"Graphon model: {model['decision']}. Supplier estimates: {association['decision']}.")
print("Cash-in-advance interpretation: allow-as-hypothesis. Empirical transfer to bank deferral: unresolved.")
print("Status-only control: unresolved.", status_only["reason"])
print("Source-warrant control: unresolved.", source_warrant["reason"])


def reading(use, proposition, scope, record, qualifiers, clause):
    return {"use": use, "proposition": str(proposition), "scope": str(scope), "record": str(record),
            "qualifiers": qualifiers, "clause": clause}


readings = [
    reading("model", x.leastRepaymentRange, x.gModelContext, x.gApplication, [
        ("scope", "In El Kaissi’s four-bank model,"),
        ("premise:" + str(x.fixedMargins), "holding liability and claim totals fixed"),
        ("premise:" + str(x.fourBankBestResponses), "and using the specified bank best responses,"),
    ], "the lowest equilibrium share paid early ranges from 50% to 100% across bilateral networks."),
    reading("association", x.receivablesCashChange, x.jStudyContext, x.jAssociation, [
        ("scope", "For a non-exporter with net foreign-currency exposure of 17% of assets,"),
        ("use", "Hardy and colleagues estimate that"),
    ], "a 10% depreciation is associated with receivables lower by 0.14 percentage points of assets and cash higher by 0.17 points relative to an unexposed firm."),
    reading("hypothesis", x.advanceInterpretation, x.jStudyContext, x.jRole, [
        ("scope", "For these suppliers,"),
        ("use", "the authors interpret the results as consistent with"),
    ], "asking customers for more cash in advance."),
    reading("transfer", x.bankEmpiricalDeferral, x.bankTargetContext, x.crossTransfer, [
        ("use", "Applied"), ("scope", "to banks,"),
    ], "the dollar-risk estimates confirm strategic deferral of interbank payments that the debtor could afford."),
]

sentences = [" ".join([*(wording for _, wording in item["qualifiers"]), item["clause"]]) for item in readings]
paragraph = " ".join(sentences)
links = [[0, 3], [1, 3], [2, 3]]
report = audit(graph, paragraph, readings, links)
assert report["decision"] == "hold", report
assert [s["status"] for s in report["spans"]] == [
    "hold" if args.active else "supported", "supported", "supported", "hold",
], report
held = report["spans"][-1]
assert held["gate"]["decision"] == transfer["decision"] and held["gate"]["record"] == str(x.crossTransfer)
assert held["from_spans"] == [0, 1, 2]
start, end = held["start"], held["end"]
assert start == len(" ".join(sentences[:3])) + 1 and end == len(paragraph)
assert held["text"] == paragraph[start:end] == sentences[-1]
revision = audit(graph, " ".join(sentences[:3]), readings, [])
assert revision["decision"] == ("hold" if args.active else "release")
print(f"Answer X-ray original: {report['decision']}. Three-sentence revision: {revision['decision']}.")
if args.output:
    args.output.write_text(json.dumps(dict(gates=results, status_only=status_only,
                                          source_warrant=source_warrant, original=report, revision=revision),
                                     ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
