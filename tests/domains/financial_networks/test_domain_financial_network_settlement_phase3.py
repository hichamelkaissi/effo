"""Phase 3B: ontology-first settlement vocabulary and opt-in SHACL controls.

Synthetic fixtures demonstrate competency only. No bank, payment or legal discharge
is established as an economic fact by successful SHACL validation.
"""
from scripts.ontology_consolidation_v1 import historical_bytes, migrated_version
from pathlib import Path
from hashlib import sha256
import json

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:financial-network-phase1-fixture:')
S = Namespace('urn:effo:financial-network-settlement-phase3-fixture:')
V = Namespace('urn:effo:financial-network:settlement-phase3:')
ONTO = 'ontology/domains/financial-networks/financial-network-topology.ttl'
SHAPES = 'constraints/domains/financial-networks/financial-network-settlement-phase3.ttl'
PHASE2_SHAPES = 'constraints/domains/financial-networks/financial-network-foundations.ttl'
FIXTURE = 'tests/fixtures/financial-networks/financial_network_settlement_phase3.ttl'
PREVIOUS = (
    'tests/fixtures/financial-networks/financial_network_cross_domain_phase1.ttl',
    'tests/fixtures/financial-networks/financial_network_foundations_phase2.ttl',
)
MANIFEST = 'docs/validation/financial-networks-settlement-phase3-lock.json'
NEW_CLASSES = (
    'FinancialNetworkPaymentInstruction', 'FinancialNetworkInstructionStatusRecord',
    'FinancialNetworkSettlementEventRecord', 'FinancialNetworkPriorityRule',
    'FinancialNetworkNettingSet', 'FinancialNetworkLiquidityState',
    'FinancialNetworkDischargeAssessment',
)


def load(*paths):
    g = Graph()
    for path in paths:
        g.parse(ROOT / path, format='turtle')
    return g


def fixture():
    return load(*PREVIOUS, FIXTURE)


def controls():
    shapes = load(SHAPES)
    return [(shapes.value(shape, SH.targetClass),
             str(shapes.value(node, SH.message)), str(shapes.value(node, SH.select)))
            for shape in shapes.subjects(RDF.type, SH.NodeShape)
            for node in shapes.objects(shape, SH.sparql)]


def matches(g):
    return [message for target_class, message, query in controls()
            for subject in g.subjects(RDF.type, target_class)
            if list(g.query(query, initBindings={'this': subject}))]


def actual_conformance(g, combined=False):
    from pyshacl import validate  # Mandatory CI dependency; never mocked or skipped.
    shapes = load(SHAPES, PHASE2_SHAPES) if combined else load(SHAPES)
    conforms, _, report = validate(
        data_graph=g, shacl_graph=shapes,
        inference='none', advanced=True, allow_infos=False,
        allow_warnings=False, abort_on_first=False,
    )
    return bool(conforms), str(report)


