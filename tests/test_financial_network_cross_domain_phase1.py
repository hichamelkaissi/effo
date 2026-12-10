"""Financial Networks Phase 1: cross-domain integration without truth promotion.

Local RDFLib executes the policy's actual SHACL-SPARQL SELECTs. Real pySHACL
is mandatory in CI, never skipped or mocked. All numerical cases are theoretical.
"""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, SH, XSD

ROOT = Path(__file__).resolve().parents[1]
N = Namespace('urn:effo:financial-network-competency:phase1:')
X = Namespace('urn:effo:financial-network-phase1-fixture:')
E = Namespace('https://w3id.org/effo/')
SHAPES = 'constraints/profiles/financial-networks/financial-network-cross-domain-phase1.ttl'
FIXTURE = 'tests/fixtures/financial-networks/financial_network_cross_domain_phase1.ttl'
REGISTRY = 'registry/governance/financial-network-cross-domain-phase1.json'
DOC = 'docs/specifications/domains/financial-networks-cross-domain-phase1.md'
SOURCES = 'docs/specifications/domains/financial-networks-source-map-phase1.md'

CASES = {
    N.FinancialNetworkCaseShape: (X.caseBC,),
    N.SettlementScenarioShape: (X.fullReceiptMechanical, X.missedReceiptMechanical, X.strategicHypothesis),
    N.SettlementProfileShape: (X.fourBankFull, X.fourBankFreeze),
    N.LiquidityCommitmentShape: (X.canonicalFacility, X.affineFacility),
}


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def controls(shape):
    g = load(SHAPES)
    result = [(str(g.value(node, SH.message)), str(g.value(node, SH.select)))
              for node in g.objects(shape, SH.sparql)]
    assert len(result) == {N.FinancialNetworkCaseShape: 6,
                           N.SettlementScenarioShape: 5,
                           N.SettlementProfileShape: 3,
                           N.LiquidityCommitmentShape: 2}[shape]
    return result


def hits(graph, shape, subject):
    return [message for message, query in controls(shape)
            if list(graph.query(query, initBindings={'this': subject}))]


