from rdflib import Graph, Literal, Namespace, RDF

from scripts.epistemic_gate import E, decide

X = Namespace("urn:gate:test:")


def snapshot(triples):
    graph = Graph()
    for triple in triples:
        graph.add(triple)
    return graph


def test_attribution_does_not_license_causality():
    graph = snapshot([(X.a, RDF.type, E.AssertionRecord), (X.a, E.assertsContent, X.p),
                      (X.a, E.reviewStatus, E.Approved), (X.a, E.hasProvenance, X.prov), (X.prov, RDF.type, E.ProvenanceRecord),
                      (X.prov, E.sourceVersion, X.source), (X.source, RDF.type, E.SourceVersion)])
    assert decide(graph, "attribution", X.p, X.source, X.a)["decision"] == "allow-as-attributed"
    assert decide(graph, "empirical-cause", X.p, X.ctx, X.a)["decision"] == "unresolved"
    assert decide(graph, "attribution", X.p, X.other, X.a)["decision"] == "unresolved"


def test_adoption_withdrawal_and_rejection():
    graph = snapshot([(X.a, RDF.type, E.ConditionalRuleApplicationAssessment),
                      (X.a, E.ruleApplicationAssessmentModel, X.model),
                      (X.a, E.ruleApplicationAssessmentRule, X.rule),
                      (X.a, E.ruleApplicationCandidateConclusion, X.p),
                      (X.a, E.ruleApplicationAssessmentContext, X.ctx),
                      (X.rule, RDF.type, E.ScopedInferenceRule), (X.rule, E.ruleSpecification, X.model),
                      (X.rule, E.ruleContext, X.ctx), (X.rule, E.rulePremise, X.h),
                      (X.rule, E.ruleConclusion, X.p), (X.a, E.ruleApplicationPremiseAssessment, X.ha),
                      (X.ha, RDF.type, E.AssumptionAssessment), (X.ha, E.assessedProposition, X.h),
                      (X.ha, E.modelAssumptionAssessment, X.model),
                      (X.ha, E.hasScopeContext, X.ctx)])
    graph.add((X.ha, E.assumptionDisposition, Literal("adopted")))
    assert decide(graph, "model", X.p, X.ctx, X.a)["decision"] == "unresolved"
    graph.add((X.a, E.premiseApplicabilityStatus, Literal("assumptions-satisfied")))
    graph.set((X.ha, E.hasScopeContext, X.other))
    assert decide(graph, "model", X.p, X.ctx, X.a)["decision"] == "unresolved"
    graph.set((X.ha, E.hasScopeContext, X.ctx))
    def decision():
        return decide(graph, "model", X.p, X.ctx, X.a)["decision"]
    graph.add((X.ha, E.assumptionDisposition, Literal("adopted")))
    assert decision() == "allow-conditionally"
    graph.remove((X.ha, E.assumptionDisposition, None))
    assert decision() == "unresolved"
    graph.add((X.ha, E.assumptionDisposition, Literal("rejected")))
    assert decision() == "blocked-for-application"


def test_causal_review_requires_matching_scope_evidence_and_unchallenged_warrant():
    graph = snapshot([(X.r, RDF.type, E.GuardianEpistemicDisposition),
                      (X.r, E.guardianDispositionProposition, X.p), (X.r, E.guardianDispositionContext, X.ctx),
                      (X.r, E.guardianDispositionStatus, Literal("supported")), (X.r, E.guardianDispositionWarrant, X.w),
                      (X.w, RDF.type, E.GuardianInferenceWarrant), (X.w, RDF.type, E.CausalIdentificationArgument),
                      (X.w, E.guardianWarrantConclusion, X.p), (X.w, E.guardianWarrantContext, X.ctx),
                      (X.w, E.guardianWarrantDisposition, Literal("supported")), (X.w, E.guardianWarrantPremise, X.h),
                      (X.w, E.guardianWarrantLimitation, Literal("Sample period only")),
                      (X.w, E.guardianWarrantEvidence, X.ev), (X.ev, RDF.type, E.EvidenceItem),
                      (X.ev, E.evidenceSource, X.source), (X.source, RDF.type, E.SourceVersion)])
    answer = decide(graph, "empirical-cause", X.p, X.ctx, X.r)
    assert answer["decision"] == "allow-as-reviewed" and answer["limitations"] == ["Sample period only"]
    assert decide(graph, "empirical-cause", X.p, X.other, X.r)["decision"] == "unresolved"
    graph.add((X.challenge, E.guardianChallengeWarrant, X.w))
    assert decide(graph, "empirical-cause", X.p, X.ctx, X.r)["decision"] == "unresolved"