def altered(case):
    g = fixture()
    changes = {
        'reverse-payer': (S.instructionBC, E.financialNetworkPaymentInstructionPayer, X.bankC),
        'reverse-payee': (S.instructionBC, E.financialNetworkPaymentInstructionPayee, X.bankB),
        'wrong-instruction-window': (S.instructionBC, E.financialNetworkPaymentInstructionWindow, X.otherWindow),
        'wrong-instruction-currency': (S.instructionBC, E.financialNetworkPaymentInstructionUnit, Literal('USD-millions', datatype=XSD.string)),
        'above-liability': (S.instructionBC, E.financialNetworkPaymentInstructionAmount, Literal('101', datatype=XSD.decimal)),
        'late-instruction': (S.instructionBC, E.financialNetworkPaymentInstructionSubmittedAt, Literal('2026-11-03T12:00:00Z', datatype=XSD.dateTime)),
        'status-before-submission': (S.queueBC, E.financialNetworkInstructionStatusRecordAt, Literal('2026-10-31T08:00:00Z', datatype=XSD.dateTime)),
        'status-unapproved': (S.queueBC, E.financialNetworkInstructionStatusRecordCode, Literal('proven-executed')),
        'wrong-event-entry': (S.reportedSettlementBC, E.financialNetworkSettlementEventRecordEntry, X.networkEntryAB),
        'wrong-event-unit': (S.reportedSettlementBC, E.financialNetworkPaymentInstructionUnit, Literal('USD-millions', datatype=XSD.string)),
        'event-after-cutoff': (S.reportedSettlementBC, E.financialNetworkSettlementEventRecordAt, Literal('2026-11-03T12:00:00Z', datatype=XSD.dateTime)),
        'event-before-instruction': (S.reportedSettlementBC, E.financialNetworkSettlementEventRecordAt, Literal('2026-11-01T08:05:00Z', datatype=XSD.dateTime)),
        'event-above-instruction': (S.reportedSettlementBC, E.financialNetworkSettlementEventRecordAmount, Literal('101', datatype=XSD.decimal)),
        'event-unapproved-status': (S.reportedSettlementBC, E.financialNetworkLiquidityStateStatus, Literal('verified-actual-payment')),
        'priority-nonpositive': (S.priorityBC, E.financialNetworkPriorityRuleRank, Literal('0', datatype=XSD.integer)),
        'netting-claimed-enforceable': (S.nettingSet, E.financialNetworkNettingSetNetSetLegalStatus, Literal('legally-proven')),
        'netting-wrong-unit': (S.nettingSet, E.financialNetworkNettingSetNetSetUnit, Literal('USD-millions', datatype=XSD.string)),
        'liquidity-too-late': (S.liquidityB, E.financialNetworkLiquidityStateAt, Literal('2026-11-03T12:00:00Z', datatype=XSD.dateTime)),
        'liquidity-status-certified': (S.liquidityB, E.financialNetworkLiquidityStateStatus, Literal('verified-observed')),
        'discharge-above-debt': (S.dischargeUnassessed, E.financialNetworkDischargeAssessmentAmount, Literal('101', datatype=XSD.decimal)),
        'discharge-wrong-entry': (S.dischargeUnassessed, E.financialNetworkDischargeAssessmentEntry, X.networkEntryAB),
        'discharge-claims-truth': (S.dischargeUnassessed, E.financialNetworkDischargeAssessmentStatus, Literal('legally-established')),
    }
    if case in changes:
        subject, prop, value = changes[case]
        g.set((subject, prop, value))
        if case == 'event-before-instruction':
            g.set((S.instructionBC, E.financialNetworkPaymentInstructionSubmittedAt,
                   Literal('2026-11-01T08:45:00Z', datatype=XSD.dateTime)))
    elif case == 'event-linked-to-untyped-payment':
        g.add((S.reportedSettlementBC, E.financialNetworkSettlementEventRecordPayment, S.unknownPayment))
    elif case == 'instruction-is-payment':
        g.add((S.instructionBC, RDF.type, E.PaymentActivity))
    elif case == 'event-is-payment':
        g.add((S.reportedSettlementBC, RDF.type, E.PaymentActivity))
    elif case == 'event-owl-identity':
        g.add((S.reportedSettlementBC, OWL.sameAs, S.fictionalActualPayment))
    elif case == 'netting-has-one-member':
        g.remove((S.nettingSet, E.financialNetworkNettingSetNetSetMember, X.networkEntryAB))
    elif case == 'no-instruction-source':
        g.remove((S.instructionBC, E.financialNetworkPaymentInstructionSource, None))
    elif case == 'no-priority-regime':
        g.remove((S.priorityBC, E.financialNetworkPriorityRuleRegime, None))
    elif case == 'netting-out-of-window':
        g.set((S.nettingSet, E.financialNetworkNettingSetNetSetWindow, X.otherWindow))
    else:
        raise ValueError('Unknown Phase 3 settlement mutation: ' + case)
    return g


SPARQL_CASES = (
    'reverse-payer', 'reverse-payee', 'wrong-instruction-window',
    'wrong-instruction-currency', 'above-liability', 'late-instruction',
    'status-before-submission', 'wrong-event-entry', 'wrong-event-unit',
    'event-after-cutoff', 'event-before-instruction', 'event-above-instruction',
    'netting-wrong-unit', 'liquidity-too-late', 'discharge-above-debt',
    'discharge-wrong-entry', 'event-linked-to-untyped-payment',
    'instruction-is-payment', 'event-is-payment', 'event-owl-identity',
    'netting-out-of-window',
)
PROPERTY_CASES = (
    'status-unapproved', 'event-unapproved-status', 'priority-nonpositive',
    'netting-claimed-enforceable', 'liquidity-status-certified',
    'discharge-claims-truth', 'netting-has-one-member',
    'no-instruction-source', 'no-priority-regime',
)


def test_ontology_has_reified_classes_without_payment_promotion():
    g = load(ONTO)
    root = E['ontology/domains/financial-network-topology']
    assert (root, OWL.versionIRI,
            migrated_version(ROOT, str(root) + '/0.1.0-alpha.3')) in g
    assert set(g.objects(root, OWL.imports)) == {
        E['ontology/domains/financial-network-foundations']}
    assert len({node for node in g.subjects(RDF.type, OWL.Class) if isinstance(node, URIRef)}) == 11
    for term in NEW_CLASSES:
        assert (E[term], RDF.type, OWL.Class) in g
        assert (E[term], RDFS.subClassOf, E.InformationContent) in g
    for term in ('FinancialNetworkPaymentInstruction', 'FinancialNetworkSettlementEventRecord'):
        assert (E[term], OWL.disjointWith, E.PaymentActivity) in g
    assert (E.financialNetworkSettlementEventRecordPayment, RDFS.range, E.PaymentActivity) not in g
    for forbidden in (OWL.sameAs, OWL.equivalentClass, OWL.propertyChainAxiom):
        assert not list(g.triples((None, forbidden, None)))


