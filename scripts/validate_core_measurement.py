"""Bounded economic measurement: exact arithmetic, explicit scope and time."""
import json,calendar
from pathlib import Path
from fractions import Fraction
from decimal import Decimal
from datetime import datetime
from rdflib import Graph,RDF,RDFS,OWL,Literal,XSD
from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import E,iri,one,require,parse
from scripts.dependency_lock import resolve
from scripts.release_inventory import ontology_inventory
from scripts.validate_core_instruments import instruments_closure
from scripts.validate_quantities import read_quantity
from scripts.validate_temporal import read_extent,validate_temporal_graph
ROOT=Path(__file__).resolve().parents[1]
MODULE='ontology/core/measurement.ttl'
LOCK='docs/specifications/core/measurement-dependency-lock-alpha1.json'
PROFILE={'measurementSubject': ('EconomicMeasurementRecord', 'Entity', 1, 1), 'measurementContext': ('EconomicMeasurementRecord', 'Context', 1, 1), 'measurementBasis': ('EconomicMeasurementRecord', 'MeasurementBasis', 1, 1), 'measurementTime': ('EconomicMeasurementRecord', 'TemporalContext', 1, 1), 'measurementAmount': ('MonetaryMeasurement', 'QuantityValue', 1, 1), 'rateFlow': ('RateMeasurement', 'FlowMeasurement', 1, 1), 'ratioNumerator': ('RatioMeasurement', 'MonetaryMeasurement', 1, 1), 'ratioDenominator': ('RatioMeasurement', 'MonetaryMeasurement', 1, 1), 'aggregationComponent': ('AggregationRecord', 'MonetaryMeasurement', 2, None), 'aggregationResult': ('AggregationRecord', 'MonetaryMeasurement', 1, 1), 'aggregationScope': ('AggregationRecord', 'Context', 1, 1), 'aggregationMethod': ('AggregationRecord', 'AssessmentMethod', 1, 1), 'consolidationElimination': ('ConsolidationRecord', 'ConsolidationElimination', 1, None), 'eliminationAmount': ('ConsolidationElimination', 'QuantityValue', 1, 1), 'eliminationComponent': ('ConsolidationElimination', 'MonetaryMeasurement', 1, 1), 'reconciliationOpening': ('StockFlowReconciliation', 'StockMeasurement', 1, 1), 'reconciliationClosing': ('StockFlowReconciliation', 'StockMeasurement', 1, 1), 'reconciliationFlow': ('StockFlowReconciliation', 'FlowMeasurement', 1, None), 'reconciliationAdjustment': ('StockFlowReconciliation', 'StockFlowAdjustment', 0, None), 'recognitionSubject': ('AccountingRecognitionRecord', 'Entity', 1, 1), 'recognitionFramework': ('AccountingRecognitionRecord', 'AccountingFramework', 1, 1), 'recognitionContext': ('AccountingRecognitionRecord', 'Context', 1, 1), 'recognitionTime': ('AccountingRecognitionRecord', 'TemporalContext', 1, 1), 'recognitionConclusion': ('AccountingRecognitionRecord', 'InformationContent', 1, 1), 'realPriceReference': ('RealMeasurement', 'TemporalContext', 1, 1)}
DATA={'rateCalendarMonths': ('RateMeasurement', 'positiveInteger', 1, 1), 'rateMagnitude': ('RateMeasurement', 'decimal', 1, 1), 'ratioMagnitude': ('RatioMeasurement', 'decimal', 1, 1)}
def measurement_closure(root=ROOT):
    root=Path(root);base=instruments_closure(root)
    actual=resolve(ontology_inventory(root,historical=True,paths=[root/x['path'] for x in base['modules'].values()]+[root/MODULE]),entry=str(E['ontology/core/measurement']))
    require(actual==json.loads((root/LOCK).read_text()),'Measurement closure mismatch')
    require(all(actual['modules'][k]==v for k,v in base['modules'].items()),'Dependency changed')
    return actual
def schema_graph(root=ROOT):
    return load_locked_schema(root, measurement_closure(root))
