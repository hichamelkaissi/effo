"""AP1: existing vocabulary contracts and synthetic explicit-RDF competencies.

These are not numerical pricing tests, OWL non-entailment proofs, or complete
SHACL data profiles. The live schema checks resolve local ontology imports.
"""
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
FOUNDATION = str(E['ontology/effo'])
CORE = str(E['ontology/core/economic-financial-core'])
EPISTEMIC = str(E['ontology/epistemic-evaluation'])
EVALUATION = str(E['ontology/domains/statistical-evaluation'])
PREFIX = 'PREFIX e: <https://w3id.org/effo/>\n'


def add(g, subject, **links):
    for p, o in links.items():
        g.add((subject, E[p], o))


def typed(g, node, cls):
    g.add((node, RDF.type, E[cls]))
    return node


def decimal(value):
    return Literal(value, datatype=XSD.decimal)


def quote_and_valuations(subject_class):
    """Same subject, date and currency; different records and value bases."""
    g = Graph()
    n = Namespace('urn:effo:ap1:' + subject_class + ':')
    typed(g, n.asset, subject_class)
    typed(g, n.date, 'TemporalContext')
    for name, cls, value in [('quote', 'QuotedPriceRecord', '100'),
                             ('valuation-a', 'ValuationRecord', '85'),
                             ('valuation-b', 'ValuationRecord', '115')]:
        record = typed(g, n[name], cls)
        basis = typed(g, n[name+'-basis'], 'ValueBasis')
        amount = typed(g, n[name+'-amount'], 'QuantityValue')
        add(g, record, valueSubject=n.asset, valueBasis=basis,
            valueTime=n.date, monetaryValue=amount)
        add(g, amount, quantityKind=E.MonetaryAmount, quantityUnit=E.GBP,
            quantityNumber=decimal(value))
        if cls == 'ValuationRecord':
            method = typed(g, n[name+'-method'], 'AssessmentMethod')
            add(g, record, valuationMethod=method)
    # A report of an exchange is quoted content, not an executed exchange.
    typed(g, n.claim, 'Proposition')
    typed(g, n.expression, 'AtomicContent')
    typed(g, n.designator, 'RelationDesignator')
    add(g, n.designator, predicateIRI=Literal(str(E.priceExchangeOccurrence), datatype=XSD.anyURI),
        predicateMode=E.ObjectMode, direction=E.Forward)
    add(g, n.expression, subjectResource=n.quote, predicateDesignator=n.designator,
        objectResource=n['alleged-exchange'])
    add(g, n.claim, hasExpression=n.expression)
    typed(g, n.report, 'AssertionRecord')
    typed(g, n.provenance, 'ProvenanceRecord')
    typed(g, n.source, 'SourceVersion')
    add(g, n.report, assertsContent=n.claim, stance=E.Affirmed, hasProvenance=n.provenance)
    add(g, n.provenance, sourceVersion=n.source)
    return g, n


def returns_fixture():
    """A forecast and a reported realised return for the same subject/horizon."""
    g = Graph()
    n = Namespace('urn:effo:ap1:return:')
    typed(g, n.asset, 'FinancialInstrument')
    typed(g, n.period, 'TemporalContext')
    typed(g, n.issued, 'TemporalContext')
    typed(g, n.observed, 'TemporalContext')
    typed(g, n['forecast-source'], 'SourceVersion')
    typed(g, n['outcome-source'], 'SourceVersion')
    typed(g, n.forecast, 'EconomicForecastRecord')
    typed(g, n.outcome, 'RealisedOutcomeRecord')
    add(g, n.forecast, expectationSubject=n.asset, expectationPeriod=n.period,
        expectationIssued=n.issued, expectationSource=n['forecast-source'],
        forecastRateFraction=decimal('0.08'))
    add(g, n.outcome, outcomeSubject=n.asset, outcomePeriod=n.period,
        outcomeObserved=n.observed, outcomeSource=n['outcome-source'],
        outcomeRateFraction=decimal('-0.04'))
    return g, n


