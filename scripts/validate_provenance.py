"""Alpha 4 explicit-record checks; not a truth, trust or entailment engine."""
from decimal import Decimal
from collections import deque, defaultdict
import re
from rdflib import RDF, XSD, Literal, Namespace
if __package__:
    from .validate_temporal import E, _iri, read_extent
else:
    from validate_temporal import E, _iri, read_extent

class ProvenanceError(ValueError): pass
F = Namespace("urn:effo:faithfulness:")

def require(ok, message):
    if not ok: raise ProvenanceError(message)

def one(g,n,p,required=True):
    vs=list(g.objects(n,p)); require(len(vs)<=1 and (vs or not required),f'{n}: cardinality {p}')
    return vs[0] if vs else None

def typed(g,n,c):
    require(_iri(n) and (n,RDF.type,c) in g,f'{n}: expected explicit {c}')
    return n

def text(v):
    require(isinstance(v,Literal) and v.datatype in (None,XSD.string) and not v.language and bool(str(v).strip()),'Expected nonempty string')

def number(v):
    require(isinstance(v,Literal) and v.datatype==XSD.decimal and re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)',str(v)), 'Expected finite decimal')
    return Decimal(str(v))

def method(g,n):
    typed(g,n,E.AssessmentMethod); text(one(g,n,E.methodVersion))

