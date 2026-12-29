"""Bounded financial instrument and risk records; no automatic settlement or loss inference."""
import json
from pathlib import Path
from rdflib import Graph,RDF,RDFS,OWL,Literal,XSD
from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import E,iri,one,require,parse
from scripts.dependency_lock import resolve
from scripts.release_inventory import ontology_inventory
from scripts.validate_core_activities import activities_closure,validate as validate_activities
from scripts.validate_core_value import validate as validate_value
from scripts.validate_core_rights import validate as validate_rights
from scripts.validate_quantities import read_quantity
from scripts.validate_temporal import read_extent,validate_temporal_graph
from scripts.validate_causality import uncertainty
ROOT=Path(__file__).resolve().parents[1]
MODULE='ontology/core/financial-instruments.ttl'
LOCK='docs/specifications/core/financial-instruments-dependency-lock-alpha1.json'
def instruments_closure(root=ROOT):
    root=Path(root);base=activities_closure(root)
    paths=[root/x['path'] for x in base['modules'].values()]+[root/MODULE]
    actual=resolve(ontology_inventory(root,historical=True,paths=paths),entry=str(E['ontology/core/financial-instruments']))
    require(actual==json.loads((root/LOCK).read_text()),'Instrument closure mismatch')
    require(all(actual['modules'][k]==v for k,v in base['modules'].items()),'Dependency changed')
    return actual
def schema_graph(root=ROOT):
    return load_locked_schema(root, instruments_closure(root))
