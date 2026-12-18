"""Financial Networks Phase 4: ontology-first EN model/clearing competencies.

Synthetic-only: no observation, source-endorsement, default event or actual
payment is inferred. Real pySHACL is mandatory in CI; no mocks or skips.
"""
from decimal import Decimal
from hashlib import sha256
import json
from scripts.ontology_consolidation_v1 import historical_bytes, migrated_version
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace
from tests.profile_focus import focus_nodes
from rdflib.namespace import RDF, RDFS, OWL, SH, XSD

from scripts.check_financial_network_clearing_phase4 import (
    ENModelInputError, audit_candidate, en_operator, extremal_fixed_points,
)

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:financial-network-phase1-fixture:')
C = Namespace('urn:effo:financial-network-clearing-phase4-fixture:')
MODULE = 'ontology/domains/financial-networks/financial-network-clearing.ttl'
SHAPES = 'constraints/domains/financial-networks/financial-network-clearing.ttl'
FIXTURES = (
    'tests/fixtures/financial-networks/financial_network_cross_domain_phase1.ttl',
    'tests/fixtures/financial-networks/financial_network_foundations_phase2.ttl',
    'tests/fixtures/financial-networks/financial_network_clearing_phase4.ttl',
)
LOCK = 'docs/validation/financial-networks-clearing-phase4-lock.json'
CLASSES = ('FinancialNetworkENModel', 'FinancialNetworkENAssumption',
           'FinancialNetworkENCandidate', 'FinancialNetworkENNodePayment',
           'FinancialNetworkENRelativeWeight', )


def load(*paths):
    graph = Graph()
    for path in paths:
        graph.parse(ROOT / path, format='turtle')
    return graph


def fixture():
    return load(*FIXTURES)


def controls(s=None):
    if s is None:
        s = load(SHAPES)
    return [(shape, str(s.value(node, SH.message)), str(s.value(node, SH.select)))
            for shape in s.subjects(RDF.type, SH.NodeShape)
            for node in s.objects(shape, SH.sparql)]


def hits(g):
    shapes = load(SHAPES)
    return [(str(subject), message)
            for shape, message, select in controls(shapes)
            for subject in focus_nodes(g, shapes, shape)
            if list(g.query(select, initBindings={'this': subject}))]


def real_pyshacl(g):
    from pyshacl import validate  # mandatory, never mocked or skipped
    conforms, _, report = validate(data_graph=g, shacl_graph=load(SHAPES),
                                   inference='none', advanced=True,
                                   allow_infos=False, allow_warnings=False,
                                   abort_on_first=False)
    return bool(conforms), str(report)


