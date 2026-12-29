"""Hand-built graphs, one change to the evidence or proposed wording per check."""
import unittest
from pathlib import Path

from rdflib import Graph, Literal, Namespace, RDF

from scripts.answer_xray import audit
from scripts.epistemic_gate import decide
from scripts.evidence_review import A, E, G, I, P
from scripts.faithfulness import F

X = Namespace("urn:example:")
PREFIXES = """
@prefix e: <https://w3id.org/effo/> .
@prefix g: <urn:effo:gate:> .
@prefix a: <urn:effo:guardian-accountability:phase6:> .
@prefix p: <urn:effo:guardian-review-policy:phase5:> .
@prefix i: <urn:effo:guardian-identification:phase8:> .
@prefix adopt: <urn:effo:empirical-adoption:> .
@prefix x: <urn:example:> .
"""


class GateReviewTests(unittest.TestCase):
    def add(self, ttl):
        self.graph.parse(data=PREFIXES + ttl, format="turtle")

    def setUp(self):
        self.graph = Graph()
        self.add("""
          x:r a e:GuardianEpistemicDisposition ; e:guardianDispositionStatus "supported" ;
              e:guardianDispositionProposition x:claim ; e:guardianDispositionContext x:ctx ;
              e:guardianDispositionWarrant x:w .
          x:w a e:GuardianInferenceWarrant, e:CausalIdentificationArgument ;
              e:guardianWarrantContext x:ctx ; e:guardianWarrantConclusion x:claim ;
              e:guardianWarrantPremise x:p ; e:guardianWarrantEvidence x:item ;
              e:guardianWarrantDisposition "supported" .
          x:item a e:EvidenceItem ; e:evidenceSource x:version .
          x:version a e:SourceVersion .
        """)

    def gate(self, use="empirical-cause", record=X.r, prop=X.claim, scope=X.ctx):
        return decide(self.graph, use, prop, scope, record, explain=True)

    def second_route(self):
        self.add("""
          x:r e:guardianDispositionWarrant x:w2 .
          x:w2 a e:GuardianInferenceWarrant, e:CausalIdentificationArgument ;
              e:guardianWarrantContext x:ctx ; e:guardianWarrantConclusion x:claim ;
              e:guardianWarrantPremise x:p2 ; e:guardianWarrantEvidence x:item2 ;
              e:guardianWarrantDisposition "supported" .
          x:item2 a e:EvidenceItem ; e:evidenceSource x:version2 . x:version2 a e:SourceVersion .
        """)

    def independence(self):
        self.add("""
          x:pair a e:EvidenceDependenceRecord ; e:evidenceDependenceMember x:item, x:item2 .
          x:investigation a a:DependencyInvestigation ; a:investigatedDependence x:pair ;
              e:epistemicContext x:ctx ; e:assessmentTarget x:claim ; g:threat "miscoding" ;
              a:investigationStatus "examined" ; a:investigationSource x:version2 ;
              a:investigationMethod x:method ; a:investigationEvidence x:item2 ;
              a:investigationFinding "Independent collection and coding were reviewed." ;
              g:dependenceOutcome "independent-for-this-threat" .
          x:method a e:AssessmentMethod .
        """)

    def comparable_sources(self):
        # Use the two passage-backed interpretations in the documentary example.
        doc = Namespace("urn:demand:")
        self.graph.parse(Path(__file__).resolve().parents[1] / "validation/examples/epistemology/demand_meaning_comparison.ttl")
        self.graph.set((doc.a, E.representationSource, X.version))
        self.graph.set((doc.passageA, E.sourceVersion, X.version))
        self.graph.set((doc.b, E.representationSource, X.version2))
        self.graph.set((doc.passageB, E.sourceVersion, X.version2))
        self.graph.set((doc.comparison, E.scopedGeneralisationAssessmentCandidateConclusion, X.claim))
        self.graph.set((doc.comparison, E.scopedGeneralisationAssessmentReviewContext, X.ctx))
        # Both papers report the same volume result in this alternative snapshot.
        self.graph.set((doc.senseB, E.scopedReferentInterpretationRecordCandidateReferent, doc.quantityPurchased))
        self.graph.set((doc.senseB, G.operationalMeasure, doc.unitsSold))
        self.graph.set((doc.senseB, E.scopedReferentInterpretationRecordProposition, doc.volumeFell))
        self.graph.set((doc.b, E.assertsContent, doc.volumeFell))
        self.graph.set((doc.comparison, G.meaningOutcome, Literal("equivalent")))
        self.graph.set((doc.comparison, G.meaningRationale, Literal("Both series count units purchased.")))
        self.graph.add((X.r, G.meaningReview, doc.comparison))
        for item in (X.item, X.item2):
            self.graph.add((item, E.referencesProposition, doc.volumeFell))

    def objection(self):
        self.add("""
          x:o a a:ObjectionRecord ; e:guardianChallengeWarrant x:w ;
              e:guardianChallengeDefeater x:def ; a:objectionStatus "open" ;
              g:affectedGround x:item ; g:threat "miscoding" .
          x:def e:candidateDefeaterChallengeKind "undercutting" ;
              e:candidateDefeaterTargetProposition x:claim .
        """)

    def test_open_undercutter_can_leave_an_independent_route(self):
        self.objection()
        self.second_route()
        self.assertEqual(self.gate()["decision"], "unresolved")
        self.independence()
        review = self.gate()
        self.assertEqual(review["warrants"], {str(X.w2): [str(X.p2)]})
        self.assertEqual(review["challenges"], [str(X.o)])
        self.graph.set((X.investigation, G.threat, Literal("attrition")))
        self.assertEqual(self.gate()["decision"], "unresolved")

    def test_rebuttal_targets_all_routes_and_premise_attack_propagates(self):
        self.second_route()
        self.independence()
        self.objection()
        self.graph.set((X["def"], E.candidateDefeaterChallengeKind, Literal("rebutting")))
        self.assertIn("conclusion itself", self.gate()["reason"])
        self.graph.set((X.o, G.affectedGround, X.p2))
        self.graph.set((X["def"], E.candidateDefeaterTargetProposition, X.p2))
        self.assertEqual(self.gate()["decision"], "unresolved")

    def test_documented_response_restores_warrant_and_keeps_history(self):
        self.objection()
        self.graph.set((X.o, A.objectionStatus, Literal("addressed")))
        self.assertEqual(self.gate()["decision"], "unresolved")
        self.add("""
          x:o a:objectionProposition x:claim ; a:responseEvidence x:item ; a:responseSource x:version ;
              a:responseRationale "The corrected coding was checked against original entries." .
          x:revision a a:ReassessmentRecord ; a:reviewedObjection x:o ; a:priorReview x:before ;
              a:resultingReview x:after ; a:reviewer x:reviewer ; a:reviewedAt "2025-02-02" ;
              a:accountabilityStatus "documented-for-human-review" ; a:reviewMethod x:method ;
              a:reassessmentRationale "Correction addresses the recorded error" .
          x:method a e:AssessmentMethod .
          x:revision a:previousDisposition x:old ; a:revisedDisposition x:r ; a:revisionRecord x:edge .
          x:old a e:GuardianEpistemicDisposition ; e:guardianDispositionProposition x:claim ;
              e:guardianDispositionContext x:ctx ; e:guardianDispositionStatus "challenged" .
          x:edge a e:GuardianBeliefRevision ; e:guardianRevisionEarlier x:old ; e:guardianRevisionLater x:r .
          x:before a p:EvidenceReview ; p:asOf "2025-02-01" ; p:reviewWarrant x:w .
          x:after a p:EvidenceReview ; p:asOf "2025-02-02" ; p:reviewWarrant x:w ; p:reviewOutcome "ready-for-human-review" .
          x:reviewer a e:EconomicAgent .
        """)
        proposed = self.gate()
        self.assertEqual(proposed["decision"], "unresolved")
        self.assertNotIn(str(X.old), proposed["superseded"])
        self.graph.set((X.after, P.reviewOutcome, Literal("accepted")))
        self.graph.set((X.revision, A.accountabilityStatus, Literal("accepted")))
        self.assertEqual(self.gate()["decision"], "allow-as-reviewed")
        self.assertEqual(self.gate()["routes"][0]["objections"][0]["resolution"], str(X.revision))
        self.assertIn(str(X.old), self.gate()["superseded"])
        self.assertEqual(self.gate(record=X.old)["decision"], "unresolved")
        self.graph.set((X.after, P.reviewWarrant, X.other))
        self.assertEqual(self.gate()["decision"], "unresolved")

    def test_corroboration_requires_independence_and_different_origins(self):
        self.second_route()
        self.assertEqual(self.gate("corroboration")["decision"], "unresolved")
        self.independence()
        self.assertEqual(self.gate("corroboration")["decision"], "unresolved")
        self.comparable_sources()
        self.assertEqual(self.gate("corroboration")["decision"], "allow-as-corroborated")
        for field in (G.dataset, G.measurementProcedure, G.identifyingAssumption):
            self.graph.add((X.item, field, X.shared))
            self.graph.add((X.item2, field, X.shared))
            self.assertEqual(self.gate("corroboration")["decision"], "unresolved")
            self.graph.remove((None, field, X.shared))
        self.graph.set((X.item2, E.evidenceSource, X.version))
        self.assertEqual(self.gate("corroboration")["decision"], "unresolved")
        self.assertEqual(self.gate()["decision"], "allow-as-reviewed")

    def test_defective_encoding_withdraws_only_dependent_routes(self):
        self.second_route()
        self.independence()
        self.comparable_sources()
        self.assertEqual(self.gate("corroboration")["decision"], "allow-as-corroborated")
        for predicate, value in [
            (RDF.type, E.FaithfulnessAssessment), (E.assessmentTarget, X.item),
            (E.assessmentReference, X.version), (E.epistemicContext, X.ctx),
            (E.assessmentMethod, X.method), (E.assessor, X.reviewer),
            (E.assessmentKind, E.EpistemicEvaluation), (E.hasEvidence, X.item2),
            (E.assessmentConclusion, F.unfaithful), (E.assessmentFailureMode, F.distortion),
        ]:
            self.graph.add((X.encoding, predicate, value))
        outcome = self.gate()
        self.assertEqual(outcome["decision"], "allow-as-reviewed")
        self.assertEqual(outcome["warrants"], {str(X.w2): [str(X.p2)]})
        self.assertEqual(self.gate("corroboration")["decision"], "unresolved")
        self.graph.set((X.w2, E.guardianWarrantEvidence, X.item))
        self.assertEqual(self.gate()["decision"], "unresolved")

    def test_indirect_circular_route_has_no_authority(self):
        self.add("""
          x:wp a e:GuardianInferenceWarrant ; e:guardianWarrantConclusion x:p ;
              e:guardianWarrantContext x:ctx ; e:guardianWarrantPremise x:loop ;
              e:guardianWarrantDisposition "supported" ; e:guardianWarrantEvidence x:item .
          x:wloop a e:GuardianInferenceWarrant ; e:guardianWarrantConclusion x:loop ;
              e:guardianWarrantContext x:ctx ; e:guardianWarrantPremise x:claim ;
              e:guardianWarrantDisposition "supported" ; e:guardianWarrantEvidence x:item .
        """)
        self.assertEqual(self.gate()["decision"], "unresolved")
        self.assertIn("circular", self.gate()["reason"])
        self.second_route()
        self.assertEqual(self.gate()["warrants"], {str(X.w2): [str(X.p2)]})

    def test_strict_warrant_review_keeps_an_independently_faithful_route(self):
        self.second_route()
        self.independence()
        self.comparable_sources()
        for index, (target, source) in enumerate((
            (X.w, X.ctx), (X.w2, X.ctx), (X.p, X.ctx), (X.p2, X.ctx),
            (X.item, X.version), (X.item2, X.version2),
        )):
            record = X[f"strict-{index}"]
            for predicate, value in (
                (RDF.type, E.FaithfulnessAssessment), (E.assessmentTarget, target),
                (E.assessmentReference, source), (E.epistemicContext, X.ctx),
                (E.assessmentConclusion, F.faithful), (E.assessmentKind, E.EpistemicEvaluation),
                (E.assessor, X.reviewer), (E.assessmentMethod, X.method), (E.hasEvidence, X.item),
            ):
                self.graph.add((record, predicate, value))
        def run(use):
            return decide(self.graph, use, X.claim, X.ctx, X.r, explain=True, strict_fidelity=True)

        self.assertEqual(run("corroboration")["decision"], "allow-as-corroborated")
        self.graph.remove((X["strict-1"], None, None))
        result = run("empirical-cause")
        self.assertEqual(result["decision"], "allow-as-reviewed")
        self.assertEqual(set(result["warrants"]), {str(X.w)})
        self.assertEqual(run("corroboration")["decision"], "unresolved")

    def test_diagnostic_sensitivity_and_residual_qualification(self):
        self.add('x:w g:requiresDiagnostic x:p .')
        self.assertIn("Missing diagnostic", self.gate()["reason"])
        self.add("""
          x:w g:diagnostic x:test .
          x:test a e:SensitivityAssessment ; e:assessmentTarget x:p ; e:epistemicContext x:ctx ;
              e:assessmentScale x:bp ; e:assessmentMethod x:placebo ; e:hasEvidence x:item ;
              g:threat "pre-trend" ; g:materialError 10 ; g:detectableError 20 ;
              g:outcome "excluded-at-material-size" ; e:assessmentCaveat "Pre-period only" .
        """)
        self.assertIn("material error", self.gate()["reason"])
        self.graph.set((X.test, G.detectableError, Literal(8)))
        self.assertEqual(self.gate()["limitations"], ["Pre-period only"])
        self.assertEqual(self.gate()["decision"], "allow-as-reviewed")
        self.graph.set((X.test, G.outcome, Literal("not-significant")))
        self.assertEqual(self.gate()["decision"], "unresolved")

    def test_linked_phase_eight_identification_review_is_operational(self):
        self.add("""
          x:w g:identificationReview x:id .
          x:id a i:CausalIdentificationReview ; i:assumption x:p ; i:assumptionEvidence x:item ;
               i:reviewSource x:version ; i:confounderReview x:conf ; i:limitations "Short panel" ;
               i:identificationStrategy "backdoor" ; i:identificationStatus "conditionally-identified" .
          x:conf a i:ConfounderReview ; i:confounderStatus "unresolved" ;
              i:confounderRationale "Selection reviewed" ; i:confounderEvidence x:item .
        """)
        self.assertEqual(self.gate()["decision"], "unresolved")
        self.graph.set((X.conf, I.confounderStatus, Literal("addressed")))
        self.assertEqual(self.gate()["decision"], "allow-as-reviewed")
        self.assertEqual(self.gate()["limitations"], ["Short panel"])

    def weaker_records(self):
        self.add("""
          x:obs a e:ScientificRoleAssignment ; e:roleContent x:claim ; e:roleContext x:ctx ;
              e:scientificRole e:ObservationRole ; e:hasEvidence x:item .
          x:hyp a e:ScientificRoleAssignment ; e:roleContent x:claim ; e:roleContext x:ctx ;
              e:scientificRole e:HypothesisRole .
          x:assoc a e:AssociationMechanismRecord ; e:mechanismClaim x:claim ;
              e:mechanismContext x:ctx ; e:mechanismEvidence x:item .
          x:pred a e:EconomicForecastRecord ; e:referencesProposition x:claim ;
              e:expectationContext x:ctx ; e:expectationIssued x:issued ; e:expectationPeriod x:period ;
              e:forecastInputSource x:version .
          x:period a e:TemporalContext . x:issued a e:TemporalContext .
        """)

    def test_claim_uses_have_independent_requirements(self):
        self.weaker_records()
        for use, rec in (("observation", X.obs), ("hypothesis", X.hyp), ("association", X.assoc), ("prediction", X.pred)):
            self.assertTrue(self.gate(use, rec)["decision"].startswith("allow-"))
            self.assertEqual(self.gate(use, rec, scope=X.other)["decision"], "unresolved")
            self.assertEqual(self.gate("empirical-cause", rec)["decision"], "unresolved")
        self.graph.remove((X.pred, E.expectationPeriod, None))
        self.graph.remove((X.item, E.evidenceSource, None))
        for use, rec in (("prediction", X.pred), ("association", X.assoc), ("observation", X.obs)):
            self.assertEqual(self.gate(use, rec)["decision"], "unresolved")
        self.assertEqual(self.gate("hypothesis", X.hyp)["decision"], "allow-as-hypothesis")

    def transfer_record(self):
        self.add("""
          x:t a e:ContextTransferAssessment ; e:transferSourceContext x:ctx ; e:transferTargetContext x:new ;
              e:epistemicContext x:new ; adopt:targetProposition x:target ; e:empiricalTransferStatus "supported" ;
              e:empiricalTransferPremise x:claim ; e:empiricalTransferWarrant x:bridgeW ;
              e:transferBridgePremise x:bridge ; e:hasEvidence x:item ;
              g:sourceUse "empirical-cause" ; g:sourceRecord x:r ; g:bridgeAssessment x:b ;
              g:materialDifferences "Funding options differ" .
          x:bridgeW a e:GuardianInferenceWarrant ; e:guardianWarrantConclusion x:target ;
              e:guardianWarrantContext x:new ; e:guardianWarrantPremise x:claim, x:bridge ;
              e:guardianWarrantDisposition "supported" ; e:guardianWarrantEvidence x:item .
          x:b a e:EvidenceAssessment ; e:assessmentTarget x:bridge ; e:epistemicContext x:new ;
              e:assessmentConclusion e:Supports ; e:hasEvidence x:item .
        """)

    def test_transfer_rechecks_source_and_target_bridge(self):
        self.transfer_record()
        check = lambda: self.gate("transfer", X.t, X.target, X.new)
        self.assertEqual(check()["decision"], "allow-as-transferred")
        self.assertEqual(self.gate("transfer", X.t, X.target, X.other)["decision"], "unresolved")
        self.graph.set((X.b, E.epistemicContext, X.ctx))
        self.assertIn("Bridge premise", check()["reason"])
        self.graph.set((X.b, E.epistemicContext, X.new))
        self.objection()
        self.assertIn("source result", check()["reason"])

    def test_xray_checks_transfer_link_and_carries_conditions(self):
        self.transfer_record()
        def reading(use, clause, record, scope, prop, qualifiers):
            return dict(use=use, clause=clause, record=str(record), scope=str(scope),
                        proposition=str(prop), qualifiers=qualifiers)
        orig = reading("empirical-cause", "lending fell.", X.r, X.ctx, X.claim, [["scope", "at large banks,"]])
        dest = reading("transfer", "the result extends.", X.t, X.new, X.target, [
            ["scope", "for small banks,"], ["use", "by transfer,"], ["origin", "from large banks,"],
            ["differences", "despite different funding options,"], ["premise:" + str(X.bridge), "if access is stable,"]])
        text = ("At large banks, lending fell. Therefore, for small banks, by transfer, from large banks, "
                "despite different funding options, if access is stable, the result extends.")
        self.assertEqual(audit(self.graph, text, [orig, dest])["decision"], "release")
        self.assertEqual(audit(self.graph, text.replace("if access is stable, ", ""), [orig, dest])["decision"], "hold")

    def test_xray_offers_reviewed_weaker_reading_and_never_releases_proposal_alone(self):
        self.weaker_records()
        self.objection()
        common = dict(proposition=str(X.claim), scope=str(X.ctx))
        causal = dict(common, record=str(X.r), use="empirical-cause", clause="funding mattered.",
                      qualifiers=[["scope", "in the sample,"]])
        hyp = dict(common, record=str(X.hyp), use="hypothesis", clause="funding mattered.",
                   qualifiers=[["scope", "in the sample,"], ["use", "one hypothesis is that"]])
        spans = audit(self.graph, "In the sample, funding mattered.", [causal, hyp])["spans"]
        self.assertEqual(spans[0]["independently_supported_wordings"],
                         ["In the sample, one hypothesis is that funding mattered."])
        text = "Perhaps funding mattered."
        proposal = dict(common, start=0, end=len(text), text=text, use="hypothesis", record=str(X.hyp),
                        speaker="authors", polarity="positive", population="sample", period="crisis")
        result = audit(self.graph, text, [hyp], proposals=[proposal])
        self.assertEqual(result["decision"], "hold")
        self.assertEqual(result["spans"][0]["proposed_readings"][0]["hypothetical_gate"]["decision"], "allow-as-hypothesis")
        with self.assertRaises(ValueError):
            audit(self.graph, text, [hyp], proposals=[dict(proposal, start=1)])

    def test_xray_retracts_independent_wording_for_shared_measurement(self):
        self.second_route()
        self.independence()
        self.comparable_sources()
        reading = dict(proposition=str(X.claim), scope=str(X.ctx), record=str(X.r), use="corroboration",
                       clause="the decline recurs.", qualifiers=[["scope", "in the sample,"],
                       ["use", "across independent analyses,"]])
        text = "In the sample, across independent analyses, the decline recurs."
        self.assertEqual(audit(self.graph, text, [reading])["decision"], "release")
        self.add("x:item g:measurementProcedure x:common . x:item2 g:measurementProcedure x:common .")
        result = audit(self.graph, text, [reading])
        self.assertEqual(result["decision"], "hold")
        self.assertIn("shared measurementProcedure", result["spans"][0]["gate"]["dependence"][0]["findings"])

    def test_xray_association_can_be_a_registered_premise_but_cannot_supply_a_missing_warrant(self):
        self.weaker_records()
        self.graph.set((X.assoc, E.mechanismClaim, X.p))
        a = dict(use="association", record=str(X.assoc), scope=str(X.ctx), proposition=str(X.p),
                 clause="funding and lending moved together.",
                 qualifiers=[["scope", "in this sample,"], ["use", "as an association,"]])
        b = dict(use="empirical-cause", record=str(X.r), scope=str(X.ctx), proposition=str(X.claim),
                 clause="funding affected lending.", qualifiers=[["scope", "in this sample,"]])
        text = ("In this sample, as an association, funding and lending moved together. "
                "Therefore, in this sample, funding affected lending.")
        self.assertEqual(audit(self.graph, text, [a, b])["decision"], "release")
        self.add("x:w g:requiresDiagnostic x:p .")
        result = audit(self.graph, text, [a, b])
        self.assertEqual(result["spans"][0]["status"], "supported")
        self.assertEqual(result["spans"][1]["status"], "hold")
        self.assertIn("Missing diagnostic", result["spans"][1]["gate"]["reason"])

    def test_independence_cannot_rescue_a_semantic_mismatch(self):
        self.second_route()
        self.independence()
        self.comparable_sources()
        doc = Namespace("urn:demand:")
        self.graph.set((doc.comparison, G.meaningOutcome, Literal("different")))
        self.assertIn("meanings are different", self.gate("corroboration")["reason"])
        self.graph.set((doc.comparison, G.meaningOutcome, Literal("equivalent")))
        self.graph.set((doc.comparison, G.findingRelation, Literal("contradiction")))
        self.assertIn("agreement on the finding", self.gate("corroboration")["reason"])
        self.graph.remove((doc.comparison, G.findingRelation, None))
        self.graph.set((X.item, E.referencesProposition, X.unrelated))
        self.assertEqual(self.gate("corroboration")["decision"], "unresolved")

    def test_cross_paper_transfer_needs_meaning_review_in_source_to_target_direction(self):
        self.transfer_record()
        self.second_route()
        self.comparable_sources()
        self.graph.remove((X.r, E.guardianDispositionWarrant, X.w2))
        self.graph.set((X.t, E.hasEvidence, X.item2))
        self.graph.set((X.bridgeW, E.guardianWarrantEvidence, X.item2))
        check = lambda: self.gate("transfer", X.t, X.target, X.new)
        self.assertIn("meaning review", check()["reason"])
        doc = Namespace("urn:demand:")
        self.graph.add((X.t, G.meaningReview, doc.comparison))
        self.graph.set((doc.comparison, E.scopedGeneralisationAssessmentCandidateConclusion, X.target))
        self.graph.set((doc.comparison, E.scopedGeneralisationAssessmentReviewContext, X.new))
        self.graph.set((doc.senseA, E.scopedReferentInterpretationRecordContext, X.ctx))
        self.graph.set((doc.senseB, E.scopedReferentInterpretationRecordContext, X.new))
        self.assertEqual(check()["decision"], "allow-as-transferred")
        self.graph.set((doc.comparison, E.scopedGeneralisationAssessmentSourceInterpretation, doc.senseB))
        self.graph.set((doc.comparison, E.scopedGeneralisationAssessmentTargetInterpretation, doc.senseA))
        self.assertEqual(check()["decision"], "unresolved")

    def test_cross_source_inference_checks_comparability_at_the_actual_step(self):
        self.second_route()
        self.graph.remove((X.r, E.guardianDispositionWarrant, X.w2))
        self.weaker_records()
        self.graph.set((X.obs, E.hasEvidence, X.item2))
        self.graph.set((X.obs, E.roleContent, X.p))
        self.comparable_sources()
        doc = Namespace("urn:demand:")
        self.graph.remove((X.item2, E.referencesProposition, None))
        self.graph.set((doc.senseB, E.scopedReferentInterpretationRecordProposition, X.p))
        self.graph.set((doc.b, E.assertsContent, X.p))
        a = dict(use="observation", record=str(X.obs), scope=str(X.ctx), proposition=str(X.p),
                 clause="units fell.", qualifiers=[["scope", "in B,"]])
        b = dict(use="empirical-cause", record=str(X.r), scope=str(X.ctx), proposition=str(X.claim),
                 clause="the cause was identified.", qualifiers=[["scope", "in A,"]])
        text = "In B, units fell. Therefore, in A, the cause was identified."
        self.assertEqual(audit(self.graph, text, [a, b])["decision"], "release")
        self.graph.set((doc.comparison, G.meaningOutcome, Literal("conditional")))
        self.graph.set((doc.comparison, G.meaningCondition, Literal("constant price")))
        self.assertEqual(audit(self.graph, text, [a, b])["decision"], "hold")
        b["qualifiers"].append(["limitation:constant price", "assuming a constant price,"])
        qualified = text.replace("in A, ", "in A, assuming a constant price, ")
        self.assertEqual(audit(self.graph, qualified, [a, b])["decision"], "release")
        self.graph.remove((X.r, G.meaningReview, None))
        self.assertEqual(audit(self.graph, qualified, [a, b])["decision"], "hold")
