"""One reviewed source comparison, with small changes to senses, units or provenance."""
from pathlib import Path
import unittest

from rdflib import Graph, Literal, Namespace, RDFS
from scripts.answer_xray import audit, annotation_graph
from scripts.epistemic_gate import decide
from scripts.meaning_review import E, G

X = Namespace("urn:demand:")
EXAMPLE = Path(__file__).resolve().parents[1] / "validation/examples/epistemology/demand_meaning_comparison.ttl"


class MeaningReviewTests(unittest.TestCase):
    def setUp(self):
        self.graph = Graph().parse(EXAMPLE)
        # The synthetic modified comparisons exercise approved attributions.
        for assertion in (X.a, X.b):
            self.graph.add((assertion, E.reviewStatus, E.Approved))
        self.comparison = dict(use="contradiction", record=str(X.comparison), scope=str(X.reviewSetting),
                               proposition=str(X.papersDisagree), clause="the findings conflict.",
                               qualifiers=[["scope", "for this market,"], ["use", "comparing the two reports,"]])
        self.readings = [
            dict(use="attribution", record=str(X.a), scope=str(X.paperA), proposition=str(X.volumeFell),
                 clause="volume fell.", qualifiers=[["scope", "according to A,"]]),
            dict(use="attribution", record=str(X.b), scope=str(X.paperB), proposition=str(X.expenditureRose),
                 clause="spending rose.", qualifiers=[["scope", "according to B,"]]),
            self.comparison,
        ]
        self.headline = "For this market, comparing the two reports, the findings conflict."

    def decision(self, use="contradiction", prop=X.papersDisagree, scope=X.reviewSetting):
        return decide(self.graph, use, prop, scope, X.comparison, explain=True)

    def equivalent(self, relation):
        self.graph.set((X.b, RDFS.label, Literal("physical purchases")))
        self.graph.set((X.b, E.assertsContent, X.unitsRose))
        self.graph.set((X.senseB, E.scopedReferentInterpretationRecordProposition, X.unitsRose))
        self.graph.set((X.senseB, E.scopedReferentInterpretationRecordCandidateReferent, X.quantityPurchased))
        self.graph.set((X.senseB, G.operationalMeasure, X.unitsSold))
        self.graph.set((X.comparison, G.meaningOutcome, Literal("equivalent")))
        self.graph.set((X.comparison, G.meaningRationale, Literal("Both passages count the same physical units.")))
        self.graph.set((X.comparison, G.findingRelation, Literal(relation)))

    def test_demand_keeps_individual_attributions_and_holds_the_headline(self):
        text = "According to A, volume fell. According to B, spending rose. " + self.headline
        result = audit(self.graph, text, self.readings, [[0, 2], [1, 2]])
        self.assertEqual([s["status"] for s in result["spans"]], ["supported", "supported", "hold"])
        unit = result["spans"][2]
        self.assertIn("higher price", unit["gate"]["reason"])
        self.assertEqual(set(unit["independently_supported_wordings"]),
                         {"According to A, volume fell.", "According to B, spending rose."})
        pair, = unit["gate"]["meaning_reviews"]
        self.assertEqual(pair["left"]["terms"], pair["right"]["terms"])
        self.assertNotEqual(pair["left"]["concept"], pair["right"]["concept"])
        self.assertEqual(pair["right"]["passages"], ["Section 2, expenditure series"])
        self.assertTrue(list(annotation_graph(text, result).subjects(G.meaningReview, X.comparison)))

    def test_different_terms_can_support_a_real_contradiction(self):
        self.equivalent("contradiction")
        self.assertEqual(self.decision()["decision"], "allow-as-contradiction")
        self.assertEqual(self.decision("agreement")["decision"], "unresolved")
        self.readings[1].update(clause="purchases rose.", proposition=str(X.unitsRose))
        text = "According to A, volume fell. According to B, purchases rose. " + self.headline
        self.assertEqual(audit(self.graph, text, self.readings, [[0, 2], [1, 2]])["decision"], "release")
        self.assertEqual(audit(self.graph, text, self.readings, [[0, 2]])["decision"], "hold")

    def test_meaning_equivalence_alone_does_not_establish_agreement(self):
        self.equivalent("agreement")
        self.graph.set((X.senseB, E.scopedReferentInterpretationRecordProposition, X.purchasesFell))
        self.graph.set((X.b, E.assertsContent, X.purchasesFell))
        self.graph.set((X.comparison, E.scopedGeneralisationAssessmentCandidateConclusion, X.papersAgree))
        self.assertEqual(self.decision("agreement", X.papersAgree)["decision"], "allow-as-agreement")
        self.assertEqual(self.decision("agreement", X.other)["decision"], "unresolved")
        self.assertEqual(self.decision("agreement", X.papersAgree, X.other)["decision"], "unresolved")
        self.graph.remove((X.comparison, G.findingRelation, None))
        self.assertEqual(self.decision("agreement", X.papersAgree)["decision"], "unresolved")

    def test_conversion_is_required_in_graph_and_final_wording(self):
        condition = "after converting cases to bottles"
        self.equivalent("contradiction")
        self.graph.set((X.senseB, G.operationalMeasure, X.cases))
        self.graph.set((X.comparison, G.meaningOutcome, Literal("conditional")))
        self.assertEqual(self.decision()["decision"], "unresolved")
        self.graph.add((X.comparison, G.meaningCondition, Literal(condition)))
        self.assertEqual(self.decision()["limitations"], [condition])
        self.assertEqual(audit(self.graph, self.headline, self.readings)["decision"], "hold")
        self.comparison["qualifiers"].append(["limitation:" + condition, condition + ","])
        omitted = audit(self.graph, self.headline, self.readings)["spans"][0]
        self.assertEqual(omitted["status"], "hold")
        self.assertEqual(audit(self.graph, omitted["qualified_wording"], self.readings)["decision"], "release")

    def test_unclear_or_missing_source_and_conflicting_reviews(self):
        self.equivalent("contradiction")
        self.graph.set((X.comparison, G.meaningOutcome, Literal("unclear")))
        self.assertEqual(self.decision()["meaning_reviews"][0]["outcome"], "unclear")
        self.assertEqual(self.decision()["decision"], "unresolved")
        self.graph.set((X.comparison, G.meaningOutcome, Literal("equivalent")))
        for p, o in self.graph.predicate_objects(X.comparison):
            self.graph.add((X.secondReview, p, o))
        self.graph.set((X.secondReview, G.meaningOutcome, Literal("different")))
        self.assertEqual(self.decision()["decision"], "unresolved")
        self.graph.remove((X.secondReview, None, None))
        self.graph.remove((X.passageA, E.sourceLocator, None))
        self.assertEqual(self.decision()["decision"], "unresolved")
        self.graph.set((X.passageA, E.sourceLocator, Literal("Table 1")))
        self.graph.set((X.passageA, E.sourceVersion, X.paperB))
        self.assertEqual(self.decision()["decision"], "unresolved")
