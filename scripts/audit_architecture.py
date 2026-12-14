"""Audit EFFO's existing ontology boundaries without rewriting historical releases.

The audit checks local OWL imports, scope boundaries and declarative SHACL.
It does not certify claims, economic truth, professional standards or releases.
"""
from collections import defaultdict
from pathlib import Path
from rdflib import Graph, OWL, RDF, RDFS, SH, URIRef

ROOT = Path(__file__).resolve().parents[1]
VOCABULARY_KINDS = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
EQUIVALENCE_PREDICATES = (OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs)
ACCOUNTING_ROOT = 'ontology/domains/accounting/accounting-digital-interoperability.ttl'
HISTORICAL_ACCOUNTING_ROOT = 'ontology/profiles/effo-accounting-phase9-closure.ttl'
BRIDGE_PROFILE = 'ontology/profiles/effo-cross-domain-integration.ttl'
RR1_ALIGNMENT_PROFILE = 'ontology/profiles/effo-representation-referent-integration.ttl'
RR1_ALIGNMENT_TARGETS = {
    URIRef('https://w3id.org/effo/' + name)
    for name in ('representationAbout', 'representationDenotes',
                 'representationSource', 'representationProposition')
}


def _location(path, root):
    return path.relative_to(root).as_posix()


def _scope(path):
    if path.startswith('ontology/foundations/') or path == 'ontology/effo.ttl':
        return 'foundation'
    if path.startswith('ontology/core/'):
        return 'core'
    if path.startswith('ontology/domains/accounting/'):
        return 'accounting'
    if path.startswith('ontology/domains/'):
        return 'other_domain'
    if path.startswith('ontology/extensions/'):
        return 'extension'
    if path.startswith('ontology/profiles/'):
        return 'profile'
    return 'other'


