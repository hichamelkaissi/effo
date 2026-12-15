"""MM2: source-qualified interest and view semantics; no fabricated executions.

SPARQL queries show joins on asserted RDF only. Positive bounded RDFS classification
is not full OWL DL reasoning, nor evidence of real events. SHACL is optional review.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, BNode
from rdflib.namespace import RDF, RDFS, OWL, SH
import pytest

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:mm2:financial:')
U = Namespace('urn:effo:mm2:unseen:')
MODULE = Path('ontology/domains/market-microstructure/trading-interests.ttl')
MM1 = Path('ontology/domains/market-microstructure/market-mechanisms.ttl')
FIN = Path('tests/fixtures/domains/market-microstructure/mm2_financial.ttl')
UNSEEN = Path('tests/fixtures/domains/market-microstructure/mm2_unseen.ttl')
REVIEW = Path('constraints/domains/market-microstructure/trading-interests-review.ttl')
REGISTER = Path('docs/specifications/domains/market-microstructure-mm2-competencies.json')
IRI = URIRef('https://w3id.org/effo/ontology/domains/market-microstructure/trading-interests')
IMPORT = URIRef('https://w3id.org/effo/ontology/domains/market-microstructure/market-mechanisms')
CLASSES = {E.TradingInterestRecord, E.MarketInterestView}
PROPS = {E[x] for x in (
    'interestTradingAccount', 'interestMechanism', 'interestCharacterisation',
    'interestTerms', 'interestCondition', 'interestContext', 'interestSource',
    'interestModel', 'interestRevises', 'viewMechanism', 'viewInterest',
    'viewContext', 'viewSource', 'viewPrior')}


def parse(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def tbox():
    return parse(MODULE)


@pytest.fixture(scope='module')
def mm1():
    return parse(MM1)


@pytest.fixture(scope='module')
def finance():
    return parse(FIN)


@pytest.fixture(scope='module')
def novel():
    return parse(UNSEEN)


def rdfs_types(schema, data):
    """Domain, range, subclass closure only; never a test of world truth."""
    closure = set(data.subject_objects(RDF.type))
    for subject, predicate, obj in data:
        closure.update((subject, c) for c in schema.objects(predicate, RDFS.domain))
        if isinstance(obj, (URIRef, BNode)):
            closure.update((obj, c) for c in schema.objects(predicate, RDFS.range))
    parents = {}
    for child, parent in (schema + data).subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(parent)
    pending = list(closure)
    while pending:
        subject, cls = pending.pop()
        for parent in parents.get(cls, ()):
            item = (subject, parent)
            if item not in closure:
                closure.add(item)
                pending.append(item)
    return closure


def test_mm2_one_ontology_iri(tbox):
    assert set(tbox.subjects(RDF.type, OWL.Ontology)) == {IRI}


def test_mm2_imports_mm1_only(tbox):
    assert set(tbox.objects(IRI, OWL.imports)) == {IMPORT}


def test_mm2_two_reusable_information_classes(tbox):
    assert set(tbox.subjects(RDF.type, OWL.Class)) == CLASSES
    for c in CLASSES:
        assert (c, RDFS.subClassOf, E.InformationContent) in tbox


def test_mm2_fourteen_optional_object_properties(tbox):
    assert set(tbox.subjects(RDF.type, OWL.ObjectProperty)) == PROPS


def test_mm2_no_datatypes_or_ontology_individuals(tbox):
    assert not list(tbox.subjects(RDF.type, OWL.DatatypeProperty))
    assert not list(tbox.subjects(RDF.type, OWL.NamedIndividual))


def test_mm2_no_rigid_or_unsafe_axioms(tbox):
    forbidden = (OWL.disjointWith, OWL.equivalentClass, OWL.sameAs, OWL.cardinality,
                 OWL.minCardinality, OWL.maxCardinality, OWL.someValuesFrom,
                 OWL.allValuesFrom, OWL.hasValue, OWL.propertyChainAxiom)
    assert all(not list(tbox.triples((None, p, None))) for p in forbidden)


def test_mm2_properties_labelled_and_documented(tbox):
    for item in CLASSES | PROPS:
        assert list(tbox.objects(item, RDFS.label)), item
        assert list(tbox.objects(item, RDFS.comment)), item


def test_mm2_relationships_use_existing_descriptions(tbox):
    assert (E.interestTradingAccount, RDFS.range, E.MarketTradingSpecification) in tbox
    assert (E.interestMechanism, RDFS.range, E.MarketMechanismSpecification) in tbox
    assert (E.interestCondition, RDFS.range, E.Proposition) in tbox
    assert (E.interestSource, RDFS.range, E.SourceVersion) in tbox


def test_mm2_views_are_partial_information_not_events(tbox):
    assert (E.viewInterest, RDFS.range, E.TradingInterestRecord) in tbox
    assert (E.viewSource, RDFS.range, E.SourceVersion) in tbox
    assert (E.viewPrior, RDFS.range, E.MarketInterestView) in tbox


def test_mm2_revisions_do_not_use_owl_identity(tbox):
    assert (E.interestRevises, RDFS.range, E.TradingInterestRecord) in tbox
    assert not list(tbox.triples((E.interestRevises, OWL.inverseOf, None)))
    assert not list(tbox.triples((E.interestRevises, RDF.type, OWL.TransitiveProperty)))


def test_mm2_positive_interest_classification(tbox, finance):
    types = rdfs_types(tbox, finance)
    for subject in (F.buyInterest, F.sellInterest, F.revisedBuy, F.dealerInterest):
        assert (subject, E.TradingInterestRecord) in types
        assert (subject, E.InformationContent) in types


def test_mm2_positive_view_classification(tbox, finance):
    types = rdfs_types(tbox, finance)
    for subject in (F.bookInitial, F.bookLater, F.dealerPanel):
        assert (subject, E.MarketInterestView) in types
        assert (subject, E.InformationContent) in types


def test_mm2_range_inferences_are_description_qualified(tbox, finance):
    types = rdfs_types(tbox, finance)
    assert (F.bidQuote, E.InformationContent) in types
    assert (F.limitCondition, E.Proposition) in types
    assert (F.researchV1, E.SourceVersion) in types
    assert (F.limitModel, E.ModelSpecification) in types


def test_mm2_financial_same_market_joins(finance):
    q = '''PREFIX e: <https://w3id.org/effo/> SELECT ?interest WHERE {
      ?interest e:interestTradingAccount ?acct ; e:interestMechanism ?mechanism .
      ?acct e:tradingMarket ?market . ?mechanism e:mechanismMarket ?market . }'''
    assert {r.interest for r in finance.query(q)} == {F.buyInterest, F.sellInterest, F.dealerInterest}


def test_mm2_book_membership_not_automatically_all_available(finance):
    q = '''PREFIX e: <https://w3id.org/effo/> SELECT ?member WHERE {
     <urn:effo:mm2:financial:bookInitial> e:viewInterest ?member }'''
    assert {r.member for r in finance.query(q)} == {F.buyInterest, F.sellInterest}


def test_mm2_revised_view_explicit_membership(finance):
    assert (F.bookLater, E.viewInterest, F.revisedBuy) in finance
    assert (F.bookLater, E.viewPrior, F.bookInitial) in finance
    assert (F.revisedBuy, E.interestRevises, F.buyInterest) in finance


def test_mm2_revisions_do_not_erase_original_descriptions(finance):
    assert (F.buyInterest, E.interestTerms, F.bidQuote) in finance
    assert (F.revisedBuy, E.interestTerms, F.newBidQuote) in finance
    assert (F.bookInitial, E.viewInterest, F.buyInterest) in finance


def test_mm2_mutated_market_prevents_false_mechanism_join(finance):
    changed = Graph(); changed += finance
    changed.remove((F.accountBuy, E.tradingMarket, F.bondMarket))
    changed.add((F.accountBuy, E.tradingMarket, F.unrelatedMarket))
    q = '''PREFIX e: <https://w3id.org/effo/> SELECT ?interest WHERE {
      ?interest e:interestTradingAccount ?account ; e:interestMechanism ?mechanism .
      ?account e:tradingMarket ?market . ?mechanism e:mechanismMarket ?market .
      FILTER(?interest = <urn:effo:mm2:financial:buyInterest>) }'''
    assert not list(changed.query(q))


def test_mm2_dealer_quotation_not_promoted_to_book_execution(tbox, finance):
    types = rdfs_types(tbox, finance)
    assert (F.dealerInterest, E.TradingInterestRecord) in types
    assert (F.dealerInterest, E.MarketTransaction) not in types
    assert (F.dealerPanel, E.SettlementActivity) not in types


def test_mm2_quote_and_instruction_are_not_transaction(tbox, finance):
    types = rdfs_types(tbox, finance)
    for item in (F.buyInterest, F.sellInterest, F.revisedBuy, F.bidQuote, F.bookInitial):
        assert (item, E.MarketTransaction) not in types
        assert (item, E.PaymentActivity) not in types


def test_mm2_no_automated_quote_firmness_or_execution(tbox):
    for p in PROPS:
        assert (p, RDFS.range, E.MarketTransaction) not in tbox
        assert (p, RDFS.range, E.EconomicTransaction) not in tbox
        assert (p, RDFS.range, E.PaymentActivity) not in tbox


def test_mm2_competing_model_sources_retained(finance):
    q = '''PREFIX e: <https://w3id.org/effo/> SELECT ?source WHERE {
      <urn:effo:mm2:financial:dealerInterest> e:interestSource ?source }'''
    assert {r.source for r in finance.query(q)} == {F.dealerReportV1}
    assert (F.buyInterest, E.interestSource, F.researchV1) in finance


def test_mm2_positive_subclass_inference_unseen(tbox, novel):
    inferred = rdfs_types(tbox, novel)
    assert (U.proposalOne, E.TradingInterestRecord) in inferred
    assert (U.proposalOne, E.InformationContent) in inferred


def test_mm2_nonfinancial_subject_is_not_forced_into_finance(tbox, novel):
    types = rdfs_types(tbox, novel)
    assert (U.conservationAllocation, E.FinancialInstrument) not in types
    assert (U.habitatMarket, E.Market) not in types  # MM1 import needed separately
    assert (U.proposalOne, E.MarketTransaction) not in types


def test_mm2_mm1_cross_module_reuse(tbox, mm1, novel):
    inferred = rdfs_types(tbox + mm1, novel)
    assert (U.habitatExchange, E.MarketMechanismSpecification) in inferred
    assert (U.habitatMarket, E.Market) in inferred


def test_mm2_unseen_revisions_are_source_distinct(novel):
    assert (U.proposalRevised, E.interestRevises, U.proposalOne) in novel
    assert (U.proposalRevised, E.interestSource, U.paperVersionTwo) in novel
    assert (U.proposalOne, E.interestSource, U.paperVersionOne) in novel


def test_mm2_unknown_model_stays_separate(novel):
    assert (U.otherModel, E.interestModel, U.alternativeModel) in novel
    assert (U.proposalOne, E.interestModel, U.alternativeModel) not in novel


def test_mm2_unseen_kg_serialisation(novel):
    restored = Graph().parse(data=novel.serialize(format='turtle'), format='turtle')
    assert set(restored) == set(novel)


def test_mm2_shacl_warnings_are_non_normative():
    g = parse(REVIEW)
    assert len(list(g.objects(None, SH.select))) == 3
    assert set(g.objects(None, SH.severity)) == {SH.Warning}
    assert not list(g.triples((None, SH.closed, None)))


def test_mm2_review_source_warnings_detect_missing_only():
    g = parse(REVIEW)
    selections = [str(x) for x in g.objects(None, SH.select)]
    assert all('NOT EXISTS' in q for q in selections)
    assert 'absence is not evidence' in (ROOT / REVIEW).read_text().lower()


def test_mm2_optional_pyshacl_review_of_synthetic_incomplete():
    pyshacl = pytest.importorskip('pyshacl')
    data = Graph().parse(data='''@prefix e: <https://w3id.org/effo/> .
      <urn:mm2:unattributed> a e:TradingInterestRecord ; e:interestTerms <urn:terms> .''', format='turtle')
    conforms, report, _ = pyshacl.validate(data, shacl_graph=parse(REVIEW),
                                             inference='none', advanced=True)
    # A Warning-level shape may or may not determine conforms under severity settings;
    # inspect the actual documentary warning rather than treating it as OWL invalidity.
    assert list(report.objects(None, SH.resultSeverity))
    assert SH.Warning in set(report.objects(None, SH.resultSeverity))


def test_mm2_competency_sources_cover_all_eight_books():
    register = json.loads((ROOT / REGISTER).read_text())
    assert register['phase'] == 'MM2'
    assert len(register['sources']) == 10
    for ident in ('HARRIS2003', 'OHARA1995', 'HASBROUCK2007', 'FOUCAULT2013',
                  'LYONS2001', 'CARTEA2015', 'LEHALLE2013', 'DACOROGNA2001',
                  'NAGEL', 'GODFREY'):
        assert ident in register['sources']


def test_mm2_register_references_real_tests():
    register = json.loads((ROOT / REGISTER).read_text())
    tree = ast.parse(Path(__file__).read_text())
    defined = {node.name for node in ast.walk(tree)
               if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
               and node.name.startswith('test_')}
    questions = register['competency_questions']
    assert len(questions) >= 30
    assert all(q['test'] in defined and q['source_ids'] and q['question'] for q in questions)
    assert len({q['id'] for q in questions}) == len(questions)


def test_mm2_import_closure_full_repo_optional():
    try:
        from scripts.inspect_ontology_modules import inventory, plan
    except ImportError:
        pytest.skip('Full-repository import planner unavailable in isolated MM2 package')
    modules = inventory(ROOT)
    order = plan(modules, [str(IRI)])
    assert order[-1]['iri'] == str(IRI)
    assert str(IMPORT) in {entry['iri'] for entry in order}
