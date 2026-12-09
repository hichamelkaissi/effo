"""ADR-04 temporal comparison prototype. No truth assertion or graph mutation."""
from dataclasses import dataclass
from collections import deque
from datetime import date
from fractions import Fraction
import re
from rdflib import Namespace, RDF, XSD, Literal, URIRef
from urllib.parse import urlsplit

E = Namespace('https://w3id.org/effo/')
DATE, INSTANT = 'CivilDate', 'OffsetInstant'
NEG, POS = float('-inf'), float('inf')
DAY = 86400
MAX_DAY = date.max.toordinal()

class TemporalError(ValueError):
    pass

def value(text, domain):
    """Exact comparison scalar; timezone offsets normalised without rounding."""
    if not isinstance(text, str):
        raise TemporalError('Expected lexical string')
    try:
        if domain == DATE and re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', text):
            return date.fromisoformat(text).toordinal()
        if domain == INSTANT:
            m = re.fullmatch(r'([0-9]{4}-[0-9]{2}-[0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(?:\.([0-9]+))?(Z|[+-][0-9]{2}:[0-9]{2})', text)
            if m:
                d,h,mi,s,frac,tz=m.groups(); h,mi,s=map(int,(h,mi,s))
                if h>23 or mi>59 or s>59: raise TemporalError('Unsupported clock value')
                off=0
                if tz!='Z':
                    oh,om=map(int,tz[1:].split(':'))
                    if oh>14 or om>59 or (oh==14 and om): raise TemporalError('Invalid offset')
                    off=(oh*60+om)*60*(1 if tz[0]=='+' else -1)
                v=Fraction((date.fromisoformat(d).toordinal()-1)*DAY+h*3600+mi*60+s-off)
                if frac: v+=Fraction(int(frac),10**len(frac))
                if not 0<=v<MAX_DAY*DAY: raise TemporalError('UTC outside supported years')
                return v
    except (ValueError, OverflowError) as exc:
        raise TemporalError(str(exc)) from exc
    raise TemporalError('Unsupported lexical form or comparison domain')

@dataclass(frozen=True)
class Bounds:
    lo: object
    hi: object
    unknown: bool=False
    hi_open: bool=False

@dataclass(frozen=True)
class Endpoint:
    mode: str
    lower: str|None=None
    upper: str|None=None

    def bounds(self, domain, side):
        if domain not in (DATE,INSTANT): raise TemporalError('Unknown domain')
        if self.mode=='Exact' and self.lower is not None and self.upper is None:
            v=value(self.lower,domain); return Bounds(v,v)
        if self.mode=='Imprecise' and self.lower is not None and self.upper is not None:
            a,b=value(self.lower,domain),value(self.upper,domain)
            if a>b: raise TemporalError('Reversed imprecision bounds')
            return Bounds(a,b)
        if self.lower is None and self.upper is None:
            if self.mode=='Unknown':
                return Bounds(1,MAX_DAY,True) if domain==DATE else Bounds(0,MAX_DAY*DAY,True,True)
            if self.mode=='Unbounded' and side in ('start','end'):
                v=NEG if side=='start' else POS; return Bounds(v,v)
        raise TemporalError('Invalid endpoint mode or fields')

@dataclass(frozen=True)
class Extent:
    state: str
    domain: str|None=None
    kind: str|None=None
    start: Endpoint|None=None
    end: Endpoint|None=None

    def bounds(self):
        if self.state in ('Unknown','NotApplicable'):
            if any(x is not None for x in (self.domain,self.kind,self.start,self.end)):
                raise TemporalError('Unqualified extent carries values')
            return None
        if self.state!='Specified' or self.domain not in (DATE,INSTANT) or self.start is None:
            raise TemporalError('Invalid specified extent')
        a=self.start.bounds(self.domain,'instant' if self.kind=='Instant' else 'start')
        if self.kind=='Instant' and self.end is None: return a,None
        if self.kind=='Interval' and self.end is not None:
            b=self.end.bounds(self.domain,'end')
            if a.lo>=b.hi: raise TemporalError('No admissible ordered endpoints')
            return a,b
        raise TemporalError('Invalid extent kind or cardinality')

def _has_above(b,t): return b.hi>t