def model_fixture():
    """Two model scopes, distinct measures, one contested proposition.

    Symbols are local declarations; mathematical objects are not inserted into
    specificationComponent (whose range is InformationContent). The fixture
    deliberately leaves the full mathematical expression unspecified.
    """
    g = Graph()
    n = Namespace('urn:effo:ap1:model:')
    typed(g, n.claim, 'Proposition')
    g.add((n.claim, RDFS.label, Literal('The candidate pricing relation is adequate for the stated task.')))
    typed(g, n.dataset, 'StatisticalDataset')
    typed(g, n.evidence, 'EvidenceItem')
    typed(g, n['common-source'], 'SourceVersion')
    add(g, n.evidence, evidenceSource=n['common-source'])
    typed(g, n.context, 'EpistemicEvaluationContext')
    typed(g, n.criterion, 'InformationContent')
    for suffix, stance, conclusion in [('a', E.Affirmed, E.Supports), ('b', E.Denied, E.Challenges)]:
        def item(name, cls):
            return typed(g, n[name+'-'+suffix], cls)
        spec = item('spec', 'ModelSpecification')
        symbol = item('symbol', 'MathematicalSymbol')
        factor = item('factor', 'RandomVariable')
        measure = item('space', 'ProbabilitySpace')
        assumption = item('assumption', 'Proposition')
        role = item('role', 'ScientificRoleAssignment')
        record = item('record', 'AssertionRecord')
        provenance = item('provenance', 'ProvenanceRecord')
        source = item('source', 'SourceVersion')
        evaluation = item('evaluation', 'StatisticalEvaluation')
        method = item('method', 'AssessmentMethod')
        add(g, spec, specificationComponent=symbol)
        add(g, symbol, symbolScope=spec, symbolGlyph=Literal('m'), denotesMathObject=factor)
        add(g, factor, randomSpace=measure)
        add(g, role, roleContext=spec, roleContent=assumption, scientificRole=E.AssumptionRole)
        add(g, record, assertsContent=n.claim, stance=stance, hasProvenance=provenance)
        add(g, provenance, sourceVersion=source)
        add(g, evaluation, assessmentTarget=spec, assessmentMethod=method,
            assessmentConclusion=conclusion, hasEvidence=n.evidence, epistemicContext=n.context,
            statisticalEvaluationCriterion=n.criterion, statisticalEvaluationDataset=n.dataset,
            statisticalEvaluationCondition=assumption, statisticalEvaluationConclusionRecord=record)
    # An application-local model family can be named without changing EFFO.
    g.add((n['unseen-model'], RDF.type, OWL.Class))
    g.add((n['unseen-model'], RDFS.subClassOf, E.ModelSpecification))
    g.add((n['spec-b'], RDF.type, n['unseen-model']))
    return g, n


@pytest.mark.parametrize('subject_class', ['FinancialInstrument', 'EconomicResource'])
def test_explicit_quote_and_competing_valuations(subject_class):
    g, n = quote_and_valuations(subject_class)
    before = set(g)
    rows = g.query(PREFIX + '''SELECT ?record ?basis ?amount WHERE {
        ?record e:valueSubject ?asset ; e:valueTime ?date ; e:valueBasis ?basis ;
                e:monetaryValue/e:quantityNumber ?amount .
    }''', initBindings={'asset': n.asset, 'date': n.date})
    assert set(map(tuple, rows)) == {
        (n[k], n[k+'-basis'], decimal(v)) for k, v in
        [('quote', '100'), ('valuation-a', '85'), ('valuation-b', '115')]}
    assert (n.quote, RDF.type, E.QuotedPriceRecord) in g
    assert set(g.subjects(RDF.type, E.ValuationRecord)) == {n['valuation-a'], n['valuation-b']}
    assert not list(g.triples((None, OWL.sameAs, None)))
    assert set(g) == before