def altered(case):
    g = fixture()
    D = lambda v: Literal(v, datatype=XSD.decimal)
    changes = {
        'wrong-model-unit': (C.enFullModel, E.financialNetworkENModelUnit, Literal('USD-millions')),
        'wrong-model-window': (C.enFullModel, E.financialNetworkENModelWindow, X.otherWindow),
        'invalid-assumption-kind': (C.limitedLiability, E.financialNetworkENAssumptionKind, Literal('observational-truth')),
        'wrong-review-status': (C.review, E.financialNetworkENComputationReviewStatus, Literal('proven-economic-truth')),
        'missing-source-review': (C.review, E.numericalReviewSource, None),
        'node-negative-cash': (C.nodeB, E.financialNetworkENNodePaymentPositionOutsideCash, D('-1')),
        'node-wrong-resource-bound': (C.nodeB, E.financialNetworkENNodePaymentPositionProposedPayment, D('101')),
        'node-not-mechanical': (C.nodeB, E.financialNetworkENNodePaymentPositionProposedPayment, D('90')),
        'weight-reverse': (C.weightAB, E.financialNetworkENRelativeWeightDebtor, X.bankB),
        'weight-too-large': (C.weightAB, E.financialNetworkENRelativeWeightValue, D('1.01')),
        'review-missing-method': (C.review, E.numericalReviewMethodDescription, None),
        'candidate-false-status': (C.fullCandidate, E.financialNetworkENCandidateStatus, Literal('verified-equilibrium')),
    }
    if case in changes:
        subj, prop, val = changes[case]
        if val is None:
            g.remove((subj, prop, None))
        else:
            g.set((subj, prop, val))
    elif case == 'missing-node':
        g.remove((C.fullCandidate, E.financialNetworkENCandidatePosition, C.nodeC))
    elif case == 'unlisted-member':
        g.add((C.fullCandidate, E.financialNetworkENCandidatePosition, C.ghostNode))
        g.add((C.ghostNode, RDF.type, E.FinancialNetworkENNodePayment))
        g.add((C.ghostNode, E.financialNetworkENNodePaymentPositionAgent, C.ghostAgent))
        g.add((C.ghostNode, E.financialNetworkENNodePaymentPositionCandidate, C.fullCandidate))
    elif case == 'duplicate-agent':
        g.add((C.fullCandidate, E.financialNetworkENCandidatePosition, C.duplicateNode))
        g.add((C.duplicateNode, E.financialNetworkENNodePaymentPositionAgent, X.bankA))
        g.add((C.duplicateNode, E.financialNetworkENNodePaymentPositionCandidate, C.fullCandidate))
    elif case == 'wrong-position-backlink':
        g.set((C.nodeB, E.financialNetworkENNodePaymentPositionCandidate, C.someOtherCandidate))
    elif case == 'candidate-is-payment':
        g.add((C.fullCandidate, RDF.type, E.PaymentActivity))
    elif case == 'position-is-payment':
        g.add((C.nodeB, RDF.type, E.PaymentActivity))
    elif case == 'candidate-equated-event':
        g.add((C.fullCandidate, OWL.sameAs, C.actualPayment))
    elif case == 'wrong-weight-entry':
        g.set((C.weightAB, E.financialNetworkENRelativeWeightEntry, X.networkEntryBC))
    elif case == 'missing-assumption-link':
        g.remove((C.enFullModel, E.financialNetworkENModelAssumption, C.simultaneous))
    elif case == 'position-negative-proposed':
        g.set((C.nodeA, E.financialNetworkENNodePaymentPositionProposedPayment, D('-1')))
    elif case == 'model-missing-source':
        g.remove((C.enFullModel, E.financialNetworkENModelSource, None))
    else:
        raise ValueError(case)
    return g


SPARQL_CASES = (
    'wrong-model-unit', 'wrong-model-window', 'missing-assumption-link',
    'missing-node', 'unlisted-member', 'duplicate-agent', 'wrong-position-backlink',
    'candidate-is-payment', 'candidate-equated-event', 'node-wrong-resource-bound',
    'node-not-mechanical', 'position-is-payment', 'weight-reverse', 'wrong-weight-entry',
)
PROPERTY_CASES = (
    'invalid-assumption-kind', 'wrong-review-status', 'missing-source-review',
    'node-negative-cash', 'weight-too-large', 'review-missing-method',
    'candidate-false-status', 'position-negative-proposed', 'model-missing-source',
)


def test_new_ontology_is_scoped_and_does_not_promote_reports_to_executed_payments():
    graph = load(MODULE)
    root = E['ontology/domains/financial-network-clearing']
    assert (root, OWL.versionIRI, migrated_version(ROOT, str(E['ontology/domains/financial-network-clearing/0.1.0-alpha.2']))) in graph
    assert list(graph.objects(root, OWL.imports)) == [E['ontology/domains/financial-network-topology']]
    assert len(list(graph.subjects(RDF.type, OWL.Class))) == 5
    for name in CLASSES:
        assert (E[name], RDF.type, OWL.Class) in graph
    assert (E.FinancialNetworkENModel, RDFS.subClassOf, E.ModelSpecification) in graph
    for name in ('FinancialNetworkENCandidate', 'FinancialNetworkENNodePayment'):
        assert (E[name], OWL.disjointWith, E.PaymentActivity) in graph
    for forbidden in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom):
        assert not list(graph.triples((None, forbidden, None)))
    assert (E.financialNetworkENComputationReviewCandidate, RDFS.range, E.PaymentActivity) not in graph


def test_shapes_are_non_generative_and_no_truth_certification():
    s = load(SHAPES)
    assert len(list(s.subjects(RDF.type, SH.NodeShape))) == 6
    assert len(controls()) == 12
    assert set(s.objects(None, SH.targetClass)) == {E[name] for name in CLASSES}
    assert len(set(s.objects(None, SH.target))) == 1
    for forbidden in (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass):
        assert not list(s.triples((None, forbidden, None)))


