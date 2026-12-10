"""Check the historical specialised closure and independent accounting root.

The historical 55-document closure must remain exact. A new, import-only
accounting distribution is additive and forms a second intentional root.
"""
from pathlib import Path
import re
from rdflib import Graph, RDF, OWL, URIRef

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / 'ontology/profiles/effo-full-specialised-reasoning.ttl'
ACCOUNTING = 'https://w3id.org/effo/ontology/profiles/effo-accounting'
DECL = re.compile(r'<([^>]+)>\s+a\s+owl:Ontology\s*;')
IMPORT = re.compile(r'owl:imports\s+<([^>]+)>')
PREFIX = 'https://w3id.org/effo/ontology/profiles/effo-accounting-phase'
EXPECTED = {5:48, 6:50, 7:52, 8:54, 9:55}


def inventory():
    modules, edges = {}, {}
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        content = path.read_text()
        match = DECL.search(content)
        assert match, path
        iri = match.group(1)
        assert iri not in modules, ('Duplicate ontology IRI', iri)
        modules[iri] = path
        edges[iri] = set(IMPORT.findall(content))
    return modules, edges


def current_accounting_root(modules):
    phases = [n for n in EXPECTED if PREFIX + str(n) + '-closure' in modules]
    assert phases, 'No accounting release closure found'
    phase = max(phases)
    assert set(range(5, phase + 1)) == set(phases), 'Missing intermediate accounting release'
    return phase, PREFIX + str(phase) + '-closure'


def closure(root, edges):
    reached, todo = set(), [root]
    while todo:
        iri = todo.pop()
        if iri in reached:
            continue
        assert iri in edges, ('Unresolved import', iri)
        reached.add(iri)
        todo.extend(edges[iri])
    return reached


def test_complete_local_owl_import_closure():
    modules, edges = inventory()
    phase, root = current_accounting_root(modules)
    assert len(modules) == EXPECTED[phase] + 1
    assert ACCOUNTING in modules
    assert all(iri in modules for imports in edges.values() for iri in imports)
    assert modules['https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning'] == PROFILE
    heads = set(modules) - set.union(set(), *edges.values())
    assert heads == {root, ACCOUNTING}, ('Unexpected roots', heads)
    historic = closure(root, edges)
    assert len(historic) == EXPECTED[phase]
    assert historic == set(modules) - {ACCOUNTING}
    accounting = closure(ACCOUNTING, edges)
    assert len(accounting) == 23
    assert historic | accounting == set(modules)
    assert accounting - historic == {ACCOUNTING}
    assert not any('/macroeconomics' in iri or '/microeconomics' in iri or
                   '/game-theory' in iri or '/epistemic-guardian' in iri
                   for iri in accounting)
    graph = Graph().parse(PROFILE, format='turtle')
    assert len(list(graph.objects(URIRef('https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning'), OWL.imports))) == 5


def test_old_macroeconomic_profile_still_locked():
    from scripts.check_macroeconomic_models_profile import check
    assert check()[0] == 32


def test_no_new_semantic_assertions_in_aggregation_profile():
    graph = Graph().parse(PROFILE, format='turtle')
    assert len(list(graph.subjects(RDF.type, OWL.Class))) == 0
    assert len(list(graph.subjects(RDF.type, OWL.ObjectProperty))) == 0
    assert len(list(graph.subjects(RDF.type, OWL.DatatypeProperty))) == 0
    standalone = Graph().parse(ROOT/'ontology/profiles/effo-accounting.ttl', format='turtle')
    assert len(list(standalone.subjects(RDF.type, OWL.Class))) == 0
    assert len(list(standalone.subjects(RDF.type, OWL.ObjectProperty))) == 0
    assert len(list(standalone.subjects(RDF.type, OWL.DatatypeProperty))) == 0


def test_full_import_closure_supplies_foundation_classes_used_by_epistemic_extension():
    modules, edges = inventory()
    _, root = current_accounting_root(modules)
    historical = closure(root, edges)
    assert historical == set(modules) - {ACCOUNTING}
    union = Graph()
    for iri in historical:
        union.parse(modules[iri], format='turtle')
    ns = 'https://w3id.org/effo/'
    assert 'https://w3id.org/effo/ontology/context' in historical
    extension = Graph().parse(ROOT/'ontology/extensions/epistemology/epistemic-evaluation.ttl', format='turtle')
    from rdflib import RDFS
    for term in ('EvidenceItem','ModelSpecification','SourceVersion'):
        uri = URIRef(ns + term)
        assert (None, RDFS.range, uri) in extension
        assert (uri, RDF.type, OWL.Class) in union


def test_specialised_profile_checks_combined_axioms_without_waiving_owl2dl():
    source = (ROOT/'tools/owl-validation/src/main/java/org/effo/validation/'/'SpecialisedProfileChecks.java').read_text()
    assert 'm.addAxioms(combined, item.getAxioms())' in source
    assert 'new OWL2DLProfile().checkOntology(combined)' in source
    assert 'new OWL2DLProfile().checkOntology(accountingCombined)' in source
    assert 'require(violations.isInProfile() && accountingViolations.isInProfile(),' in source
    assert '"S2: specialised OWL 2 DL profile"' in source
    assert 'reasoner.isConsistent()' in source
    assert 'accountingReasoner.isConsistent()' in source
    assert 'getUnsatisfiableClasses()' in source
