"""Alpha 4 explicit-record checks; not a truth, trust or entailment engine."""
from decimal import Decimal
import re
from rdflib import RDF, XSD, Literal
if __package__:
    from .validate_temporal import E, _iri, read_extent
else:
    from validate_temporal import E, _iri, read_extent

class ProvenanceError(ValueError): pass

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
    edges={}
    assertions=set(g.subjects(RDF.type,E.AssertionRecord))|set(g.subjects(E.sourceProfile,None))|set(g.subjects(E.hasProvenance,None))|set(g.subjects(E.reviewStatus,E.Approved))
    for a in assertions:
        typed(g,a,E.AssertionRecord)
        status=one(g,a,E.reviewStatus,False); profile=one(g,a,E.sourceProfile,False)
        if status is not None: require(status in (E.Approved,E.Candidate),'Invalid review status')
        if profile is not None: require(profile in (E.CorpusDerived,E.Derived,E.Direct),'Invalid source profile')
        approved=status==E.Approved
        if approved:
            require(profile is not None,'Approved assertion requires source profile')
            p=typed(g,one(g,a,E.assertsContent),E.Proposition)
            expr=one(g,p,E.hasExpression); require(_iri(expr) and any((expr,RDF.type,k) in g for k in (E.Expression,E.AtomicContent,E.CompoundExpression,E.NotExpression,E.AndExpression,E.OrExpression,E.ImpliesExpression)), 'Missing explicitly typed expression')
            read_extent(g,one(g,p,E.hasValidity)); scope=typed(g,one(g,p,E.hasApplicability),E.ApplicabilityContext)
            require(one(g,scope,E.qualificationState) in (E.Specified,E.Unknown,E.NotApplicable),'Invalid applicability qualification state')
            require(one(g,a,E.stance) in (E.Affirmed,E.Denied,E.Reported,E.Questioned),'Invalid stance')
            t=read_extent(g,one(g,a,E.recordingTime)); require(t.state=='Specified' and t.kind=='Instant' and t.start.mode=='Exact','Approval requires exact recording time')
        ps=refs(a,E.hasProvenance,E.ProvenanceRecord,int(approved)); edges[a]=set()
        for n in ps: edges[a].update(provenance(n,profile,approved))
    # Detect cycles in supplied derivation lineage, not disagreements between claims.
    done=set(); active=set()
    def visit(a):
        require(a not in active,'Cyclic derivation lineage')
        if a in done: return
        active.add(a)
        for b in edges.get(a,()): visit(b)
        active.remove(a); done.add(a)
    for a in edges: visit(a)
    for n in set(g.subjects(RDF.type,E.ProvenanceRecord))|set(g.subjects(E.sourceVersion,None))|set(g.subjects(E.derivationActivity,None))|set(g.subjects(E.extractionActivity,None)):
        provenance(n,None,False)
    for s in g.subjects(RDF.type,E.SourceVersion): source(s)
    for r in set(g.subjects(RDF.type,E.ScientificRoleAssignment))|set(g.subjects(E.roleContent,None)):
        typed(g,r,E.ScientificRoleAssignment); typed(g,one(g,r,E.roleContent),E.Proposition)
        require(_iri(one(g,r,E.scientificRole)) and _iri(one(g,r,E.roleContext)),'Invalid role assignment')
    assessments=set(g.subjects(RDF.type,E.EvidenceAssessment))|set(g.subjects(E.assessmentTarget,None))
    kinds={E.ExtractionConfidence:E.ExtractionActivity,E.SourceReliability:E.SourceVersion,E.StatisticalUncertainty:E.Proposition,E.ModelUncertainty:E.Proposition,E.EpistemicEvaluation:E.Proposition}
    for a in assessments:
        typed(g,a,E.EvidenceAssessment); k=one(g,a,E.assessmentKind); require(k in kinds,'Unknown assessment kind')
        target=one(g,a,E.assessmentTarget)
        if k==E.EpistemicEvaluation and (target,RDF.type,E.AssertionRecord) in g: typed(g,target,E.AssertionRecord)
        else: typed(g,target,kinds[k])
        require(_iri(one(g,a,E.assessor)),'Missing assessor IRI'); method(g,one(g,a,E.assessmentMethod))
        require(one(g,a,E.assessmentConclusion) in (E.Supports,E.Challenges,E.Inconclusive),'Invalid assessment conclusion')
        for ev in refs(a,E.hasEvidence,E.EvidenceItem,1): source(one(g,ev,E.evidenceSource))
        v=one(g,a,E.assessmentValue,False); scale=one(g,a,E.assessmentScale,False)
        require((v is None)==(scale is None),'Numeric value and scale must occur together')
        if scale is not None:
            typed(g,scale,E.AssessmentScale); lo=number(one(g,scale,E.scaleMinimum)); hi=number(one(g,scale,E.scaleMaximum)); val=number(v)
            require(lo<=val<=hi and lo<hi,'Value outside valid scale'); require(_iri(one(g,scale,E.scaleUnit)),'Missing scale unit')
    return assessments