def membership(extent, query, domain):
    t=value(query,domain)
    try: bounds=extent.bounds()
    except TemporalError: return 'Invalid'
    if extent.state=='NotApplicable': return 'NotApplicable'
    if bounds is None or extent.domain!=domain: return 'Indeterminate'
    a,b=bounds
    if b is None:
        possible=a.lo<=t<=a.hi and not (a.hi_open and t==a.hi)
        if not possible: return 'DefiniteOutside'
        if a.unknown: return 'Indeterminate'
        return 'DefiniteInside' if a.lo==a.hi==t else 'PossibleInside'
    inside=a.lo<=t and _has_above(b,t)
    if not inside: return 'DefiniteOutside'
    if a.unknown or b.unknown: return 'Indeterminate'
    # Outside is feasible iff an admissible start > t or end <= t exists.
    outside_start=a.hi>t and b.hi>t and a.lo<b.hi
    if domain==DATE: outside_start=outside_start and b.hi>t+1
    outside_end=b.lo<=t and a.lo<min(b.hi,t)
    return 'PossibleInside' if outside_start or outside_end else 'DefiniteInside'

def cutoff(extent, query, domain):
    t=value(query,domain)
    try: bounds=extent.bounds()
    except TemporalError: return 'Invalid'
    if bounds is None: return 'Indeterminate'
    a,b=bounds
    if b is not None: return 'Invalid'
    if extent.domain!=domain: return 'Indeterminate'
    if a.unknown: return 'Indeterminate'
    if a.hi<=t: return 'DefiniteAvailable'
    if a.lo>t: return 'DefiniteUnavailable'
    return 'PossibleAvailable'

def _one(g,node,p,required=True):
    v=list(g.objects(node,p))
    if len(v)>1 or (required and len(v)!=1): raise TemporalError(f'{node}: cardinality of {p}')
    return v[0] if v else None

def _iri(v):
    return isinstance(v,URIRef) and bool(urlsplit(str(v)).scheme) and not any(c.isspace() or c in '<>"{}|\\^`' for c in str(v))

def _name(v):
    if not isinstance(v,URIRef) or not str(v).startswith(str(E)): raise TemporalError('Expected EFFO designation')
    return str(v)[len(str(E)):]

def _lex(g,n,p,domain):
    v=_one(g,n,p,False)
    if v is None: return None
    allowed=(XSD.date,) if domain==DATE else (XSD.dateTime,XSD.dateTimeStamp)
    if not isinstance(v,Literal) or v.datatype not in allowed: raise TemporalError('Wrong temporal datatype')
    return str(v)

def read_endpoint(g,n,domain):
    if not _iri(n) or (n,RDF.type,E.TemporalEndpoint) not in g: raise TemporalError('Untyped or anonymous endpoint')
    mode=_name(_one(g,n,E.endpointMode)); exact,lo,hi=(_lex(g,n,p,domain) for p in (E.endpointValue,E.earliestValue,E.latestValue))
    granularity=_one(g,n,E.temporalGranularity,False)
    if granularity is not None and (not isinstance(granularity,Literal) or granularity.datatype not in (None,XSD.string) or granularity.language): raise TemporalError('Invalid granularity')
    if mode=='Exact' and exact is not None and lo is None and hi is None: return Endpoint(mode,exact)
    if mode=='Imprecise' and exact is None and lo is not None and hi is not None and granularity is not None and str(granularity).strip(): return Endpoint(mode,lo,hi)
    if mode in ('Unknown','Unbounded') and exact is None and lo is None and hi is None and granularity is None: return Endpoint(mode)
    raise TemporalError('Inconsistent endpoint fields')

def read_extent(g,n):
    if not _iri(n) or (n,RDF.type,E.TemporalContext) not in g: raise TemporalError('Untyped or anonymous extent')
    state=_name(_one(g,n,E.qualificationState)); d,k,s,e=(_one(g,n,p,False) for p in (E.temporalDomain,E.temporalKind,E.startEndpoint,E.endEndpoint))
    domain=_name(d) if d is not None else None
    ext=Extent(state,domain,_name(k) if k is not None else None,read_endpoint(g,s,domain) if s is not None else None,read_endpoint(g,e,domain) if e is not None else None)
    ext.bounds(); return ext

