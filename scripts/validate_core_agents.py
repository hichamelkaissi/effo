"""Bounded agents/institutions explicit-record profile; not a truth or law engine."""
from pathlib import Path
import json
from rdflib import Graph, RDF, RDFS, OWL, URIRef
from scripts.core_schema_loader import load_locked_schema
from scripts.validate_expressions import E, iri, require, one, parse
from scripts.dependency_lock import resolve, verify
from scripts.release_inventory import ontology_inventory, foundation_paths
from scripts.validate_roles import validate as validate_roles
from scripts.validate_temporal import read_extent, membership, value, validate_temporal_graph

ROOT = Path(__file__).resolve().parents[1]
ENTRY = str(E['ontology/core/agents'])
MODULE = 'ontology/core/agents.ttl'
LOCK = 'docs/specifications/core/agents-dependency-lock-alpha1.json'


def agents_closure(root=ROOT):
    root = Path(root)
    foundation = verify(root)
    entries = ontology_inventory(root,historical=True, paths=[*foundation_paths(root), root/MODULE])
    actual = resolve(entries, entry=ENTRY)
    require(actual == json.loads((root/LOCK).read_text()), 'Core agents lock mismatch')
    require({k: actual['modules'][k] for k in foundation['modules']} == foundation['modules'],
            'Core foundation closure differs from Alpha 11 lock')
    return actual


def schema_graph(root=ROOT):
    return load_locked_schema(root, agents_closure(root))


def validate(g, *, root=ROOT):
    """Validate only explicit core records using the trusted local schema.

    No RDFS domain/range materialisation, no equality inference, no import of
    instance-supplied subclass axioms, and no modification of the input.
    """
    schema = schema_graph(root)
    def kinds(c):
        return {c, *schema.transitive_subjects(RDFS.subClassOf, c)}
    def member(n,c):
        return iri(n) and bool(set(g.objects(n,RDF.type)) & kinds(c))
    def named(n,c):
        require(member(n,c), f'{n}: expected named explicit {c}')
        return n
    def records(c,*props):
        ns=set(g.subjects(RDF.type,c))
        for k in kinds(c): ns.update(g.subjects(RDF.type,k))
        for p in props: ns.update(g.subjects(p,None))
        for n in ns: named(n,c)
        return ns
    def link(n,p,c): return named(one(g,n,p),c)
    def validity(n,p):
        ext = read_extent(g, one(g,n,p))
        require(ext.state != 'NotApplicable', f'{n}: temporal qualification must apply')
        return ext
    for n in records(E.EconomicAgent):
        require(not any(member(n,c) for c in (E.ModelAgentRepresentation,E.InstitutionalRule,E.EconomicPopulation)),
                f'{n}: economic agent category collision')
        require(not (member(n,E.IndividualAgent) and member(n,E.CollectiveAgent)),
                f'{n}: individual/collective category collision')
    for n in records(E.ModelAgentRepresentation,E.representedInSpecification,E.representsActualAgent):
        link(n,E.representedInSpecification,E.ModelSpecification)
        for a in g.objects(n,E.representsActualAgent):
            named(a,E.EconomicAgent); require(a!=n,'Representation is not its actual participant')
    roles=set(schema.subjects(RDF.type,E.EconomicRoleType))
    # The legacy role validator requires explicit RoleType declarations. Supply
    # only the reviewed designators from the locked module in a separate graph.
    role_graph=Graph()
    for t in g: role_graph.add(t)
    for role in roles: role_graph.add((role,RDF.type,E.RoleType))
    role_records=records(E.EconomicRoleAssignment,E.economicRoleValidity)
    for role in roles:
        for n in g.subjects(E.roleType,role):
            named(n,E.EconomicRoleAssignment); role_records.add(n)
    validate_roles(role_graph)
    for n in role_records:
        require((n,RDF.type,E.RoleAssignment) in g, 'Explicit foundation RoleAssignment required')
        link(n,E.roleBearer,E.EconomicAgent)
        require(one(g,n,E.roleType) in roles, 'Unregistered economic role designator')
        validity(n,E.economicRoleValidity)
    for n in records(E.InstitutionalApplicability,E.institutionalParticipant,E.applicableInstitutionalRule,E.institutionalValidity):
        a=link(n,E.institutionalParticipant,E.EconomicAgent)
        r=link(n,E.applicableInstitutionalRule,E.InstitutionalRule)
        require(len({n,a,r})==3,'Rule, applicability and participant must be separate records')
        validity(n,E.institutionalValidity)
    for n in records(E.ChoicePatternRecord,E.choicePatternAgent,E.choicePatternProposition):
        a=link(n,E.choicePatternAgent,E.EconomicAgent)
        p=link(n,E.choicePatternProposition,E.Proposition)
        require(len({n,a,p})==3,'Choice pattern, agent and proposition must be separate records')
    validate_temporal_graph(g)


def role_at(g, agent, context, day, domain, *, root=ROOT):
    """Return assignment, designation, membership status; no truth inference.

    Unknown/possible states are retained; only DefiniteOutside is excluded.
    """
    require(iri(agent) and iri(context),'Agent and context must be named')
    value(day,domain)
    validate(g,root=root)
    return frozenset((n,one(g,n,E.roleType),status)
        for n in g.subjects(E.roleBearer,agent)
        if (n,RDF.type,E.EconomicRoleAssignment) in g and (n,E.assignmentContext,context) in g
        for status in [membership(read_extent(g,one(g,n,E.economicRoleValidity)),day,domain)]
        if status!='DefiniteOutside')


def applicable_rules(g, agent, day, domain, *, root=ROOT):
    """Return recorded applicability states, not a legal compliance judgement."""
    require(iri(agent),'Agent must be named')
    value(day,domain)
    validate(g,root=root)
    return frozenset((n,one(g,n,E.applicableInstitutionalRule),status)
        for n in g.subjects(E.institutionalParticipant,agent)
        for status in [membership(read_extent(g,one(g,n,E.institutionalValidity)),day,domain)]
        if status!='DefiniteOutside')