def validate(g):
    """Check the explicit profile records and linked targets without graph mutation.

    Legacy candidate/temporal-only fixtures are not a complete assertion profile.
    All Approved assertions are checked; unknown/missing source profile blocks approval.
    """
    def records(c,*fields):
        nodes=set(g.subjects(RDF.type,c))
        for field in fields: nodes.update(g.subjects(field,None))
        return nodes
    def refs(n,p,c,minimum=0):
        xs=list(g.objects(n,p)); require(len(xs)>=minimum,f'{n}: missing {p}')
        for x in xs: typed(g,x,c)
        return xs
    def source(n):
        typed(g,n,E.SourceVersion)
        work=one(g,n,E.sourceWork,False)
        if work is not None: typed(g,work,E.SourceWork)
        for x in g.objects(n,E.sourceIdentifier): text(x)
        for a in refs(n,E.hasContributor,E.ContributorAssignment):
            require(_iri(one(g,a,E.contributor)) and _iri(one(g,a,E.contributorRole)), 'Invalid contributor assignment')
    def provenance(n,profile,approved):
        typed(g,n,E.ProvenanceRecord)
        s=one(g,n,E.sourceVersion,False); loc=one(g,n,E.sourceLocator,False)
        if s is not None: source(s)
        if loc is not None: text(loc)
        if approved and profile==E.CorpusDerived: require(s is not None and loc is not None,'Approved corpus assertion requires source version and locator')
        act=one(g,n,E.originalAct,False)
        if act is not None:
            typed(g,act,E.AssertionAct); require(_iri(one(g,act,E.assertingAgent)), 'Missing original asserting agent')
        if approved and profile==E.Direct: require(act is not None,'Direct assertion requires original act')
        ex=one(g,n,E.extractionActivity,False)
        if ex is not None:
            typed(g,ex,E.ExtractionActivity); method(g,one(g,ex,E.activityMethod))
        d=one(g,n,E.derivationActivity,False)
        if approved and profile==E.Derived: require(d is not None,'Derived assertion requires derivation activity')
        if d is not None:
            typed(g,d,E.DerivationActivity); method(g,one(g,d,E.activityMethod)); refs(d,E.inputAssertion,E.AssertionRecord,1)
        return list(g.objects(d,E.inputAssertion)) if d is not None else []
    # Supplied qualifications must be well formed even on provisional content.
    def applicability(n):
        typed(g,n,E.ApplicabilityContext)
        require(one(g,n,E.qualificationState) in (E.Specified,E.Unknown,E.NotApplicable),'Invalid applicability qualification state')
    for n in g.subjects(RDF.type,E.ApplicabilityContext): applicability(n)
    for p in set(g.subjects(E.hasApplicability,None)):
        typed(g,p,E.Proposition); applicability(one(g,p,E.hasApplicability))
    edges={}
    assertions=records(E.AssertionRecord,E.sourceProfile,E.hasProvenance,E.reviewStatus,E.assertsContent,E.stance,E.recordingTime)
    for a in assertions:
        typed(g,a,E.AssertionRecord)
        status=one(g,a,E.reviewStatus,False); profile=one(g,a,E.sourceProfile,False)
        if status is not None: require(status in (E.Approved,E.Candidate,E.Rejected),'Invalid review status')
        if profile is not None: require(profile in (E.CorpusDerived,E.Derived,E.Direct),'Invalid source profile')
        approved=status==E.Approved
        # Missing fields are allowed on provisional records; malformed supplied fields are not.
        stance=one(g,a,E.stance,approved)
        if stance is not None: require(stance in (E.Affirmed,E.Denied,E.Reported,E.Questioned),'Invalid stance')
        content=one(g,a,E.assertsContent,approved)
        if content is not None: typed(g,content,E.Proposition)
        time=one(g,a,E.recordingTime,approved)
        t=read_extent(g,time) if time is not None else None
        if approved:
            require(profile is not None,'Approved assertion requires source profile')
            p=content
            expr=one(g,p,E.hasExpression); require(_iri(expr) and any((expr,RDF.type,k) in g for k in (E.Expression,E.AtomicContent,E.CompoundExpression,E.NotExpression,E.AndExpression,E.OrExpression,E.ImpliesExpression)), 'Missing explicitly typed expression')
            read_extent(g,one(g,p,E.hasValidity)); applicability(one(g,p,E.hasApplicability))
            require(t.state=='Specified' and t.kind=='Instant' and t.start.mode=='Exact','Approval requires exact recording time')
        ps=refs(a,E.hasProvenance,E.ProvenanceRecord,int(approved)); edges[a]=set()
        for n in ps: edges[a].update(provenance(n,profile,approved))
    # Detect cycles in supplied derivation lineage, not disagreements between claims.
    # Parent-first traversal avoids recursion limits on long valid derivations.
    pending={a:len(parents) for a,parents in edges.items()}
    children=defaultdict(set)
    for a,parents in edges.items():
        for parent in parents:
            children[parent].add(a)
    ready=deque(a for a,count in pending.items() if count==0)
    visited=0
    while ready:
        parent=ready.popleft(); visited+=1
        for child in children[parent]:
            pending[child]-=1
            if pending[child]==0: ready.append(child)
    require(visited==len(edges),'Cyclic derivation lineage')
    for n in records(E.ProvenanceRecord,E.sourceVersion,E.sourceLocator,E.originalAct,E.derivationActivity,E.extractionActivity):
        provenance(n,None,False)
    for s in records(E.SourceVersion,E.sourceWork,E.sourceIdentifier,E.hasContributor): source(s)
    for c in records(E.ContributorAssignment,E.contributor,E.contributorRole):
        typed(g,c,E.ContributorAssignment)
        require(_iri(one(g,c,E.contributor)) and _iri(one(g,c,E.contributorRole)), 'Invalid contributor assignment')
    for a in records(E.AssertionAct,E.assertingAgent):
        typed(g,a,E.AssertionAct); require(_iri(one(g,a,E.assertingAgent)), 'Missing original asserting agent')
    for d in records(E.DerivationActivity,E.inputAssertion):
        typed(g,d,E.DerivationActivity); method(g,one(g,d,E.activityMethod)); refs(d,E.inputAssertion,E.AssertionRecord,1)
    for x in records(E.ExtractionActivity):
        typed(g,x,E.ExtractionActivity); method(g,one(g,x,E.activityMethod))
    for m in records(E.AssessmentMethod,E.methodVersion): method(g,m)
    for ev in records(E.EvidenceItem,E.evidenceSource):
        typed(g,ev,E.EvidenceItem); source(one(g,ev,E.evidenceSource))
    for sc in records(E.AssessmentScale,E.scaleMinimum,E.scaleMaximum,E.scaleUnit):
        typed(g,sc,E.AssessmentScale)
        require(number(one(g,sc,E.scaleMinimum))<number(one(g,sc,E.scaleMaximum)),'Invalid scale bounds')
        require(_iri(one(g,sc,E.scaleUnit)),'Missing scale unit')
    for r in records(E.ScientificRoleAssignment,E.roleContent,E.scientificRole,E.roleContext):
        typed(g,r,E.ScientificRoleAssignment); typed(g,one(g,r,E.roleContent),E.Proposition)
        require(_iri(one(g,r,E.scientificRole)) and _iri(one(g,r,E.roleContext)),'Invalid role assignment')
    assessments=records(E.EvidenceAssessment,E.assessmentTarget,E.assessmentKind,E.assessor,E.assessmentMethod,E.assessmentConclusion,E.hasEvidence,E.assessmentValue,E.assessmentScale)
    kinds={E.ExtractionConfidence:E.ExtractionActivity,E.SourceReliability:E.SourceVersion,E.StatisticalUncertainty:E.Proposition,E.ModelUncertainty:E.Proposition,E.EpistemicEvaluation:E.Proposition}
    for a in assessments:
        faithfulness = (a, RDF.type, E.FaithfulnessAssessment) in g
        question = (a, RDF.type, E.QuestionAssessment) in g
        typed(g,a,E.FaithfulnessAssessment if faithfulness else E.QuestionAssessment if question else E.EvidenceAssessment)
        k=one(g,a,E.assessmentKind); require(k in kinds,'Unknown assessment kind')
        target=one(g,a,E.assessmentTarget)
        if faithfulness:
            require(_iri(target) and _iri(one(g,a,E.assessmentReference)) and _iri(one(g,a,E.epistemicContext)),
                    'Faithfulness assessment requires exact target, reference and scope')
        elif question:
            typed(g,target,E.QuestionRecord)
            typed(g,one(g,a,E.epistemicContext),E.EpistemicEvaluationContext)
        elif k==E.EpistemicEvaluation and (target,RDF.type,E.AssertionRecord) in g: typed(g,target,E.AssertionRecord)
        else: typed(g,target,kinds[k])
        require(_iri(one(g,a,E.assessor)),'Missing assessor IRI'); method(g,one(g,a,E.assessmentMethod))
        conclusion=one(g,a,E.assessmentConclusion)
        if faithfulness:
            require(conclusion in (F.faithful,F.unfaithful,F.unresolved),'Invalid faithfulness conclusion')
            modes=set(g.objects(a,E.assessmentFailureMode))
            require(modes <= {F.addition,F.omission,F.distortion} and bool(modes)==(conclusion==F.unfaithful),
                    'Invalid faithfulness failure modes')
        else:
            require(conclusion in (E.Supports,E.Challenges,E.Inconclusive),'Invalid assessment conclusion')
        for ev in refs(a,E.hasEvidence,E.EvidenceItem,1): source(one(g,ev,E.evidenceSource))
        v=one(g,a,E.assessmentValue,False); scale=one(g,a,E.assessmentScale,False)
        require((v is None)==(scale is None),'Numeric value and scale must occur together')
        if scale is not None:
            typed(g,scale,E.AssessmentScale); lo=number(one(g,scale,E.scaleMinimum)); hi=number(one(g,scale,E.scaleMaximum)); val=number(v)
            require(lo<=val<=hi and lo<hi,'Value outside valid scale'); require(_iri(one(g,scale,E.scaleUnit)),'Missing scale unit')
    return assessments
