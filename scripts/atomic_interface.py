"""Bounded explicit-graph atomic view; never materialises quoted facts."""
from scripts.validate_expressions import E, validate, one, require
from rdflib import RDF, URIRef


def atomic_view(data, registry, schema, assertion):
    validate(registry, data, schema)
    require((assertion, RDF.type, E.AssertionRecord) in data, 'not an explicit assertion record')
    prop = one(data, assertion, E.assertsContent)
    require((prop, RDF.type, E.Proposition) in data, 'not an explicit proposition')
    expr = one(data, prop, E.hasExpression)
    if (expr, RDF.type, E.AtomicContent) not in data:
        return {'status': 'UnsupportedAtomicView', 'assertion': assertion, 'proposition': prop, 'expression': expr}
    designator = one(data, expr, E.predicateDesignator)
    s = one(data, expr, E.subjectResource)
    o = next(iter(list(data.objects(expr, E.objectResource)) + list(data.objects(expr, E.objectLiteral))))
    # Surface positions are preserved; direction and version remain explicit.
    return {'status': 'AtomicView', 'assertion': assertion, 'proposition': prop, 'expression': expr,
            's': s, 'p': URIRef(str(one(registry, designator, E.predicateIRI))), 'o': o,
            'designator': designator, 'direction': one(registry, designator, E.direction),
            'registry_version': one(registry, designator, E.registryVersion),
            'tau': one(data, prop, E.hasValidity), 'kappa': one(data, prop, E.hasApplicability),
            'pi': tuple(sorted(data.objects(assertion, E.hasProvenance))),
            'epsilon': {'stance': one(data, assertion, E.stance), 'review': one(data, assertion, E.reviewStatus)}}