def mutation(name):
    g = load(FIXTURE)
    target, shape = X.caseBC, N.FinancialNetworkCaseShape
    if name == 'reversed-creditor':
        g.set((target, N.creditor, X.bankB))
    elif name == 'wrong-obligor':
        g.set((X.obligationBC, E.obligor, X.bankA))
    elif name == 'wrong-claim-counterparty':
        g.set((X.claimBC, E.claimCounterparty, X.bankA))
    elif name == 'reversed-scheduled-flow':
        g.set((X.promisedBtoC, E.cashFlowPayer, X.bankC))
    elif name == 'incoming-obligation-wrong-obligor':
        g.set((X.obligationAB, E.obligor, X.bankC))
    elif name == 'incoming-claim-wrong-holder':
        g.set((X.claimAB, E.rightHolder, X.bankA))
    elif name == 'incoming-flow-reversed':
        g.set((X.promisedAtoB, E.cashFlowPayee, X.bankC))
    elif name == 'game-benchmark-different-model':
        g.set((X.mechanicalBenchmark, E.gtBenchmarkModel, X.fourBankModel))
    elif name == 'journal-unattributed':
        g.remove((X.illustrativeAccountingEntry, E.accEntrySource, None))
    elif name == 'ledger-asserts-real-payment':
        g.add((X.illustrativeAccountingEntry, E.accEntryUnderlyingOccurrence, X.imaginedPayment))
    elif name == 'cashflow-asserts-real-payment':
        g.add((X.promisedBtoC, E.cashFlowRelatedPayment, X.imaginedPayment))
    elif name == 'obligation-same-as-journal':
        g.add((X.obligationBC, OWL.sameAs, X.illustrativeAccountingEntry))
    elif name == 'warrant-promotes-truth':
        g.set((X.unresolvedNetworkWarrant, E.guardianWarrantDisposition,
               Literal('supported', datatype=XSD.string)))
    elif name == 'warrant-evidence-unattributed':
        g.remove((X.paperEvidence, E.evidenceSource, None))
    elif name in ('incoming-exceeds-claim', 'wrong-mechanical-capacity',
                  'strategic-exceeds-capacity', 'strategic-without-rationale',
                  'mechanical-pays-less-than-capacity', 'scenario-source-different',
                  'scenario-asserts-actual-payment', 'scenario-equated-with-reality'):
        shape = N.SettlementScenarioShape
        target = X.strategicHypothesis if name.startswith('strategic-') else X.fullReceiptMechanical
        if name == 'incoming-exceeds-claim':
            g.set((target, N.incomingAssumed, Literal('120', datatype=XSD.decimal)))
        elif name == 'wrong-mechanical-capacity':
            g.set((target, N.maxFeasibleEarlyPayment, Literal('90', datatype=XSD.decimal)))
        elif name == 'strategic-exceeds-capacity':
            g.set((target, N.chosenEarlyPayment, Literal('101', datatype=XSD.decimal)))
        elif name == 'strategic-without-rationale':
            g.remove((target, N.choiceExplanation, None))
        elif name == 'mechanical-pays-less-than-capacity':
            g.set((target, N.chosenEarlyPayment, Literal('80', datatype=XSD.decimal)))
        elif name == 'scenario-source-different':
            g.set((target, N.caseSource, X.liquidityPaper))
        elif name == 'scenario-asserts-actual-payment':
            g.add((target, RDF.type, E.PaymentActivity))
        elif name == 'scenario-equated-with-reality':
            g.add((target, OWL.sameAs, X.imaginedPayment))
    elif name in ('early-accounting-not-balanced', 'terminal-accounting-not-balanced',
                  'freeze-status-without-delay', 'simulated-profile-asserts-loss'):
        shape, target = N.SettlementProfileShape, X.fourBankFreeze
        if name == 'early-accounting-not-balanced':
            g.set((target, N.deferredAtCutoff, Literal('232', datatype=XSD.decimal)))
        elif name == 'terminal-accounting-not-balanced':
            g.set((target, N.terminalPrincipalDefault, Literal('233', datatype=XSD.decimal)))
        elif name == 'freeze-status-without-delay':
            g.set((target, N.deferredAtCutoff, Literal('0', datatype=XSD.decimal)))
        else:
            g.add((target, RDF.type, E.FinancialLossEvent))
    elif name in ('draw-exceeds-commitment', 'facility-asserts-real-payment'):
        shape, target = N.LiquidityCommitmentShape, X.canonicalFacility
        if name == 'draw-exceeds-commitment':
            g.set((target, N.drawnAtFullPayment, Literal('18', datatype=XSD.decimal)))
        else:
            g.add((target, RDF.type, E.PaymentActivity))
    elif name == 'invalid-case-state':
        g.set((target, N.caseStatus, Literal('real-financial-fact', datatype=XSD.string)))
    elif name == 'missing-case-source':
        g.remove((target, N.source, None))
    elif name == 'negative-incoming-amount':
        shape, target = N.SettlementScenarioShape, X.fullReceiptMechanical
        g.set((target, N.incomingAssumed, Literal('-1', datatype=XSD.decimal)))
    elif name == 'invalid-commitment-status':
        shape, target = N.LiquidityCommitmentShape, X.canonicalFacility
        g.set((target, N.scenarioStatus, Literal('verified', datatype=XSD.string)))
    elif name == 'literal-obligation':
        g.set((target, N.obligation, Literal('Bank B owes £100m')))
    else:
        raise AssertionError('Unrecognised Phase 1 adversarial case ' + name)
    return g, shape, target


