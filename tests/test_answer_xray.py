import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from rdflib import Graph, Literal, Namespace, RDF

from scripts.answer_xray import annotation_graph, audit
from scripts.epistemic_gate import E

X = Namespace("urn:xray:")


def reading(use, clause, proposition, record, qualifiers, scope=X.context):
    return dict(use=use, clause=clause, proposition=str(proposition), scope=str(scope),
                record=str(record), qualifiers=qualifiers)


class AnswerXrayTests(unittest.TestCase):
    def setUp(self):
        self.graph = Graph()
        self.graph.parse(data="""
            @prefix e: <https://w3id.org/effo/> .
            @prefix x: <urn:xray:> .
            x:assertion a e:AssertionRecord ; e:assertsContent x:fall ; e:reviewStatus e:Approved ; e:hasProvenance x:prov .
            x:prov a e:ProvenanceRecord ; e:sourceVersion x:source .
            x:source a e:SourceVersion .
            x:review a e:GuardianEpistemicDisposition ; e:guardianDispositionProposition x:fall ;
                e:guardianDispositionContext x:context ; e:guardianDispositionStatus "supported" ;
                e:guardianDispositionWarrant x:warrant .
            x:warrant a e:GuardianInferenceWarrant, e:CausalIdentificationArgument ;
                e:guardianWarrantConclusion x:fall ; e:guardianWarrantContext x:context ;
                e:guardianWarrantDisposition "supported" ; e:guardianWarrantPremise x:fixed ;
                e:guardianWarrantEvidence x:item ; e:guardianWarrantLimitation "sample period only" .
            x:item a e:EvidenceItem ; e:evidenceSource x:source .
        """, format="turtle")
        self.attribution = reading("attribution", "stress reduced lending.", X.fall, X.assertion,
                                   [["scope", "according to the report,"]], X.source)
        self.causal = reading("empirical-cause", "stress reduced lending.", X.fall, X.review,
                              [["scope", "among the sampled banks,"],
                               ["limitation:sample period only", "during the sample period,"]])

    def model_reading(self, proposition, clause, condition):
        rule = X["rule-" + str(proposition).split(":")[-1]]
        record = X["review-" + str(proposition).split(":")[-1]]
        assessment = X["assessment-" + str(condition).split(":")[-1]]
        for s, p, o in [
            (record, RDF.type, E.ConditionalRuleApplicationAssessment),
            (record, E.ruleApplicationAssessmentModel, X.model),
            (record, E.ruleApplicationAssessmentContext, X.context),
            (record, E.ruleApplicationAssessmentRule, rule),
            (record, E.ruleApplicationCandidateConclusion, proposition),
            (rule, RDF.type, E.ScopedInferenceRule), (rule, E.ruleSpecification, X.model),
            (rule, E.ruleContext, X.context), (rule, E.ruleConclusion, proposition),
            (rule, E.rulePremise, condition), (record, E.ruleApplicationPremiseAssessment, assessment),
            (assessment, RDF.type, E.AssumptionAssessment), (assessment, E.assessedProposition, condition),
            (assessment, E.modelAssumptionAssessment, X.model),
            (assessment, E.hasScopeContext, X.context),
            (record, E.premiseApplicabilityStatus, Literal("assumptions-satisfied")),
            (assessment, E.assumptionDisposition, Literal("adopted")),
        ]:
            self.graph.add((s, p, o))
        return reading("model", clause, proposition, record,
                       [["scope", "in this model,"], ["premise:" + str(condition), "under the stated condition,"]])

    def test_headline_loses_attribution_and_offsets_refer_to_original(self):
        text = "# Stress reduced lending.\nAccording to the report, stress reduced lending."
        answer = audit(self.graph, text, [self.attribution])
        headline, body = answer["spans"]
        self.assertEqual(answer["decision"], "hold")
        self.assertEqual(headline["omitted"], {"scope": "according to the report,"})
        self.assertEqual(headline["qualified_wording"], body["text"])
        self.assertEqual(body["status"], "supported")
        for span in answer["spans"]:
            self.assertEqual(span["text"], text[span["start"]:span["end"]])

    def test_causal_gap_can_be_closed_but_scope_survives(self):
        text = "Among the sampled banks, during the sample period, stress reduced lending."
        check = lambda: audit(self.graph, text, [self.causal])["spans"][0]
        self.assertEqual(check()["gate"]["evidence"], {str(X.item): str(X.source)})
        self.assertEqual(check()["status"], "supported")
        self.graph.remove((X.warrant, RDF.type, E.CausalIdentificationArgument))
        self.assertEqual(check()["status"], "hold")
        self.graph.add((X.warrant, RDF.type, E.CausalIdentificationArgument))
        self.graph.add((X.objection, E.guardianChallengeWarrant, X.warrant))
        self.assertEqual(check()["gate"]["challenges"], [str(X.objection)])
        self.assertEqual(check()["status"], "hold")
        self.graph.remove((X.objection, E.guardianChallengeWarrant, X.warrant))
        self.assertEqual(check()["status"], "supported")
        limited = audit(self.graph, text.replace("during the sample period, ", ""), [self.causal])
        self.assertIn("limitation:sample period only", limited["spans"][0]["omitted"])

    def test_mapping_cannot_discard_a_required_model_assumption(self):
        model = self.model_reading(X.fall, "lending falls.", X.fixed)
        text = "In this model, lending falls."
        missing = audit(self.graph, text, [model])["spans"][0]
        self.assertEqual(missing["gate"]["premises"], {str(X.fixed): ["adopted"]})
        self.assertIn("premise:" + str(X.fixed), missing["omitted"])
        self.assertEqual(audit(self.graph, missing["qualified_wording"], [model])["decision"], "release")
        model["qualifiers"].pop()
        result = audit(self.graph, text, [model])["spans"][0]
        self.assertEqual(result["status"], "hold")
        self.assertIn("premise:" + str(X.fixed), result["findings"][0])

    def test_missing_and_rejected_premises_have_different_outcomes(self):
        model = self.model_reading(X.fall, "lending falls.", X.fixed)
        text = "In this model, under the stated condition, lending falls."
        self.graph.remove((X["assessment-fixed"], E.assumptionDisposition, None))
        check = lambda: audit(self.graph, text, [model])["spans"][0]["gate"]
        self.assertEqual(check()["decision"], "unresolved")
        self.graph.add((X["assessment-fixed"], E.assumptionDisposition, Literal("rejected")))
        self.assertEqual(check()["decision"], "blocked-for-application")

    def test_connected_inferences_and_unrelated_premise(self):
        a = self.model_reading(X.fixed, "funding is fixed.", X.anchor)
        b = self.model_reading(X.fall, "lending falls.", X.fixed)
        c = self.model_reading(X.other, "supply rises.", X.anchor)
        prefix = "In this model, under the stated condition, "
        text = prefix + a["clause"] + " Therefore, " + prefix + b["clause"]
        self.assertEqual(audit(self.graph, text, [a, b])["decision"], "release")
        bad = audit(self.graph, text.replace(a["clause"], c["clause"]), [b, c])
        self.assertEqual(bad["spans"][1]["from_spans"], [0])
        self.assertIn("premises", bad["spans"][1]["findings"][-1])
        cycle = audit(self.graph, text, [a, b], [[1, 0]])
        self.assertTrue(all(s["status"] == "hold" for s in cycle["spans"]))

    def test_implied_jump_from_attribution_with_independently_licensed_conclusion(self):
        # Even when each sentence is individually defensible, the link can fail.
        a = dict(self.attribution, proposition=str(X.fixed), clause="funding was fixed.")
        self.graph.set((X.assertion, E.assertsContent, X.fixed))
        text = ("According to the report, funding was fixed. "
                "Among the sampled banks, during the sample period, stress reduced lending.")
        pair = [a, self.causal]
        self.assertEqual(audit(self.graph, text, pair)["decision"], "hold")
        self.assertEqual(audit(self.graph, text, pair, [])["decision"], "release")
        step = audit(self.graph, text, pair, [[0, 1]])["spans"][1]
        self.assertEqual(step["status"], "hold")
        self.assertIn("separate warrant", step["findings"][-1])

    def test_unknown_ambiguous_empty_and_revised_answers(self):
        for text, readings in [
            ("", []), ("# A new claim", []),
            ("According to the report, stress reduced lending. All banks failed.", [self.attribution]),
            ("According to the report, stress reduced lending.", [self.attribution] * 2),
            ("According to the report, stress did not reduce lending.", [self.attribution]),
            ("According to the report, stress reduced lending.", [dict(self.attribution, use="forecast")]),
        ]:
            with self.subTest(text=text):
                self.assertEqual(audit(self.graph, text, readings)["decision"], "hold")

    def test_separate_queryable_graph_and_speculative_alternative(self):
        before = set(self.graph)
        text = "Stress reduced lending."
        reading = dict(self.attribution, possible_alternatives=["Could credit demand have fallen?"])
        result = audit(self.graph, text, [reading])
        self.assertEqual(result["spans"][0]["gate"]["challenges"], [])
        output = annotation_graph(text, result)
        graph = Graph().parse(data=output.serialize(format="turtle"), format="turtle")
        oa = Namespace("http://www.w3.org/ns/oa#")
        node, = graph.subjects(RDF.type, oa.Annotation)
        selector = graph.value(graph.value(node, oa.hasTarget), oa.hasSelector)
        self.assertEqual((int(graph.value(selector, oa.start)), int(graph.value(selector, oa.end))),
                         (0, len(text)))
        body = json.loads(str(graph.value(graph.value(node, oa.hasBody), RDF.value)))
        self.assertEqual(body["possible_alternatives"], reading["possible_alternatives"])
        self.assertEqual(set(self.graph), before)

    def test_cli_returns_json_and_exit_status(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.graph.serialize(folder / "snapshot.ttl", format="turtle")
            (folder / "readings.json").write_text(json.dumps([self.attribution]), encoding="utf-8")
            for sentence, code in [("According to the report, stress reduced lending.", 0),
                                   ("Stress reduced lending.", 1)]:
                (folder / "answer.txt").write_text(sentence, encoding="utf-8")
                proc = subprocess.run([sys.executable, "-m", "scripts.answer_xray",
                                       folder / "snapshot.ttl", folder / "readings.json", folder / "answer.txt"],
                                      cwd=root, capture_output=True, text=True)
                self.assertEqual(proc.returncode, code, proc.stderr)
                self.assertEqual(json.loads(proc.stdout)["spans"][0]["text"], sentence)