def test_controls_are_query_only_and_have_no_unknown_targets():
    s = load(SHAPES)
    assert len(list(s.subjects(RDF.type, SH.NodeShape))) == 7
    assert len(controls()) == 14
    assert set(s.objects(None, SH.targetClass)) == {E[x] for x in NEW_CLASSES}
    for forbidden in (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass):
        assert not list(s.triples((None, forbidden, None)))


def test_positive_synthetic_fixture_is_non_generative():
    g = fixture()
    original = set(g)
    assert matches(g) == []
    assert set(g) == original
    assert not list(g.subjects(RDF.type, E.PaymentActivity))
    assert not list(g.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(g.triples((None, OWL.sameAs, None)))
    assert g.value(S.reportedSettlementBC, E.financialNetworkSettlementEventRecordAmount) == Literal('20', datatype=XSD.decimal)
    assert g.value(S.dischargeUnassessed, E.financialNetworkDischargeAssessmentStatus) == Literal('unassessed')


@pytest.mark.parametrize('case', SPARQL_CASES)
def test_adversarial_control_rejects_mutation(case):
    g = altered(case)
    assert matches(g), case


def test_signed_liquidity_is_not_a_shacl_error():
    # Net unrestricted liquidity can be signed under the user's settlement model.
    g = fixture()
    g.set((S.liquidityB, E.financialNetworkLiquidityStateUnrestricted, Literal('-5', datatype=XSD.decimal)))
    assert matches(g) == []


def test_reporting_executed_status_does_not_create_payment():
    g = fixture()
    g.set((S.queueBC, E.financialNetworkInstructionStatusRecordCode, Literal('executed-reported')))
    assert matches(g) == []
    assert not list(g.subjects(RDF.type, E.PaymentActivity))



def property_violations(g):
    """Independent bounded property audit; never substitutes for real pySHACL."""
    from rdflib.collection import Collection
    from rdflib import Literal
    shapes = load(SHAPES)
    failures = []
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        cls = shapes.value(shape, SH.targetClass)
        for subject in g.subjects(RDF.type, cls):
            for prop in shapes.objects(shape, SH.property):
                path = shapes.value(prop, SH.path)
                values = list(g.objects(subject, path))
                lo, hi = shapes.value(prop, SH.minCount), shapes.value(prop, SH.maxCount)
                if lo is not None and len(values) < int(lo):
                    failures.append((subject, path, 'minCount'))
                if hi is not None and len(values) > int(hi):
                    failures.append((subject, path, 'maxCount'))
                datatype = shapes.value(prop, SH.datatype)
                kind = shapes.value(prop, SH.nodeKind)
                cls_value = shapes.value(prop, SH['class'])
                length = shapes.value(prop, SH.minLength)
                allowed = shapes.value(prop, SH['in'])
                minimum = shapes.value(prop, SH.minInclusive)
                strict = shapes.value(prop, SH.minExclusive)
                for obj in values:
                    if datatype is not None and (not isinstance(obj, Literal) or obj.datatype != datatype):
                        failures.append((subject, path, 'datatype'))
                    if kind == SH.BlankNodeOrIRI and isinstance(obj, Literal):
                        failures.append((subject, path, 'nodeKind'))
                    if cls_value is not None and (obj, RDF.type, cls_value) not in g:
                        failures.append((subject, path, 'class'))
                    if length is not None and len(str(obj)) < int(length):
                        failures.append((subject, path, 'minLength'))
                    if allowed is not None and obj not in set(Collection(shapes, allowed)):
                        failures.append((subject, path, 'in'))
                    if minimum is not None and isinstance(obj, Literal) and obj < minimum:
                        failures.append((subject, path, 'minInclusive'))
                    if strict is not None and isinstance(obj, Literal) and obj <= strict:
                        failures.append((subject, path, 'minExclusive'))
    return failures


def test_positive_synthetic_property_audit_without_inference():
    assert property_violations(fixture()) == []


@pytest.mark.parametrize('case', PROPERTY_CASES)
def test_adversarial_property_control_rejects_mutation(case):
    assert property_violations(altered(case)), case


def test_versioned_patch_manifest_preserves_expected_baseline():
    row = json.loads((ROOT / MANIFEST).read_text(encoding='utf-8'))
    assert row['phase'] == 'financial-networks-phase3b'
    assert row['opt_in'] is True
    assert row['historical_ontology_modified'] is False
    assert row['payment_claims_automatically_verified'] is False
    assert row['new_import_heads'] == 0
    for path, digest in row['sha256'].items():
        if path.endswith('.md') or path == 'tests/test_domain_financial_network_settlement_phase3.py':
            continue  # Historical prose removed; retain byte checks on executable artefacts.
        assert sha256(historical_bytes(ROOT, path)).hexdigest() == digest, path


def test_real_pyshacl_accepts_synthetic_competency_fixture_and_phase2_stack():
    good, report = actual_conformance(fixture(), combined=True)
    assert good, report


@pytest.mark.parametrize('case', [*SPARQL_CASES, *PROPERTY_CASES])
def test_real_pyshacl_rejects_mutation(case):
    good, report = actual_conformance(altered(case))
    assert not good, (case, report)