def inspect(root=ROOT):
    """Return a source-grounded inventory. A failed invariant raises ValueError.

    No source graph is mutated; no cached test outcomes or prior-run attestations
    are used. Every import must resolve to an actual local ontology document.
    """
    root = Path(root).resolve()
    graphs = {}
    module_by_iri = {}
    iri_by_path = {}
    declarations = defaultdict(list)
    for file in sorted((root / 'ontology').rglob('*.ttl')):
        relative = _location(file, root)
        graph = Graph().parse(file, format='turtle')
        subjects = set(graph.subjects(RDF.type, OWL.Ontology))
        if len(subjects) != 1:
            raise ValueError(f'{relative}: expected exactly one owl:Ontology')
        identifier = next(iter(subjects))
        if str(identifier) in module_by_iri:
            raise ValueError(f'Duplicate ontology IRI: {identifier}')
        if len(set(graph.objects(identifier, OWL.versionIRI))) != 1:
            raise ValueError(f'{relative}: expected exactly one ontology version IRI')
        module_by_iri[str(identifier)] = relative
        iri_by_path[relative] = str(identifier)
        graphs[relative] = graph
        for kind in VOCABULARY_KINDS:
            for subject in graph.subjects(RDF.type, kind):
                declarations[str(subject)].append(relative)

    if not graphs:
        raise ValueError('No ontology documents found')
    edges = {}
    for path, graph in graphs.items():
        identifier = iri_by_path[path]
        imported = {str(item) for item in graph.objects(URIRef(identifier), OWL.imports)}
        unknown = imported - module_by_iri.keys()
        if unknown:
            raise ValueError(f'{path}: unresolved local imports: {sorted(unknown)}')
        edges[path] = {module_by_iri[item] for item in imported}
        if _scope(path) in ('foundation', 'core'):
            forbidden = sorted(p for p in edges[path] if _scope(p) not in ('foundation', 'core'))
            if forbidden:
                raise ValueError(f'{path}: lower-layer ontology imports specialist modules: {forbidden}')
        if _scope(path) == 'accounting':
            forbidden = sorted(p for p in edges[path] if _scope(p) not in ('foundation', 'core', 'accounting'))
            if forbidden:
                raise ValueError(f'{path}: accounting domain imports unrelated specialist modules: {forbidden}')

    complete = set()
    active = set()

    def traverse(node):
        if node in active:
            raise ValueError(f'Cyclic ontology imports involving {node}')
        if node in complete:
            return
        active.add(node)
        for child in sorted(edges[node]):
            traverse(child)
        active.remove(node)
        complete.add(node)

    for path in sorted(graphs):
        traverse(path)

    def closure(start):
        if start not in graphs:
            raise ValueError(f'Missing expected ontology entry point: {start}')
        found = set()
        todo = [start]
        while todo:
            node = todo.pop()
            if node not in found:
                found.add(node)
                todo.extend(edges[node])
        return found

    accounting = closure(ACCOUNTING_ROOT)
    unexpected = sorted(path for path in accounting if _scope(path) not in ('accounting', 'core', 'foundation'))
    if unexpected:
        raise ValueError(f'Accounting-only closure crosses into other disciplines: {unexpected}')
    if {p for p in graphs if _scope(p) == 'accounting'} - accounting:
        raise ValueError('Accounting entry point omits substantive accounting modules')

    # A missing owl:imports edge is not the only possible cross-domain link:
    # a domain can reference another module's declared class/property IRI.
    # Reject references whose *all* declaring owners lie outside the reviewed
    # accounting/core/foundation closure. Unresolved IRIs remain visible to
    # independent ownership checks; do not infer their semantics from spelling.
    for path, graph in graphs.items():
        if _scope(path) != 'accounting':
            continue
        for triple in graph:
            for term in triple:
                if not isinstance(term, URIRef):
                    continue
                owners = set(declarations.get(str(term), ()))
                if owners and not (owners & accounting):
                    raise ValueError(f'{path}: references specialist vocabulary outside accounting closure: {term}')

    historical = closure(HISTORICAL_ACCOUNTING_ROOT)
    if not accounting < historical:
        raise ValueError('Historical accounting validation and domain-only closures unexpectedly coincide')

    for path, graph in graphs.items():
        if _scope(path) == 'profile':
            ontology = next(graph.subjects(RDF.type, OWL.Ontology))
            additions = [(subject, predicate, obj) for subject, predicate, obj in graph
                         if subject != ontology]
            if path == RR1_ALIGNMENT_PROFILE:
                # RR1 intentionally contains *one-way* semantic bridges, not merely
                # imports. Permit only explicitly sourced EFFO subproperty alignments.
                # This does not authorise owl:equivalentProperty, descriptions becoming
                # events, identity axioms or arbitrary axioms in other profiles.
                if any(predicate != RDFS.subPropertyOf
                       or not isinstance(subject, URIRef)
                       or not str(subject).startswith('https://w3id.org/effo/')
                       or obj not in RR1_ALIGNMENT_TARGETS
                       for subject, predicate, obj in additions):
                    raise ValueError(f'{path}: unreviewed RR1 alignment axiom')
            elif path != BRIDGE_PROFILE and additions:
                raise ValueError(f'{path}: an import-only profile asserts extra axioms')
        # Exact identity/equivalence across any domain requires a separately
        # reviewed, explicit alignment change. The current ontology declares no
        # such axiom, including in its optional cross-domain bridge.
        for predicate in EQUIVALENCE_PREDICATES:
            if any(graph.triples((None, predicate, None))):
                raise ValueError(f'{path}: unreviewed identity/equivalence assertion')

    shacl_count = 0
    shacl_rule_terms = (SH.rule, SH.TripleRule, SH.SPARQLRule, SH.construct)
    for file in sorted((root / 'constraints').rglob('*.ttl')):
        relative = _location(file, root)
        graph = Graph().parse(file, format='turtle')
        shacl_count += 1
        if any(any(graph.triples((None, predicate, None))) or
               any(graph.triples((None, None, predicate))) for predicate in shacl_rule_terms):
            raise ValueError(f'{relative}: rule-based triple materialisation needs a separately approved profile')

    optional_mapping_count = 0
    for file in sorted((root / 'mappings').rglob('*.ttl')):
        graph = Graph().parse(file, format='turtle')
        optional_mapping_count += 1
        for predicate in EQUIVALENCE_PREDICATES:
            if any(graph.triples((None, predicate, None))):
                raise ValueError(f'{_location(file, root)}: unreviewed exact equivalence in optional mapping')

    duplicates = {iri: sorted(set(paths)) for iri, paths in declarations.items()
                  if len(set(paths)) > 1}
    return {
        'ontology_documents': len(graphs),
        'shacl_documents': shacl_count,
        'optional_mapping_documents': optional_mapping_count,
        'accounting_domain_documents': sum(_scope(p) == 'accounting' for p in graphs),
        'accounting_only_closure': sorted(accounting),
        'historical_phase9_closure': sorted(historical),
        'historical_profile_extra_domains': sorted(path for path in historical-accounting
                                                   if _scope(path) == 'other_domain'),
        'duplicate_vocabulary_declarations_for_review': duplicates,
        'release_certified': False,
    }


if __name__ == '__main__':
    import json
    print(json.dumps(inspect(), indent=2, ensure_ascii=False))
