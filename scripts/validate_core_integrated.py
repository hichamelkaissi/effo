"""Local integrated core checks; no public resolution or release certification."""
import json
from pathlib import Path
from rdflib import Graph, RDF, RDFS, OWL, URIRef
from scripts.validate_expressions import E, iri, parse, require
from scripts.release_inventory import ontology_inventory, foundation_paths
from scripts.dependency_lock import resolve, verify
from scripts.validate_core_decisions import decisions_closure, validate as validate_decisions
from scripts.validate_core_measurement import validate as validate_measurement
from scripts.validate_core_instruments import validate as validate_instruments

ROOT = Path(__file__).resolve().parents[1]
MODULE = 'ontology/core/economic-financial-core.ttl'
ENTRY = str(E['ontology/core/economic-financial-core'])
LOCK = 'docs/specifications/core/integrated-dependency-lock-alpha1.json'
MANIFEST = 'docs/specifications/core/core-manifest.json'
MODULES = ('agents', 'resources', 'rights-obligations', 'value-money', 'activities', 'financial-instruments', 'measurement', 'decisions')
FIXTURES = ('agents', 'resources', 'rights', 'value', 'activities', 'instruments', 'measurement', 'decisions', 'integrated')
KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual)


def integrated_closure(root=ROOT):
    root = Path(root)
    base = decisions_closure(root)
    paths = [root / x['path'] for x in base['modules'].values()] + [root / MODULE]
    actual = resolve(ontology_inventory(root, paths=paths), entry=ENTRY)
    require(actual == json.loads((root / LOCK).read_text()), 'Integrated dependency lock mismatch')
    require(len(actual['modules']) == 14 and all(actual['modules'][k] == v for k,v in base['modules'].items()), 'Changed child closure')
    require(set(actual['modules'][ENTRY]['imports']) == {str(E['ontology/core/'+m]) for m in MODULES}, 'Missing direct core import')
    require(set(json.loads((root / MANIFEST).read_text())['modules']) == set(MODULES), 'Core manifest scope mismatch')
    g = parse(root / MODULE)
    metadata = {RDF.type, OWL.versionIRI, OWL.imports, RDFS.label, RDFS.comment}
    require(all(s == URIRef(ENTRY) and p in metadata for s,p,o in g), 'Aggregate root must contain only ontology metadata')
    return actual


def schema_graph(root=ROOT):
    g = Graph()
    for row in integrated_closure(root)['modules'].values():
        g += parse(Path(root) / row['path'])
    return g


def registry_inventory(root=ROOT):
    """Check unique declarations and registry ownership across the full closure."""
    root = Path(root)
    graphs = {Path(r['path']).stem: parse(root / r['path']) for r in integrated_closure(root)['modules'].values()}
    owned = {}
    for module,g in graphs.items():
        declared = {s for k in KINDS for s in g.subjects(RDF.type,k) if iri(s) and str(s).startswith(str(E))}
        # Earlier foundational controlled individuals are typed without all having
        # explicit owl:NamedIndividual declarations. Their class typing counts.
        if module not in MODULES:
            declared |= {s for s,t in g.subject_objects(RDF.type) if iri(s) and str(s).startswith(str(E)) and iri(t) and str(t).startswith(str(E))}
        for term in declared:
            require(term not in owned, f'Duplicate term ownership: {term}')
            owned[term] = module
    rows = json.loads((root/'registry/terms.json').read_text()) + json.loads((root/'registry/controlled-individuals-candidate.json').read_text())['individuals']
    for module in MODULES:
        rows += json.loads((root/f'registry/core/{module}-terms.json').read_text())['terms']
    require(len(rows) == len({r['iri'] for r in rows}), 'Duplicate registry identifier')
    require(set(owned) == {URIRef(r['iri']) for r in rows}, 'Registry and ontology inventory differ')
    for row in rows:
        t = URIRef(row['iri']); m = row['owning_module']
        require(owned[t] == m, f'Wrong registry owner: {t}')
        g = graphs[m]
        if m in MODULES:
            require((t,RDF.type,OWL[row['kind']]) in g, f'Wrong registry kind: {t}')
        require(row['label'] in {str(v) for v in g.objects(t,RDFS.label)}, f'Wrong label: {t}')
        require(row['definition'] in {str(v) for v in g.objects(t,RDFS.comment)}, f'Wrong definition: {t}')
    return owned


def project_types(g, schema):
    """Only reviewed superclass assertions, never input-supplied schema axioms."""
    projected = Graph(); projected += g
    for n,c in g.subject_objects(RDF.type):
        if (c,RDF.type,OWL.Class) in schema:
            for parent in schema.transitive_objects(c,RDFS.subClassOf):
                if iri(parent): projected.add((n,RDF.type,parent))
    return projected


def validate(g, *, root=ROOT):
    """Validate the combined explicit-record profile, without changing input data."""
    schema = schema_graph(root)
    # Preserve the foundation's explicit RoleAssignment requirement: a
    # superclass projection must not silently repair a missing record type.
    role_records = set(g.subjects(RDF.type,E.RoleAssignment)) | set(g.subjects(RDF.type,E.EconomicRoleAssignment))
    for prop in (E.roleBearer,E.roleType,E.assignmentContext):
        role_records.update(g.subjects(prop,None))
    require(all((n,RDF.type,E.RoleAssignment) in g for n in role_records), 'Explicit RoleAssignment required before projection')
    projected = project_types(g,schema)
    # Instruments invokes rights, agents, resources, activities and value validators.
    validate_instruments(projected, root=root)
    validate_measurement(projected, root=root)
    validate_decisions(projected, root=root)


def fixture_graph(root=ROOT):
    """Union of the explicitly enumerated synthetic fixture graphs (not production data)."""
    g=Graph()
    for name in FIXTURES:
        g += parse(Path(root)/f'tests/fixtures/core_{name}_positive.ttl')
    return g


def requirement_summary(root, contracts):
    """Reconcile exactly 20 original requirements with their 40 child contracts."""
    manifest=json.loads((Path(root)/MANIFEST).read_text())
    planned={r['id']:r for r in manifest['competency_contracts']}
    actual={r['id']:r for r in contracts}
    require(len(planned)==40 and len(contracts)==len(actual)==40 and set(planned)==set(actual), 'Core competency inventory mismatch')
    out=[]; covered=[]
    for row in manifest['requirements']:
        ids=row['acceptance']; covered.extend(ids)
        require(ids and all(planned[i]['requirement']==row['id']==actual[i]['requirement'] for i in ids), 'Core requirement mapping mismatch')
        require(all(actual[i]['release_certified'] is False for i in ids), 'Unexpected release certification')
        require(all(actual[i]['status'] in ('bounded_controls_passed','partial_or_unavailable') for i in ids), 'Invalid child status')
        out.append({'id':row['id'],'contracts':ids,'parent_requirements':row['parent_requirements'],
                    'status':'bounded_controls_passed' if all(actual[i]['status']=='bounded_controls_passed' for i in ids) else 'partial_or_unavailable',
                    'release_certified':False})
    require(len(out)==len({r['id'] for r in out})==20 and len(covered)==len(set(covered))==40 and set(covered)==set(planned),'Incomplete requirement mapping')
    return out