def test_explicit_report_does_not_materialise_quoted_exchange():
    g, n = quote_and_valuations('FinancialInstrument')
    before = set(g)
    rows = g.query(PREFIX + '''SELECT ?subject ?predicate ?object ?source WHERE {
        ?record e:assertsContent/e:hasExpression ?expression ;
                e:hasProvenance/e:sourceVersion ?source .
        ?expression e:subjectResource ?subject ; e:objectResource ?object ;
                    e:predicateDesignator/e:predicateIRI ?predicate .
    }''', initBindings={'record': n.report})
    assert set(map(tuple, rows)) == {(n.quote,
        Literal(str(E.priceExchangeOccurrence), datatype=XSD.anyURI),
        n['alleged-exchange'], n.source)}
    assert (n.quote, E.priceExchangeOccurrence, n['alleged-exchange']) not in g
    assert (n.quote, RDF.type, E.TransactionPriceRecord) not in g
    assert (n['alleged-exchange'], RDF.type, E.Occurrence) not in g
    assert set(g) == before


def test_explicit_forecast_and_realised_return_keep_horizon_and_source():
    g, n = returns_fixture()
    rows = g.query(PREFIX + '''SELECT ?expected ?realised ?forecastSource ?outcomeSource WHERE {
        ?f e:expectationSubject ?asset ; e:expectationPeriod ?period ;
           e:forecastRateFraction ?expected ; e:expectationSource ?forecastSource .
        ?o e:outcomeSubject ?asset ; e:outcomePeriod ?period ;
           e:outcomeRateFraction ?realised ; e:outcomeSource ?outcomeSource .
    }''')
    assert set(map(tuple, rows)) == {(decimal('0.08'), decimal('-0.04'),
                                      n['forecast-source'], n['outcome-source'])}
    assert (n.forecast, E.expectationIssued, n.issued) in g
    assert (n.outcome, E.outcomeObserved, n.observed) in g
    assert (n.forecast, E.outcomeRateFraction, None) not in g


def test_explicit_model_local_symbols_and_assumptions():
    g, n = model_fixture()
    rows = g.query(PREFIX + '''SELECT ?spec ?symbol ?space ?assumption WHERE {
        ?spec e:specificationComponent ?symbol .
        ?symbol e:symbolScope ?spec ; e:symbolGlyph "m" ;
                e:denotesMathObject/e:randomSpace ?space .
        ?role e:roleContext ?spec ; e:scientificRole e:AssumptionRole ; e:roleContent ?assumption .
    }''')
    assert set(map(tuple, rows)) == {tuple(n[k+'-'+s] for k in
        ('spec', 'symbol', 'space', 'assumption')) for s in ('a', 'b')}
    assert not list(g.triples((None, RDF.type, E.FiniteProbabilitySpace)))
    assert not list(g.triples((None, OWL.sameAs, None)))
    assert (n['unseen-model'], RDFS.subClassOf, E.ModelSpecification) in g


def test_explicit_contested_evaluation_preserves_shared_evidence_and_attribution():
    g, n = model_fixture()
    before = set(g)
    rows = g.query(PREFIX + '''SELECT ?spec ?stance ?conclusion ?source ?evidence WHERE {
        ?evaluation e:assessmentTarget ?spec ; e:assessmentConclusion ?conclusion ;
                    e:hasEvidence ?evidence ; e:statisticalEvaluationConclusionRecord ?record .
        ?record e:assertsContent ?claim ; e:stance ?stance ;
                e:hasProvenance/e:sourceVersion ?source .
    }''', initBindings={'claim': n.claim})
    assert set(map(tuple, rows)) == {
        (n['spec-a'], E.Affirmed, E.Supports, n['source-a'], n.evidence),
        (n['spec-b'], E.Denied, E.Challenges, n['source-b'], n.evidence)}
    assert (n.evidence, E.evidenceSource, n['common-source']) in g
    assert not list(g.triples((None, RDF.type, E.NotExpression)))
    assert not list(g.triples((None, RDF.type, E.ModelApplication)))
    assert set(g) == before


