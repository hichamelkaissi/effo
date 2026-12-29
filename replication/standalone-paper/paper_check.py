"""Run the journal markup comparison with the pinned EFFO checkout and case.ttl."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import sys

from rdflib import Graph, Namespace, RDF, URIRef

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path)
parser.add_argument("case", nargs="?", type=Path, default=Path(__file__).with_name("case.ttl"))
parser.add_argument("--active", action="store_true", help="Check the active decisions on the original case")
parser.add_argument("--output", type=Path)
args = parser.parse_args()
root = args.root.resolve()
sys.path.insert(0, str(root))
from scripts.epistemic_gate import decide
from scripts.answer_xray import audit

graph = Graph().parse(args.case, format="turtle")
x = Namespace("urn:effo-paper:markups:")
qje = URIRef("https://doi.org/10.1093/qje/qjz041")
ecta = URIRef("https://doi.org/10.3982/ECTA22733")
e = Namespace("https://w3id.org/effo/")
for assertion, estimates in [
    (x.trendA, {x.us1980Estimate: "1.21", x.us2016Estimate: "1.61"}),
    (x.trendB, {}),
    (x.levelA, {x.us2016Estimate: "1.61"}),
    (x.levelB, {x.frRevenueEstimate: "1.08", x.frQuantityEstimate: "1.45"}),
]:
    actual = {}
    for estimate in graph.objects(assertion, e.referencesAccount):
        quantity = graph.value(estimate, e.estimateQuantity, any=False)
        assert graph.value(quantity, e.quantityUnit, any=False) == x.markupRatio
        actual[estimate] = graph.value(quantity, e.quantityNumber, any=False).toPython()
    assert actual == {node: Decimal(number) for node, number in estimates.items()}
# Each asserted claim must retain its original source and a selected verbatim passage.
sources = set()
provenances = set()
assertions = set(graph.subjects(RDF.type, e.AssertionRecord))
assert len(assertions) == 10
oa = Namespace("http://www.w3.org/ns/oa#")
attributions = {}
for assertion in sorted(assertions, key=str):
    claim = graph.value(assertion, e.assertsContent, any=False)
    version = graph.value(assertion, e.representationSource, any=False)
    provenance = graph.value(assertion, e.hasProvenance, any=False)
    selector = graph.value(provenance, oa.hasSelector, any=False)
    assert graph.value(provenance, e.sourceVersion, any=False) == version
    assert graph.value(provenance, e.sourceLocator, any=False)
    assert graph.value(selector, oa.exact, any=False)
    outcome = decide(graph, "attribution", claim, version, assertion, explain=True)
    assert outcome["decision"] == ("unresolved" if args.active else "allow-as-attributed"), outcome
    attributions[str(assertion)] = outcome
    sources.add(version)
    provenances.add(provenance)
assert sources == {qje, ecta} and len(provenances) == 7
assert (x.stabilityChallenge, e.candidateDefeaterTargetProposition, x.unconditionalTransfer) in graph
assert (x.stabilityChallenge, e.referencesProposition, x.stabilityPremise) in graph
print(f"Source attributions: {sum(x['decision'] == 'allow-as-attributed' for x in attributions.values())}/10 allowed; "
      "2 journal versions, 7 located passages.")

agreement = decide(graph, "agreement", x.usTrend, x.review, x.trendComparison, explain=True)
assert agreement["decision"] == "allow-as-agreement", agreement
print("Documentary agreement on the reported U.S. trend:", agreement["decision"])

independence = decide(graph, "corroboration", x.usTrend, x.review, x.reviewedTrend, explain=True)
assert independence["decision"] == "unresolved", independence
assert len(independence["routes"]) == 2, independence
assert any("documented shared origin" in pair["findings"] for pair in independence["dependence"]), independence
print("Independent corroboration: unresolved; dependence trace: documented shared origin.")

levels = decide(graph, "contradiction", x.levelsConflict, x.review, x.levelComparison, explain=True)
assert levels["decision"] == "unresolved", levels
pair, = levels["meaning_reviews"]
assert pair["outcome"] == "different" and pair["left"]["passages"] and pair["right"]["passages"]
print("Contradiction between the U.S. and French level estimates: unresolved (different estimands).")


# The first two source-qualified sentences identify the numerical estimates.
# Check the same paragraph with and without an unwarranted final inference.
sentences = [
    "De Loecker and colleagues report an average American markup of 1.61 in 2016.",
    "De Ridder and colleagues report that the French revenue-based and quantity-based series averaged 1.08 and 1.45.",
    "In the French study, Figure 5 indexes both series to one in 2010.",
    "Taken together, these figures give conflicting estimates of the same level.",
]

def reading(use, record, scope, proposition, prefix, clause):
    return {"use": use, "record": str(record), "scope": str(scope), "proposition": str(proposition),
            "qualifiers": [["scope", prefix]], "clause": clause}

readings = [
    reading("attribution", x.levelA, qje, x.usLevel, "De Loecker and colleagues report",
            "an average American markup of 1.61 in 2016."),
    reading("attribution", x.levelB, ecta, x.frenchLevels, "De Ridder and colleagues report",
            "that the French revenue-based and quantity-based series averaged 1.08 and 1.45."),
    reading("attribution", x.indexClaim, ecta, x.indexProposition, "In the French study,",
            "Figure 5 indexes both series to one in 2010."),
    reading("contradiction", x.levelComparison, x.review, x.levelsConflict, "Taken together,",
            "these figures give conflicting estimates of the same level."),
]
paragraph = " ".join(sentences)
report = audit(graph, paragraph, readings, [[0, 3], [1, 3]])
assert report["decision"] == "hold", report
assert [span["status"] for span in report["spans"]] == (["hold"] * 4 if args.active else ["supported"] * 3 + ["hold"]), report
held = report["spans"][-1]
start, end = held["start"], held["end"]
assert (start, end) == (paragraph.index(sentences[-1]), len(paragraph))
assert held["text"] == paragraph[start:end] == sentences[-1]
assert held["from_spans"] == [0, 1] and held["gate"]["meaning_reviews"][0]["outcome"] == "different"
assert set(held.get("independently_supported_wordings", [])) == (set() if args.active else set(sentences[:2]))
revision = audit(graph, " ".join(sentences[:3]), readings, [])
assert revision["decision"] == ("hold" if args.active else "release")
print(f"Answer X-ray original: {report['decision']}. Three-sentence revision: {revision['decision']}.")
if args.output:
    args.output.write_text(json.dumps(dict(attributions=attributions, agreement=agreement,
                                          corroboration=independence, comparison=levels,
                                          original=report, revision=revision), ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
