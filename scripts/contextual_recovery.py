"""Explicit graph closure, profile 1. No assertion materialisation or inference.
The registry and instance graph remain separate. Boundary IRIs are not dereferenced.
"""
from dataclasses import dataclass
from rdflib import Graph, URIRef, BNode, RDF, RDFS, Literal
from rdflib.compare import to_isomorphic, isomorphic
from scripts.validate_expressions import E, validate, one, require, iri
from scripts.validate_temporal import validate_temporal_graph
from scripts.atomic_interface import atomic_view
from scripts.lossless_rdf import export_turtle

PROFILE = 'effo-contextual-graph/1'
# Explicit property policy: record edges, terminal references, scalar values.
RECORDS = {E[x] for x in '''assertsContent hasExpression operands hasValidity hasApplicability
hasProvenance sourceVersion hasAvailability originalAct extractionActivity derivationActivity
inputAssertion supersedes revisionActivity hasEvidence sourceWork hasContributor activityMethod
assessmentMethod assessmentScale evidenceSource roleContent assessmentTarget startEndpoint endEndpoint
observationTime referencePeriod publicationTime recordingTime availabilityTime revisionEffectiveTime
ongoingAsOf conditionalObjective'''.split()} | {RDF.first, RDF.rest}
BOUNDARIES = {E[x] for x in '''subjectResource objectResource stance reviewStatus qualificationState
sourceProfile temporalDomain temporalKind endpointMode temporalGranularity audience availabilityEvidence
contributor contributorRole assertingAgent assessor assessmentKind assessmentConclusion scaleUnit
scientificRole roleContext contentKind'''.split()} | {RDF.type}
SCALARS = {E[x] for x in '''objectLiteral sourceLocator recordedAt endpointValue earliestValue latestValue
sourceIdentifier methodVersion assessmentValue scaleMinimum scaleMaximum'''.split()} | {RDFS.label, RDFS.comment}
# Registry reference is verified by expression validation; export the entire pinned registry separately.
REGISTRY = {E.predicateDesignator}

@dataclass
class Recovery:
    graph: Graph
    registry: Graph
    metadata: dict
    views: tuple

    def export(self):
        return {'data': export_turtle(self.graph), 'registry': export_turtle(self.registry),
                'metadata': self.metadata, 'views': self.views}


def recover(data, registry, schema, assertions, *, expected_registry_digest):
    """Recover selected assertion roots, forward records and inverse roles/evaluations.

    expected_registry_digest is the pinned RDF graph digest (not the file SHA-256).
    Reject unknown outgoing fields and dangling required record references. Schema is
    supplied externally, not included in data. Graph-only profile; no dataset coercion.
    """
    require(all(type(g) is Graph for g in (data, registry, schema)), 'Graph-only recovery profile')
    digest = str(to_isomorphic(registry).graph_digest())
    require(digest == expected_registry_digest, 'Registry graph digest mismatch')
    supplied = tuple(assertions)
    require(all(iri(root) for root in supplied), 'Invalid assertion root')
    roots = tuple(sorted(set(supplied)))
    require(bool(roots), 'No assertion roots')
    validate(registry, data, schema)
    for root in roots:
        require(iri(root) and (root, RDF.type, E.AssertionRecord) in data, 'Invalid assertion root')
    out = Graph(); visited = set(); todo = list(roots); boundaries = set(); unknown = set()
    while todo:
        node = todo.pop()
        if node in visited or node == RDF.nil:
            continue
        require(isinstance(node, (URIRef, BNode)), 'Invalid record reference')
        triples = list(data.triples((node, None, None)))
        require(bool(triples), f'Missing referenced record: {node}')
        visited.add(node)
        for s, p, o in triples:
            require(p in RECORDS | BOUNDARIES | SCALARS | REGISTRY, f'Unsupported contextual predicate: {p}')
            out.add((s,p,o))
            if p in RECORDS:
                todo.append(o)
            elif p in BOUNDARIES:
                require(iri(o), f'Expected boundary IRI: {p}')
                boundaries.add((s,p,o))
                if p == E.qualificationState and o == E.Unknown:
                    unknown.add(node)
            elif p in SCALARS:
                require(isinstance(o,Literal), f'Expected literal: {p}')
            else:
                require((o,RDF.type,E.RelationDesignator) in registry, 'Missing registry designator')
        # Do not discover arbitrary inverse domain edges or unrelated assertions.
        if (node,RDF.type,E.Proposition) in data:
            todo.extend(data.subjects(E.roleContent,node))
        todo.extend(data.subjects(E.assessmentTarget,node))
    # Validate the recovered closure, not just the source graph.
    validate(registry,out,schema)
    validate_temporal_graph(out)
    from scripts.validate_provenance import validate as provenance
    provenance(out)
    from scripts.validate_content_kinds import validate as content_kinds
    content_kinds(out)
    for a in set(out.subjects(RDF.type,E.AssertionRecord)):
        atomic_view(out,registry,schema,a)
        require(one(out,a,E.stance) in (E.Affirmed,E.Denied,E.Reported,E.Questioned), "Invalid stance")
        require(one(out,a,E.reviewStatus) in (E.Candidate,E.Approved), "Invalid review status")
        p=one(out,a,E.assertsContent)
        t=one(out,p,E.hasValidity); k=one(out,p,E.hasApplicability)
        require((t,RDF.type,E.TemporalContext) in out, 'Missing typed temporal context')
        require((k,RDF.type,E.ApplicabilityContext) in out, 'Missing typed applicability context')
        require(one(out,k,E.qualificationState) in (E.Specified,E.Unknown,E.NotApplicable), 'Invalid applicability state')
    reg_copy=Graph()
    for triple in registry: reg_copy.add(triple)
    return Recovery(out,reg_copy,{'profile':PROFILE,'registry_graph_digest':digest,
        'assertions':tuple(map(str,roots)), 'boundary_references':tuple(sorted((str(s),str(p),str(o)) for s,p,o in boundaries if o not in visited)),
        'unknown_qualification_nodes':tuple(sorted(map(str,unknown))),
        'scope_limit':'Explicit RDF graph; applicability state only; external references not expanded'},
        tuple(atomic_view(out,registry,schema,a) for a in roots))
