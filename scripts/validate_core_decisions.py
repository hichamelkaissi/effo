"""Bounded decisions profile: scoped records and point-in-time evidence."""
import json
from pathlib import Path
from rdflib import Graph,RDF,RDFS,OWL,Literal,XSD
from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import E,iri,one,require,parse
from scripts.dependency_lock import resolve
from scripts.release_inventory import ontology_inventory
from scripts.validate_core_measurement import measurement_closure
from scripts.validate_temporal import read_extent,validate_temporal_graph
ROOT=Path(__file__).resolve().parents[1]
MODULE='ontology/core/decisions.ttl'
LOCK='docs/specifications/core/decisions-dependency-lock-alpha1.json'
from scripts.validate_temporal import availability, INSTANT
from scripts.validate_mathematics import decimal_value
PROFILE={'decisionMaker': ('DecisionSituation', 'EconomicAgent', 1, 1), 'decisionScope': ('DecisionSituation', 'Context', 1, 1), 'decisionTime': ('DecisionSituation', 'TemporalContext', 1, 1), 'feasibleAlternative': ('DecisionSituation', 'DecisionAlternative', 1, None), 'preferenceSituation': ('PreferenceRelationRecord', 'DecisionSituation', 1, 1), 'preferenceComparison': ('PreferenceRelationRecord', 'PreferenceComparison', 1, None), 'weaklyPreferredAlternative': ('PreferenceComparison', 'DecisionAlternative', 1, 1), 'weaklyDispreferredAlternative': ('PreferenceComparison', 'DecisionAlternative', 1, 1), 'utilityPreference': ('UtilityRepresentation', 'PreferenceRelationRecord', 1, 1), 'utilityFunction': ('UtilityRepresentation', 'MathematicalFunction', 1, 1), 'utilityModel': ('UtilityRepresentation', 'ModelSpecification', 1, 1), 'choiceSituation': ('ObservedChoiceRecord', 'DecisionSituation', 1, 1), 'selectedAlternative': ('ObservedChoiceRecord', 'DecisionAlternative', 1, None), 'choiceOccurrence': ('ObservedChoiceRecord', 'Occurrence', 1, 1), 'choiceSource': ('ObservedChoiceRecord', 'SourceVersion', 1, 1), 'incentiveSituation': ('IncentiveDescription', 'DecisionSituation', 1, 1), 'incentiveAlternative': ('IncentiveDescription', 'DecisionAlternative', 1, 1), 'incentiveContent': ('IncentiveDescription', 'Proposition', 1, 1), 'beliefHolder': ('BeliefRecord', 'EconomicAgent', 1, 1), 'beliefContent': ('BeliefRecord', 'Proposition', 1, 1), 'beliefContext': ('BeliefRecord', 'Context', 1, 1), 'beliefTime': ('BeliefRecord', 'TemporalContext', 1, 1), 'expectationAgent': ('EconomicExpectationRecord', 'EconomicAgent', 1, 1), 'expectationSubject': ('EconomicExpectationRecord', 'Entity', 1, 1), 'expectationContext': ('EconomicExpectationRecord', 'Context', 1, 1), 'expectationPeriod': ('EconomicExpectationRecord', 'TemporalContext', 1, 1), 'expectationIssued': ('EconomicExpectationRecord', 'TemporalContext', 1, 1), 'expectationSource': ('EconomicExpectationRecord', 'SourceVersion', 1, 1), 'forecastInputSource': ('EconomicForecastRecord', 'SourceVersion', 1, None), 'forecastAudience': ('EconomicForecastRecord', 'Entity', 1, 1), 'outcomeSubject': ('RealisedOutcomeRecord', 'Entity', 1, 1), 'outcomeContext': ('RealisedOutcomeRecord', 'Context', 1, 1), 'outcomePeriod': ('RealisedOutcomeRecord', 'TemporalContext', 1, 1), 'outcomeObserved': ('RealisedOutcomeRecord', 'TemporalContext', 1, 1), 'outcomeSource': ('RealisedOutcomeRecord', 'SourceVersion', 1, 1), 'mechanismSpecification': ('EconomicMechanismRecord', 'ModelSpecification', 1, 1), 'mechanismContext': ('EconomicMechanismRecord', 'Context', 1, 1), 'mechanismClaim': ('EconomicMechanismRecord', 'Proposition', 1, 1), 'mechanismAssumption': ('EconomicMechanismRecord', 'ScientificRoleAssignment', 1, None), 'mechanismEvidence': ('EconomicMechanismRecord', 'EvidenceItem', 1, None), 'mechanismAttribution': ('EconomicMechanismRecord', 'Entity', 1, 1), 'competingMechanism': ('EconomicMechanismRecord', 'EconomicMechanismRecord', 0, None), 'behaviouralModel': ('BehaviouralAssumptionRecord', 'ModelSpecification', 1, 1), 'behaviouralAssumption': ('BehaviouralAssumptionRecord', 'ScientificRoleAssignment', 1, 1)}
DATA={'forecastRateFraction': ('EconomicForecastRecord', 'decimal', 1, 1), 'outcomeRateFraction': ('RealisedOutcomeRecord', 'decimal', 1, 1)}
def decisions_closure(root=ROOT):
    root=Path(root);base=measurement_closure(root)
    actual=resolve(ontology_inventory(root,historical=True,paths=[root/x['path'] for x in base['modules'].values()]+[root/MODULE]),entry=str(E['ontology/core/decisions']))
    require(actual==json.loads((root/LOCK).read_text()),'Decisions closure mismatch')
    require(all(actual['modules'][k]==v for k,v in base['modules'].items()),'Dependency changed')
    return actual
