"""Offline validation of the bounded ground expression profile (ADR-03/06)."""
from urllib.parse import urlsplit
import re
from hashlib import sha256
from rdflib import Graph, Namespace, URIRef, Literal, BNode, RDF, RDFS, OWL, XSD
E = Namespace('https://w3id.org/effo/')
KINDS = {E.AtomicContent: 'atom', E.NotExpression: 'not', E.AndExpression: 'and', E.OrExpression: 'or', E.ImpliesExpression: 'implies'}
class Invalid(ValueError): pass

def require(ok, message):
    if not ok: raise Invalid(message)

def iri(x):
    """Bounded absolute IRI syntax check; not a resolver or identity policy."""
    if not isinstance(x, URIRef):
        return False
    value = str(x)
    if not re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', value):
        return False
    if any(c.isspace() or c in '<>"{}|\\^`' or ord(c) < 32 or
           0x7f <= ord(c) <= 0x9f or 0xd800 <= ord(c) <= 0xdfff
           for c in value):
        return False
    if re.search(r'%(?![0-9A-Fa-f]{2})', value):
        return False
    try:
        return bool(urlsplit(value).scheme)
    except ValueError:
        return False

def one(g, s, p):
    v = list(g.objects(s,p)); require(len(v)==1, f'{s}: expected one {p}'); return v[0]

def none(g,s,*ps):
    require(not any((s,p,None) in g for p in ps), f'{s}: forbidden field')

def parse(path):
    # RDFLib otherwise normalises some typed literal lexical forms on parsing.
    import rdflib
    old=rdflib.NORMALIZE_LITERALS
    try:
        rdflib.NORMALIZE_LITERALS=False
        return Graph().parse(path,format='turtle')
    finally: rdflib.NORMALIZE_LITERALS=old

def load_registry(path, expected_sha256):
    require(sha256(path.read_bytes()).hexdigest()==expected_sha256,'registry digest mismatch')
    return parse(path)

