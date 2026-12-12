"""D1: foundational derivatives ontology REUSE, not an instrument taxonomy.

The two ABoxes are synthetic documentary examples, not statements about real
markets, contracts, floods, science, or financial performance. Plain SPARQL
returns asserted links; rdfs_types implements ONLY domain/range/subclass type
entailment, not complete OWL 2 DL. A missing triple is NOT evidence of
falsehood under open-world semantics. No new canonical vocabulary is minted.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
D = Namespace('urn:effo:derivatives:d1:contracts:')
N = Namespace('urn:effo:derivatives:d1:unseen:')
SPEC = Path('docs/specifications/domains/derivatives-d1-competencies.json')
MAIN = Path('tests/fixtures/domains/derivatives/d1_contracts_models_and_markets.ttl')
UNSEEN = Path('tests/fixtures/domains/derivatives/d1_unseen_contingent_arrangements.ttl')


def parse(p: Path) -> Graph:
    return Graph().parse(ROOT / p, format='turtle')


def clone(g: Graph) -> Graph:
    c = Graph()
    c += g
    return c


def rows(g: Graph, query: str) -> set[tuple]:
    return {tuple(r) for r in g.query(query)}


def rdfs_types(tbox: Graph, data: Graph) -> set[tuple]:
    """Bounded RDFS domain/range/subclass type consequences only."""
    result = set(data.subject_objects(RDF.type))
    for subject, pred, obj in data:
        result.update((subject, kind) for kind in tbox.objects(pred, RDFS.domain))
        if isinstance(obj, (URIRef, BNode)):
            result.update((obj, kind) for kind in tbox.objects(pred, RDFS.range))
    parents: dict = {}
    for cls, parent in tbox.subject_objects(RDFS.subClassOf):
        parents.setdefault(cls, set()).add(parent)
    queue = list(result)
    while queue:
        subject, cls = queue.pop()
        for parent in parents.get(cls, ()):
            inferred = (subject, parent)
            if inferred not in result:
                result.add(inferred)
                queue.append(inferred)
    return result


@pytest.fixture(scope='module')
def spec() -> dict:
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def schema(spec) -> Graph:
    g = Graph()
    for p in spec['ontology_modules_reused']:
        g += parse(Path(p))
    return g


@pytest.fixture(scope='module')
def main() -> Graph:
    return parse(MAIN)


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return parse(UNSEEN)


FORWARD = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?instrument ?claim ?duty ?holder ?writer WHERE {
  ?instrument a e:DerivativeInstrument ; e:instrumentAgreement ?agreement ; e:instrumentTerms ?terms .
  ?agreement e:agreementClaim ?claim ; e:agreementObligation ?duty .
  ?claim e:correspondingObligation ?duty ; e:rightHolder ?holder ; e:claimCounterparty ?writer .
  ?duty e:obligationTerms ?terms ; e:obligor ?writer .
  ?position e:positionInstrument ?instrument ; e:positionBearer ?holder .
}'''

OPTION = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?option ?right ?duty ?flow ?condition WHERE {
  ?option a e:DerivativeInstrument ; e:instrumentAgreement ?agreement ; e:instrumentTerms ?terms .
  ?agreement e:agreementClaim ?right ; e:agreementObligation ?duty .
  ?right e:correspondingObligation ?duty ; e:rightTerms ?terms .
  ?flow a e:ContingentCashFlow ; e:cashFlowInstrument ?option ;
    e:cashFlowTerms ?terms ; e:cashFlowCondition ?condition .
  ?payoff a e:PayoffSpecification ; e:payoffSubject ?option ;
    e:payoffContractualFlow ?flow ; e:payoffCondition ?condition .
}'''

TWO_MODELS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?instrument ?modelA ?modelB ?valueA ?valueB WHERE {
  ?valueA a e:ValuationRecord ; e:valueSubject ?instrument ;
    e:valuationSpecification ?modelA ; e:valuationPayoff ?payoff .
  ?valueB a e:ValuationRecord ; e:valueSubject ?instrument ;
    e:valuationSpecification ?modelB ; e:valuationPayoff ?payoff .
  ?payoff e:payoffSubject ?instrument .
  ?comparison a e:ModelComparison ; e:comparisonBaseline ?modelA ; e:comparisonTarget ?modelB .
  FILTER(?valueA != ?valueB && ?modelA != ?modelB)
}'''

REPORTS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?report ?claim ?source ?assessment WHERE {
  ?report a e:AssertionRecord ; e:assertsContent ?claim ;
    e:hasProvenance/e:sourceVersion ?source .
  ?assessment a e:EvidenceAssessment ; e:assessmentTarget ?claim ;
    e:hasEvidence/e:evidenceSource ?source .
  ?claim a e:Proposition .
}'''

UNSEEN_RIGHTS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?agreement ?right ?duty ?payoff ?condition WHERE {
  ?agreement a e:EconomicAgreement ; e:agreementClaim ?right ; e:agreementObligation ?duty .
  ?right e:correspondingObligation ?duty .
  ?payoff a e:PayoffSpecification ; e:payoffSubject ?agreement ; e:payoffCondition ?condition .
}'''

SCIENTIFIC = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?model ?claim ?source WHERE {
  ?result a e:ScientificResult ; e:resultSpecification ?model ; e:resultContent ?claim .
  ?report e:assertsContent ?claim ; e:hasProvenance/e:sourceVersion ?source .
  ?review e:assessmentTarget ?claim ; e:hasEvidence/e:evidenceSource ?source .
}'''


# Baseline governance and source-led competency contract.
def test_d1_contract_is_additive_and_open_world(spec):
    assert spec['stage'] == 'D1' and spec['workstream'] == 'derivatives'
    assert spec['new_vocabulary'] == {'classes': [], 'properties': [], 'axioms': []}
    assert 'open-world' in ' '.join(spec['principles'])
    assert len(spec['competency_questions']) >= 36


def test_unique_competencies_with_epistemic_boundaries(spec):
    cq = spec['competency_questions']
    assert len({q['id'] for q in cq}) == len(cq)
    assert all(q['id'].startswith('D1-CQ') and q['question'] and q['epistemic_boundary'] for q in cq)


def test_reference_books_and_solutions_are_identified(spec):
    refs = ' '.join(r['source'] for r in spec['reference_basis'])
    for name in ('Hull', 'McDonald', 'Mazzoni', 'Ross', 'Nagel', 'Godfrey-Smith'):
        assert name in refs
    assert sum('solutions' in r['source'].lower() for r in spec['reference_basis']) >= 2


def test_no_canonical_term_invention_in_instance_graphs(main, unseen, schema):
    # All EFFO IRIs used by D1 ABoxes are pre-existing, independently declared.
    known = set(schema.subjects())
    for g in (main, unseen):
        assert g and len(g) > 50
        for subject, predicate, obj in g:
            for iri in (subject, predicate, obj):
                if isinstance(iri, URIRef) and str(iri).startswith(str(E)):
                    assert iri in known, f'Undeclared canonical term: {iri}'


def test_no_imported_data_fixture(spec, schema):
    for path in (MAIN, UNSEEN):
        assert str(path) not in spec['ontology_modules_reused']
        assert (None, OWL.imports, URIRef(str(ROOT / path))) not in schema


@pytest.mark.parametrize('term,kind', [
    ('DerivativeInstrument', OWL.Class),
    ('ContingentCashFlow', OWL.Class),
    ('DirectedClaim', OWL.Class),
    ('PayoffSpecification', OWL.Class),
    ('ValuationRecord', OWL.Class),
    ('SourceVersion', OWL.Class),
    ('ModelSpecification', OWL.Class),
    ('ModelComparison', OWL.Class),
    ('MarketTradingSpecification', OWL.Class),
    ('ClearingSettlementSpecification', OWL.Class),
])
def test_reused_classes_declared_in_live_schema_mirror(schema, term, kind):
    assert (E[term], RDF.type, kind) in schema


@pytest.mark.parametrize('term', [
    'instrumentAgreement', 'instrumentTerms', 'positionInstrument', 'agreementClaim',
    'correspondingObligation', 'cashFlowCondition', 'cashFlowRelatedPayment',
    'payoffContractualFlow', 'payoffCondition', 'valuationPayoff',
    'valuationSpecification', 'tradingPlan', 'tradingQuotation',
    'clearingInstruction', 'hasProvenance', 'sourceVersion', 'hasEvidence'
])
def test_reused_links_declared_and_not_new(schema, term):
    assert (E[term], RDF.type, OWL.ObjectProperty) in schema


# Positive joins and non-identity of independently identified records.
def test_forward_exact_contract_join(main):
    assert (D.forward, D.receiveCurrencyClaim, D.payCurrency, D.exporter, D.dealer) in rows(main, FORWARD)


def test_forward_separates_agreement_terms_and_instrument(main):
    assert len({D.forward, D.forwardAgreement, D.forwardTerms, D.forwardLong, D.forwardPayoff}) == 5
    assert (D.forward, E.instrumentAgreement, D.forwardAgreement) in main
    assert (D.forward, E.instrumentTerms, D.forwardTerms) in main


def test_forward_has_two_distinct_obligations(main):
    assert set(main.objects(D.forwardAgreement, E.agreementObligation)) == {D.deliverCurrency, D.payCurrency}


def test_long_and_short_positions_do_not_force_value_sign(main):
    assert {D.forwardLong, D.forwardShort} <= set(main.subjects(E.positionInstrument, D.forward))
    assert (D.forwardLong, RDF.type, E.FinancialAssetPosition) not in main
    assert (D.forwardShort, RDF.type, E.FinancialLiabilityPosition) not in main


def test_forward_schedule_is_not_an_executed_payment(main):
    assert (D.promisedDelivery, RDF.type, E.ScheduledCashFlow) in main
    assert not list(main.objects(D.promisedDelivery, E.cashFlowRelatedPayment))


def test_forward_payoff_description_is_not_payment(main):
    assert (D.forwardPayoff, E.payoffContractualFlow, D.promisedDelivery) in main
    assert (D.forwardPayoff, RDF.type, E.PaymentActivity) not in main


def test_option_exact_holder_right_writer_duty_condition(main):
    assert (D.call, D.exerciseRight, D.writerDuty, D.callConditionalFlow, D.inMoneyCondition) in rows(main, OPTION)


def test_holder_and_writer_are_distinct_positions(main):
    assert (D.callHolderPosition, E.positionClaim, D.exerciseRight) in main
    assert (D.callWriterPosition, E.positionObligation, D.writerDuty) in main
    assert D.callHolderPosition != D.callWriterPosition


def test_option_exercise_is_not_recorded_as_activity(main):
    assert (D.inMoneyCondition, RDF.type, E.Proposition) in main
    assert not list(main.subjects(RDF.type, E.SettlementActivity))
    assert not list(main.objects(D.callConditionalFlow, E.cashFlowRelatedPayment))


def test_quote_and_proposed_order_do_not_constitute_trade(main):
    assert (D.optionMarketAccount, E.tradingQuotation, D.quotedCall) in main
    assert (D.optionMarketAccount, E.tradingPlan, D.proposedOrder) in main
    assert not list(main.objects(D.optionMarketAccount, E.tradingTransaction))
    assert (D.quotedCall, RDF.type, E.TransactionPriceRecord) not in main


def test_reported_quote_retains_its_source(main):
    assert (D.optionMarketAccount, E.tradingSource, D.dealerBulletin) in main
    assert (D.quotedCall, E.valueContext, D.quotedMarketContext) in main
    assert (D.quotedCall, E.valueTime, D.observationContext) in main


def test_two_competing_model_valuations_are_retrievable(main):
    assert (D.call, D.binomialModel, D.stochasticModel, D.valuationA, D.valuationB) in rows(main, TWO_MODELS)


def test_model_values_do_not_equal_quote(main):
    assert (D.quotedCall, E.monetaryValue, D.quoteAmount) in main
    assert (D.valuationA, E.monetaryValue, D.modelValueA) in main
    assert (D.valuationB, E.monetaryValue, D.modelValueB) in main
    assert len({D.quoteAmount, D.modelValueA, D.modelValueB}) == 3


def test_model_reports_retain_independent_sources(main):
    got = rows(main, REPORTS)
    assert (D.reportA, D.valuationClaimA, D.modelSource, D.modelReview) in got
    assert (D.reportB, D.valuationClaimB, D.dealerBulletin, D.quoteReview) in got


def test_futures_margin_instruction_not_payment(main):
    assert (D.clearingAccount, E.clearingInstruction, D.marginInstruction) in main
    assert (D.clearingAccount, E.clearingSource, D.marketRulebook) in main
    assert not list(main.objects(D.clearingAccount, E.clearingPayment))


def test_swap_keeps_two_legs_distinct(main):
    flows = set(main.subjects(E.cashFlowInstrument, D.swap))
    assert flows == {D.fixedLeg, D.floatingLeg}
    assert (D.floatingLeg, E.cashFlowCondition, D.referenceRateCondition) in main


def test_actual_swap_payment_is_separately_identified(main):
    assert (D.fixedLeg, E.cashFlowRelatedPayment, D.attestedPriorPayment) in main
    assert (D.attestedPriorPayment, RDF.type, E.PaymentActivity) in main
    assert not list(main.objects(D.floatingLeg, E.cashFlowRelatedPayment))


# Positive bounded RDFS entailments; no claim of full OWL 2 DL inference.
@pytest.mark.parametrize('individual,category', [
    (D.forward, E.FinancialInstrument),
    (D.call, E.FinancialInstrument),
    (D.futures, E.FinancialInstrument),
    (D.swap, E.FinancialInstrument),
    (D.callConditionalFlow, E.ContractualCashFlow),
    (D.fixedLeg, E.ContractualCashFlow),
    (D.quotedCall, E.PriceRecord),
    (D.quotedCall, E.MonetaryValueRecord),
    (D.valuationA, E.EconomicValueRecord),
    (D.forwardPayoff, E.InformationContent),
    (D.modelReview, E.Entity),
    (D.attestedPriorPayment, E.Occurrence),
])
def test_positive_rdfs_inferences(schema, main, individual, category):
    assert (individual, category) in rdfs_types(schema, main)


def test_sparse_data_domain_range_reasoning(schema):
    small = Graph()
    small.add((D.newInstrument, E.instrumentAgreement, D.newAgreement))
    small.add((D.newClaim, E.correspondingObligation, D.newObligation))
    closure = rdfs_types(schema, small)
    assert (D.newInstrument, E.FinancialInstrument) in closure
    assert (D.newAgreement, E.EconomicAgreement) in closure
    assert (D.newClaim, E.DirectedClaim) in closure
    assert (D.newObligation, E.EconomicObligation) in closure
    assert (D.newAgreement, E.PaymentActivity) not in closure


@pytest.mark.parametrize('individual,forbidden', [
    (D.promisedDelivery, E.PaymentActivity),
    (D.callConditionalFlow, E.PaymentActivity),
    (D.quotedCall, E.TransactionPriceRecord),
    (D.proposedOrder, E.MarketTransaction),
    (D.marginInstruction, E.PaymentActivity),
    (D.callPayoff, E.Occurrence),
    (D.forwardLong, E.FinancialAssetPosition),
    (D.forwardShort, E.FinancialLiabilityPosition),
])
def test_rdfs_does_not_derive_unsupported_positive_class(schema, main, individual, forbidden):
    # Open-world: this only tests lack of entailment in the bounded fragment.
    assert (individual, forbidden) not in rdfs_types(schema, main)


# Deliberate edge corruption tests, not accidental truth/falsity assumptions.
def test_wrong_forward_obligation_does_not_join(main):
    altered = clone(main)
    altered.remove((D.receiveCurrencyClaim, E.correspondingObligation, D.payCurrency))
    altered.add((D.receiveCurrencyClaim, E.correspondingObligation, D.unrelatedDuty))
    assert not any(row[0] == D.forward for row in rows(altered, FORWARD))


def test_wrong_option_exercise_condition_breaks_exact_join(main):
    altered = clone(main)
    altered.remove((D.callPayoff, E.payoffCondition, D.inMoneyCondition))
    altered.add((D.callPayoff, E.payoffCondition, D.unrelatedCondition))
    assert not rows(altered, OPTION)


def test_wrong_value_payoff_subject_breaks_exact_model_join(main):
    altered = clone(main)
    altered.remove((D.callPayoff, E.payoffSubject, D.call))
    altered.add((D.callPayoff, E.payoffSubject, D.anotherInstrument))
    assert not rows(altered, TWO_MODELS)


def test_wrong_model_compare_target_breaks_join(main):
    altered = clone(main)
    altered.remove((D.modelCompare, E.comparisonTarget, D.stochasticModel))
    altered.add((D.modelCompare, E.comparisonTarget, D.unrelatedModel))
    assert not rows(altered, TWO_MODELS)


def test_wrong_provenance_source_does_not_match_evidence(main):
    altered = clone(main)
    altered.remove((D.provenanceA, E.sourceVersion, D.modelSource))
    altered.add((D.provenanceA, E.sourceVersion, D.unrelatedSource))
    assert not any(x[0] == D.reportA for x in rows(altered, REPORTS))
    assert any(x[0] == D.reportB for x in rows(altered, REPORTS))


def test_wrong_evidence_source_does_not_match_assertion(main):
    altered = clone(main)
    altered.remove((D.dealerEvidence, E.evidenceSource, D.dealerBulletin))
    altered.add((D.dealerEvidence, E.evidenceSource, D.modelSource))
    assert not any(x[0] == D.reportB for x in rows(altered, REPORTS))


def test_unrelated_futures_margin_does_not_become_swap_payment(main):
    assert D.marginInstruction != D.attestedPriorPayment
    assert not list(main.objects(D.marginInstruction, E.paymentRelatedObligation))


# Unseen cases: reuse the ontology without making everything financial.
def test_unseen_wetland_contract_join(unseen):
    assert (N.waterAccessAgreement, N.conditionalAccessRight, N.restorationDuty,
            N.waterAccessPayoff, N.waterThresholdCondition) in rows(unseen, UNSEEN_RIGHTS)


def test_unseen_scientific_reports_join_by_exact_source(unseen):
    assert (N.riverModelA, N.riverClaimA, N.wetlandPaperA) in rows(unseen, SCIENTIFIC)
    assert (N.riverModelB, N.riverClaimB, N.wetlandPaperB) in rows(unseen, SCIENTIFIC)
    assert len(rows(unseen, SCIENTIFIC)) == 2


def test_unseen_models_not_merged(unseen):
    assert (N.wetlandCompare, E.comparisonBaseline, N.riverModelA) in unseen
    assert (N.wetlandCompare, E.comparisonTarget, N.riverModelB) in unseen
    assert N.riverClaimA != N.riverClaimB


def test_unseen_information_capacity_uses_existing_rights(unseen):
    assert (N.computeAgreement, E.agreementClaim, N.computeUseRight) in unseen
    assert (N.computePayoff, E.payoffCondition, N.computeCondition) in unseen
    assert (N.computePayoff, E.payoffSubject, N.computeAgreement) in unseen


def test_unseen_rainfall_product_uses_existing_derivative_class(unseen, schema):
    assert (N.rainfallIndexedFinancialProduct, E.FinancialInstrument) in rdfs_types(schema, unseen)
    assert (N.rainfallContingentFlow, E.ContractualCashFlow) in rdfs_types(schema, unseen)
    assert (N.rainfallPayoff, E.payoffSubject, N.rainfallIndexedFinancialProduct) in unseen


@pytest.mark.parametrize('individual', [
    N.waterAccessAgreement, N.conditionalAccessRight, N.restorationDuty,
    N.computeAgreement, N.computeUseRight, N.waterAccessPayoff,
])
def test_unseen_nonfinance_does_not_infer_financial_instrument(schema, unseen, individual):
    assert (individual, E.FinancialInstrument) not in rdfs_types(schema, unseen)
    assert (individual, E.DerivativeInstrument) not in rdfs_types(schema, unseen)


@pytest.mark.parametrize('individual', [
    N.riverClaimA, N.riverClaimB, N.wetlandReportA, N.wetlandReportB,
    N.waterAccessPayoff, N.proposedRelease,
])
def test_unseen_proposals_and_reports_not_actual_events(schema, unseen, individual):
    assert (individual, E.Occurrence) not in rdfs_types(schema, unseen)
    assert (individual, E.PaymentActivity) not in rdfs_types(schema, unseen)


def test_unseen_wrong_source_mutation_is_detected(unseen):
    altered = clone(unseen)
    altered.remove((N.wetlandProvenanceA, E.sourceVersion, N.wetlandPaperA))
    altered.add((N.wetlandProvenanceA, E.sourceVersion, N.wetlandPaperB))
    result = rows(altered, SCIENTIFIC)
    assert (N.riverModelA, N.riverClaimA, N.wetlandPaperA) not in result
    assert (N.riverModelB, N.riverClaimB, N.wetlandPaperB) in result


def test_no_auto_true_theories_trades_exercise_payments(schema, main, unseen):
    closure_main = rdfs_types(schema, main)
    closure_unseen = rdfs_types(schema, unseen)
    for item in (D.valuationA, D.modelCompare, D.callPayoff, D.reportA):
        assert (item, E.MarketTransaction) not in closure_main
    for item in (N.wetlandResultA, N.riverClaimA, N.waterAccessPayoff):
        assert (item, E.PaymentActivity) not in closure_unseen
    # The only actual PaymentActivity explicitly represented is the prior swap payment.
    assert set(main.subjects(RDF.type, E.PaymentActivity)) == {D.attestedPriorPayment}
    assert not list(unseen.subjects(RDF.type, E.PaymentActivity))
