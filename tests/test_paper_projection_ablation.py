"""Controlled projection contrasts, not an LLM performance benchmark."""
from rdflib import Graph, Namespace, RDF, Literal
from rdflib.compare import isomorphic
from scripts.question_xray import audit, E
from scripts.epistemic_gate import decide

N = Namespace("urn:effo:paper:ablation:")

def fixture():
    g = Graph()
    q = "What explains the increase in systemic risk?"
    for t in [
        (N.q,RDF.type,E.QuestionRecord),(N.q,E.questionText,Literal(q)),
        (N.q,E.representationProposition,N.result),(N.result,RDF.type,E.Proposition),
        (N.context,RDF.type,E.EpistemicEvaluationContext),
        (N.review,RDF.type,E.QuestionAssessment),(N.review,E.assessmentTarget,N.q),
        (N.review,E.epistemicContext,N.context),(N.review,E.assessmentMethod,N.method),
        (N.method,RDF.type,E.AssessmentMethod),(N.review,E.hasEvidence,N.evidence),
        (N.evidence,RDF.type,E.EvidenceItem),
        (N.application,RDF.type,E.ConditionalRuleApplicationAssessment),
        (N.application,E.ruleApplicationAssessmentModel,N.model),
        (N.application,E.ruleApplicationAssessmentRule,N.rule),
        (N.application,E.ruleApplicationCandidateConclusion,N.result),
        (N.application,E.ruleApplicationAssessmentContext,N.context),
        (N.rule,RDF.type,E.ScopedInferenceRule),(N.rule,E.ruleSpecification,N.model),
        (N.rule,E.ruleContext,N.context),(N.rule,E.ruleConclusion,N.result),
        (N.rule,E.rulePremise,N.premise),
        (N.application,E.ruleApplicationPremiseAssessment,N.passessment),
        (N.passessment,RDF.type,E.AssumptionAssessment),
        (N.passessment,E.assessedProposition,N.premise),
        (N.passessment,E.modelAssumptionAssessment,N.model),
        (N.passessment,E.hasScopeContext,N.context),
        (N.application,E.premiseApplicabilityStatus,Literal("assumptions-satisfied")),
        (N.review,E.assessor,N.method),(N.review,E.assessmentKind,E.EpistemicEvaluation),
        (N.review,E.assessmentConclusion,E.Supports),
    ]:
        g.add(t)
    return g,q

def catalogue(q,role):
    return dict(record=str(N.review),original=q,coverage="reviewed",commitments=[
        dict(role=role,origin="inferred",proposition=str(N.result),
             gate=dict(use="model",scope=str(N.context),record=str(N.application)))])

def test_question_role_ablation():
    g,q=fixture()
    g.add((N.passessment,E.assumptionDisposition,Literal("rejected")))
    p=audit(g,N.q,N.context,q,catalogue(q,"presupposition"),decide)
    h=audit(g,N.q,N.context,q,catalogue(q,"hypothetical"),decide)
    assert p["disposition"]=="hold"
    assert h["disposition"]=="conditional"
    # The graph and original wording are identical: only the reviewed role differs.
    assert p["original"]==h["original"]==q
    assert p["findings"][0]["gate"]["decision"]=="blocked-for-application"

def test_model_premise_projection():
    a,q=fixture()
    b,_=fixture()
    a.add((N.passessment,E.assumptionDisposition,Literal("adopted")))
    b.add((N.passessment,E.assumptionDisposition,Literal("rejected")))
    assert decide(a,"model",N.result,N.context,N.application)["decision"]=="allow-conditionally"
    assert decide(b,"model",N.result,N.context,N.application)["decision"]=="blocked-for-application"
    for g in (a,b):
        g.remove((N.passessment,E.assumptionDisposition,None))
    assert isomorphic(a,b)
    for g in (a,b):
        assert decide(g,"model",N.result,N.context,N.application)["decision"]=="unresolved"
