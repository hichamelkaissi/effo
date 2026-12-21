"""Preserve historical reasoning while validating independently scoped consumer roots.

The historical 55-document closure stays exact. Accounting, contractual financial
networks, mechanical clearing and strategic repayment remain separate opt-in roots.
"""
from pathlib import Path
from rdflib import Graph, RDF, OWL, URIRef

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / 'ontology/profiles/effo-full-specialised-reasoning.ttl'
ACCOUNTING = 'https://w3id.org/effo/ontology/profiles/effo-accounting'
NETWORK = 'https://w3id.org/effo/ontology/profiles/effo-financial-networks'
NETWORK_DOMAIN = 'https://w3id.org/effo/ontology/domains/financial-network-foundations'
TOPOLOGY = 'https://w3id.org/effo/ontology/domains/financial-network-topology'
CLEARING = 'https://w3id.org/effo/ontology/domains/financial-network-clearing'
STRATEGIC = 'https://w3id.org/effo/ontology/domains/financial-network-strategic-repayment'
SUPPORT = 'https://w3id.org/effo/ontology/domains/contingent-financial-support'
PREFIX = 'https://w3id.org/effo/ontology/profiles/effo-accounting-phase'
DATA = 'https://w3id.org/effo/ontology/domains/statistical-data'
ESTIMATION = 'https://w3id.org/effo/ontology/domains/statistical-estimation'
INFERENCE = 'https://w3id.org/effo/ontology/domains/statistical-inference'
IDENTIFICATION = 'https://w3id.org/effo/ontology/domains/causal-identification'
EVALUATION = 'https://w3id.org/effo/ontology/domains/statistical-evaluation'
PAYOFF = 'https://w3id.org/effo/ontology/domains/asset-pricing-payoffs'
PORTFOLIO = 'https://w3id.org/effo/ontology/domains/asset-pricing-portfolio'
PRICING = 'https://w3id.org/effo/ontology/domains/asset-pricing-mechanisms'
INTERTEMPORAL = 'https://w3id.org/effo/ontology/domains/asset-pricing-intertemporal'
EXPECTED = {5:48, 6:50, 7:52, 8:54, 9:55}


