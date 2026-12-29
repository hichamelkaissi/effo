"""Controlled synthetic contrasts against the unchanged release policies."""
import pytest
from rdflib import Graph, Literal, Namespace, RDF
from scripts.epistemic_gate import E, decide
from scripts.meaning_review import G
from tests.test_meaning_review import MeaningReviewTests, X

def test_correction_restores_documentary_decision():
    case = MeaningReviewTests()
    case.setUp()
    g = case.graph
    original = set(g)
    def outcomes():
        return (case.decision()["decision"],
                decide(g,"attribution",X.volumeFell,X.paperA,X.a)["decision"],
                decide(g,"attribution",X.expenditureRose,X.paperB,X.b)["decision"])
    baseline = ("unresolved","allow-as-attributed","allow-as-attributed")
    assert outcomes() == baseline
    g.set((X.comparison,G.meaningOutcome,Literal("equivalent")))
    g.set((X.comparison,G.findingRelation,Literal("contradiction")))
    assert outcomes() == ("allow-as-contradiction",*baseline[1:])
    for p in (G.meaningOutcome,G.findingRelation):
        g.remove((X.comparison,p,None))
        for t in original:
            if t[:2] == (X.comparison,p):
                g.add(t)
    assert set(g) == original
    assert outcomes() == baseline

@pytest.mark.parametrize("domain,claim", [
    ("environment","Driving restrictions reduce ambient pollution"),
    ("health","Insurance coverage reduces emergency department visits"),
    ("trade","Import tariffs raise domestic consumer prices"),
])
def test_same_content_distinct_epistemic_roles(domain,claim):
    n = Namespace("urn:ipm:"+domain+":")
    g = Graph()
    for t in [
        (n.p,RDF.type,E.Proposition),
        (n.a,RDF.type,E.AssertionRecord),(n.a,E.assertsContent,n.p),(n.a,E.reviewStatus,E.Approved),
        (n.a,E.hasProvenance,n.prov),(n.prov,RDF.type,E.ProvenanceRecord),
        (n.prov,E.sourceVersion,n.source),(n.source,RDF.type,E.SourceVersion),
        (n.role,RDF.type,E.ScientificRoleAssignment),(n.role,E.roleContent,n.p),
        (n.role,E.roleContext,n.ctx),(n.role,E.scientificRole,E.HypothesisRole),
        (n.item,RDF.type,E.EvidenceItem),(n.item,E.evidenceSource,n.source),
        (n.app,RDF.type,E.ConditionalRuleApplicationAssessment),
        (n.app,E.ruleApplicationAssessmentModel,n.model),
        (n.app,E.ruleApplicationAssessmentRule,n.rule),
        (n.app,E.ruleApplicationCandidateConclusion,n.p),
        (n.app,E.ruleApplicationAssessmentContext,n.ctx),
        (n.rule,RDF.type,E.ScopedInferenceRule),(n.rule,E.ruleSpecification,n.model),
        (n.rule,E.ruleContext,n.ctx),(n.rule,E.rulePremise,n.h),
        (n.rule,E.ruleConclusion,n.p),(n.app,E.ruleApplicationPremiseAssessment,n.ha),
        (n.ha,RDF.type,E.AssumptionAssessment),(n.ha,E.assessedProposition,n.h),
        (n.ha,E.modelAssumptionAssessment,n.model),
        (n.ha,E.assumptionDisposition,Literal("adopted")),
        (n.ha,E.hasScopeContext,n.ctx),
        (n.app,E.premiseApplicabilityStatus,Literal("assumptions-satisfied")),
    ]: g.add(t)
    def d(use,record,scope=n.ctx):
        return decide(g,use,n.p,scope,record)["decision"]
    assert d("attribution",n.a,n.source) == "allow-as-attributed"
    assert d("hypothesis",n.role) == "allow-as-hypothesis"
    assert d("observation",n.role) == "unresolved"
    assert d("empirical-cause",n.role) == "unresolved"
    assert d("model",n.app) == "allow-conditionally"
    g.set((n.role,E.scientificRole,E.ObservationRole))
    assert d("observation",n.role) == "unresolved"
    g.add((n.role,E.hasEvidence,n.item))
    assert d("observation",n.role) == "allow-as-observed"
    assert d("hypothesis",n.role) == "unresolved"
    g.add((n.app,E.ruleApplicationPremiseAssessment,n.conflict))
    for t in [(n.conflict,RDF.type,E.AssumptionAssessment),
              (n.conflict,E.assessedProposition,n.h),
              (n.conflict,E.modelAssumptionAssessment,n.model),
              (n.conflict,E.hasScopeContext,n.ctx),
              (n.conflict,E.assumptionDisposition,Literal("rejected"))]: g.add(t)
    assert d("model",n.app) == "blocked-for-application"
    assert d("observation",n.role) == "allow-as-observed"
    g.remove((n.app,E.ruleApplicationPremiseAssessment,n.conflict))
    assert d("model",n.app) == "allow-conditionally"
    assert d("attribution",n.a,n.source) == "allow-as-attributed"