def validate(g,*,root=ROOT):
    schema=schema_graph(root);module=parse(Path(root)/MODULE)
    def kinds(c):return {c,*schema.transitive_subjects(RDFS.subClassOf,c)}
    def nodes(c):return {n for k in kinds(c) for n in g.subjects(RDF.type,k)}
    def member(n,c):return iri(n) and bool(set(g.objects(n,RDF.type)) & kinds(c))
    for c in module.subjects(RDF.type,OWL.Class):
        for n in nodes(c):require(iri(n),'Named measurement record required')
    for a,b in module.subject_objects(OWL.disjointWith):require(not nodes(a)&nodes(b),'Incompatible measurement categories')
    for p,(c,t,lo,hi) in {**PROFILE,**DATA}.items():
        for n in nodes(E[c])|set(g.subjects(E[p],None)):
            require(member(n,E[c]),f'{n}: explicit domain for {p} required')
            vs=set(g.objects(n,E[p]));require(len(vs)>=lo and (hi is None or len(vs)<=hi),f'{n}: cardinality {p}')
            for v in vs:
                if p in DATA:require(isinstance(v,Literal) and v.datatype==XSD[t] and v.toPython()!=v,f'{p}: typed numeric literal required')
                else:require(member(v,E[t]) and v!=n,f'{p}: invalid target')
    def val(n,p):return one(g,n,E[p])
    def time(n):
        x=read_extent(g,val(n,'measurementTime'));require(x.state=='Specified' and x.start.mode=='Exact' and (x.end is None or x.end.mode=='Exact'),'Exact time required');return x
    def key(n):
        x=time(n);return x.domain,x.kind,tuple(b.lo if b else None for b in x.bounds())
    def money(q):
        kind,unit,amount,_=read_quantity(g,q);require(kind==E.MonetaryAmount,'Monetary quantity required');return unit,amount
    def amount(n):return money(val(n,'measurementAmount'))
    def category(n):
        cs=[c for c in ('StockMeasurement','FlowMeasurement') if member(n,E[c])];require(len(cs)==1,'Stock or flow required');return cs[0]
    def comparable(a,b,*,subject=False):
        require(category(a)==category(b) and key(a)==key(b),'Incompatible temporal measurement categories')
        require(val(a,'measurementBasis')==val(b,'measurementBasis') and val(a,'measurementContext')==val(b,'measurementContext'),'Incompatible basis or context')
        require(amount(a)[0]==amount(b)[0],'Incompatible currencies')
        if subject:require(val(a,'measurementSubject')==val(b,'measurementSubject'),'Incompatible subjects')
    def number(n,p):
        x=Decimal(str(val(n,p)));require(x.is_finite(),'Finite magnitude required');return Fraction(x)
    for n in nodes(E.MonetaryMeasurement):
        amount(n);category(n)
    for c,k in ((E.StockMeasurement,'Instant'),(E.FlowMeasurement,'Interval')):
        for n in nodes(c):require(time(n).kind==k,'Wrong temporal extent for measurement category')
    for n in nodes(E.RealMeasurement):
        x=read_extent(g,val(n,'realPriceReference'));require(x.state=='Specified' and x.kind=='Instant' and x.start.mode=='Exact','Exact price reference required')
    for n in nodes(E.RateMeasurement):
        f=val(n,'rateFlow');x=time(f);require(key(n)==key(f) and all(val(n,p)==val(f,p) for p in ('measurementSubject','measurementContext','measurementBasis')),'Rate alignment required')
        # Bounded calendar-month profile: UTC first-of-month midnight endpoints.
        from scripts.validate_temporal import INSTANT
        require(x.domain==INSTANT,'UTC instant interval required')
        a,b=(datetime.fromisoformat(t.lower.replace('Z','+00:00')) for t in (x.start,x.end))
        require(all(t.utcoffset().total_seconds()==0 and (t.day,t.hour,t.minute,t.second,t.microsecond)==(1,0,0,0,0) for t in (a,b)),'Whole UTC calendar months required')
        m=(b.year-a.year)*12+b.month-a.month;require(m>0 and number(n,'rateCalendarMonths')==m,'Incorrect calendar month count')
        require(number(n,'rateMagnitude')==amount(f)[1]/m,'Incorrect rate')
    for n in nodes(E.RatioMeasurement):
        a,b=val(n,'ratioNumerator'),val(n,'ratioDenominator');comparable(a,b)
        require(key(n)==key(a) and all(val(n,p)==val(a,p) for p in ('measurementContext','measurementBasis')),'Ratio alignment required')
        require(amount(b)[1]!=0 and number(n,'ratioMagnitude')==amount(a)[1]/amount(b)[1],'Invalid ratio')
    results={}
    for n in nodes(E.AggregationRecord):
        result=val(n,'aggregationResult');parts=set(g.objects(n,E.aggregationComponent));require(result not in parts and result not in results,'Circular or ambiguous result');results[result]=parts
        require(val(n,'aggregationScope')==val(result,'measurementContext'),'Scope mismatch')
        method=val(n,'aggregationMethod');v=val(method,'methodVersion');require(isinstance(v,Literal) and bool(str(v).strip()),'Versioned method required')
        for p in parts:comparable(p,result)
        # Bounded direct aggregation requires distinct component subjects.
        require(len({val(p,'measurementSubject') for p in parts})==len(parts),'Repeated component subject')
        total=sum((amount(p)[1] for p in parts),Fraction(0))
        if member(n,E.ConsolidationRecord):
            seen=set()
            for el in g.objects(n,E.consolidationElimination):
                p=val(el,'eliminationComponent');q=val(el,'eliminationAmount');u,a=money(q)
                require(p in parts and p not in seen and u==amount(p)[0] and 0<=a<=amount(p)[1],'Invalid elimination');seen.add(p);total-=a
        require(amount(result)[1]==total,'Incorrect aggregate')
    for parts in results.values():require(not parts&set(results),'Nested aggregates excluded from bounded profile')
    for n in nodes(E.StockFlowReconciliation):
        a,b=val(n,'reconciliationOpening'),val(n,'reconciliationClosing');ka,kb=key(a),key(b)
        require(ka[0]==kb[0] and ka[2][0]<kb[2][0],'Invalid stock endpoints')
        fs=set(g.objects(n,E.reconciliationFlow));ads=set(g.objects(n,E.reconciliationAdjustment));require(not fs&ads and not any(member(f,E.StockFlowAdjustment) for f in fs),'Double-counted adjustment')
        for f in {b}|fs|ads:
            require(all(val(a,p)==val(f,p) for p in ('measurementSubject','measurementContext','measurementBasis')) and amount(a)[0]==amount(f)[0],'Reconciliation alignment')
            if f!=b:require(key(f)==(ka[0],'Interval',(ka[2][0],kb[2][0])),'Reconciliation period mismatch')
        require(amount(b)[1]==amount(a)[1]+sum((amount(f)[1] for f in fs|ads),Fraction(0)),'Incorrect reconciliation')
    for n in nodes(E.AccountingRecognitionRecord):
        x=read_extent(g,val(n,'recognitionTime'));require(x.state=='Specified','Recognition time required')
    validate_temporal_graph(g)
