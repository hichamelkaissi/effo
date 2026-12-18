"""Bounded economic value records; no pricing, utility or FX inference."""
import json,re
from pathlib import Path
from rdflib import Graph,RDF,RDFS,OWL,Literal,XSD
from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import E,iri,one,require,parse
from scripts.dependency_lock import resolve,verify
from scripts.release_inventory import ontology_inventory,foundation_paths
from scripts.validate_quantities import read_quantity
from scripts.validate_temporal import read_extent,validate_temporal_graph
ROOT=Path(__file__).resolve().parents[1]
MODULE='ontology/core/value-money.ttl'
LOCK='docs/specifications/core/value-money-dependency-lock-alpha1.json'
def value_closure(root=ROOT):
    root=Path(root);base=verify(root)
    actual=resolve(ontology_inventory(root,historical=True,paths=[*foundation_paths(root),root/'ontology/core/agents.ttl',root/'ontology/core/resources.ttl',root/MODULE]),entry=str(E['ontology/core/value-money']))
    require(actual==json.loads((root/LOCK).read_text()),'Value closure lock mismatch')
    require({k:actual['modules'][k] for k in base['modules']}==base['modules'],'Foundation closure mismatch')
    return actual
def schema_graph(root=ROOT):
    return load_locked_schema(root, value_closure(root))
def validate(g,*,root=ROOT):
    schema=schema_graph(root)
    def kinds(c):return {c,*schema.transitive_subjects(RDFS.subClassOf,c)}
    def member(n,c):return iri(n) and bool(set(g.objects(n,RDF.type)) & kinds(c))
    def named(n,c):require(member(n,c),f'{n}: expected named explicit {c}');return n
    def link(n,p,c):return named(one(g,n,p),c)
    module=parse(Path(root)/MODULE)
    for c in module.subjects(RDF.type,OWL.Class):
        for n in {n for k in kinds(c) for n in g.subjects(RDF.type,k)}:named(n,c)
    for a,b in module.subject_objects(OWL.disjointWith):
        for k in kinds(a):
            for n in g.subjects(RDF.type,k):require(not member(n,b),f'{n}: incompatible value categories')
    for p in module.subjects(RDF.type,OWL.ObjectProperty):
        c=module.value(p,RDFS.domain);t=module.value(p,RDFS.range)
        for n in {n for k in kinds(c) for n in g.subjects(RDF.type,k)}|set(g.subjects(p,None)):
            named(n,c);v=link(n,p,t);require(v!=n,'Self-linked value record')
    for n in {n for k in kinds(E.EconomicValueRecord) for n in g.subjects(RDF.type,k)}:
        require(member(n,E.MonetaryValueRecord) or member(n,E.ModelUtilityRecord),'Unclassified value record in bounded profile')
        t=read_extent(g,one(g,n,E.valueTime));require(t.state=='Specified' and t.kind=='Instant' and t.start.mode=='Exact','Exact valuation or record reference instant required')
        if member(n,E.MonetaryValueRecord):
            require(read_quantity(g,one(g,n,E.monetaryValue))[0]==E.MonetaryAmount,'Monetary amount required')
        if member(n,E.ValuationRecord):
            v=one(g,one(g,n,E.valuationMethod),E.methodVersion)
            require(isinstance(v,Literal) and v.datatype in (None,XSD.string) and not v.language and bool(str(v).strip()),'Versioned valuation method required')
    for n in {n for k in kinds(E.ModelUtilityRecord) for n in g.subjects(RDF.type,k)}|set(g.subjects(E.utilityScore,None)):
        named(n,E.ModelUtilityRecord);v=one(g,n,E.utilityScore)
        require(isinstance(v,Literal) and v.datatype==XSD.decimal and bool(re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)',str(v))),'Finite decimal utility score required')
    validate_temporal_graph(g)
