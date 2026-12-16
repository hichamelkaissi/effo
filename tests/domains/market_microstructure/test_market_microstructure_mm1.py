"""MM1: mechanism descriptions are source- and context-qualified information, not market events.

SPARQL tests asserted joins; bounded RDFS tests sound subclass/domain/range consequences;
neither establishes economic truth, OWL DL non-entailment, or actual transaction execution.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, URIRef, BNode
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:mm1:financial:')
U = Namespace('urn:effo:mm1:unseen:')
MODULE = Path('ontology/domains/market-microstructure/market-mechanisms.ttl')
REVIEW = Path('constraints/domains/market-microstructure/market-mechanisms-review.ttl')
REGISTER = Path('docs/specifications/domains/market-microstructure-mm1-competencies.json')
FIN = Path('tests/fixtures/domains/market-microstructure/mm1_financial.ttl')
UNSEEN = Path('tests/fixtures/domains/market-microstructure/mm1_unseen.ttl')
IRI = URIRef('https://w3id.org/effo/ontology/domains/market-microstructure/market-mechanisms')
IMPORT = URIRef('https://w3id.org/effo/ontology/domains/financial-instruments-markets/market-trading')
PROPERTIES = tuple(E[x] for x in ('mechanismMarket', 'mechanismVenue', 'mechanismParticipant',
    'mechanismParticipantRole', 'mechanismRule', 'mechanismInteraction', 'marketMechanismContext',
    'mechanismSource', 'mechanismModel', 'mechanismAssessment'))


def parse(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def tbox():
    return parse(MODULE)


@pytest.fixture(scope='module')
def financial():
    return parse(FIN)


@pytest.fixture(scope='module')
def unseen():
    return parse(UNSEEN)


def bounded_types(tbox: Graph, data: Graph):
    """Positive RDFS typing only, not complete OWL DL entailment or a truth assessor."""
    closure = set(data.subject_objects(RDF.type))
    for s, p, o in data:
        for d in tbox.objects(p, RDFS.domain):
            closure.add((s, d))
        if isinstance(o, (URIRef, BNode)):
            for r in tbox.objects(p, RDFS.range):
                closure.add((o, r))
    supers = {}
    for a, b in (tbox + data).subject_objects(RDFS.subClassOf):
        supers.setdefault(a, set()).add(b)
    queue = list(closure)
    while queue:
        subject, cls = queue.pop()
        for parent in supers.get(cls, set()):
            pair = (subject, parent)
            if pair not in closure:
                closure.add(pair)
                queue.append(pair)
    return closure


def test_mm1_ontology_has_one_named_iri(tbox):
    assert set(tbox.subjects(RDF.type, OWL.Ontology)) == {IRI}


def test_mm1_import_reuses_existing_market_trading(tbox):
    assert set(tbox.objects(IRI, OWL.imports)) == {IMPORT}


def test_mm1_only_one_new_class(tbox):
    assert set(tbox.subjects(RDF.type, OWL.Class)) == {E.MarketMechanismSpecification}


def test_mm1_class_is_information_not_occurrence(tbox):
    assert (E.MarketMechanismSpecification, RDFS.subClassOf, E.InformationContent) in tbox


def test_mm1_ten_optional_properties_are_canonical(tbox):
    assert set(tbox.subjects(RDF.type, OWL.ObjectProperty)) == set(PROPERTIES)


def test_mm1_reuse_only_no_new_datatype_properties_or_individuals(tbox):
    assert not list(tbox.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(tbox.subjects(RDF.type, OWL.NamedIndividual))


def test_mm1_no_disjointness_cardinality_equivalence_or_sameas(tbox):
    for forbidden in (OWL.disjointWith, OWL.equivalentClass, OWL.sameAs, OWL.cardinality,
                      OWL.minCardinality, OWL.maxCardinality, OWL.allValuesFrom,
                      OWL.someValuesFrom, OWL.hasValue, OWL.propertyChainAxiom):
        assert not list(tbox.triples((None, forbidden, None))), str(forbidden)


def test_mm1_properties_have_scope_and_label(tbox):
    for term in (E.MarketMechanismSpecification, *PROPERTIES):
        assert list(tbox.objects(term, RDFS.label))
        assert list(tbox.objects(term, RDFS.comment))
    for prop in PROPERTIES:
        assert set(tbox.objects(prop, RDFS.domain)) == {E.MarketMechanismSpecification}


def test_mm1_venue_and_participant_are_not_exclusively_agents(tbox):
    assert set(tbox.objects(E.mechanismVenue, RDFS.range)) == {E.Entity}
    assert set(tbox.objects(E.mechanismParticipant, RDFS.range)) == {E.Entity}


def test_mm1_rules_are_propositions_not_actual_execution(tbox):
    assert set(tbox.objects(E.mechanismRule, RDFS.range)) == {E.Proposition}


def test_mm1_market_range_is_existing_market(tbox):
    assert set(tbox.objects(E.mechanismMarket, RDFS.range)) == {E.Market}


def test_mm1_financial_records_remain_fictional_data(financial):
    assert (F.auctionAccount, E.mechanismRule, F.periodicMatchingRule) in financial
    assert (F.dealerAccount, E.mechanismRule, F.bilateralNegotiationRule) in financial


def test_mm1_financial_positive_domain_type_inference(tbox, financial):
    types = bounded_types(tbox, financial)
    assert (F.auctionAccount, E.MarketMechanismSpecification) in types
    assert (F.dealerAccount, E.MarketMechanismSpecification) in types


def test_mm1_financial_positive_information_content_inference(tbox, financial):
    assert (F.auctionAccount, E.InformationContent) in bounded_types(tbox, financial)


def test_mm1_positive_range_typing_without_execution(tbox, financial):
    types = bounded_types(tbox, financial)
    assert (F.paperVersion1, E.SourceVersion) in types
    assert (F.periodicMatchingRule, E.Proposition) in types
    assert (F.describedIntent, E.MarketTradingSpecification) in types


def test_mm1_hybrid_market_supports_multiple_mechanisms(financial):
    q = '''PREFIX e: <https://w3id.org/effo/>
      SELECT ?market (COUNT(DISTINCT ?mechanism) AS ?n) WHERE {
        ?mechanism e:mechanismMarket ?market .
      } GROUP BY ?market'''
    rows = list(financial.query(q))
    assert any(row.market == F.hybridMarket and int(row.n) == 2 for row in rows)


def test_mm1_join_mechanism_to_existing_trading_account(financial):
    q = '''PREFIX e: <https://w3id.org/effo/> SELECT ?mechanism ?asset WHERE {
        ?mechanism e:mechanismInteraction ?trade .
        ?trade e:tradingSubject ?asset ; e:tradingMarket ?market .
        ?mechanism e:mechanismMarket ?market . }'''
    assert (F.auctionAccount, F.bond) in set(financial.query(q))


def test_mm1_mismatched_market_does_not_satisfy_join(financial):
    g = Graph(); g += financial
    g.remove((F.describedIntent, E.tradingMarket, F.hybridMarket))
    g.add((F.describedIntent, E.tradingMarket, F.otherMarket))
    q = '''PREFIX e: <https://w3id.org/effo/> SELECT ?mechanism WHERE {
      ?mechanism e:mechanismInteraction ?trade ; e:mechanismMarket ?market .
      ?trade e:tradingMarket ?market . }'''
    assert not list(g.query(q))


def test_mm1_competing_models_retain_different_sources(financial):
    q = '''PREFIX e: <https://w3id.org/effo/> SELECT ?source1 ?source2 WHERE {
      <urn:effo:mm1:financial:auctionAccount> e:mechanismModel ?m1 ; e:mechanismSource ?source1 .
      <urn:effo:mm1:financial:dealerAccount> e:mechanismModel ?m2 ; e:mechanismSource ?source2 .
      FILTER(?m1 != ?m2 && ?source1 != ?source2) }'''
    assert set(financial.query(q)) == {(F.paperVersion1, F.paperVersion2)}


def test_mm1_documented_model_does_not_become_trade(tbox, financial):
    types = bounded_types(tbox, financial)
    for item in (F.auctionAccount, F.dealerAccount, F.describedIntent):
        assert (item, E.MarketTransaction) not in types
        assert (item, E.PaymentActivity) not in types
        assert (item, E.SettlementActivity) not in types


def test_mm1_quote_or_rule_not_actual_market_price(tbox, financial):
    types = bounded_types(tbox, financial)
    assert (F.periodicMatchingRule, E.MarketTransaction) not in types
    assert (F.proposedOrderFlow, E.MarketTransaction) not in types


def test_mm1_unseen_custom_mechanism_subclass_is_open(unseen, tbox):
    types = bounded_types(tbox, unseen)
    assert (U.habitatProtocol, E.MarketMechanismSpecification) in types
    assert (U.habitatProtocol, E.InformationContent) in types


def test_mm1_unseen_nonfinancial_market_and_participants(unseen, tbox):
    types = bounded_types(tbox, unseen)
    assert (U.habitatExchange, E.Market) in types
    assert (U.communityA, E.Entity) in types
    assert (U.stewardRoleDescription, E.InformationContent) in types


def test_mm1_unseen_competing_scientific_models(unseen):
    q = '''PREFIX e: <https://w3id.org/effo/> SELECT ?model WHERE {
        ?m e:mechanismMarket <urn:effo:mm1:unseen:habitatExchange> ; e:mechanismModel ?model . }'''
    assert {r.model for r in unseen.query(q)} == {U.ecosystemModel, U.alternativeModel}


def test_mm1_unseen_no_actual_exchange_implied(tbox, unseen):
    types = bounded_types(tbox, unseen)
    assert (U.possibleAllocation, E.MarketTransaction) not in types
    assert (U.habitatProtocol, E.EconomicActivity) not in types


def test_mm1_unseen_kg_roundtrip_preserves_information(unseen):
    restored = Graph().parse(data=unseen.serialize(format='turtle'), format='turtle')
    assert set(unseen) == set(restored)


def test_mm1_source_attribution_does_not_imply_truth(tbox, financial):
    assert not list(tbox.triples((E.mechanismSource, RDFS.subPropertyOf, None)))
    assert (F.auctionAccount, E.mechanismSource, F.paperVersion1) in financial


def test_mm1_optional_review_has_two_documentary_warnings():
    shapes = parse(REVIEW)
    assert len(list(shapes.objects(None, SH.select))) == 2
    assert set(shapes.objects(None, SH.severity)) == {SH.Warning}


def test_mm1_optional_review_never_asserts_closed_world_not_truth():
    shapes = parse(REVIEW)
    assert not list(shapes.triples((None, OWL.sameAs, None)))
    assert 'absence is not evidence' in (ROOT / REVIEW).read_text().lower()


def test_mm1_competency_register_is_versioned_and_sources_named():
    obj = json.loads((ROOT / REGISTER).read_text())
    assert obj['phase'] == 'MM1'
    assert len(obj['sources']) == 10
    assert len(obj['competency_questions']) >= 25
    assert all(x['source_ids'] and x['test'] for x in obj['competency_questions'])


def test_mm1_registered_tests_exist():
    import ast
    obj = json.loads((ROOT / REGISTER).read_text())
    funcs = {node.name for node in ast.walk(ast.parse(Path(__file__).read_text()))
             if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    assert {c['test'] for c in obj['competency_questions']} <= funcs
    ids = [c['id'] for c in obj['competency_questions']]
    assert len(ids) == len(set(ids))


def test_mm1_optional_pyshacl_documentary_warnings(financial):
    pyshacl = pytest.importorskip('pyshacl')
    report = pyshacl.validate(financial, shacl_graph=parse(REVIEW), inference='rdfs',
                               advanced=True, allow_warnings=True)
    assert report[0]


def test_mm1_import_closure_full_checkout_only():
    inspector = ROOT / 'scripts/inspect_ontology_modules.py'
    if not inspector.is_file():
        pytest.skip('Full repository import inspector unavailable in local MM1 staging')
    import importlib.util
    spec = importlib.util.spec_from_file_location('effo_inspector_mm1', inspector)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    modules = module.inventory(ROOT)
    assert str(IRI) in modules
    assert str(IMPORT) in modules
    order = module.plan(modules, [str(IRI)])
    assert order[-1]['iri'] == str(IRI)
    assert any(v['iri'] == str(IMPORT) for v in order[:-1])