SPARQL_FAILURES = {
    'reversed-creditor': 'debtor-to-creditor direction',
    'wrong-obligor': 'debtor-to-creditor direction',
    'wrong-claim-counterparty': 'debtor-to-creditor direction',
    'reversed-scheduled-flow': 'debtor-to-creditor direction',
    'incoming-obligation-wrong-obligor': 'upstream incoming claim',
    'incoming-claim-wrong-holder': 'upstream incoming claim',
    'incoming-flow-reversed': 'upstream incoming claim',
    'game-benchmark-different-model': 'same model',
    'journal-unattributed': 'illustrative journal entry',
    'ledger-asserts-real-payment': 'illustrative ledger entries',
    'cashflow-asserts-real-payment': 'illustrative ledger entries',
    'obligation-same-as-journal': 'illustrative ledger entries',
    'warrant-promotes-truth': 'Guardian warrant',
    'warrant-evidence-unattributed': 'Guardian warrant',
    'incoming-exceeds-claim': 'incoming settlement cannot exceed',
    'wrong-mechanical-capacity': 'Mechanical payment capacity',
    'strategic-exceeds-capacity': 'proposed strategic early payment',
    'strategic-without-rationale': 'proposed strategic early payment',
    'mechanical-pays-less-than-capacity': 'proposed strategic early payment',
    'scenario-source-different': 'scenario must use',
    'scenario-asserts-actual-payment': 'Hypothetical payment choices',
    'scenario-equated-with-reality': 'Hypothetical payment choices',
    'early-accounting-not-balanced': 'Early paid plus early deferred',
    'terminal-accounting-not-balanced': 'Early paid plus early deferred',
    'freeze-status-without-delay': 'early freeze',
    'simulated-profile-asserts-loss': 'Model profiles cannot assert',
    'draw-exceeds-commitment': 'committed capacity',
    'facility-asserts-real-payment': 'hypothetical facility outcome',
}
PROPERTY_FAILURES = ('invalid-case-state', 'missing-case-source',
                     'negative-incoming-amount', 'invalid-commitment-status',
                     'literal-obligation')


def test_phase1_uses_only_explicit_opt_in_shapes_and_no_world_generating_rules():
    graph = load(SHAPES)
    assert set(graph.subjects(RDF.type, SH.NodeShape)) == set(CASES)
    for shape in CASES:
        targets = list(graph.objects(shape, SH.targetClass))
        assert len(targets) == 1 and str(targets[0]).startswith(str(N))
    for predicate in (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass,
                      OWL.equivalentProperty, OWL.propertyChainAxiom):
        assert not list(graph.triples((None, predicate, None)))
    assert not list(graph.triples((None, RDF.type, OWL.Class)))
    assert not any(str(s).startswith(str(E)) for s in graph.subjects())


def test_phase1_manifest_fingerprints_and_nonendorsement_contract():
    row = json.loads((ROOT / REGISTRY).read_text(encoding='utf-8'))
    assert row['shapes'] == SHAPES and row['fixture'] == FIXTURE
    assert row['shacl_sparql_control_count'] == sum(len(controls(shape)) for shape in CASES) == 16
    assert row['integration_domains'] == [
        'contractual-rights-and-obligations', 'cash-flows-and-transactions',
        'financial-exposures', 'accounting', 'game-theory', 'epistemic-guardian',
        'network-settlement', 'liquidity-facility-design']
    assert row['opt_in'] is True
    for key in ('historical_ontology_changed', 'automatic_truth_promotion',
                'automatic_default_inference', 'verified_equilibrium_asserted',
                'actual_payment_asserted', 'shacl_triple_generation',
                'source_authenticity_implies_truth', 'release_ready'):
        assert row[key] is False
    for path, digest in row['sha256'].items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
    assert (ROOT / DOC).is_file() and (ROOT / SOURCES).is_file()


