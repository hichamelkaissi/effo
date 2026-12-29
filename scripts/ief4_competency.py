"""IEF4 finite, read-only authored competency checks, not a market or scientific oracle.

All arithmetic is conditional; neither numeric agreement nor apparent excess return
establishes real-world profit, absence of risk, market efficiency or empirical parity.
"""
from __future__ import annotations
import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL

E = Namespace('https://w3id.org/effo/')
H = Namespace('urn:effo:ief4:test:')
ROOT = Path(__file__).resolve().parents[1]
TBOX = Path('ontology/domains/international-economics-finance/exchange-rates-parity-arbitrage.ttl')
FIXTURE = Path('validation/examples/international-economics-finance/ief4_hypothetical_cases.ttl')
SHAPES = Path('constraints/domains/international-economics-finance/exchange-parity-review.ttl')


def one(g, s, p):
    values = set(g.objects(s, p))
    return next(iter(values)) if len(values) == 1 else None


def positive_decimal(value):
    if not isinstance(value, Literal) or value.datatype != URIRef('http://www.w3.org/2001/XMLSchema#decimal'):
        return None
    try:
        n = Decimal(str(value))
        return n if n.is_finite() and n > 0 else None
    except InvalidOperation:
        return None


def quotation(g, item):
    base, counter = one(g, item, E.exchangeQuotationDescriptionBaseUnit), one(g, item, E.exchangeQuotationDescriptionCounterUnit)
    context, time = one(g, item, E.exchangeQuotationDescriptionQuoteContext), one(g, item, E.exchangeQuotationDescriptionQuoteTime)
    rate = positive_decimal(one(g, item, E.exchangeQuotationDescriptionNumericRate))
    kind, horizon = one(g, item, E.exchangeQuotationDescriptionRateKind), one(g, item, E.exchangeQuotationDescriptionSettlementHorizon)
    if not all(isinstance(x, URIRef) for x in (base, counter, context, time)) or base == counter or rate is None or not isinstance(kind, Literal):
        return None
    return dict(iri=str(item), base=base, counter=counter, context=context,
                time=time, rate=rate, kind=str(kind), horizon=str(horizon) if isinstance(horizon, Literal) else None)


def conditional_assessment(g, a):
    kind, convention, context, condition = [one(g, a, p) for p in (E.internationalMechanismDescriptionComparisonKind,E.internationalMechanismDescriptionCalculationConvention,E.internationalMechanismDescriptionAssessmentContext,E.internationalMechanismDescriptionModelCondition)]
    name = str(kind) if isinstance(kind, Literal) else ''
    if not isinstance(context, URIRef) or not isinstance(condition, Literal):
        return {'status':'not_evaluable','reason':'missing contextual/model qualification'}
    required_convention = 'ordered-counter-per-base' if name == 'exchange-path' else 'counter-per-base'
    if convention != Literal(required_convention):
        return {'status':'not_evaluable','reason':'unsupported quotation convention'}
    if name == 'exchange-path':
        # RDF predicates are unordered. Explicitly supplied path sequence is required by caller.
        return {'status':'not_evaluable','reason':'unordered RDF leg set cannot establish executable ordered path'}
    qs = [quotation(g, q) for q in g.objects(a,E.internationalMechanismDescriptionAssessmentQuote)]
    if any(x is None for x in qs):
        return {'status':'not_evaluable','reason':'incomplete or ambiguous quotation'}
    if name == 'covered-interest':
        if str(condition) != 'matched-horizon-gross-returns':
            return {'status':'not_evaluable','reason':'missing adopted matched-return condition'}
        specs = {'spot':1,'forward':1}
    elif name == 'uncovered-interest':
        if str(condition) != 'matched-horizon-gross-returns':
            return {'status':'not_evaluable','reason':'missing adopted matched-return condition'}
        specs = {'spot':1,'expectation':1}
    elif name == 'purchasing-power':
        if str(condition) != 'same-basket-and-valuation-basis':
            return {'status':'not_evaluable','reason':'missing comparable basket condition'}
        specs = {'spot':1}
    else:
        return {'status':'not_evaluable','reason':'unsupported assessment kind'}
    if len(qs)!=sum(specs.values()) or {q['kind'] for q in qs} != set(specs) or any(q['context'] != context for q in qs):
        return {'status':'not_evaluable','reason':'quote kind or context mismatch'}
    spot = next(q for q in qs if q['kind']=='spot')
    horizon_value = one(g,a,E.internationalMechanismDescriptionAssessmentHorizon)
    if not isinstance(horizon_value, Literal) or not str(horizon_value):
        return {'status':'not_evaluable','reason':'missing model horizon'}
    if name != 'purchasing-power':
        other = next(q for q in qs if q['kind']!='spot')
        if any(spot[k]!=other[k] for k in ('base','counter','time')) or other['horizon'] != str(horizon_value):
            return {'status':'not_evaluable','reason':'direction, observation time or tenor mismatch'}
        lhs = other['rate']/spot['rate']
    else:
        if spot['horizon'] != str(horizon_value):
            return {'status':'not_evaluable','reason':'mismatched price comparison horizon'}
        lhs = spot['rate']
    rhs = positive_decimal(one(g,a,E.internationalMechanismDescriptionComparableRatio))
    if rhs is None:
        return {'status':'not_evaluable','reason':'missing positive comparable ratio'}
    # Caller-supplied rhs is a model input. Arithmetic equality is NOT a proposition of world fact.
    # A matched-horizon gross-return ratio is domestic-to-foreign under the specified quote direction.
    residual=lhs-rhs
    return {'status':'evaluated_conditional','kind':name,'lhs':str(lhs),'rhs':str(rhs),
            'residual':str(residual),'zero_residual':residual==0,
            'market_fact':False,'executable_arbitrage':False,'scientific_truth':'not_assessed'}