@pytest.fixture(scope='module')
def modules():
    from scripts.inspect_ontology_modules import inventory
    return inventory(ROOT)


def selected_schema(modules, *roots):
    from scripts.inspect_ontology_modules import plan
    entries = plan(modules, roots)
    g = Graph()
    for row in entries:
        g.parse(ROOT / row['path'], format='turtle')
    return entries, g


def assert_fixture_vocabulary(schema, data):
    # Test vocabulary availability, not closed-world data validation.
    for _, p, o in data:
        if str(p).startswith(str(E)):
            assert any((p, RDF.type, kind) in schema for kind in
                       (OWL.ObjectProperty, OWL.DatatypeProperty)), p
        if p == RDF.type and str(o).startswith(str(E)):
            assert (o, RDF.type, OWL.Class) in schema, o


def test_live_core_reuses_prices_valuations_and_returns(modules):
    entries, g = selected_schema(modules, CORE)
    assert all(not any(x in Path(r['path']).parts for x in ('domains', 'extensions', 'profiles'))
               for r in entries)
    for fixture in (quote_and_valuations('FinancialInstrument'),
                    quote_and_valuations('EconomicResource'), returns_fixture()):
        assert_fixture_vocabulary(g, fixture[0])
    for a, b in [('PriceRecord', 'ValuationRecord'),
                 ('QuotedPriceRecord', 'TransactionPriceRecord'),
                 ('EconomicExpectationRecord', 'RealisedOutcomeRecord'),
                 ('ContractualCashFlow', 'PaymentActivity'),
                 ('Market', 'ModelEquilibriumSolution')]:
        assert ((E[a], OWL.disjointWith, E[b]) in g or
                (E[b], OWL.disjointWith, E[a]) in g), (a, b)
    for p, domain, range_ in [('valueSubject', 'EconomicValueRecord', 'Entity'),
                               ('cashFlowCondition', 'ContingentCashFlow', 'Proposition'),
                               ('marketNoArbitrageAssessment', 'Market', 'Proposition'),
                               ('marketEfficiencyAssessment', 'Market', 'Proposition')]:
        assert (E[p], RDFS.domain, E[domain]) in g
        assert (E[p], RDFS.range, E[range_]) in g


def test_live_foundation_reuses_mathematics_without_financial_assumptions(modules):
    entries, g = selected_schema(modules, FOUNDATION)
    assert all(not any(x in Path(r['path']).parts for x in ('core', 'domains', 'extensions', 'profiles'))
               for r in entries)
    for p, domain, range_ in [('symbolScope', 'MathematicalSymbol', 'InformationContent'),
                               ('denotesMathObject', 'MathematicalSymbol', 'MathematicalObject'),
                               ('randomSpace', 'RandomVariable', 'ProbabilitySpace'),
                               ('roleContent', 'ScientificRoleAssignment', 'Proposition'),
                               ('roleContext', 'ScientificRoleAssignment', 'Entity')]:
        assert (E[p], RDFS.domain, E[domain]) in g
        assert (E[p], RDFS.range, E[range_]) in g
    assert (E.FiniteProbabilitySpace, RDFS.subClassOf, E.ProbabilitySpace) in g
    assert (E.FiniteRandomVariable, RDFS.subClassOf, E.RandomVariable) in g


def test_live_evaluation_and_epistemology_remain_optional(modules):
    base, _ = selected_schema(modules, FOUNDATION)
    entries, g = selected_schema(modules, FOUNDATION, EVALUATION, EPISTEMIC)
    assert {r['iri'] for r in entries} == {r['iri'] for r in base} | {EVALUATION, EPISTEMIC}
    assert_fixture_vocabulary(g, model_fixture()[0])
    assert (E.StatisticalEvaluation, RDFS.subClassOf, E.EvidenceAssessment) in g
    assert (E.EvidenceDependenceRecord, RDF.type, OWL.Class) in g
    assert (E.DefeaterAssessment, RDFS.subClassOf, E.EvidenceAssessment) in g