def test_positive_source_qualified_synthetic_case_and_independent_en_audit():
    g = fixture()
    before = set(g)
    assert hits(g) == []
    assert set(g) == before
    audited = audit_candidate(g, C.fullCandidate)
    assert audited.valid, audited.discrepancies
    assert audited.computed_outgoing[X.bankC] == Decimal('0')
    assert audited.computed_incoming[X.bankB] == Decimal('80')
    assert audited.computed_incoming[X.bankC] == Decimal('100')
    assert not list(g.subjects(RDF.type, E.PaymentActivity))
    assert not list(g.subjects(RDF.type, E.FinancialLossEvent))


def test_shared_numerical_review_roles_preserve_model_specific_candidate_types():
    from owlrl import DeductiveClosure, RDFS_Semantics

    strategic = Namespace('urn:effo:strategic-repayment:phase5:')
    graph = load(
        'ontology/foundations/context.ttl',
        MODULE,
        'ontology/domains/financial-networks/financial-network-strategic-repayment.ttl',
        FIXTURES[-1],
        'tests/fixtures/financial-networks/financial_network_strategic_repayment_phase5.ttl',
    )
    DeductiveClosure(RDFS_Semantics).expand(graph)
    reviews = set(graph.query(
        """
        SELECT ?review ?candidate WHERE {
            ?review a e:NumericalComputationReview ;
                e:numericalReviewCandidate ?candidate ;
                e:numericalReviewSource ?source ;
                e:numericalReviewMethodDescription ?method ;
                e:numericalReviewLimitations ?limitations .
        }
        """,
        initNs={'e': E},
    ))
    assert reviews == {(C.review, C.fullCandidate), (strategic.review, strategic.full)}
    assert (C.fullCandidate, RDF.type, E.FinancialNetworkStrategicCandidate) not in graph
    assert (strategic.full, RDF.type, E.FinancialNetworkENCandidate) not in graph


@pytest.mark.parametrize('case', SPARQL_CASES)
def test_each_adversarial_sparql_case_is_rejected_locally(case):
    assert hits(altered(case)), case


@pytest.mark.parametrize('case', SPARQL_CASES + PROPERTY_CASES)
def test_real_pyshacl_rejects_every_adversarial_case(case):
    conforms, report = real_pyshacl(altered(case))
    assert not conforms, (case, report)


def test_real_pyshacl_positive_case():
    valid, report = real_pyshacl(fixture())
    assert valid, report


def test_independent_audit_rejects_false_incoming_cash_and_outgoing_due():
    for prop, number, expected in ((E.financialNetworkENNodePaymentPositionIncomingComputed, '79', 'Incoming'),
                                   (E.financialNetworkENNodePaymentPositionOutgoingTotal, '101', 'Outgoing')):
        g = fixture()
        g.set((C.nodeB, prop, Literal(number, datatype=XSD.decimal)))
        result = audit_candidate(g, C.fullCandidate)
        assert not result.valid
        assert any(expected in row for row in result.discrepancies)


def test_signed_outside_resources_are_not_silently_classical_en():
    g = fixture()
    g.set((C.nodeA, E.financialNetworkENNodePaymentPositionOutsideCash, Literal('-2', datatype=XSD.decimal)))
    with pytest.raises(ENModelInputError, match='Negative outside'):
        audit_candidate(g, C.fullCandidate)


def test_nonunique_zero_external_assets_cycle():
    a, b = 'a', 'b'
    L = {(a,b):Decimal('50'), (b,a):Decimal('50')}
    e = {a:Decimal(0), b:Decimal(0)}
    extremal = extremal_fixed_points(L,e)
    assert extremal['least_approx'] == {a:Decimal(0), b:Decimal(0)}
    assert extremal['greatest_approx'] == {a:Decimal('50'), b:Decimal('50')}
    assert not extremal['numerically_indistinguishable']
    _, _, phi = en_operator(L,e,{a:Decimal('25'),b:Decimal('25')})
    assert phi == {a:Decimal('25'),b:Decimal('25')}