def ordered_path(g, legs, *, context, time, horizon='now'):
    """Evaluate explicit application order; symbolic conversion only (no spreads or execution)."""
    if not legs or len(legs)>12:
        return {'status':'not_evaluable','reason':'invalid number of legs'}
    qs=[quotation(g,x) for x in legs]
    if any(q is None for q in qs):
        return {'status':'not_evaluable','reason':'incomplete leg'}
    if any(q['context']!=context or q['time']!=time or q['horizon'] != horizon for q in qs):
        return {'status':'not_evaluable','reason':'different context, time or horizon'}
    if any(qs[i]['counter'] != qs[i+1]['base'] for i in range(len(qs)-1)):
        return {'status':'not_evaluable','reason':'broken directional chain'}
    product=Decimal(1)
    for q in qs: product*=q['rate']
    return {'status':'evaluated_conditional','path_factor':str(product),
            'closed_cycle':qs[-1]['counter']==qs[0]['base'],
            'market_fact':False,'executable_arbitrage':False,
            'frictions_included':False,'scientific_truth':'not_assessed'}


def lightweight_closure(schema,data):
    """Selected monotone RDFS consequences only, not an OWL 2 DL reasoner."""
    g=Graph();g+=data
    rels={p:set(schema.triples((None,p,None))) for p in (RDFS.subClassOf,RDFS.subPropertyOf)}
    for p in rels:
        changed=True
        while changed:
            old=len(rels[p]);rels[p]|={(s,p,o2) for s,_,o in rels[p] for s2,_,o2 in rels[p] if s2==o}
            changed=len(rels[p])>old
    for s,p,o in list(g):
        for a,_,b in rels[RDFS.subPropertyOf]:
            if p==a:g.add((s,b,o))
    for s,p,o in list(g):
        for a,_,c in schema.triples((None,RDFS.domain,None)):
            if p==a:g.add((s,RDF.type,c))
        for a,_,c in schema.triples((None,RDFS.range,None)):
            if p==a:g.add((o,RDF.type,c))
    for s,_,o in list(g.triples((None,RDF.type,None))):
        for a,_,c in rels[RDFS.subClassOf]:
            if o==a:g.add((s,RDF.type,c))
    return g


def assess(root=ROOT):
    s=Graph().parse(root/TBOX,format='turtle')
    d=Graph().parse(root/FIXTURE,format='turtle')
    original=set(d);g=lightweight_closure(s,d)
    expected=[(H.forward,RDF.type,E.ExchangeQuotationDescription),
              (H.forward,RDF.type,E.InternationalRelativeComparisonDescription),
              (H.expectation,RDF.type,E.ExchangeQuotationDescription),
              (H.covered,RDF.type,E.InternationalMechanismDescription),
              (H.path,RDF.type,E.InternationalMechanismDescription),
              (H.nonFinancialQuote,RDF.type,E.InternationalRelativeComparisonDescription)]
    forbidden=[(H.forward,RDF.type,E.TransactionPriceRecord),
               (H.spot,RDF.type,E.PaymentActivity),
               (H.expectation,RDF.type,E.ForwardExchangeQuotationDescription),
               (H.nonFinancialQuote,RDF.type,E.InternationalTradeFlowDescription),
               (H.covered,RDF.type,E.ScientificResult),
               (H.path,RDF.type,E.EconomicActivity)]
    failures=[f'expected {x}' for x in expected if x not in g]+[f'forbidden {x}' for x in forbidden if x in g]
    if set(d)!=original:failures.append('input mutated')
    cip=conditional_assessment(d,H.covered)
    uip=conditional_assessment(d,H.uncovered)
    ppp=conditional_assessment(d,H.priceParity)
    if cip.get('zero_residual') is not True:failures.append('covered parity conditional arithmetic')
    if uip.get('zero_residual') is not False:failures.append('uncovered parity should not be automatic equality')
    if ppp.get('zero_residual') is not True:failures.append('PPP conditional arithmetic')
    path=ordered_path(d,[H.leg1,H.leg2,H.leg3],context=H.context,time=H.time)
    if path.get('path_factor')!='1.02':failures.append('path arithmetic')
    return {'status':'passed' if not failures else 'failed','failures':failures,
            'positive_checks':len(expected),'negative_checks':len(forbidden),
            'covered':cip,'uncovered':uip,'purchasing_power':ppp,'path':path,
            'independent_unseen_paper_evaluation':'not_performed','full_owl_dl_reasoner':'not_performed'}


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--strict',action='store_true');p.add_argument('--output',type=Path)
    a=p.parse_args();v=assess(a.root);blob=json.dumps(v,indent=2,sort_keys=True)
    if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(blob+'\n',encoding='utf-8')
    print(blob)
    if a.strict and v['status']!='passed':raise SystemExit(1)
if __name__=='__main__':main()
