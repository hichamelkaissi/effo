"""Run the journal markup comparison with the pinned EFFO checkout and case.ttl."""
from decimal import Decimal
from pathlib import Path
import sys

from rdflib import Graph, Namespace, RDF, URIRef

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
from scripts.epistemic_gate import decide
from scripts.answer_xray import audit

case_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name("case.ttl")
graph = Graph().parse(case_path, format="turtle")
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
for assertion in assertions:
    claim = graph.value(assertion, e.assertsContent, any=False)
    version = graph.value(assertion, e.representationSource, any=False)
    provenance = graph.value(assertion, e.hasProvenance, any=False)
    selector = graph.value(provenance, oa.hasSelector, any=False)
    assert graph.value(provenance, e.sourceVersion, any=False) == version
    assert graph.value(provenance, e.sourceLocator, any=False)
    assert graph.value(selector, oa.exact, any=False)
    outcome = decide(graph, "attribution", claim, version, assertion, explain=True)
    assert outcome["decision"] == "allow-as-attributed", outcome
    sources.add(version)
    provenances.add(provenance)
assert sources == {qje, ecta} and len(provenances) == 7
assert (x.stabilityChallenge, e.candidateDefeaterTargetProposition, x.unconditionalTransfer) in graph
assert (x.stabilityChallenge, e.referencesProposition, x.stabilityPremise) in graph
print("Source attributions: 10/10 allowed; 2 journal versions, 7 located passages.")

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
assert [span["status"] for span in report["spans"]] == ["supported"] * 3 + ["hold"], report
held = report["spans"][-1]
start, end = held["start"], held["end"]
assert (start, end) == (paragraph.index(sentences[-1]), len(paragraph))
assert held["text"] == paragraph[start:end] == sentences[-1]
assert held["from_spans"] == [0, 1] and held["gate"]["meaning_reviews"][0]["outcome"] == "different"
assert set(held["independently_supported_wordings"]) == set(sentences[:2])
assert audit(graph, " ".join(sentences[:3]), readings, [])["decision"] == "release"
print("Answer X-ray: three supported spans; unsupported span [%s,%s): %s" % (start, end, held["text"]))
print("Three-sentence paragraph with that inference removed: release.")
