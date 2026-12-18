"""IEF3 read-only local semantics and explicit stock-flow numerical review.

This is a finite RDFS subset and a selected, named equation convention,
not OWL 2 DL reasoning, a truth engine or a universal BOP identity.
"""
from __future__ import annotations
import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, OWL, XSD

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
H = Namespace('urn:effo:ief3:example:')
S = Path('ontology/domains/international-economics-finance/external-accounts-positions-valuation.ttl')
D = Path('tests/fixtures/international-economics-finance/ief3_hypothetical_cases.ttl')
CONVENTION = 'signed_opening_plus_transactions_plus_valuation_plus_other_equals_closing_v1'


def closure(schema: Graph, data: Graph) -> Graph:
    out = Graph()
    out += data
    classes = set(schema.subject_objects(RDFS.subClassOf))
    props = set(schema.subject_objects(RDFS.subPropertyOf))
    for edges in (classes, props):
        while True:
            more = {(x,z) for x,y in edges for y2,z in edges if y == y2}
            if more <= edges: break
            edges.update(more)
    for s,p,o in list(out):
        for sub,sup in props:
            if p == sub: out.add((s,sup,o))
    for s,p,o in list(out):
        for prop,dom in schema.subject_objects(RDFS.domain):
            if p == prop: out.add((s,RDF.type,dom))
        for prop,rng in schema.subject_objects(RDFS.range):
            if p == prop and rng != XSD.decimal and rng != XSD.string:
                out.add((o,RDF.type,rng))
    for s,cls in list(out.subject_objects(RDF.type)):
        for sub,sup in classes:
            if cls == sub: out.add((s,RDF.type,sup))
    return out


def _only(g, n, p):
    x = set(g.objects(n,p))
    if len(x) != 1: raise ValueError('missing_or_ambiguous:'+p.split('/')[-1])
    return next(iter(x))


def reconcile(g: Graph, node):
    """Do not infer missing zeros; fail closed on incomplete/malformed records.

    Applicability of an accounting convention is a user-supplied assertion.
    Result is an arithmetic comparison, not an epistemic acceptance decision.
    """
    try:
        if (node,RDF.type,E.ExternalStockFlowReconciliationDescription) not in g:
            raise ValueError('not_reconciliation_record')
        for p in (E.externalStockFlowReconciliationDescriptionOpening,E.externalStockFlowReconciliationDescriptionClosing,
                  E.externalStockFlowReconciliationDescriptionPeriod,E.externalStockFlowReconciliationDescriptionScope,
                  E.externalStockFlowReconciliationDescriptionFramework,E.externalStockFlowReconciliationDescriptionContext,
                  E.externalStockFlowReconciliationDescriptionSource):
            from rdflib import URIRef
            if not isinstance(_only(g,node,p),URIRef): raise ValueError('scope_reference_must_be_iri')
        conv = _only(g,node,E.externalStockFlowReconciliationDescriptionEquationConvention)
        if str(conv) != CONVENTION: raise ValueError('unsupported_equation_convention')
        unit = _only(g,node,E.externalStockFlowReconciliationDescriptionUnitIdentifier)
        if not isinstance(unit,Literal) or unit.datatype not in (None,XSD.string) or not str(unit).strip():
            raise ValueError('missing_or_invalid_unit')
        amounts = {}
        for k,prop in [('opening',E.externalStockFlowReconciliationDescriptionOpeningAmount),('closing',E.externalStockFlowReconciliationDescriptionClosingAmount),
                       ('transactions',E.externalStockFlowReconciliationDescriptionTransactionAmount),('valuation',E.externalStockFlowReconciliationDescriptionValuationAmount),
                       ('other_changes',E.externalStockFlowReconciliationDescriptionOtherChangeAmount)]:
            v = _only(g,node,prop)
            if not isinstance(v,Literal) or v.datatype != XSD.decimal:
                raise ValueError('amount_not_xsd_decimal:'+k)
            amounts[k] = Decimal(str(v))
            if not amounts[k].is_finite(): raise ValueError('nonfinite_amount:'+k)
        expected = amounts['opening']+amounts['transactions']+amounts['valuation']+amounts['other_changes']
        residual = amounts['closing']-expected
        return {'record':str(node),'status':'balanced' if residual == 0 else 'discrepancy',
                'unit':str(unit),'residual':str(residual),'expected_closing':str(expected),
                'reported_closing':str(amounts['closing']),
                'epistemic_status':'not_assessed','underlying_data_quality':'not_assessed'}
    except (ValueError, InvalidOperation) as exc:
        return {'record':str(node),'status':'not_evaluable','reason':str(exc),
                'epistemic_status':'not_assessed'}


def assess(root=ROOT):
    schema=Graph().parse(root/S,format='turtle')
    data=Graph().parse(root/D,format='turtle')
    snap=set(data)
    expanded=closure(schema,data)
    positive={
       'statement_is_external_account':(H.statement,RDF.type,E.ExternalAccountingDescription),
       'valuation_is_information':(H.val,RDF.type,E.InformationContent),
       'snapshot_is_position':(H.opening,RDF.type,E.ExternalPositionDescription),
       'snapshot_has_generic_time':(H.opening,E.externalPositionReferenceTime,H.t0),
       'valuation_is_change':(H.val,RDF.type,E.ExternalPositionChangeDescription),
       'net_is_external_balance':(H.net,RDF.type,E.ExternalAccountingDescription),
       'component_statement':(H.statement,E.externalAccountStatementDescriptionComponent,H.component),
       'component_is_information':(H.component,RDF.type,E.InformationContent),
       'reconciliation_is_information':(H.reconciliation,RDF.type,E.InformationContent),
    }
    forbidden={
       'snapshot_not_flow':(H.opening,RDF.type,E.ExternalFlowDescription),
       'component_not_transaction':(H.component,RDF.type,E.AccountingTransaction),
       'valuation_not_transaction':(H.val,RDF.type,E.AccountingTransaction),
       'statement_not_reality':(H.statement,RDF.type,E.EconomicActivity),
       'reconciliation_not_knowledge':(H.reconciliation,RDF.type,E.ScientificResult),
       'no_auto_export':(H.component,RDF.type,E.InternationalTradeFlowDescription),
       'no_scope_identity':(H.areaA,OWL.sameAs,H.areaB),
    }
    failures=[f'missing:{k}' for k,v in positive.items() if v not in expanded]
    failures += [f'forbidden:{k}' for k,v in forbidden.items() if v in expanded]
    numeric=[reconcile(data,node) for node in sorted(set(data.subjects(RDF.type,E.ExternalStockFlowReconciliationDescription)),key=str)]
    if set(data)!=snap: failures.append('input_mutated')
    if not numeric or not {'balanced','discrepancy','not_evaluable'} <= {r['status'] for r in numeric}:
        failures.append('numeric_control_cases_absent')
    return {'status':'passed' if not failures else 'failed','positive_checks':len(positive),
            'forbidden_checks':len(forbidden),'numeric_cases':numeric,'failures':failures,
            'ontology_reasoner':'not_assessed','scientific_external_validation':'not_assessed'}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--output',type=Path)
    p.add_argument('--strict',action='store_true')
    args=p.parse_args()
    result=assess(args.root)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(result,sort_keys=True))
    if args.strict and result['status']!='passed': raise SystemExit(1)

if __name__=='__main__': main()