def inventory(root=ROOT):
    """Parse each OWL import as RDF, including comma-separated Turtle objects.

    A text regex silently omitted some core imports and made the standalone
    accounting closure appear to have 17 rather than its actual 23 documents.
    Never infer the import graph from the surface syntax of a Turtle file.
    """
    modules, edges = {}, {}
    for path in sorted((Path(root) / 'ontology').rglob('*.ttl')):
        graph = Graph().parse(path, format='turtle')
        ontologies = set(graph.subjects(RDF.type, OWL.Ontology))
        assert len(ontologies) == 1, ('Expected exactly one ontology IRI', path)
        identifier = next(iter(ontologies))
        assert isinstance(identifier, URIRef), ('Ontology IRI must be a URI', path)
        iri = str(identifier)
        assert iri not in modules, ('Duplicate ontology IRI', iri)
        modules[iri] = path
        edges[iri] = {str(item) for item in graph.objects(identifier, OWL.imports)}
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
    assert len(modules) >= EXPECTED[phase] + 16
    assert ACCOUNTING in modules
    assert all(iri in modules for imports in edges.values() for iri in imports)
    assert modules['https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning'] == PROFILE
    heads = set(modules) - set.union(set(), *edges.values())
    expected_old_roots = {root, ACCOUNTING, NETWORK, CLEARING, STRATEGIC, SUPPORT,
                          ESTIMATION, INFERENCE, IDENTIFICATION, EVALUATION,
                          PAYOFF, PORTFOLIO, PRICING, INTERTEMPORAL}
    # An independently importable module may become a dependency of a later
    # optional domain (e.g. C4 imports AP2, FIM5 imports AP4, FIC3 imports AP5).
    assert PAYOFF in modules
    assert PORTFOLIO in modules  # May be imported by household finance; exact closure checked below.
    # E3 and E6 are reused by ML1; E4 by D5; E5 by DE8; support by DE7.
    # Independent importability is not global import-graph head status.
    # Exact standalone statistical closures remain mandatory below.
    assert (expected_old_roots - {PAYOFF, PORTFOLIO, PRICING, INTERTEMPORAL,
                                  INFERENCE, ESTIMATION, EVALUATION, IDENTIFICATION,
                                  SUPPORT}) <= heads
    supplemental_heads = heads - expected_old_roots
    assert all(modules[h].relative_to(ROOT).as_posix().startswith(
        ('ontology/domains/', 'ontology/extensions/', 'ontology/profiles/'))
        for h in supplemental_heads)
    supplemental_closure = set().union(*(closure(h, edges) for h in supplemental_heads)) if supplemental_heads else set()
    historic = closure(root, edges)
    assert len(historic) == EXPECTED[phase]
    nonhistoric_legacy = {ACCOUNTING, NETWORK, NETWORK_DOMAIN, TOPOLOGY, CLEARING,
        STRATEGIC, SUPPORT, DATA, ESTIMATION, INFERENCE, IDENTIFICATION, EVALUATION,
        PAYOFF, PORTFOLIO, PRICING, INTERTEMPORAL}
    additional = set(modules) - historic - nonhistoric_legacy
    assert additional <= supplemental_closure
    assert all(modules[iri].relative_to(ROOT).as_posix().startswith(
        ('ontology/domains/', 'ontology/extensions/', 'ontology/profiles/'))
        for iri in additional)
    accounting = closure(ACCOUNTING, edges)
    assert len(accounting) == 23
    network = closure(NETWORK, edges)
    assert len(network) == 13
    assert network - historic == {NETWORK, NETWORK_DOMAIN}
    topology = closure(TOPOLOGY, edges)
    assert len(topology) == 13
    assert topology == (network - {NETWORK}) | {TOPOLOGY}
    clearing = closure(CLEARING, edges)
    assert len(clearing) == 14
    assert clearing == topology | {CLEARING}
    strategic = closure(STRATEGIC, edges)
    assert len(strategic) == 14
    assert strategic == topology | {STRATEGIC}
    assert CLEARING not in strategic
    assert STRATEGIC not in clearing
    support = closure(SUPPORT, edges)
    expected_support = (network - {NETWORK, NETWORK_DOMAIN}) | {SUPPORT}
    assert support == expected_support
    assert len(support) == 12
    assert not {STRATEGIC, CLEARING, TOPOLOGY, NETWORK_DOMAIN, ACCOUNTING} & support
    data = closure(DATA, edges)
    estimation = closure(ESTIMATION, edges)
    assert edges[DATA] == {'https://w3id.org/effo/ontology/effo'}
    assert edges[ESTIMATION] == {DATA}
    assert data == closure('https://w3id.org/effo/ontology/effo', edges) | {DATA}
    assert len(data) == 6
    assert estimation == data | {ESTIMATION}
    assert len(estimation) == 7
    inference = closure(INFERENCE, edges)
    assert edges[INFERENCE] == {'https://w3id.org/effo/ontology/effo'}
    assert inference == closure('https://w3id.org/effo/ontology/effo', edges) | {INFERENCE}
    assert len(inference) == 6
    identification = closure(IDENTIFICATION, edges)
    assert edges[IDENTIFICATION] == {'https://w3id.org/effo/ontology/effo'}
    assert identification == closure('https://w3id.org/effo/ontology/effo', edges) | {IDENTIFICATION}
    assert len(identification) == 6
    evaluation = closure(EVALUATION, edges)
    assert edges[EVALUATION] == {'https://w3id.org/effo/ontology/effo'}
    assert evaluation == closure('https://w3id.org/effo/ontology/effo', edges) | {EVALUATION}
    assert len(evaluation) == 6
    payoff = closure(PAYOFF, edges)
    assert edges[PAYOFF] == {'https://w3id.org/effo/ontology/core/financial-instruments'}
    assert payoff == (support - {SUPPORT}) | {PAYOFF}
    assert len(payoff) == 12
    portfolio = closure(PORTFOLIO, edges)
    core = 'https://w3id.org/effo/ontology/core/'
    assert edges[PORTFOLIO] == {core + 'decisions'}
    assert portfolio == (payoff - {PAYOFF}) | {core + 'measurement', core + 'decisions', PORTFOLIO}
    assert len(portfolio) == 14
    pricing = closure(PRICING, edges)
    assert edges[PRICING] == {core + 'decisions'}
    assert pricing == (portfolio - {PORTFOLIO}) | {PRICING}
    assert len(pricing) == 14
    intertemporal = closure(INTERTEMPORAL, edges)
    assert edges[INTERTEMPORAL] == {'https://w3id.org/effo/ontology/effo'}
    assert intertemporal == closure('https://w3id.org/effo/ontology/effo', edges) | {INTERTEMPORAL}
    assert len(intertemporal) == 6
    assert historic | accounting | network | topology | clearing | strategic | support | estimation | inference | identification | evaluation | payoff | portfolio | pricing | intertemporal | supplemental_closure == set(modules)
    assert closure(NETWORK_DOMAIN, edges) == network - {NETWORK}
    assert accounting - historic == {ACCOUNTING}
    assert not any('/macroeconomics' in iri or '/microeconomics' in iri or
                   '/game-theory' in iri or '/epistemic-guardian' in iri
                   for iri in accounting)
    assert not any('/game-theory' in iri or '/accounting-' in iri or
                   '/macroeconomics' in iri or '/epistemic-guardian' in iri
                   for iri in network)
    graph = Graph().parse(PROFILE, format='turtle')
    assert len(list(graph.objects(URIRef('https://w3id.org/effo/ontology/profiles/effo-full-specialised-reasoning'), OWL.imports))) == 5



