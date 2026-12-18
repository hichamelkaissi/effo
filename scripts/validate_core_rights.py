"""Explicit bounded records; no legal adjudication or open-world completeness claim."""
import json
from pathlib import Path
from rdflib import Graph,RDF,RDFS,OWL
from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import E,iri,one,require,parse
from scripts.validate_core_agents import agents_closure, validate as validate_agents
from scripts.validate_core_resources import resources_closure,validate as validate_resources
from scripts.release_inventory import ontology_inventory,foundation_paths
from scripts.dependency_lock import resolve
from scripts.validate_temporal import read_extent
ROOT=Path(__file__).resolve().parents[1]
MODULE='ontology/core/rights-obligations.ttl'
LOCK='docs/specifications/core/rights-obligations-dependency-lock-alpha1.json'
def rights_closure(root=ROOT):
    root=Path(root)
    actual=resolve(ontology_inventory(root,historical=True,paths=[*foundation_paths(root),root/'ontology/core/agents.ttl',root/'ontology/core/resources.ttl',root/MODULE]),entry=str(E['ontology/core/rights-obligations']))
    require(actual==json.loads((root/LOCK).read_text()),'Rights dependency lock mismatch')
    for base in (agents_closure(root),resources_closure(root)):
        require(all(actual['modules'][k]==v for k,v in base['modules'].items()),'Dependency changed')
    return actual

def schema_graph(root=ROOT):
    return load_locked_schema(root, rights_closure(root))

# min/max counts apply to explicit records, not OWL existential requirements.
FIELDS={
 'EconomicRight': [('rightHolder','EconomicAgent',1,None),('rightContext','Context',1,1),('rightValidity','TemporalContext',1,1),('rightTerms','InformationContent',0,None)],
 'DirectedClaim':[('claimCounterparty','EconomicAgent',1,None),('correspondingObligation','EconomicObligation',0,None)],
 'EconomicObligation':[('obligor','EconomicAgent',1,None),('obligationContext','Context',1,1),('obligationValidity','TemporalContext',1,1),('obligationTerms','InformationContent',1,None)],
 'EconomicAgreement':[('agreementParty','EconomicAgent',2,None),('agreementClaim','DirectedClaim',0,None),('agreementObligation','EconomicObligation',0,None),('agreementDocument','AgreementDocument',0,None),('agreementTerms','InformationContent',0,None)],
 'ResourceHoldingRecord':[('holdingAgent','EconomicAgent',1,1),('holdingResource','EconomicResource',1,1),('holdingKind','ResourceHoldingKind',1,1),('holdingContext','Context',1,1),('holdingValidity','TemporalContext',1,1)],
 'LegalApplicabilityRecord':[('applicableLegalRule','LegalRule',1,1),('applicableJurisdiction','Jurisdiction',1,1),('legalApplicabilityValidity','TemporalContext',1,1),('legalExceptionStatus','ExceptionStatus',1,1)],
 'LegalRule':[('legalRuleText','LegalRuleText',0,None)],
 'LegalEnforceabilityAssessment':[('assessedAgreement','EconomicAgreement',1,1),('assessmentJurisdiction','Jurisdiction',1,1),('enforceabilityValidity','TemporalContext',1,1),('enforceabilityStatus','EnforceabilityStatus',1,1)]}