def schema_graph(root=ROOT):
    return load_locked_schema(root, decisions_closure(root))
def validate(g,*,root=ROOT):
    schema=schema_graph(root);module=parse(Path(root)/MODULE)
    def kinds(c):return {c,*schema.transitive_subjects(RDFS.subClassOf,c)}
    def nodes(c):return {n for k in kinds(c) for n in g.subjects(RDF.type,k)}
    def member(n,c):return iri(n) and bool(set(g.objects(n,RDF.type)) & kinds(c))
    for c in module.subjects(RDF.type,OWL.Class):
        for n in nodes(c):require(iri(n),'Named decision record required')
    for a,b in module.subject_objects(OWL.disjointWith):require(not nodes(a)&nodes(b),'Incompatible decision categories')
    for p,(c,t,lo,hi) in {**PROFILE,**DATA}.items():
        for n in nodes(E[c])|set(g.subjects(E[p],None)):
            require(member(n,E[c]),f'{n}: explicit domain for {p} required')
            vs=set(g.objects(n,E[p]));require(len(vs)>=lo and (hi is None or len(vs)<=hi),f'{n}: cardinality {p}')
            for v in vs:
                if p in DATA:require(isinstance(v,Literal) and v.datatype==XSD[t] and v.toPython()!=v,f'{p}: typed numeric literal required')
                else:require(member(v,E[t]) and v!=n,f'{p}: invalid target')
    def val(n,p):return one(g,n,E[p])
    def exact(n,kind):
        x=read_extent(g,n)
        require(x.state=='Specified' and x.domain==INSTANT and x.kind==kind and x.start.mode=='Exact' and (x.end is None or x.end.mode=='Exact'),'Exact offset time required')
        return x
    def bounds(n,kind):return exact(n,kind).bounds()
    def instant(n):return bounds(n,'Instant')[0].lo
    # This bounded record profile does not accept identity rewriting of its named records.
    records=set().union(*(nodes(c) for c in module.subjects(RDF.type,OWL.Class)))
    for a,b in g.subject_objects(OWL.sameAs):
        require(a==b or not ({a,b}&records),'Identity rewriting of decision records is outside this profile')
    for n in nodes(E.DecisionSituation):instant(val(n,'decisionTime'))
    for n in nodes(E.PreferenceRelationRecord):
        s=val(n,'preferenceSituation'); feasible=set(g.objects(s,E.feasibleAlternative))
        for pair in g.objects(n,E.preferenceComparison):
            require({val(pair,'weaklyPreferredAlternative'),val(pair,'weaklyDispreferredAlternative')}<=feasible,'Preference alternative outside scope')
            require(len(set(g.subjects(E.preferenceComparison,pair)))==1,'Comparison must have one relation owner')
    for n in nodes(E.UtilityRepresentation):
        fn=val(n,'utilityFunction')
        for p in ('mathematicalFunctionDomain','mathematicalFunctionCodomain'):require(member(val(fn,p),E.MathematicalSet),'Named function domain and codomain required')
    for n in nodes(E.ObservedChoiceRecord):
        s=val(n,'choiceSituation');require(set(g.objects(n,E.selectedAlternative))<=set(g.objects(s,E.feasibleAlternative)),'Selected alternative outside scope')
    for n in nodes(E.IncentiveDescription):
        require(val(n,'incentiveAlternative') in set(g.objects(val(n,'incentiveSituation'),E.feasibleAlternative)),'Incentive alternative outside scope')
    for n in nodes(E.BeliefRecord):instant(val(n,'beliefTime'))
    for n in nodes(E.EconomicExpectationRecord):
        issue=instant(val(n,'expectationIssued'));a,b=bounds(val(n,'expectationPeriod'),'Interval');require(issue<=a.lo,'Forecast issued after target period begins')
    for n in nodes(E.EconomicForecastRecord):
        decimal_value(val(n,'forecastRateFraction'));issue=exact(val(n,'expectationIssued'),'Instant');aud=val(n,'forecastAudience')
        require(val(n,'expectationSource') not in set(g.objects(n,E.forecastInputSource)),'Forecast cannot be its own input')
        for src in g.objects(n,E.forecastInputSource):
            require(availability(g,src,aud,issue.start.lower,issue.domain)=='DefiniteAvailable','Forecast input not definitely available at issue time')
    for n in nodes(E.RealisedOutcomeRecord):
        decimal_value(val(n,'outcomeRateFraction'));_,b=bounds(val(n,'outcomePeriod'),'Interval');require(instant(val(n,'outcomeObserved'))>=b.lo,'Outcome observed before target period ends')
    def assumption(n,spec):
        require(val(n,'scientificRole')==E.AssumptionRole and val(n,'roleContext')==spec and member(val(n,'roleContent'),E.Proposition),'Model-local assumption required')
    for n in nodes(E.EconomicMechanismRecord):
        spec=val(n,'mechanismSpecification');require(member(val(spec,'specifiesModel'),E.ScientificModel),'Named model required')
        for role in g.objects(n,E.mechanismAssumption):assumption(role,spec)
        for ev in g.objects(n,E.mechanismEvidence):require(member(val(ev,'evidenceSource'),E.SourceVersion),'Attributed evidence source required')
        for other in g.objects(n,E.competingMechanism):
            require(other!=n and val(other,'mechanismClaim')!=val(n,'mechanismClaim'),'Competing mechanism claims must remain distinct')
            p,q=val(n,'mechanismClaim'),val(other,'mechanismClaim')
            # Follow asserted sameAs chains (both directions); absence is not logical proof of inequality.
            seen={p}; stack=[p]
            while stack:
                current=stack.pop()
                for x in set(g.objects(current,OWL.sameAs))|set(g.subjects(OWL.sameAs,current)):
                    if x not in seen:seen.add(x);stack.append(x)
            require(q not in seen,'Competing claims cannot be merged by identity')
    for n in nodes(E.BehaviouralAssumptionRecord):assumption(val(n,'behaviouralAssumption'),val(n,'behaviouralModel'))
    validate_temporal_graph(g)

def historical_forecasts(g,audience,cutoff,*,root=ROOT):
    """Return explicit forecasts issued and definitely available to audience by cutoff.

    Input availability is checked at issue, and publication alone is insufficient.
    The bounded query does not select revisions or prove corpus completeness.
    """
    validate(g,root=root)
    from scripts.validate_temporal import value
    t=value(cutoff,INSTANT)
    found=set()
    for n in g.subjects(RDF.type,E.EconomicForecastRecord):
        issue=read_extent(g,one(g,n,E.expectationIssued))
        if issue.bounds()[0].lo<=t and availability(g,one(g,n,E.expectationSource),audience,cutoff,INSTANT)=='DefiniteAvailable':found.add(n)
    return frozenset(found)
