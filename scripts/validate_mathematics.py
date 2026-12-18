"""Bounded, non-evaluating real/Boolean expression profile. No theorem proving."""
from decimal import Decimal, InvalidOperation
import re
from rdflib import Namespace, URIRef, Literal, RDF, XSD
E = Namespace('https://w3id.org/effo/')
R, B = E.RealSort, E.BooleanSort
SIGNATURES = {E.Add:((R,R),R), E.Subtract:((R,R),R), E.Multiply:((R,R),R), E.Divide:((R,R),R), E.EqualReal:((R,R),B), E.LessReal:((R,R),B), E.AndMath:((B,B),B), E.NotMath:((B,),B)}
BINDERS = {E.ForAllReal, E.ExistsReal}
ROLES = {E.IdentityRole,E.DefinitionRole,E.ModelEquationRole,E.InequalityRole,E.ConstraintRole,E.GeneralExpressionRole}
FIELDS = {E.mathematicalExpressionNumber,E.mathematicalExpressionSymbol,E.mathematicalExpressionOperator,E.mathematicalExpressionArguments,E.mathematicalExpressionBoundSymbol,E.mathematicalExpressionBody}

def one(g,n,p):
    vals=list(g.objects(n,p))
    if len(vals)!=1: raise ValueError(f'{n}: expected exactly one {p}')
    return vals[0]

def typed(g,n,t):
    if not isinstance(n,URIRef) or (n,RDF.type,t) not in g: raise ValueError(f'{n}: expected named {t}')

def records(g, cls, *fields):
    """Discover explicit records even when their type declaration is missing."""
    nodes = set(g.subjects(RDF.type, cls))
    for field in fields:
        nodes.update(g.subjects(field, None))
    return sorted(nodes, key=str)

def decimal_value(v):
    if (not isinstance(v, Literal) or v.datatype != XSD.decimal or v.ill_typed
            or not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", str(v))):
        raise ValueError("expected finite xsd:decimal lexical form")
    try:
        d = Decimal(str(v))
    except InvalidOperation as exc:
        raise ValueError("invalid decimal") from exc
    if not d.is_finite():
        raise ValueError("nonfinite decimal")
    return d

def rdf_list(g,n):
    seen=set(); result=[]
    while n!=RDF.nil:
        if isinstance(n,Literal) or n in seen: raise ValueError('malformed or cyclic operand list')
        seen.add(n); result.append(one(g,n,RDF.first)); n=one(g,n,RDF.rest)
    return result

def expression_key(g,record):
    """Return sort and structural key modulo bound-variable renaming only."""
    typed(g,record,E.MathematicalExpressionRecord)
    ctx=one(g,record,E.mathematicalExpressionRecordContext)
    if not isinstance(ctx,URIRef): raise ValueError('context must be named')
    free=set(g.objects(record,E.mathematicalExpressionRecordFreeSymbol)); used=set()
    role=one(g,record,E.mathematicalExpressionRecordRole)
    if role not in ROLES: raise ValueError('unknown expression role')
    def symbol(s,owner):
        typed(g,s,E.MathematicalSymbol)
        if one(g,s,E.symbolScope)!=owner: raise ValueError('symbol scope mismatch')
        sort=one(g,s,E.mathematicalSymbolSort)
        if sort not in (R,B): raise ValueError('unsupported symbol sort')
        glyph=one(g,s,E.symbolGlyph)
        if not isinstance(glyph,Literal) or glyph.language or glyph.datatype not in (None,XSD.string) or not str(glyph): raise ValueError('invalid glyph')
        return sort
    for s in free: symbol(s,ctx)
    def walk(n,env,path):
        typed(g,n,E.MathematicalExpression)
        if n in path: raise ValueError('cyclic expression')
        path=path|{n}; k=one(g,n,E.mathematicalExpressionConstructor)
        expected={E.NumberNode:{E.mathematicalExpressionNumber},E.SymbolNode:{E.mathematicalExpressionSymbol},E.ApplicationNode:{E.mathematicalExpressionOperator,E.mathematicalExpressionArguments},E.BinderNode:{E.mathematicalExpressionOperator,E.mathematicalExpressionBoundSymbol,E.mathematicalExpressionBody}}.get(k)
        if expected is None or {p for p in FIELDS if (n,p,None) in g}!=expected: raise ValueError('constructor fields mismatch')
        if k==E.NumberNode:
            v=one(g,n,E.mathematicalExpressionNumber)
            d=decimal_value(v)
            return R,('number',d)
        if k==E.SymbolNode:
            s=one(g,n,E.mathematicalExpressionSymbol)
            for i,(bound,sort) in enumerate(reversed(env)):
                if s==bound:return sort,('bound',i,sort)
            if s not in free: raise ValueError('undeclared or escaped symbol')
            used.add(s); return symbol(s,ctx),('free',s)
        op=one(g,n,E.mathematicalExpressionOperator)
        if k==E.ApplicationNode:
            if op not in SIGNATURES: raise ValueError('unsupported application operator')
            args=rdf_list(g,one(g,n,E.mathematicalExpressionArguments)); sig,out=SIGNATURES[op]
            if len(args)!=len(sig): raise ValueError('operator arity mismatch')
            children=[walk(a,env,path) for a in args]
            if tuple(t for t,_ in children)!=sig: raise ValueError('operator sort mismatch')
            return out,('application',op,tuple(key for _,key in children))
        if op not in BINDERS: raise ValueError('unsupported binder')
        s=one(g,n,E.mathematicalExpressionBoundSymbol); sort=symbol(s,n)
        if sort!=R or s in free or any(s==a for a,_ in env): raise ValueError('invalid bound declaration')
        t,key=walk(one(g,n,E.mathematicalExpressionBody),env+[(s,sort)],path)
        if t!=B: raise ValueError('quantifier body must be Boolean')
        return B,('binder',op,sort,key)
    t,key=walk(one(g,record,E.mathematicalExpressionRecordRoot),[],set())
    if used!=free: raise ValueError('unused free symbol declaration')
    if role!=E.GeneralExpressionRole and t!=B: raise ValueError('statement role requires Boolean expression')
    return t,key

def validate(g):
    errors=[]
    for r in records(g,E.MathematicalExpressionRecord,E.mathematicalExpressionRecordRoot,E.mathematicalExpressionRecordContext,E.mathematicalExpressionRecordFreeSymbol,E.mathematicalExpressionRecordRole):
        try: expression_key(g,r)
        except (ValueError,RecursionError) as exc: errors.append(f'{r}: {exc}')
    for f in records(g,E.MathematicalFunction,E.mathematicalFunctionDomain,E.mathematicalFunctionCodomain):
        try:
            typed(g,f,E.MathematicalFunction)
            for p in (E.mathematicalFunctionDomain,E.mathematicalFunctionCodomain):typed(g,one(g,f,p),E.MathematicalSet)
        except ValueError as exc:errors.append(str(exc))
    for n in records(g,E.MathematicalNotation,E.notationFor,E.notationText,E.notationFormat):
        try:
            typed(g,n,E.MathematicalNotation)
            typed(g,one(g,n,E.notationFor),E.MathematicalExpressionRecord)
            for p in (E.notationText,E.notationFormat):
                v=one(g,n,p)
                if not isinstance(v,Literal) or v.language or v.datatype not in (None,XSD.string) or not str(v):raise ValueError('invalid notation field')
        except ValueError as exc:errors.append(str(exc))
    return errors
