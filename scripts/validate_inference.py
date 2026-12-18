"""Bounded structural profiles; no optimisation solver or statistical truth claims."""
from fractions import Fraction
from rdflib import RDF, URIRef, Literal, XSD
from scripts.validate_mathematics import E, one, typed, expression_key, R, B, decimal_value, records
from scripts.validate_quantities import validate as validate_quantities

def number(g,n,p):
    return Fraction(decimal_value(one(g,n,p)))

def masses(g,s):
    typed(g,s,E.FiniteProbabilitySpace)
    outcomes=set(g.objects(s,E.sampleOutcome)); result={}
    if not outcomes or not all(isinstance(o,URIRef) for o in outcomes): raise ValueError('empty or unnamed sample space')
    for a in g.objects(s,E.atomicMass):
        typed(g,a,E.ProbabilityAtom); o=one(g,a,E.massOutcome); p=number(g,a,E.massNumber)
        if o not in outcomes or o in result or not 0<=p<=1: raise ValueError('invalid atomic mass')
        result[o]=p
    if set(result)!=outcomes or sum(result.values())!=1: raise ValueError('incomplete or unnormalised mass')
    return result

def values(g,r):
    typed(g,r,E.FiniteRandomVariable); m=masses(g,one(g,r,E.randomSpace)); result={}
    for a in g.objects(r,E.outcomeAssignment):
        typed(g,a,E.OutcomeValue); o=one(g,a,E.assignedOutcome)
        if o not in m or o in result: raise ValueError('invalid outcome assignment')
        result[o]=number(g,a,E.assignedNumber)
    if set(result)!=set(m): raise ValueError('incomplete random variable')
    return m,result

def expectation(g,r):
    m,v=values(g,r); return sum(m[o]*v[o] for o in m)

def variance(g,r):
    m,v=values(g,r); mean=sum(m[o]*v[o] for o in m); return sum(m[o]*(v[o]-mean)**2 for o in m)

def event_probability(g,s,event):
    m=masses(g,s); event=set(event)
    if not event<=set(m): raise ValueError('unknown event outcome')
    return sum((m[o] for o in event),Fraction(0))

def optimisation(g,n):
    typed(g,n,E.OptimisationProblem); obj=one(g,n,E.objectiveExpression)
    if one(g,n,E.optimisationDirection) not in (E.Minimise,E.Maximise): raise ValueError('invalid direction')
    if expression_key(g,obj)[0]!=R: raise ValueError('objective must be real')
    decisions=set(g.objects(n,E.decisionSymbol)); ctx=one(g,obj,E.mathematicalExpressionRecordContext)
    if not decisions: raise ValueError('missing decisions')
    used=set(g.objects(obj,E.mathematicalExpressionRecordFreeSymbol))
    for c in g.objects(n,E.constraintExpression):
        if expression_key(g,c)[0]!=B or one(g,c,E.mathematicalExpressionRecordContext)!=ctx: raise ValueError('invalid constraint or context')
        used.update(g.objects(c,E.mathematicalExpressionRecordFreeSymbol))
    for d in decisions:
        typed(g,d,E.MathematicalSymbol)
        if one(g,d,E.symbolScope)!=ctx or one(g,d,E.mathematicalSymbolSort)!=R or d not in used: raise ValueError('invalid decision symbol')

def inference(g,n):
    typed(g,n,E.StatisticalInference); typed(g,one(g,n,E.inferenceDataset),E.StatisticalDataset); typed(g,one(g,n,E.inferenceTarget),E.MathematicalSymbol)
    if one(g,n,E.inferenceMethod) not in (E.PointEstimation,E.IntervalEstimation,E.HypothesisTesting): raise ValueError('unsupported inference method')

def estimate(g,n):
    typed(g,n,E.StatisticalEstimate); p=one(g,n,E.estimateProcedure); inference(g,p)
    if one(g,p,E.inferenceMethod)!=E.PointEstimation: raise ValueError('estimate profile requires point estimation')
    q=one(g,n,E.estimateQuantity); typed(g,q,E.QuantityValue)
    if validate_quantities(g): raise ValueError('invalid quantity record')

def validate(g):
    errors=[]
    for cls,fn,fields in [
        (E.OptimisationProblem,optimisation,(E.objectiveExpression,E.optimisationDirection,E.decisionSymbol,E.constraintExpression)),
        (E.FiniteProbabilitySpace,masses,(E.sampleOutcome,E.atomicMass)),
        (E.FiniteRandomVariable,values,(E.outcomeAssignment,)),
        (E.StatisticalInference,inference,(E.inferenceDataset,E.inferenceTarget,E.inferenceMethod)),
        (E.StatisticalEstimate,estimate,(E.estimateProcedure,E.estimateQuantity)),
    ]:
        # randomSpace is shared by the broader RandomVariable class.
        for n in records(g,cls,*fields):
            try: fn(g,n)
            except (ValueError,RecursionError) as exc: errors.append(f'{n}: {exc}')
    return errors