def test_all_positive_theoretical_cases_satisfy_direct_sparql():
    g = load(FIXTURE)
    for shape, subjects in CASES.items():
        for subject in subjects:
            assert hits(g, shape, subject) == [], (subject, hits(g, shape, subject))
    assert not list(g.triples((None, E.PaymentActivity, None)))
    assert not list(g.triples((None, OWL.sameAs, None)))
    assert not list(g.subjects(RDF.type, E.PaymentActivity))
    assert not list(g.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(g.subjects(RDF.type, E.RealisedLossRecord))


def test_strategic_delay_and_terminal_default_are_distinct():
    g = load(FIXTURE)
    assert g.value(X.fourBankFreeze, N.paidEarly) == Literal('22', datatype=XSD.decimal)
    assert g.value(X.fourBankFreeze, N.deferredAtCutoff) == Literal('233', datatype=XSD.decimal)
    assert g.value(X.fourBankFreeze, N.terminalPrincipalDefault) == Literal('0', datatype=XSD.decimal)
    assert g.value(X.fourBankFreeze, N.terminalPrincipalSettled) == Literal('255', datatype=XSD.decimal)
    assert g.value(X.fullReceiptMechanical, N.maxFeasibleEarlyPayment) == Literal('100', datatype=XSD.decimal)
    assert g.value(X.missedReceiptMechanical, N.maxFeasibleEarlyPayment) == Literal('80', datatype=XSD.decimal)
    assert g.value(X.strategicHypothesis, N.chosenEarlyPayment) == Literal('0', datatype=XSD.decimal)
    assert g.value(X.strategicHypothesis, N.maxFeasibleEarlyPayment) == Literal('100', datatype=XSD.decimal)
    assert g.value(X.canonicalFacility, N.committedCapacity) == Literal('17', datatype=XSD.decimal)
    assert g.value(X.canonicalFacility, N.drawnAtFullPayment) == Literal('0', datatype=XSD.decimal)


@pytest.mark.parametrize('name,phrase', list(SPARQL_FAILURES.items()))
def test_each_adversarial_mutation_triggers_the_expected_constraint(name, phrase):
    before = load(FIXTURE)
    after, shape, target = mutation(name)
    assert set(before) != set(after), name
    messages = hits(after, shape, target)
    assert any(phrase.lower() in message.lower() for message in messages), (name, messages)


def test_validation_is_non_generative_even_with_all_cross_domain_links():
    g = load(FIXTURE)
    before = set(g)
    for shape, subjects in CASES.items():
        for subject in subjects:
            hits(g, shape, subject)
    assert set(g) == before


def test_all_positive_records_have_required_shacl_properties():
    """Sanity check, not a substitute for mandatory real pySHACL."""
    shape_graph, data = load(SHAPES), load(FIXTURE)
    for shape, subjects in CASES.items():
        for prop in shape_graph.objects(shape, SH.property):
            path = shape_graph.value(prop, SH.path)
            if shape_graph.value(prop, SH.minCount) is not None:
                lower = int(shape_graph.value(prop, SH.minCount))
                for subject in subjects:
                    assert len(list(data.objects(subject, path))) >= lower, (shape, subject, path)
            if shape_graph.value(prop, SH.maxCount) is not None:
                upper = int(shape_graph.value(prop, SH.maxCount))
                for subject in subjects:
                    assert len(list(data.objects(subject, path))) <= upper, (shape, subject, path)


def real_pyshacl(graph):
    from pyshacl import validate  # intentionally required, never importorskip
    conforms, _, report = validate(
        data_graph=graph, shacl_graph=load(SHAPES),
        inference='none', advanced=True, allow_infos=False,
        allow_warnings=False, abort_on_first=False)
    return bool(conforms), str(report)


def test_real_pyshacl_accepts_all_positive_cross_domain_cases():
    passed, report = real_pyshacl(load(FIXTURE))
    assert passed, report


@pytest.mark.parametrize('name', [*SPARQL_FAILURES, *PROPERTY_FAILURES])
def test_real_pyshacl_rejects_every_bad_cross_domain_record(name):
    g, _, _ = mutation(name)
    passed, report = real_pyshacl(g)
    assert not passed, (name, report)