DESIGNATORS={'ResourceHoldingKind':{'PossessionHolding','CustodyHolding','ControlHolding'},'ExceptionStatus':{'ExceptionApplies','ExceptionDoesNotApply','ExceptionUnknown'},'EnforceabilityStatus':{'RecordedEnforceable','RecordedNotEnforceable','EnforceabilityUndetermined'}}
def validate(g,*,root=ROOT):
    schema=schema_graph(root)
    def kinds(c):return {c,*schema.transitive_subjects(RDFS.subClassOf,c)}
    def member(n,c):return iri(n) and bool(set(g.objects(n,RDF.type)) & kinds(c))
    def instances(c):return {n for k in kinds(c) for n in g.subjects(RDF.type,k)}
    for c,fields in FIELDS.items():
        nodes=instances(E[c])
        for p,_,_,_ in fields:nodes.update(g.subjects(E[p],None))
        for n in nodes:
            require(member(n,E[c]),f'{n}: expected explicit {c}')
            for p,r,lo,hi in fields:
                values=set(g.objects(n,E[p]));require(len(values)>=lo and (hi is None or len(values)<=hi),f'{n}: invalid {p} count')
                for v in values:
                    require(v!=n,f'{n}: self link {p}')
                    if r in DESIGNATORS:require(v in {E[x] for x in DESIGNATORS[r]},f'Unknown {r}')
                    else:require(member(v,E[r]),f'{n}: invalid {p} target')
                    if r=='TemporalContext':require(read_extent(g,v).state!='NotApplicable','Applicable time required')
    for a,b in schema.subject_objects(OWL.disjointWith):
        for n in instances(a):require(not member(n,b),f'{n}: incompatible categories')
    for c in (E.OwnershipRight,E.BeneficialInterest):
        for n in instances(c):
            resource=one(g,n,E.entitlementResource)
            require(member(resource,E.EconomicResource) and n!=resource,'Invalid entitlement resource')
    # Earlier validator cannot see new subclasses: project only their reviewed parent types.
    projected=Graph();projected+=g
    for n in instances(E.ResourceEntitlement):projected.add((n,RDF.type,E.ResourceEntitlement))
    validate_resources(projected,root=root)
    validate_agents(g,root=root)


def _matching_time(g, record, predicate, instant, domain):
    from scripts.validate_temporal import membership
    return membership(read_extent(g,one(g,record,predicate)),instant,domain)


def resource_relationships_at(g,resource,instant,domain,*,root=ROOT):
    """Retrieve recorded relationships, not a definitive legal ownership list.

    Return (record, agent, class or holding designator, temporal status).
    Preserve unknown and possible intervals; exclude only definite outsiders.
    """
    from scripts.validate_temporal import value
    require(iri(resource),'Expected resource IRI');value(instant,domain);validate(g,root=root)
    schema=schema_graph(root);out=set()
    for kind in (E.OwnershipRight,E.BeneficialInterest):
        subclasses={kind,*schema.transitive_subjects(RDFS.subClassOf,kind)}
        for n in set(g.subjects(E.entitlementResource,resource)):
            if not set(g.objects(n,RDF.type)) & subclasses:continue
            state=_matching_time(g,n,E.rightValidity,instant,domain)
            if state!='DefiniteOutside':out.update((n,a,kind,state) for a in g.objects(n,E.rightHolder))
    for n in set(g.subjects(E.holdingResource,resource)):
        state=_matching_time(g,n,E.holdingValidity,instant,domain)
        if state!='DefiniteOutside':out.add((n,one(g,n,E.holdingAgent),one(g,n,E.holdingKind),state))
    return sorted(out,key=lambda row:tuple(map(str,row)))


def _scoped_records(g,subject,jurisdiction,instant,domain,subject_property,jurisdiction_property,time_property,status_property,*,root):
    from scripts.validate_temporal import value
    require(iri(subject) and iri(jurisdiction),'Expected named subject and jurisdiction');value(instant,domain);validate(g,root=root)
    out=[]
    for n in set(g.subjects(subject_property,subject)):
        if one(g,n,jurisdiction_property)!=jurisdiction:continue
        state=_matching_time(g,n,time_property,instant,domain)
        if state!='DefiniteOutside':out.append((n,one(g,n,status_property),state))
    return sorted(out,key=lambda row:tuple(map(str,row)))


def legal_applicability_at(g,rule,jurisdiction,instant,domain,*,root=ROOT):
    """Retrieve explicitly scoped applicability records, including exceptions."""
    return _scoped_records(g,rule,jurisdiction,instant,domain,E.applicableLegalRule,E.applicableJurisdiction,E.legalApplicabilityValidity,E.legalExceptionStatus,root=root)


def enforceability_at(g,agreement,jurisdiction,instant,domain,*,root=ROOT):
    """Retrieve recorded assessments; no result does not mean unenforceable."""
    return _scoped_records(g,agreement,jurisdiction,instant,domain,E.assessedAgreement,E.assessmentJurisdiction,E.enforceabilityValidity,E.enforceabilityStatus,root=root)
