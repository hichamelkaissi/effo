"""Bounded explicit role-assignment profile (OC-05, SEM-02/06/07).

This is record validation, not OWL reasoning, legal identity matching, or a
claim that a role exists in the world. No class membership is materialised.
"""
from rdflib import RDF
if __package__:
    from .validate_expressions import E, iri, require, one
else:
    from validate_expressions import E, iri, require, one

FIELDS = (E.roleBearer, E.roleType, E.assignmentContext)


def validate(g):
    """Validate complete explicitly supplied role records, including untyped ones."""
    records = set(g.subjects(RDF.type, E.RoleAssignment))
    for p in FIELDS:
        records.update(g.subjects(p, None))
    for n in sorted(records, key=str):
        require(iri(n) and (n, RDF.type, E.RoleAssignment) in g,
                f'{n}: expected named explicit RoleAssignment')
        bearer, role, context = (one(g, n, p) for p in FIELDS)
        require(all(iri(x) for x in (bearer, role, context)),
                f'{n}: role fields require absolute IRIs')
        require((role, RDF.type, E.RoleType) in g,
                f'{n}: expected explicit RoleType')
        require(n not in (bearer, role, context),
                f'{n}: role record cannot identify itself as a participant, role or context')


def contextual_participants(g, context):
    """Return distinct explicit (assignment, bearer, role) triples for a context.

    Repeated assignments are retained. Empty results indicate no matching
    records, not that the relationship has no participants. Bearer/context
    IRIs may refer to external resources; no local type is inferred.
    """
    require(iri(context), 'Expected absolute context IRI')
    validate(g)
    return frozenset((n, one(g, n, E.roleBearer), one(g, n, E.roleType))
                     for n in g.subjects(E.assignmentContext, context))
