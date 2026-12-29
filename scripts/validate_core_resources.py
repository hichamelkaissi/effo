"""Bounded resource record validation against the reviewed local schema."""
import json
from pathlib import Path
from rdflib import Graph, RDF, RDFS, OWL
from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import E, iri, one, require, parse
from scripts.dependency_lock import resolve, verify
from scripts.release_inventory import ontology_inventory, foundation_paths
from scripts.validate_temporal import read_extent, validate_temporal_graph
ROOT=Path(__file__).resolve().parents[1]
MODULE='ontology/core/resources.ttl'
ENTRY=str(E['ontology/core/resources'])
LOCK='docs/specifications/core/resources-dependency-lock-alpha1.json'

def resources_closure(root=ROOT):
    root=Path(root); base=verify(root)
    actual=resolve(ontology_inventory(root,historical=True,paths=[*foundation_paths(root),root/MODULE]),entry=ENTRY)
    require(actual==json.loads((root/LOCK).read_text()),'Core resources lock mismatch')
    require({k:actual['modules'][k] for k in base['modules']}==base['modules'],'Foundation closure mismatch')
    return actual

def schema_graph(root=ROOT):
    return load_locked_schema(root, resources_closure(root))

def validate(g, *, root=ROOT):
    schema=schema_graph(root)
    def kinds(c): return {c,*schema.transitive_subjects(RDFS.subClassOf,c)}
    def member(n,c): return iri(n) and bool(set(g.objects(n,RDF.type)) & kinds(c))
    def named(n,c):
        require(member(n,c),f'{n}: expected named explicit {c}');return n
    def records(c,*ps):
        ns={n for k in kinds(c) for n in g.subjects(RDF.type,k)}
        for p in ps: ns.update(g.subjects(p,None))
        for n in ns: named(n,c)
        return ns
    def link(n,p,c): return named(one(g,n,p),c)
    for a,b in schema.subject_objects(OWL.disjointWith):
        if a in (E.MaterialResource,E.ServiceProvision,E.ResourceUseRecord,E.PersistentEntity):
            for n in records(a): require(not member(n,b),f'{n}: incompatible categories {a}, {b}')
    for n in records(E.ResourceEntitlement,E.entitlementResource):
        r=link(n,E.entitlementResource,E.EconomicResource)
        require(n!=r,'Entitlement record cannot refer to itself in this profile')
    roles=set(schema.subjects(RDF.type,E.ResourceUseKind))
    for n in records(E.ResourceUseRecord,E.usedResource,E.resourceUseOccurrence,E.resourceUseContext,E.resourceUseKind,E.resourceUseValidity):
        r=link(n,E.usedResource,E.EconomicResource); occ=link(n,E.resourceUseOccurrence,E.Occurrence)
        ctx=link(n,E.resourceUseContext,E.Context); t=link(n,E.resourceUseValidity,E.TemporalContext)
        require(n not in {r,occ,ctx,t},'Use record cannot be its own linked resource')
        require(one(g,n,E.resourceUseKind) in roles,'Unregistered resource use kind')
        require(read_extent(g,t).state!='NotApplicable','Resource use requires applicable temporal qualification')
    validate_temporal_graph(g)