def test_statistical_inference_independent_closure_with_derivatives_consumer():
    modules, edges = inventory()
    consumer = 'https://w3id.org/effo/ontology/domains/derivatives/valuation-model-comparison'
    base = 'https://w3id.org/effo/ontology/effo'
    assert consumer in modules
    assert INFERENCE in closure(consumer, edges)
    assert edges[INFERENCE] == {base}
    assert closure(INFERENCE, edges) == closure(base, edges) | {INFERENCE}
    assert len(closure(INFERENCE, edges)) == 6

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
    network = Graph().parse(ROOT/'ontology/profiles/effo-financial-networks.ttl', format='turtle')
    assert len(list(network.subjects(RDF.type, OWL.Class))) == 0
    assert len(list(network.subjects(RDF.type, OWL.ObjectProperty))) == 0
    assert len(list(network.subjects(RDF.type, OWL.DatatypeProperty))) == 0


def test_full_import_closure_supplies_foundation_classes_used_by_epistemic_extension():
    modules, edges = inventory()
    phase, root = current_accounting_root(modules)
    historical = closure(root, edges)
    assert len(historical) == EXPECTED[phase]
    assert historical <= set(modules)
    assert not any(modules[iri].relative_to(ROOT).as_posix().startswith(
        'ontology/domains/corporate-finance/') for iri in historical)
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
    assert 'new OWL2DLProfile().checkOntology(networkCombined)' in source
    assert 'new OWL2DLProfile().checkOntology(topologyCombined)' in source
    assert 'new OWL2DLProfile().checkOntology(clearingCombined)' in source
    assert 'new OWL2DLProfile().checkOntology(strategicCombined)' in source
    assert 'new OWL2DLProfile().checkOntology(supportCombined)' in source
    assert 'new OWL2DLProfile().checkOntology(dataCombined)' in source
    assert 'new OWL2DLProfile().checkOntology(estimationCombined)' in source
    assert 'statisticalReasoner.isConsistent()' in source
    assert 'require(violations.isInProfile() && accountingViolations.isInProfile() &&' in source
    assert 'networkViolations.isInProfile() && topologyViolations.isInProfile() &&' in source
    assert 'clearingViolations.isInProfile() && strategicViolations.isInProfile()' in source
    assert '"S2: specialised OWL 2 DL profile"' in source
    assert 'reasoner.isConsistent()' in source
    assert 'accountingReasoner.isConsistent()' in source
    assert 'networkReasoner.isConsistent()' in source
    assert 'topologyReasoner.isConsistent()' in source
    assert 'clearingReasoner.isConsistent()' in source
    assert 'strategicReasoner.isConsistent()' in source
    assert 'supportReasoner.isConsistent()' in source
    assert 'getUnsatisfiableClasses()' in source


def test_import_inventory_parses_comma_and_semicolon_turtle_lists(tmp_path):
    """Prevent the parser regression behind the 17-versus-23 failure."""
    ontology_dir = tmp_path / 'ontology'
    ontology_dir.mkdir()
    base = 'urn:effo:import-regression:'
    for part in ('a', 'b', 'c'):
        (ontology_dir / (part + '.ttl')).write_text(
            '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n'
            f'<{base}{part}> a owl:Ontology ; '
            f'owl:versionIRI <{base}{part}/v1> .\n', encoding='utf-8')
    (ontology_dir / 'root.ttl').write_text(
        '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n'
        f'<{base}root> a owl:Ontology ; '
        f'owl:versionIRI <{base}root/v1> ; '
        f'owl:imports <{base}a>, <{base}b> ; '
        f'owl:imports <{base}c> .\n', encoding='utf-8')
    modules, edges = inventory(tmp_path)
    assert len(modules) == 4
    assert edges[base+'root'] == {base+'a', base+'b', base+'c'}
    assert closure(base+'root', edges) == set(modules)


def test_import_inventory_rejects_ambiguous_ontology_declarations(tmp_path):
    ontology_dir = tmp_path / 'ontology'
    ontology_dir.mkdir()
    (ontology_dir / 'bad.ttl').write_text(
        '@prefix owl: <http://www.w3.org/2002/07/owl#> .\n'
        '<urn:effo:one> a owl:Ontology .\n'
        '<urn:effo:two> a owl:Ontology .\n', encoding='utf-8')
    import pytest
    with pytest.raises(AssertionError, match='Expected exactly one ontology IRI'):
        inventory(tmp_path)


def test_turtle_import_inventory_agrees_with_accounting_distribution_lock():
    """Cross-check independent RDF parsing against the reviewed 23-file lock."""
    import json
    from scripts.check_accounting_distribution_profile import LOCK, check

    modules, edges = inventory()
    contract = json.loads((ROOT / LOCK).read_text(encoding='utf-8'))
    actual = {modules[iri].relative_to(ROOT).as_posix()
              for iri in closure(ACCOUNTING, edges)}
    assert actual == set(contract['expected_local_import_closure_paths'])
    assert len(actual) == 23
    assert check()['closure_documents'] == len(actual)