def validate_temporal_graph(g):
    """Check all explicit temporal contexts and targets of declared temporal links."""
    roles=(E.hasValidity,E.observationTime,E.referencePeriod,E.publicationTime,E.recordingTime,E.availabilityTime,E.revisionEffectiveTime,E.ongoingAsOf)
    nodes=set(g.subjects(RDF.type,E.TemporalContext))
    for prop in (E.temporalDomain,E.temporalKind,E.startEndpoint,E.endEndpoint,E.ongoingAsOf):
        nodes.update(g.subjects(prop,None))
    # Endpoints can be supplied independently of an extent. Validate their
    # structure and lexical domain without inventing an enclosing interval.
    endpoints=set(g.subjects(RDF.type,E.TemporalEndpoint))
    for prop in (E.endpointMode,E.endpointValue,E.earliestValue,E.latestValue,E.temporalGranularity):
        endpoints.update(g.subjects(prop,None))
    for n in endpoints:
        literals=[v for p in (E.endpointValue,E.earliestValue,E.latestValue) for v in g.objects(n,p)]
        domains={DATE if isinstance(v,Literal) and v.datatype==XSD.date else INSTANT if isinstance(v,Literal) and v.datatype in (XSD.dateTime,XSD.dateTimeStamp) else None for v in literals}
        if None in domains or len(domains)>1: raise TemporalError('Invalid or mixed endpoint datatypes')
        domain=next(iter(domains),DATE)
        read_endpoint(g,n,domain).bounds(domain,'start')
    for role in roles:
        for owner in set(g.subjects(role,None)):
            nodes.add(_one(g,owner,role))
    for n in nodes:
        ext=read_extent(g,n)
        ongoing=_one(g,n,E.ongoingAsOf,False)
        if ongoing is not None:
            asof=read_extent(g,ongoing)
            if (ext.state!='Specified' or ext.kind!='Interval' or asof.state!='Specified' or asof.kind!='Instant' or asof.start.mode!='Exact' or ext.domain!=asof.domain or ongoing==n):
                raise TemporalError('Invalid ongoing observation')
            if membership(ext,asof.start.lower,asof.domain) in ('DefiniteOutside','Invalid'):
                raise TemporalError('Ongoing observation contradicts interval')
    records=set(g.subjects(RDF.type,E.AvailabilityRecord))|set(g.objects(None,E.hasAvailability))
    for p in (E.audience,E.availabilityTime,E.availabilityEvidence): records.update(g.subjects(p,None))
    for r in records:
        _availability_record(g,r,require_evidence=True)
    for owner in g.subjects(E.hasAvailability,None):
        if not _iri(owner) or (owner,RDF.type,E.SourceVersion) not in g: raise TemporalError('Invalid availability source')
    revision_nodes=set(g.subjects(E.supersedes,None))|set(g.objects(None,E.supersedes))|set(g.subjects(E.revisionActivity,None))
    _revision_order(g,revision_nodes)
    activities=set(g.subjects(RDF.type,E.RevisionActivity))|set(g.subjects(E.revisionEffectiveTime,None))|set(g.objects(None,E.revisionActivity))
    for act in activities:
        _revision_effective(g,act)
    for r in g.subjects(E.recordingTime,None):
        _cutoff_extent(g,_one(g,r,E.recordingTime))
    return nodes

def _availability_record(g,r,require_evidence=False):
    if not _iri(r) or (r,RDF.type,E.AvailabilityRecord) not in g: raise TemporalError('Invalid availability record')
    a=_one(g,r,E.audience)
    if not _iri(a): raise TemporalError('Invalid audience IRI')
    evidence=list(g.objects(r,E.availabilityEvidence))
    if any(not _iri(x) for x in evidence) or (require_evidence and not evidence): raise TemporalError('Invalid availability evidence')
    ext=read_extent(g,_one(g,r,E.availabilityTime))
    if ext.state=='Specified' and ext.kind!='Instant': raise TemporalError('Availability requires an instant')
    return a,ext,bool(evidence)

def availability(g,source,audience,query,domain):
    """Existential evidence for availability by cutoff, never inferred from publication."""
    if not _iri(source) or not _iri(audience): raise TemporalError("Expected source and audience IRIs")
    value(query,domain)
    statuses=[]
    for r in g.objects(source,E.hasAvailability):
        a,ext,evidence=_availability_record(g,r)
        if a!=audience: continue
        if not evidence: statuses.append('Indeterminate'); continue
        statuses.append(cutoff(ext,query,domain))
    if 'Invalid' in statuses: return 'Invalid'
    for s in ('DefiniteAvailable','PossibleAvailable','Indeterminate'):
        if s in statuses: return s
    return 'DefiniteUnavailable' if statuses else 'Indeterminate'

