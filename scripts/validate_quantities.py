"""Bounded exact quantity profile; no market FX or annualisation assumptions."""
from fractions import Fraction
from decimal import Decimal
import re
from rdflib import Namespace, RDF, XSD, Literal, URIRef
E = Namespace('https://w3id.org/effo/')
# Kind-specific admissibility, exact scale to reference unit, conversion family.
PROFILES = {
    E.MonetaryAmount: {E.GBP: (1, 'GBP'), E.USD: (1, 'USD')},
    E.Probability: {E.PureRatio: (1, 'ratio'), E.Percent: (Fraction(1,100), 'ratio')},
    E.RateDifference: {E.PureRatio: (1, 'ratio'), E.Percent: (Fraction(1,100), 'ratio'), E.BasisPoint: (Fraction(1,10000), 'ratio')},
    E.ElapsedDuration: {E.Second: (1, 'seconds'), E.Minute: (60, 'seconds')},
}
def one(g, s, p):
    values = list(g.objects(s,p))
    if len(values) != 1: raise ValueError(f'{s}: expected exactly one {p}')
    return values[0]
def read_quantity(g, s):
    if not isinstance(s,URIRef) or (s,RDF.type,E.QuantityValue) not in g:
        raise ValueError('expected named quantity value')
    kind, unit, number = (one(g,s,p) for p in (E.quantityKind,E.quantityUnit,E.quantityNumber))
    if kind not in PROFILES or unit not in PROFILES[kind]: raise ValueError('unsupported kind/unit combination')
    if not isinstance(number,Literal) or number.datatype != XSD.decimal or not re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)',str(number)):
        raise ValueError('expected finite xsd:decimal')
    value = Fraction(Decimal(str(number)))
    scale, family = PROFILES[kind][unit]
    base = value*scale
    if kind == E.Probability and not 0 <= base <= 1: raise ValueError('probability outside [0,1]')
    if kind == E.ElapsedDuration and base < 0: raise ValueError('negative elapsed duration')
    return kind, unit, base, family

def convert(g,s,target):
    kind,_,base,family = read_quantity(g,s)
    if target not in PROFILES[kind] or PROFILES[kind][target][1] != family:
        raise ValueError('incompatible conversion; FX requires a separate contextual profile')
    return base / PROFILES[kind][target][0]

def add(g,a,b,target):
    ka,_,_,fa = read_quantity(g,a)
    kb,_,_,fb = read_quantity(g,b)
    if ka != kb or fa != fb: raise ValueError('incompatible quantities')
    if ka == E.Probability: raise ValueError('probability addition requires an explicit event algebra')
    return convert(g,a,target)+convert(g,b,target)

def validate(g):
    nodes=set(g.subjects(RDF.type,E.QuantityValue))
    for p in (E.quantityKind,E.quantityUnit,E.quantityNumber): nodes.update(g.subjects(p,None))
    errors=[]
    for s in sorted(nodes,key=str):
        try: read_quantity(g,s)
        except ValueError as exc: errors.append(f'{s}: {exc}')
    return errors
