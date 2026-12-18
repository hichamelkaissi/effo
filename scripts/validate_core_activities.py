"""Bounded actual activities; no automatic fulfilment or market equilibrium."""
import json
from pathlib import Path
from rdflib import Graph,RDF,RDFS,OWL
from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import E,iri,one,require,parse
from scripts.dependency_lock import resolve,verify
from scripts.release_inventory import ontology_inventory,foundation_paths
from scripts.validate_quantities import read_quantity
from scripts.validate_temporal import read_extent,validate_temporal_graph
ROOT=Path(__file__).resolve().parents[1]
MODULE='ontology/core/activities.ttl'
LOCK='docs/specifications/core/activities-dependency-lock-alpha1.json'
def activities_closure(root=ROOT):
    root=Path(root); base=verify(root)
    paths=[*foundation_paths(root),*[root/'ontology/core'/f'{m}.ttl' for m in ('agents','resources','rights-obligations','value-money','activities')]]
    actual=resolve(ontology_inventory(root,historical=True,paths=paths),entry=str(E['ontology/core/activities']))
    require(actual==json.loads((root/LOCK).read_text()),'Activities closure lock mismatch')
    require({k:actual['modules'][k] for k in base['modules']}==base['modules'],'Foundation mismatch')
    return actual
def schema_graph(root=ROOT):
    return load_locked_schema(root, activities_closure(root))
PROFILE={'activityParticipant': ('EconomicActivity', 'EconomicAgent', 1, None), 'activityContext': ('EconomicActivity', 'Context', 1, 1), 'activityTime': ('EconomicActivity', 'TemporalContext', 1, 1), 'activityAgreement': ('EconomicActivity', 'EconomicAgreement', 0, None), 'realisesActivityPlan': ('EconomicActivity', 'ActivityPlan', 0, None), 'productionOutput': ('ProductionActivity', 'EconomicResource', 1, None), 'outputActivity': ('OutputObservation', 'ProductionActivity', 1, 1), 'outputMagnitude': ('OutputObservation', 'QuantityValue', 1, 1), 'revisesOutputObservation': ('OutputObservation', 'OutputObservation', 0, 1), 'transactionMarket': ('MarketTransaction', 'Market', 1, 1), 'equilibriumSpecification': ('ModelEquilibriumSolution', 'ModelSpecification', 1, 1), 'transferResource': ('ResourceTransfer', 'EconomicResource', 1, 1), 'transferFrom': ('ResourceTransfer', 'EconomicAgent', 1, 1), 'transferTo': ('ResourceTransfer', 'EconomicAgent', 1, 1), 'paymentFrom': ('PaymentActivity', 'EconomicAgent', 1, 1), 'paymentTo': ('PaymentActivity', 'EconomicAgent', 1, 1), 'paymentAmount': ('PaymentActivity', 'QuantityValue', 1, 1), 'paymentRelatedObligation': ('PaymentActivity', 'EconomicObligation', 0, None), 'settlementPayment': ('SettlementActivity', 'PaymentActivity', 0, None), 'outcomeActivity': ('ActivityOutcomeRecord', 'EconomicActivity', 1, 1), 'activityOutcomeKind': ('ActivityOutcomeRecord', 'ActivityOutcomeKind', 1, 1), 'marketClearingAssessment': ('Market', 'Proposition', 0, None), 'marketEfficiencyAssessment': ('Market', 'Proposition', 0, None), 'marketNoArbitrageAssessment': ('Market', 'Proposition', 0, None)}
def validate(g,*,root=ROOT):
    schema=schema_graph(root); module=parse(Path(root)/MODULE)
    def kinds(c):return {c,*schema.transitive_subjects(RDFS.subClassOf,c)}
    def nodes(c):return {n for k in kinds(c) for n in g.subjects(RDF.type,k)}
    def member(n,c):return iri(n) and bool((set(g.objects(n,RDF.type)) | set(schema.objects(n,RDF.type))) & kinds(c))
    for c in module.subjects(RDF.type,OWL.Class):
        for n in nodes(c):require(iri(n),'Named activity profile node required')
    for a,b in module.subject_objects(OWL.disjointWith):
        require(not nodes(a)&nodes(b),'Incompatible activity categories')
    for p,(c,t,lo,hi) in PROFILE.items():
        for n in nodes(E[c])|set(g.subjects(E[p],None)):
            require(member(n,E[c]),f'{n}: explicit domain for {p} required')
            vs=set(g.objects(n,E[p]));require(len(vs)>=lo and (hi is None or len(vs)<=hi),f'{n}: cardinality {p}')
            for v in vs:require(member(v,E[t]) and v!=n,f'{n}: invalid {p} target')
    for n in nodes(E.EconomicActivity):
        t=read_extent(g,one(g,n,E.activityTime));require(t.state=='Specified','Actual activity requires specified time extent')
    for n in nodes(E.OutputObservation):
        read_quantity(g,one(g,n,E.outputMagnitude))
        seen={n};v=n
        while (v:=g.value(v,E.revisesOutputObservation)) is not None:
            require(v not in seen,'Cyclic output revision');seen.add(v)
            require(one(g,v,E.outputActivity)==one(g,n,E.outputActivity),'Revision changes production identity')
    for n in nodes(E.PaymentActivity):
        k,_,amount,_=read_quantity(g,one(g,n,E.paymentAmount));require(k==E.MonetaryAmount and amount>0,'Positive monetary payment required')
    for c,a,b in ((E.ResourceTransfer,E.transferFrom,E.transferTo),(E.PaymentActivity,E.paymentFrom,E.paymentTo)):
        for n in nodes(c):
            require({one(g,n,a),one(g,n,b)}<=set(g.objects(n,E.activityParticipant)),'Transfer endpoints must participate')
    for n in nodes(E.ActivityOutcomeRecord):
        require(one(g,n,E.activityOutcomeKind) in {E.RecordedActivityCompleted,E.RecordedActivityFailed,E.RecordedActivityOutcomeUnknown},'Unknown outcome designator')
    validate_temporal_graph(g)