def _cutoff_extent(g,n):
    ext=read_extent(g,n)
    if ext.state=='Specified' and ext.kind!='Instant':
        raise TemporalError('Cutoff role requires an instant')
    return ext


def _revision_effective(g,act):
    if not _iri(act) or (act,RDF.type,E.RevisionActivity) not in g:
        raise TemporalError('Invalid revision activity')
    eff=_one(g,act,E.revisionEffectiveTime,False)
    return _cutoff_extent(g,eff) if eff is not None else None


def _revision_order(g,records):
    """Check explicit family closure and produce parent-first order without recursion."""
    parents={}; children={r:set() for r in records}
    for r in records:
        if not _iri(r) or (r,RDF.type,E.AssertionRecord) not in g:
            raise TemporalError('Not an assertion record')
        parents[r]=set(g.objects(r,E.supersedes))
        if not parents[r]<=records: raise TemporalError('Incomplete correction family')
        act=_one(g,r,E.revisionActivity,False)
        if act is not None: _revision_effective(g,act)
        for p in parents[r]: children[p].add(r)
    pending={r:len(ps) for r,ps in parents.items()}
    queue=deque(r for r,n in pending.items() if not n); order=[]
    while queue:
        r=queue.popleft(); order.append(r)
        for c in children[r]:
            pending[c]-=1
            if not pending[c]: queue.append(c)
    if len(order)!=len(records): raise TemporalError('Cyclic revisions')
    return parents,order


def local_snapshot(g, records, recorded_cutoff, effective_cutoff, domain, audience=None):
    """Conservative local snapshot; ambiguous corrections retained as uncertain.
    Input is an explicitly selected correction family, not the entire KG.
    """
    # Validate both query values even for an empty family.
    value(recorded_cutoff,domain); value(effective_cutoff,domain)
    if audience is not None and not _iri(audience): raise TemporalError('Invalid audience IRI')
    records=set(records); parents,order=_revision_order(g,records)
    status={}; uncertain=set(); eligible=set()
    for r in order:
        t=_one(g,r,E.recordingTime,False)
        if audience is None:
            status[r]=cutoff(_cutoff_extent(g,t),recorded_cutoff,domain) if t is not None else 'Indeterminate'
        else:
            sources={s for prov in g.objects(r,E.hasProvenance) for s in g.objects(prov,E.sourceVersion)}
            states=[availability(g,s,audience,recorded_cutoff,domain) for s in sources]
            status[r]=next((x for x in ('Invalid','DefiniteAvailable','PossibleAvailable','Indeterminate') if x in states),'DefiniteUnavailable' if states else 'Indeterminate')
        if parents[r]:
            act=_one(g,r,E.revisionActivity,False)
            eff=_revision_effective(g,act) if act is not None else None
            s=cutoff(eff,effective_cutoff,domain) if eff is not None else 'Indeterminate'
            if 'Invalid' in (s,status[r]): raise TemporalError('Invalid revision cutoff')
            if 'DefiniteUnavailable' in (s,status[r]): status[r]='DefiniteUnavailable'
            elif s!='DefiniteAvailable' or status[r]!='DefiniteAvailable': status[r]='Indeterminate'
        if status[r]=='Invalid': raise TemporalError('Invalid recording cutoff')
    lineage={}
    for r in order:
        lineage[r]=parents[r].union(*(lineage[p] for p in parents[r]))
        s=status[r]
        if s=='DefiniteAvailable':
            if parents[r]<=eligible: eligible.add(r)
            else: uncertain.add(r)
        elif s!='DefiniteUnavailable': uncertain.add(r)
    removed=set().union(*(lineage[r] for r in eligible))
    heads=eligible-removed
    # Multiple eligible heads sharing an ancestor are contested, not arbitrarily ranked.
    contested={r for r in heads if any(r!=q and (lineage[r]&lineage[q]) for q in heads)}
    return {'selected':heads,'uncertain':uncertain,'contested':contested,'superseded':removed}