def validate(reg, data, schema):
    """Use explicit types only; no inference or assertion materialisation."""
    def typed(x,t): return (x,RDF.type,t) in data or (x,RDF.type,t) in schema or (x,RDF.type,t) in reg
    def sig(x):
        require(iri(x) and (x,RDF.type,E.ArgumentSignature) in reg,'invalid signature')
        k=one(reg,x,E.signatureKind)
        require(k in (E.AnyResource,E.ClassConstraint,E.AnyLiteral,E.DatatypeConstraint,E.RegisteredClass),'unknown signature kind')
        target=None
        if k in (E.ClassConstraint,E.DatatypeConstraint):
            t=one(reg,x,E.signatureTargetIRI); require(isinstance(t,Literal) and t.datatype==XSD.anyURI and iri(URIRef(str(t))),'invalid signature target'); target=URIRef(str(t))
        else: none(reg,x,E.signatureTargetIRI)
        return k,target
    # Registry declaration fields cannot be supplied or overridden by instance data.
    for field in (E.predicateIRI,E.predicateMode,E.direction,E.registryVersion,E.subjectSignature,E.objectSignature,E.signatureKind,E.signatureTargetIRI,E.registryIdentifier):
        require(not any(data.triples((None,field,None))), 'instance graph contains registry declaration fields')
    entries={}
    for d in reg.subjects(RDF.type,E.RelationDesignator):
        require(iri(d),'invalid designator IRI')
        p=one(reg,d,E.predicateIRI); require(isinstance(p,Literal) and p.datatype==XSD.anyURI and iri(URIRef(str(p))),'invalid predicate IRI'); p=URIRef(str(p))
        m=one(reg,d,E.predicateMode); direction=one(reg,d,E.direction); v=one(reg,d,E.registryVersion)
        require(iri(v) and (v,RDF.type,E.RegistryVersion) in reg,'unknown registry version')
        require(isinstance(one(reg,v,E.registryIdentifier),Literal),'missing version identifier')
        a,b=(sig(one(reg,d,k)) for k in (E.subjectSignature,E.objectSignature))
        require(a[0] in (E.AnyResource,E.ClassConstraint),'invalid subject signature')
        require(direction==E.Forward or (direction==E.Reverse and m==E.ObjectMode),'invalid direction')
        if m==E.ObjectMode: require(b[0] in (E.AnyResource,E.ClassConstraint) and (p,RDF.type,OWL.ObjectProperty) in reg,'invalid object declaration')
        elif m==E.DataMode: require(b[0] in (E.AnyLiteral,E.DatatypeConstraint) and (p,RDF.type,OWL.DatatypeProperty) in reg,'invalid data declaration')
        elif m==E.ClassMembershipMode: require(p==RDF.type and b[0]==E.RegisteredClass,'invalid membership declaration')
        else: raise Invalid('unknown mode')
        require(not any((d,k,None) in data for k in (E.predicateIRI,E.predicateMode,E.direction,E.registryVersion,E.subjectSignature,E.objectSignature)),'instance graph redeclares registry entry')
        entries[d]=(direction,a,b)
    def check(x,s):
        k,t=s
        if k in (E.AnyLiteral,E.DatatypeConstraint):
            require(isinstance(x,Literal) and x.ill_typed is not True,'invalid literal')
            # Restrict to RDFLib-supported lexical checks, plain and language literals.
            require(x.datatype is None or x.ill_typed is False,'unsupported datatype lexical validation')
            if k==E.DatatypeConstraint: require(x.datatype==t,'datatype mismatch')
        else:
            require(iri(x),'resource argument must be absolute IRI')
            if k==E.ClassConstraint: require(typed(x,t),'missing explicit class evidence')
            if k==E.RegisteredClass: require((x,RDF.type,OWL.Class) in reg,'unregistered class')
    done=set(); active=set(); cells=set()
    def walk(root):
        # Explicit enter/exit traversal preserves cycle detection without Python recursion.
        stack=[(root,False)]
        while stack:
            n,exiting=stack.pop()
            if exiting:
                active.remove(n); done.add(n)
                continue
            require(iri(n),'expression requires absolute IRI')
            require(n not in active,'expression cycle')
            if n in done: continue
            active.add(n)
            kinds=set(data.objects(n,RDF.type)) & KINDS.keys(); require(len(kinds)==1,'expected exactly one constructor')
            kind=KINDS[next(iter(kinds))]
            children=[]
            if kind=='atom':
                none(data,n,E.operands); a=one(data,n,E.subjectResource); d=one(data,n,E.predicateDesignator)
                require(d in entries,'unknown designator'); require(iri(a),'surface subject must be IRI')
                rs=list(data.objects(n,E.objectResource)); ls=list(data.objects(n,E.objectLiteral)); require(len(rs)+len(ls)==1,'object XOR')
                b=(rs+ls)[0]; require(iri(b) if rs else isinstance(b,Literal),'object field kind mismatch')
                direction,sa,sb=entries[d]
                if direction==E.Reverse: a,b=b,a
                check(a,sa); check(b,sb)
            else:
                none(data,n,E.subjectResource,E.predicateDesignator,E.objectResource,E.objectLiteral)
                cell=one(data,n,E.operands)
                require(not any(data.triples((RDF.nil,RDF.first,None))) and not any(data.triples((RDF.nil,RDF.rest,None))), 'malformed RDF nil terminator')
                while cell!=RDF.nil:
                    require(isinstance(cell,(URIRef, BNode)) and cell not in cells,'cyclic or shared list cell'); cells.add(cell)
                    children.append(one(data,cell,RDF.first)); cell=one(data,cell,RDF.rest)
                require(len(children)==1 if kind=='not' else len(children)==2 if kind=='implies' else len(children)>=2,'wrong arity')
            stack.append((n,True))
            stack.extend((child,False) for child in reversed(children))
    candidates=set().union(*(set(data.subjects(RDF.type,k)) for k in (*KINDS,E.Expression,E.CompoundExpression)),*(set(data.subjects(p,None)) for p in (E.operands,E.subjectResource,E.predicateDesignator,E.objectResource,E.objectLiteral)))
    for n in candidates: walk(n)
    for p in set(data.subjects(RDF.type,E.Proposition)) | set(data.subjects(E.hasExpression,None)):
        require((p,RDF.type,E.Proposition) in data,'expected explicit proposition type')
        require(iri(p),'proposition requires IRI'); n=one(data,p,E.hasExpression); walk(n)
    # Alpha 10 uses contentKind for communicative classification, not syntax.
    # Constructor identity is already checked by walk().
    if __package__:
        from .validate_content_kinds import validate as validate_kinds
    else:
        from validate_content_kinds import validate as validate_kinds
    validate_kinds(data)
    return len(done)
