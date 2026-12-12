"""FIC3: open-world term-structure grouping, not a closed pricing or rate taxonomy.

Fixtures are invented data. RDFS closure is limited to domain, range and
subclass typing; explicit SPARQL retrieval does not prove OWL 2 DL inference,
causality, market execution, source trustworthiness or model adequacy.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fic3:finance:')
U = Namespace('urn:effo:fic3:unseen:')
R = Namespace('urn:effo:fic3:review:')
FIC1 = Namespace('urn:effo:fic1:bond:')
FIC2 = Namespace('urn:effo:fic2:finance:')
MODULE = Path('ontology/domains/fixed-income-credit/interest-rate-term-structures.ttl')
SHAPES = Path('constraints/domains/fixed-income-credit/interest-rate-term-structures-review.ttl')
SPEC = Path('docs/specifications/domains/fixed-income-credit-fic3-competencies.json')
FINANCE = Path('tests/fixtures/domains/fixed-income-credit/fic3_term_structure_research.ttl')
UNSEEN = Path('tests/fixtures/domains/fixed-income-credit/fic3_unseen_temporal_structures.ttl')
ONTOLOGY_IRI = URIRef('https://w3id.org/effo/ontology/domains/fixed-income-credit/interest-rate-term-structures')


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def duplicate(g: Graph) -> Graph:
    c = Graph()
    c += g
    return c


def rows(g: Graph, q: str) -> set[tuple]:
    return {tuple(r) for r in g.query(q)}


def rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """Bounded RDFS domain/range/subclass closure; not full OWL reasoning."""
    types = set(data.subject_objects(RDF.type))
    for s, p, o in data:
        types |= {(s, c) for c in schema.objects(p, RDFS.domain)}
        if isinstance(o, (URIRef, BNode)):
            types |= {(o, c) for c in schema.objects(p, RDFS.range)}
    parents: dict = {}
    for cls, parent in schema.subject_objects(RDFS.subClassOf):
        parents.setdefault(cls, set()).add(parent)
    pending = list(types)
    while pending:
        node, cls = pending.pop()
        for parent in parents.get(cls, ()):
            t = (node, parent)
            if t not in types:
                types.add(t)
                pending.append(t)
    return types


FULL_POINTS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?curve ?subject ?point ?origin ?target ?representation ?kind ?source WHERE {
  ?curve a e:TermStructureSpecification ; e:termStructureSubject ?subject ;
         e:termStructurePoint ?point ; e:termStructureSource ?source .
  ?point e:intertemporalOrigin ?origin ; e:intertemporalTarget ?target ;
         e:intertemporalRepresentation ?representation ;
         e:intertemporalInformationBasis ?source .
  ?representation e:quantityKind ?kind ; e:quantityNumber ?value ; e:quantityUnit ?unit .
}'''
MODEL_VALUATION = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?valuation ?curve ?model ?subject WHERE {
  ?valuation a e:ValuationRecord ; e:valuationSpecification ?model ; e:valueSubject ?subject .
  ?curve e:termStructureSubject ?subject ; e:termStructureModel ?model .
}'''
EXACT_RATE_POINT = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?point ?value WHERE {
  <urn:effo:fic3:finance:marketCurve> e:termStructurePoint ?point .
  ?point e:intertemporalTarget <urn:effo:fic3:finance:yearTwo> ;
         e:intertemporalRepresentation ?value ;
         e:intertemporalInformationBasis <urn:effo:fic3:finance:marketSource> .
  ?value e:quantityKind <urn:effo:fic3:finance:benchmarkRateKind> .
}'''
MODEL_POINTS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?model ?curve ?point ?source WHERE {
  ?curve e:termStructureModel ?model ; e:termStructurePoint ?point ;
         e:termStructureSource ?source .
  ?point e:intertemporalInformationBasis ?source .
}'''
ASSERTIONS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?report ?content ?source WHERE {
  ?report a e:AssertionRecord ; e:assertsContent ?content ;
          e:hasProvenance/e:sourceVersion ?source .
}'''


@pytest.fixture(scope='module')
def spec():
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def schema(spec):
    g = Graph()
    for p in [*spec['reused_ontology'], str(MODULE)]:
        g += load(Path(p))
    return g


@pytest.fixture(scope='module')
def finance():
    return load(FINANCE)


@pytest.fixture(scope='module')
def unseen():
    return load(UNSEEN)


def shape_queries():
    g = load(SHAPES)
    shape = R.TermStructureReviewShape
    assert (shape, SH.targetClass, R.ReadyForTermStructureReview) in g
    return [q for sparql in g.objects(shape, SH.sparql) for q in g.objects(sparql, SH.select)]


def review_violations(g):
    # Raw SPARQL checks the selected documentary requirements, not actual SHACL conformance.
    return [{t[0] for t in rows(g, str(q).replace('$this', '?this'))} for q in shape_queries()]


def without(g, triple):
    x = duplicate(g)
    x.remove(triple)
    return x


def retarget(g, s, predicate, old, new):
    x = without(g, (s, predicate, old))
    x.add((s, predicate, new))
    return x


def test_spec_metadata_and_reuse(spec):
    assert spec['stage'] == 'FIC3'
    assert spec['workstream'] == 'fixed-income-credit'
    assert spec['baseline_commit'].startswith('aec9cf6e')
    assert spec['replaces_existing_files'] is False
    assert spec['module'] == str(MODULE)
    assert spec['optional_review'] == str(SHAPES)
    assert len(spec['competencies']) == 30
    assert len({c['id'] for c in spec['competencies']}) == 30
    assert all(c['question'] and c['boundary'] for c in spec['competencies'])
    assert len(spec['reference_basis']) >= 7
    assert set(spec['policy'].split('; ')) >= {'open-world', 'theory-neutral', 'source-qualified', 'cross-domain'}
    assert spec['new_vocabulary'] == {
        'classes': ['TermStructureSpecification'],
        'properties': ['termStructureSubject','termStructurePoint','termStructureContext',
                       'termStructureSource','termStructureModel']}
    for rel in [str(MODULE),str(SHAPES),*spec['fixtures'],*spec['reused_ontology'],*spec['reused_fixtures']]:
        path = Path(rel)
        assert not path.is_absolute() and '..' not in path.parts
        assert (ROOT / path).is_file(), rel


@pytest.mark.parametrize('boundary', [
    'risk_neutral_measure','universal_no_arbitrage','market_completeness',
    'single_curve_market','curve_continuity_or_monotonicity','curve_point_completeness',
    'discount_factor_uniqueness','automatic_rate_to_factor_conversion',
    'automatic_spot_to_forward_conversion','valuation_is_observed_price',
    'rate_quote_is_trade','cash_flow_is_payment','model_prediction_is_outcome',
    'model_assumptions_are_true','source_report_is_truth',
    'nonfinancial_structure_is_financial_instrument','RDFS_is_full_OWL_DL',
])
def test_non_entailment_policy_is_documented(spec, boundary):
    assert boundary in spec['not_established']


def test_module_reuses_intertemporal_relations_and_fic2(spec):
    g = load(MODULE)
    assert (ONTOLOGY_IRI, RDF.type, OWL.Ontology) in g
    assert set(g.objects(ONTOLOGY_IRI, OWL.imports)) == {URIRef(x) for x in spec['imports']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.TermStructureSpecification}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == {
        E[x] for x in spec['new_vocabulary']['properties']}
    assert set(g.objects(E.TermStructureSpecification, RDFS.subClassOf)) == {E.InformationContent}
    assert set(g.objects(E.TermStructureSpecification, OWL.disjointWith)) == {E.Occurrence}
    expected_ranges = {
        E.termStructureSubject:E.Entity,E.termStructurePoint:E.IntertemporalRelationSpecification,
        E.termStructureContext:E.Context,E.termStructureSource:E.SourceVersion,
        E.termStructureModel:E.ModelSpecification,
    }
    for prop, target in expected_ranges.items():
        assert set(g.objects(prop, RDFS.domain)) == {E.TermStructureSpecification}
        assert set(g.objects(prop, RDFS.range)) == {target}
        assert (prop, RDFS.label, None) in g
        assert (prop, RDFS.comment, None) in g
    assert list(g.objects(ONTOLOGY_IRI, OWL.versionIRI))
    assert (E.TermStructureSpecification, RDFS.label, None) in g
    assert (E.TermStructureSpecification, RDFS.comment, None) in g


def test_no_restrictive_owl_axioms_beyond_epistemic_occurrence_separation():
    g = load(MODULE)
    for p in (OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs,
              OWL.propertyChainAxiom, OWL.hasKey, OWL.minCardinality,
              OWL.maxCardinality, OWL.cardinality, OWL.oneOf):
        assert not list(g.triples((None, p, None))), p
    for cls in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,
                OWL.Restriction,OWL.TransitiveProperty,OWL.SymmetricProperty):
        assert not list(g.subjects(RDF.type, cls)), cls
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))
    assert set(g.subject_objects(OWL.disjointWith)) == {(E.TermStructureSpecification,E.Occurrence)}


def test_reused_declarations_not_duplicated(spec):
    names = [E.TermStructureSpecification] + [E[x] for x in spec['new_vocabulary']['properties']]
    for rel in spec['reused_ontology']:
        g = load(Path(rel))
        for iri in names:
            assert not list(g.objects(iri,RDF.type)), (rel,iri)


@pytest.mark.parametrize('point,origin,target,content', [
    (F.rateYearOne,F.valuationDate,F.yearOne,F.rateValueOne),
    (F.rateYearTwo,F.valuationDate,F.yearTwo,F.rateValueTwo),
    (F.dfYearOne,F.valuationDate,F.yearOne,F.dfValueOne),
    (F.dfYearTwo,F.valuationDate,F.yearTwo,F.dfValueTwo),
    (F.alternativeDF,F.valuationDate,F.yearTwo,F.alternativeValue),
])
def test_finance_points_explicitly_identified(finance, point, origin, target, content):
    assert (point,E.intertemporalOrigin,origin) in finance
    assert (point,E.intertemporalTarget,target) in finance
    assert (point,E.intertemporalRepresentation,content) in finance
    assert (content,RDF.type,E.QuantityValue) in finance


@pytest.mark.parametrize('curve,expected', [
    (F.marketCurve,{F.rateYearOne,F.rateYearTwo}),
    (F.discountCurve,{F.dfYearOne,F.dfYearTwo}),
    (F.alternativeCurve,{F.alternativeDF}),
    (F.incompleteCurve,set()),
])
def test_curve_membership_is_explicit_not_inferred(finance,curve,expected):
    assert set(finance.objects(curve,E.termStructurePoint)) == expected


def test_finance_exact_contextual_curve_point_join(finance):
    points = rows(finance,FULL_POINTS)
    assert len(points) == 5
    assert {p[2] for p in points} == {F.rateYearOne,F.rateYearTwo,F.dfYearOne,
                                    F.dfYearTwo,F.alternativeDF}
    assert {p[0] for p in points} == {F.marketCurve,F.discountCurve,F.alternativeCurve}
    assert all(p[1] == F.bond for p in points)
    assert all(p[3] == F.valuationDate for p in points)
    assert {(p[2],p[7]) for p in points} == {
        (F.rateYearOne,F.marketSource),(F.rateYearTwo,F.marketSource),
        (F.dfYearOne,F.modelSource),(F.dfYearTwo,F.modelSource),
        (F.alternativeDF,F.alternativeSource)}


def test_no_model_assigned_to_raw_market_curve(finance):
    assert not list(finance.objects(F.marketCurve,E.termStructureModel))
    assert rows(finance,MODEL_VALUATION) == {
        (F.discountValuation,F.discountCurve,F.discountModel,F.bond)}
    assert set(finance.objects(F.alternativeCurve,E.termStructureModel)) == {F.alternativeModel}


def test_explicit_zero_rate_point_and_maturity(finance):
    assert rows(finance,EXACT_RATE_POINT) == {(F.rateYearTwo,F.rateValueTwo)}
    assert (F.rateValueTwo,E.quantityKind,F.benchmarkRateKind) in finance
    assert (F.dfValueTwo,E.quantityKind,F.discountFactorKind) in finance


def test_terms_are_not_quantities_and_model_not_price(finance):
    assert set(finance.objects(F.coupon,E.cashFlowDue)) == {F.yearTwo}
    assert set(finance.objects(F.discountValuation,E.valuationSpecification)) == {F.discountModel}
    assert (F.discountValuation,RDF.type,E.ValuationRecord) in finance
    assert (F.quote,RDF.type,E.QuotedPriceRecord) in finance
    assert not list(finance.subjects(RDF.type,E.TransactionPriceRecord))
    assert not list(finance.subjects(RDF.type,E.MarketTransaction))
    assert not list(finance.subjects(RDF.type,E.PaymentActivity))
    assert not list(finance.subjects(RDF.type,E.FinancialLossEvent))


def test_report_provenance_retained(finance):
    assert rows(finance,ASSERTIONS) == {
        (F.marketReport,F.marketClaim,F.marketSource),
        (F.modelReport,F.modelClaim,F.modelSource)}
    assert set(finance.objects(F.assumptionRole,E.roleContext)) == {F.discountModel}
    assert set(finance.objects(F.assumptionRole,E.scientificRole)) == {E.AssumptionRole}


def test_bounded_rdfs_infers_information_but_no_trade(schema,finance):
    types = rdfs_types(schema,finance)
    for curve in (F.marketCurve,F.discountCurve,F.alternativeCurve,F.incompleteCurve):
        assert (curve,E.TermStructureSpecification) in types
        assert (curve,E.InformationContent) in types
        assert (curve,E.Occurrence) not in types
        assert (curve,E.MarketTransaction) not in types
    for point in (F.rateYearOne,F.rateYearTwo,F.dfYearOne,F.dfYearTwo,F.alternativeDF):
        assert (point,E.IntertemporalRelationSpecification) in types
        assert (point,E.InformationContent) in types
        assert (point,E.PaymentActivity) not in types
    assert (F.bond,E.FinancialInstrument) in types


def test_domain_range_infers_types_without_specialised_rate_class(schema):
    g = Graph()
    g.add((F.unknownCurve,E.termStructurePoint,F.unknownPoint))
    g.add((F.unknownCurve,E.termStructureModel,F.unknownModel))
    types = rdfs_types(schema,g)
    assert (F.unknownCurve,E.TermStructureSpecification) in types
    assert (F.unknownCurve,E.InformationContent) in types
    assert (F.unknownPoint,E.IntertemporalRelationSpecification) in types
    assert (F.unknownModel,E.ModelSpecification) in types
    for bad in (E.BondInstrument,E.Market,E.PaymentActivity,E.TransactionPriceRecord,E.FinancialRiskEstimate):
        assert (F.unknownCurve,bad) not in types
    assert (F.unknownPoint,E.ScheduledCashFlow) not in types


@pytest.mark.parametrize('curve,point', [
    (F.marketCurve,F.rateYearOne),(F.marketCurve,F.rateYearTwo),
    (F.discountCurve,F.dfYearOne),(F.discountCurve,F.dfYearTwo),
    (F.alternativeCurve,F.alternativeDF),
])
def test_removing_point_membership_breaks_one_exact_join(finance,curve,point):
    g = without(finance,(curve,E.termStructurePoint,point))
    assert point not in {r[2] for r in rows(g,FULL_POINTS)}
    assert len(rows(g,FULL_POINTS)) == 4


@pytest.mark.parametrize('point,source', [
    (F.rateYearOne,F.marketSource),(F.rateYearTwo,F.marketSource),
    (F.dfYearOne,F.modelSource),(F.dfYearTwo,F.modelSource),
    (F.alternativeDF,F.alternativeSource),
])
def test_changing_point_source_breaks_matching_record(finance,point,source):
    g = retarget(finance,point,E.intertemporalInformationBasis,source,F.unrelatedSource)
    assert point not in {r[2] for r in rows(g,FULL_POINTS)}
    assert len(rows(g,FULL_POINTS)) == 4
    assert len(rows(finance,FULL_POINTS)) == 5


def test_changing_curve_source_breaks_only_its_own_join(finance):
    g = retarget(finance,F.marketCurve,E.termStructureSource,F.marketSource,F.unrelatedSource)
    assert {r[2] for r in rows(g,FULL_POINTS)} == {F.dfYearOne,F.dfYearTwo,F.alternativeDF}


def test_changing_target_changes_only_tenor_query(finance):
    g = retarget(finance,F.rateYearTwo,E.intertemporalTarget,F.yearTwo,F.yearOne)
    assert rows(g,EXACT_RATE_POINT) == set()
    assert len(rows(g,FULL_POINTS)) == 5


def test_changing_quantity_kind_changes_kind_sensitive_retrieval(finance):
    g = retarget(finance,F.rateValueTwo,E.quantityKind,F.benchmarkRateKind,F.discountFactorKind)
    assert rows(g,EXACT_RATE_POINT) == set()
    assert len(rows(g,FULL_POINTS)) == 5


def test_replacing_valuation_model_breaks_join_without_altering_curve(finance):
    g = retarget(finance,F.discountValuation,E.valuationSpecification,F.discountModel,F.unrelatedModel)
    assert rows(g,MODEL_VALUATION) == set()
    assert len(rows(g,FULL_POINTS)) == 5


def test_reports_from_different_sources_are_not_merged(finance):
    g = retarget(finance,F.marketTrail,E.sourceVersion,F.marketSource,F.alternativeSource)
    assert (F.marketReport,F.marketClaim,F.alternativeSource) in rows(g,ASSERTIONS)
    assert (F.modelReport,F.modelClaim,F.modelSource) in rows(g,ASSERTIONS)
    assert len(rows(g,FULL_POINTS)) == 5


def test_no_realised_events_asserted_under_any_rate_scenario(finance):
    assert not list(finance.triples((None,E.cashFlowRelatedPayment,None)))
    assert not list(finance.triples((None,E.priceExchangeOccurrence,None)))
    assert not list(finance.triples((None,E.realisedLossEvent,None)))
    assert not list(finance.triples((None,OWL.sameAs,None)))


def test_unseen_curve_is_not_financial_by_default(unseen,schema):
    types = rdfs_types(schema,unseen)
    for c in (U.habitatCurve,U.repaymentCurve,U.unexplainedStructure):
        assert (c,E.TermStructureSpecification) in types
        assert (c,E.InformationContent) in types
        assert (c,E.FinancialInstrument) not in types
        assert (c,E.MarketTransaction) not in types
        assert (c,E.PaymentActivity) not in types
    assert (U.cooperativeDuty,E.EconomicObligation) in types
    assert (U.cooperativeDuty,E.FinancialDebtObligation) not in types
    assert (U.wetland,E.EconomicResource) in types
    assert not list(unseen.subjects(RDF.type,E.BondInstrument))


def test_unseen_ecological_and_cooperative_queries_are_source_qualified(unseen):
    got = rows(unseen,FULL_POINTS)
    assert len(got) == 3
    assert {t[0] for t in got} == {U.habitatCurve,U.repaymentCurve}
    assert {t[2] for t in got} == {U.habitatNear,U.habitatFar,U.cooperativeFuture}
    assert {(t[2],t[7]) for t in got} == {
        (U.habitatNear,U.ecologySource),(U.habitatFar,U.ecologySource),
        (U.cooperativeFuture,U.cooperativeSource)}


def test_unseen_point_can_be_extended_without_schema_update(unseen):
    g = duplicate(unseen)
    assert not list(g.objects(U.unexplainedStructure,E.termStructurePoint))
    g.add((U.unexplainedStructure,E.termStructurePoint,U.newPoint))
    g.add((U.newPoint,E.intertemporalRepresentation,U.newSymbol))
    g.add((U.newSymbol,RDF.type,E.MathematicalSymbol))
    assert set(g.objects(U.unexplainedStructure,E.termStructurePoint)) == {U.newPoint}
    assert not list(g.objects(U.newPoint,E.intertemporalOrigin))


def test_unseen_ecology_is_not_payment_or_credit_inference(unseen,schema):
    types = rdfs_types(schema,unseen)
    assert (U.habitatFar,E.IntertemporalRelationSpecification) in types
    assert (U.habitatIndexFar,E.QuantityValue) in types or (U.habitatIndexFar,E.InformationContent) in types
    for t in (E.FinancialDebtObligation,E.PaymentActivity,E.SettlementActivity,E.FinancialLossEvent):
        assert (U.habitatCurve,t) not in types
    assert not list(unseen.subjects(RDF.type,E.Market))


def test_fic1_reuse_with_new_curve_finance(finance):
    fic1 = load(Path('tests/fixtures/domains/fixed-income-credit/fic1_bond_credit_research.ttl'))
    g = duplicate(fic1)
    g += finance
    g.add((F.crossDomainCurve,RDF.type,E.TermStructureSpecification))
    g.add((F.crossDomainCurve,E.termStructureSubject,FIC1.bond))
    g.add((F.crossDomainCurve,E.termStructurePoint,F.dfYearTwo))
    assert rows(g,'''PREFIX e: <https://w3id.org/effo/>
      SELECT ?valuation ?curve WHERE {
        ?valuation a e:ValuationRecord ; e:valueSubject <urn:effo:fic1:bond:bond> .
        ?curve a e:TermStructureSpecification ; e:termStructureSubject <urn:effo:fic1:bond:bond> ;
               e:termStructurePoint <urn:effo:fic3:finance:dfYearTwo> .
      }''') == {(FIC1.modelValuation,F.crossDomainCurve)}


def test_fic2_reuse_keeps_exact_obligation(finance):
    fic2 = load(Path('tests/fixtures/domains/fixed-income-credit/fic2_debt_cash_flow_obligations.ttl'))
    g = duplicate(fic2)
    g += finance
    g.add((F.crossDomainCurve,RDF.type,E.TermStructureSpecification))
    g.add((F.crossDomainCurve,E.termStructureSubject,FIC2.bond))
    assert rows(g,'''PREFIX e: <https://w3id.org/effo/>
      SELECT ?flow ?obligation ?curve WHERE {
        ?flow e:cashFlowObligation ?obligation ; e:cashFlowInstrument ?instrument .
        ?curve a e:TermStructureSpecification ; e:termStructureSubject ?instrument .
        FILTER (?flow = <urn:effo:fic2:finance:futureCoupon>)
      }''') == {(FIC2.futureCoupon,FIC2.couponDuty,F.crossDomainCurve)}


def test_optional_review_is_not_a_universal_core_shape():
    sh = load(SHAPES)
    shape = R.TermStructureReviewShape
    assert set(sh.objects(shape,SH.targetClass)) == {R.ReadyForTermStructureReview}
    assert not list(sh.triples((shape,SH.targetClass,E.TermStructureSpecification)))
    assert not list(sh.triples((None,SH.targetSubjectsOf,None)))
    assert not list(sh.triples((None,SH.closed,None)))
    assert not list(sh.triples((None,SH.rule,None)))
    assert len(shape_queries()) == 3


def test_review_queries_pass_for_both_positive_fixtures(finance,unseen):
    assert review_violations(finance) == [set(),set(),set()]
    assert review_violations(unseen) == [set(),set(),set()]


@pytest.mark.parametrize('edge,idx', [
    ((F.marketCurve,E.termStructurePoint,F.rateYearOne),0),
    ((F.rateYearOne,E.intertemporalTarget,F.yearOne),1),
    ((F.rateYearOne,E.intertemporalInformationBasis,F.marketSource),2),
])
def test_raw_review_query_detects_targeted_deletions(finance,edge,idx):
    g = without(finance,edge)
    checks = review_violations(g)
    assert F.reviewMarketOne in checks[idx]
    assert len(checks) == 3
    assert F.reviewModelTwo not in set.union(*checks)


def test_review_does_not_reject_unflagged_incomplete_curve(finance):
    assert (F.incompleteCurve,RDF.type,E.TermStructureSpecification) in finance
    assert F.incompleteCurve not in set.union(*review_violations(finance))
    g = without(finance,(F.marketCurve,E.termStructurePoint,F.rateYearTwo))
    assert review_violations(g) == [set(),set(),set()]


def test_review_flags_do_not_create_economic_truth(finance):
    for r in (F.reviewMarketOne,F.reviewModelTwo):
        assert (r,RDF.type,R.ReadyForTermStructureReview) in finance
        assert (r,RDF.type,E.TermStructureSpecification) not in finance
    assert not list(finance.triples((None,E.marketNoArbitrageAssessment,None)))
    assert not list(finance.triples((None,E.marketEfficiencyAssessment,None)))


@pytest.mark.parametrize('fixture', [FINANCE,UNSEEN])
def test_optional_pyshacl_accepts_synthetic_positives(fixture):
    pyshacl = pytest.importorskip('pyshacl')
    ok,_,report = pyshacl.validate(load(fixture),shacl_graph=load(SHAPES),
                                   inference='none',advanced=True)
    assert ok,str(report)


@pytest.mark.parametrize('edge', [
    (F.marketCurve,E.termStructurePoint,F.rateYearOne),
    (F.rateYearOne,E.intertemporalTarget,F.yearOne),
    (F.rateYearOne,E.intertemporalInformationBasis,F.marketSource),
])
def test_optional_pyshacl_rejects_flagged_broken_links(finance,edge):
    pyshacl = pytest.importorskip('pyshacl')
    ok,_,report = pyshacl.validate(without(finance,edge),shacl_graph=load(SHAPES),
                                   inference='none',advanced=True)
    assert not ok,str(report)


def test_no_private_namespace_terms_in_owl_module():
    g = load(MODULE)
    for s,p,o in g:
        assert not str(s).startswith('urn:effo:fic3:')
        assert not str(p).startswith('urn:effo:fic3:')
        assert not str(o).startswith('urn:effo:fic3:')