PROFILE={'instrumentAgreement': ('FinancialInstrument', 'EconomicAgreement', 1, 1), 'instrumentTerms': ('FinancialInstrument', 'InstrumentTerms', 1, None), 'instrumentMaturity': ('FinancialInstrument', 'TemporalContext', 0, 1), 'positionInstrument': ('FinancialPosition', 'FinancialInstrument', 1, 1), 'positionBearer': ('FinancialPosition', 'EconomicAgent', 1, 1), 'positionContext': ('FinancialPosition', 'Context', 1, 1), 'positionValidity': ('FinancialPosition', 'TemporalContext', 1, 1), 'positionClaim': ('FinancialAssetPosition', 'DirectedClaim', 0, None), 'positionObligation': ('FinancialLiabilityPosition', 'EconomicObligation', 0, None), 'cashFlowTerms': ('ContractualCashFlow', 'InstrumentTerms', 1, 1), 'cashFlowInstrument': ('ContractualCashFlow', 'FinancialInstrument', 1, 1), 'cashFlowPayer': ('ContractualCashFlow', 'EconomicAgent', 1, 1), 'cashFlowPayee': ('ContractualCashFlow', 'EconomicAgent', 1, 1), 'cashFlowAmount': ('ScheduledCashFlow', 'QuantityValue', 1, 1), 'cashFlowDue': ('ScheduledCashFlow', 'TemporalContext', 1, 1), 'cashFlowCondition': ('ContingentCashFlow', 'Proposition', 1, 1), 'cashFlowRelatedPayment': ('ContractualCashFlow', 'PaymentActivity', 0, None), 'exposurePosition': ('FinancialExposureRecord', 'FinancialPosition', 1, 1), 'exposureAmount': ('FinancialExposureRecord', 'QuantityValue', 1, 1), 'exposureTime': ('FinancialExposureRecord', 'TemporalContext', 1, 1), 'exposureContext': ('FinancialExposureRecord', 'Context', 1, 1), 'vulnerabilityTarget': ('VulnerabilityAssessment', 'FinancialPosition', 1, 1), 'vulnerabilityMethod': ('VulnerabilityAssessment', 'AssessmentMethod', 1, 1), 'vulnerabilityConclusion': ('VulnerabilityAssessment', 'Proposition', 1, 1), 'lossEventPosition': ('FinancialLossEvent', 'FinancialPosition', 1, 1), 'lossEventTime': ('FinancialLossEvent', 'TemporalContext', 1, 1), 'lossEventContext': ('FinancialLossEvent', 'Context', 1, 1), 'potentialLossExposure': ('PotentialLossEstimate', 'FinancialExposureRecord', 1, 1), 'potentialLossAmount': ('PotentialLossEstimate', 'QuantityValue', 1, 1), 'potentialLossMethod': ('PotentialLossEstimate', 'AssessmentMethod', 1, 1), 'riskExposure': ('FinancialRiskEstimate', 'FinancialExposureRecord', 1, 1), 'riskProbability': ('FinancialRiskEstimate', 'QuantityValue', 1, 1), 'riskMethod': ('FinancialRiskEstimate', 'AssessmentMethod', 1, 1), 'riskOutcome': ('FinancialRiskEstimate', 'Proposition', 1, 1), 'riskHorizon': ('FinancialRiskEstimate', 'TemporalContext', 1, 1), 'realisedLossEvent': ('RealisedLossRecord', 'FinancialLossEvent', 1, 1), 'realisedLossAmount': ('RealisedLossRecord', 'QuantityValue', 1, 1)}
def validate(g,*,root=ROOT):
    schema=schema_graph(root);module=parse(Path(root)/MODULE)
    def kinds(c):return {c,*schema.transitive_subjects(RDFS.subClassOf,c)}
    def nodes(c):return {n for k in kinds(c) for n in g.subjects(RDF.type,k)}
    def member(n,c):return iri(n) and bool(set(g.objects(n,RDF.type)) & kinds(c))
    for c in module.subjects(RDF.type,OWL.Class):
        for n in nodes(c):require(iri(n),'Named financial record required')
    for a,b in module.subject_objects(OWL.disjointWith):require(not nodes(a)&nodes(b),'Incompatible financial categories')
    for p,(c,t,lo,hi) in PROFILE.items():
        for n in nodes(E[c])|set(g.subjects(E[p],None)):
            require(member(n,E[c]),f'{n}: explicit domain for {p} required')
            vs=set(g.objects(n,E[p]));require(len(vs)>=lo and (hi is None or len(vs)<=hi),f'{n}: cardinality {p}')
            for v in vs:require(member(v,E[t]) and v!=n,f'{n}: invalid {p} target')
    for n in nodes(E.ContractualCashFlow):
        instrument=one(g,n,E.cashFlowInstrument); terms=one(g,n,E.cashFlowTerms)
        require((instrument,E.instrumentTerms,terms) in g,'Cash flow terms must belong to instrument')
        # A related payment is evidence of association only, not discharge.
    for p in (E.instrumentMaturity,E.cashFlowDue,E.exposureTime):
        for t in g.objects(None,p):
            x=read_extent(g,t);require(x.state=='Specified' and x.kind=='Instant' and x.start.mode=='Exact','Exact specified instant required')
    for p in (E.positionValidity,E.lossEventTime,E.riskHorizon):
        for t in g.objects(None,p):require(read_extent(g,t).state!='NotApplicable','Applicable time required')
    for p in (E.lossEventTime,E.riskHorizon):
        for t in g.objects(None,p):require(read_extent(g,t).state=='Specified','Specified event time or horizon required')
    for p in (E.cashFlowAmount,E.exposureAmount,E.potentialLossAmount,E.realisedLossAmount):
        for q in g.objects(None,p):
            kind,_,amount,_=read_quantity(g,q);require(kind==E.MonetaryAmount and amount>=0,'Nonnegative monetary magnitude required')
    for q in g.objects(None,E.riskProbability):require(read_quantity(g,q)[0]==E.Probability,'Probability kind required')
    for p in (E.vulnerabilityMethod,E.potentialLossMethod,E.riskMethod):
        for method in g.objects(None,p):
            v=one(g,method,E.methodVersion);require(isinstance(v,Literal) and v.datatype in (None,XSD.string) and not v.language and bool(str(v).strip()),'Versioned method required')
    for n in nodes(E.UncertaintyDescription):uncertainty(g,n)
    validate_temporal_graph(g)
    # Project only reviewed subclass types to earlier validators, which have smaller import closures.
    projected=Graph();projected+=g
    for n,c in g.subject_objects(RDF.type):
        if (c,RDF.type,OWL.Class) in schema:
            for parent in schema.transitive_objects(c,RDFS.subClassOf):
                if iri(parent):projected.add((n,RDF.type,parent))
    validate_rights(projected,root=root)
    validate_activities(projected,root=root)
    validate_value(projected,root=root)