def test_acyclic_two_link_mechanical_clearing_and_shock():
    a,b,c='a','b','c'
    L={(a,b):Decimal(80),(b,c):Decimal(100)}
    full=extremal_fixed_points(L,{a:Decimal(80),b:Decimal(20),c:Decimal(0)})
    assert full['numerically_indistinguishable']
    assert full['least_approx']=={a:Decimal(80),b:Decimal(100),c:Decimal(0)}
    short=extremal_fixed_points(L,{a:Decimal(60),b:Decimal(20),c:Decimal(0)})
    assert short['least_approx']=={a:Decimal(60),b:Decimal(80),c:Decimal(0)}
    assert short['greatest_approx']==short['least_approx']
    assert not list(fixture().subjects(RDF.type,E.PaymentActivity))


def test_release_manifest_source_bytes_and_historical_imports():
    lock=json.loads((ROOT/LOCK).read_text(encoding='utf-8'))
    assert lock['base_commit']=='45a78e9329d0025841d9a78b3f1f1e2fdb500b7c'
    assert lock['opt_in'] and not lock['release_certified']
    assert lock['historical_ontologies_modified'] is False
    original_phase4_sources = {
        'tests/test_specialised_reasoning_closure.py',
        'tests/test_domain_financial_network_clearing_phase4.py',
        'tools/owl-validation/src/main/java/org/effo/validation/SpecialisedProfileChecks.java',
    }
    for path,digest in lock['new_sources_sha256'].items():
        if path.endswith('.md'):
            continue  # Historical prose removed; retain byte checks on executable artefacts.
        # The Phase 4 accepted source-byte contract is *not* rewritten when
        # Phase 5 extends the live Java and Python validator. Instead, verify
        # archived immutable Phase 4 source copies against the original lock.
        source = (ROOT / 'docs/validation/archive/financial-networks-phase4' /
                  (path + '.txt' if path.endswith('.py') else path)
                  if path in original_phase4_sources else ROOT / path)
        assert sha256(source.read_bytes() if path in original_phase4_sources else historical_bytes(ROOT, path)).hexdigest() == digest, path
    assert lock['expected_total_owl_files']==60
    assert lock['clearing_closure_documents']==14
    assert lock['historical_closure_documents']==55
    assert lock['original_network_consumer_closure_documents']==13


def explicit_property_failures(data):
    """Secondary direct structural audit, NOT a replacement for real pySHACL."""
    from rdflib.collection import Collection
    s = load(SHAPES)
    failures = []
    for shape in s.subjects(RDF.type, SH.NodeShape):
        for subject in focus_nodes(data, s, shape):
            for rule in s.objects(shape, SH.property):
                path = s.value(rule, SH.path)
                values = list(data.objects(subject, path))
                low, high = s.value(rule, SH.minCount), s.value(rule, SH.maxCount)
                if low is not None and len(values) < int(low):
                    failures.append((subject, path, 'minCount'))
                if high is not None and len(values) > int(high):
                    failures.append((subject, path, 'maxCount'))
                datatype = s.value(rule, SH.datatype)
                expected_cls = s.value(rule, SH['class'])
                allowed = s.value(rule, SH['in'])
                min_len = s.value(rule, SH.minLength)
                minimum = s.value(rule, SH.minInclusive)
                maximum = s.value(rule, SH.maxInclusive)
                for value in values:
                    if datatype is not None and (not isinstance(value, Literal) or value.datatype != datatype):
                        failures.append((subject, path, 'datatype'))
                    if expected_cls is not None and (value, RDF.type, expected_cls) not in data:
                        failures.append((subject, path, 'class'))
                    if allowed is not None and value not in set(Collection(s, allowed)):
                        failures.append((subject, path, 'in'))
                    if min_len is not None and len(str(value)) < int(min_len):
                        failures.append((subject, path, 'minLength'))
                    if minimum is not None and isinstance(value, Literal) and value < minimum:
                        failures.append((subject, path, 'minInclusive'))
                    if maximum is not None and isinstance(value, Literal) and value > maximum:
                        failures.append((subject, path, 'maxInclusive'))
    return failures


def test_positive_bounded_property_audit_no_inference():
    assert explicit_property_failures(fixture()) == []


@pytest.mark.parametrize('case', PROPERTY_CASES)
def test_each_property_level_adversary_is_detected_locally(case):
    assert explicit_property_failures(altered(case)), case
