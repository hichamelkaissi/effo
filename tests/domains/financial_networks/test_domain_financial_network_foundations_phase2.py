"""Phase 2 canonical network identity, debtor-creditor direction and settlement semantics.

The theoretical records are synthetic and source-qualified. Actual SHACL-SPARQL
is executed with RDFLib; all real pySHACL engine cases are mandatory in CI.
"""
import json
from hashlib import sha256
from scripts.ontology_consolidation_v1 import historical_bytes
from pathlib import Path
import shutil

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, OWL, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:financial-network-phase1-fixture:')
PROFILE = 'ontology/profiles/effo-financial-networks.ttl'
ONTOLOGY = 'ontology/domains/financial-networks/financial-network-foundations.ttl'
SHAPES = 'constraints/domains/financial-networks/financial-network-foundations.ttl'
PREDECESSOR = 'tests/fixtures/financial-networks/financial_network_cross_domain_phase1.ttl'
FIXTURE = 'tests/fixtures/financial-networks/financial_network_foundations_phase2.ttl'
LOCK = 'docs/validation/financial-networks-foundations-profile-lock.json'
SHAPE_TERMS = (
    'FinancialNetworkSnapshot', 'FinancialNetworkLiabilityEntry',
    'FinancialNetworkSettlementWindow', 'FinancialNetworkSettlementRecord',
    'FinancialNetworkExposureAssessment', 'FinancialNetworkStressTransmissionHypothesis')


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def fixture():
    graph = load(PREDECESSOR)
    graph.parse(ROOT / FIXTURE, format='turtle')
    return graph


def controls():
    graph = load(SHAPES)
    result = {}
    for name in SHAPE_TERMS:
        shape = Namespace('urn:effo:financial-networks:phase2:')[name + 'Shape']
        result[name] = [(str(graph.value(node, SH.message)), str(graph.value(node, SH.select)))
                        for node in graph.objects(shape, SH.sparql)]
    assert sum(map(len, result.values())) == 16
    return result


def hits(g, name, target):
    return [message for message, query in controls()[name]
            if list(g.query(query, initBindings={'this': target}))]


def altered(case):
    g = fixture()
    target, name = X.networkEntryBC, 'FinancialNetworkLiabilityEntry'
    if case == 'snapshot-absent-member':
        target, name = X.canonicalNetworkSnapshot, 'FinancialNetworkSnapshot'
        g.remove((target, E.financialNetworkSnapshotMember, X.bankC))
    elif case == 'snapshot-mixed-currency':
        target, name = X.canonicalNetworkSnapshot, 'FinancialNetworkSnapshot'
        g.set((X.networkEntryBC, E.financialNetworkLiabilityEntryCurrency, Literal('USD-millions', datatype=XSD.string)))
    elif case == 'snapshot-duplicate-obligation':
        target, name = X.canonicalNetworkSnapshot, 'FinancialNetworkSnapshot'
        g.add((target, E.financialNetworkSnapshotEntry, X.networkEntryDuplicate))
        g.add((X.networkEntryDuplicate, E.financialNetworkLiabilityEntryObligation, X.obligationBC))
        g.add((X.networkEntryDuplicate, E.financialNetworkLiabilityEntryWindow, X.networkWindow))
    elif case == 'reverse-debt-direction':
        g.set((target, E.financialNetworkLiabilityEntryDebtor, X.bankC))
    elif case == 'untyped-obligation':
        g.remove((X.obligationBC, RDF.type, E.FinancialDebtObligation))
    elif case == 'untyped-claim':
        g.remove((X.claimBC, RDF.type, E.DirectedClaim))
    elif case == 'untyped-promised-flow':
        g.remove((X.promisedBtoC, RDF.type, E.ScheduledCashFlow))
    elif case == 'missing-obligor':
        g.remove((X.obligationBC, E.obligor, None))
    elif case == 'claim-wrong-creditor':
        g.set((X.claimBC, E.rightHolder, X.bankA))
    elif case == 'claim-different-obligation':
        g.set((X.claimBC, E.correspondingObligation, X.obligationAB))
    elif case == 'promise-reversed':
        g.set((X.promisedBtoC, E.cashFlowPayer, X.bankC))
    elif case == 'zero-nominal-amount':
        g.set((target, E.financialNetworkLiabilityEntryNominalAmount, Literal('0', datatype=XSD.decimal)))
    elif case == 'entry-equated-with-obligation':
        g.add((target, OWL.sameAs, X.obligationBC))
    elif case == 'entry-is-payment':
        g.add((target, RDF.type, E.PaymentActivity))
    elif case == 'window-reversed':
        target, name = X.networkWindow, 'FinancialNetworkSettlementWindow'
        g.set((target, E.financialNetworkSettlementWindowEarlyCutoff, Literal('2026-11-03T08:00:00Z', datatype=XSD.dateTime)))
    elif case == 'settlement-wrong-window':
        target, name = X.modelDeferredBC, 'FinancialNetworkSettlementRecord'
        g.set((target, E.financialNetworkSettlementRecordWindow, X.otherWindow))
    elif case == 'early-settlement-unbalanced':
        target, name = X.modelDeferredBC, 'FinancialNetworkSettlementRecord'
        g.set((target, E.financialNetworkSettlementRecordEarlyPaid, Literal('21',datatype=XSD.decimal)))
    elif case == 'terminal-settlement-unbalanced':
        target, name = X.modelDeferredBC, 'FinancialNetworkSettlementRecord'
        g.set((target, E.financialNetworkSettlementRecordDefault, Literal('3',datatype=XSD.decimal)))
    elif case == 'settlement-claimed-as-default-event':
        target, name = X.modelDeferredBC, 'FinancialNetworkSettlementRecord'
        g.add((target, RDF.type, E.FinancialLossEvent))
    elif case == 'linked-payment-wrong-direction':
        target, name = X.modelDeferredBC, 'FinancialNetworkSettlementRecord'
        g.add((target, E.financialNetworkSettlementRecordPayment, X.actualPayment))
        g.add((X.actualPayment, RDF.type, E.PaymentActivity))
        g.add((X.actualPayment, E.paymentFrom, X.bankC))
        g.add((X.actualPayment, E.paymentTo, X.bankB))
        g.add((X.actualPayment, E.paymentRelatedObligation, X.obligationBC))
    elif case == 'exposure-is-actual-loss':
        target, name = X.reportedExposureBC, 'FinancialNetworkExposureAssessment'
        g.add((target, RDF.type, E.FinancialLossEvent))
    elif case == 'stress-unrelated-target':
        target, name = X.reverseStressHypothesis, 'FinancialNetworkStressTransmissionHypothesis'
        g.set((target, E.financialNetworkStressTransmissionHypothesisTo, X.bankC))
    elif case == 'stress-same-endpoints':
        target, name = X.reverseStressHypothesis, 'FinancialNetworkStressTransmissionHypothesis'
        g.set((target, E.financialNetworkStressTransmissionHypothesisTo, X.bankB))
    elif case == 'stress-asserts-causes':
        target, name = X.reverseStressHypothesis, 'FinancialNetworkStressTransmissionHypothesis'
        g.add((target, E.causes, X.bankA))
    elif case == 'linked-payment-untyped':
        target, name = X.modelDeferredBC, 'FinancialNetworkSettlementRecord'
        g.add((target,E.financialNetworkSettlementRecordPayment,X.claimedPayment))
    elif case == 'missing-snapshot-source':
        target, name = X.canonicalNetworkSnapshot, 'FinancialNetworkSnapshot'
        g.remove((target, E.financialNetworkSnapshotSource, None))
    elif case == 'multiple-claim-links':
        g.add((target, E.financialNetworkLiabilityEntryClaim, X.claimAB))
    elif case == 'entry-status-false-certification':
        g.set((target, E.financialNetworkLiabilityEntryStatus, Literal('verified-true',datatype=XSD.string)))
    elif case == 'entry-nominal-negative':
        g.set((target, E.financialNetworkLiabilityEntryNominalAmount, Literal('-1',datatype=XSD.decimal)))
    elif case == 'missing-scheduled-flow':
        g.remove((target, E.financialNetworkLiabilityEntryScheduledFlow, None))
    elif case == 'wrong-exposure-type':
        target, name = X.reportedExposureBC, 'FinancialNetworkExposureAssessment'
        g.set((target, E.financialNetworkExposureAssessmentExposure, X.bankC))
    elif case == 'settlement-false-certification':
        target, name = X.modelDeferredBC, 'FinancialNetworkSettlementRecord'
        g.set((target, E.financialNetworkSettlementRecordStatus, Literal('bank-default-verified',datatype=XSD.string)))
    elif case == 'wrong-stress-channel':
        target, name = X.reverseStressHypothesis, 'FinancialNetworkStressTransmissionHypothesis'
        g.set((target, E.financialNetworkStressTransmissionHypothesisChannel, Literal('proven-contagion',datatype=XSD.string)))
    elif case == 'missing-stress-model':
        target, name = X.reverseStressHypothesis, 'FinancialNetworkStressTransmissionHypothesis'
        g.remove((target, E.financialNetworkStressTransmissionHypothesisModel, None))
    elif case == 'incorrect-settlement-date-literal':
        target, name = X.networkWindow, 'FinancialNetworkSettlementWindow'
        g.set((target, E.financialNetworkSettlementWindowOpen, Literal('tomorrow',datatype=XSD.string)))
    elif case == 'claim-is-literal':
        g.set((target, E.financialNetworkLiabilityEntryClaim, Literal('a claim', datatype=XSD.string)))
    else:
        raise ValueError('Unknown Phase 2 mutation: ' + case)
    return g, name, target


RULE_CASES = {
    'snapshot-absent-member': 'both debtor and creditor',
    'snapshot-mixed-currency': 'cannot silently mix denominations',
    'snapshot-duplicate-obligation': 'duplicate an identical obligation',
    'reverse-debt-direction': 'direction must match',
    'untyped-obligation': 'direction must match',
    'untyped-claim': 'creditor claim',
    'untyped-promised-flow': 'promised cash flow',
    'missing-obligor': 'direction must match',
    'claim-wrong-creditor': 'creditor claim',
    'claim-different-obligation': 'creditor claim',
    'promise-reversed': 'promised cash flow',
    'zero-nominal-amount': 'strictly positive nominal',
    'entry-equated-with-obligation': 'must not be asserted identical',
    'entry-is-payment': 'must not be asserted identical',
    'window-reversed': 'chronologically ordered',
    'settlement-wrong-window': 'settlement window of the same',
    'early-settlement-unbalanced': 'Early paid plus early deferred',
    'terminal-settlement-unbalanced': 'Early paid plus early deferred',
    'settlement-claimed-as-default-event': 'cannot be equated with an executed',
    'linked-payment-wrong-direction': 'its actual direction and obligation',
    'exposure-is-actual-loss': 'may not be identified with a realised',
    'stress-unrelated-target': 'Stress channel endpoints',
    'stress-same-endpoints': 'Stress channel endpoints',
    'stress-asserts-causes': 'hypothetical stress channel must not',
}
PROPERTY_CASES = (
    'linked-payment-untyped', 'missing-snapshot-source', 'multiple-claim-links', 'entry-status-false-certification',
    'entry-nominal-negative', 'missing-scheduled-flow', 'wrong-exposure-type',
    'settlement-false-certification', 'wrong-stress-channel', 'missing-stress-model',
    'incorrect-settlement-date-literal', 'claim-is-literal',
)


def test_six_canonical_terms_and_no_unreviewed_identity_axioms():
    graph, shape = load(ONTOLOGY), load(SHAPES)
    assert len(list(graph.subjects(RDF.type, OWL.Class))) == 6
    assert len(list(shape.subjects(RDF.type, SH.NodeShape))) == 6
    assert sum(map(len, controls().values())) == 16
    for predicate in (OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
                      OWL.propertyChainAxiom, SH.rule, SH.construct):
        assert not list(graph.triples((None, predicate, None)))
        assert not list(shape.triples((None, predicate, None)))
    for name in SHAPE_TERMS:
        node = E[name]
        assert (node, RDF.type, OWL.Class) in graph
        assert (node, RDFS.subClassOf, E.InformationContent) in graph
    # A property assertion may not manufacture the existence of a legally
    # effective debt or payment via OWL range entailment.
    for prop,forbidden in ((E.financialNetworkLiabilityEntryObligation,E.FinancialDebtObligation),
                           (E.financialNetworkLiabilityEntryClaim,E.DirectedClaim),
                           (E.financialNetworkLiabilityEntryScheduledFlow,E.ScheduledCashFlow),
                           (E.financialNetworkSettlementRecordPayment,E.PaymentActivity)):
        assert (prop,RDFS.range,forbidden) not in graph


def test_model_and_information_records_remain_distinct_from_events():
    g = fixture()
    assert (X.obligationBC, RDF.type, E.FinancialDebtObligation) in g
    assert (X.networkEntryBC, RDF.type, E.FinancialNetworkLiabilityEntry) in g
    assert (X.networkEntryBC, RDF.type, E.FinancialDebtObligation) not in g
    assert not list(g.subjects(RDF.type,E.PaymentActivity))
    assert not list(g.subjects(RDF.type,E.FinancialLossEvent))
    assert not list(g.triples((None,OWL.sameAs,None)))
    assert g.value(X.networkEntryAB,E.financialNetworkLiabilityEntryDebtor) == X.bankA
    assert g.value(X.networkEntryAB,E.financialNetworkLiabilityEntryCreditor) == X.bankB
    assert g.value(X.reverseStressHypothesis,E.financialNetworkStressTransmissionHypothesisFrom) == X.bankB
    assert g.value(X.reverseStressHypothesis,E.financialNetworkStressTransmissionHypothesisTo) == X.bankA
    assert g.value(X.modelDeferredBC,E.financialNetworkSettlementRecordDeferred) == Literal('80',datatype=XSD.decimal)
    assert g.value(X.modelDeferredBC,E.financialNetworkSettlementRecordDefault) == Literal('0',datatype=XSD.decimal)


def test_positive_fixture_satisfies_each_real_sparql_control():
    shapes, g = load(SHAPES), fixture()
    before = set(g)
    for name in SHAPE_TERMS:
        shape = Namespace('urn:effo:financial-networks:phase2:')[name+'Shape']
        for subject in g.subjects(RDF.type, shapes.value(shape,SH.targetClass)):
            assert hits(g,name,subject) == [],(name,subject,hits(g,name,subject))
    assert set(g) == before, 'SELECT controls must not generate facts'


@pytest.mark.parametrize('case,phrase',list(RULE_CASES.items()))
def test_adversarial_record_triggers_expected_control(case,phrase):
    g,name,target = altered(case)
    assert set(g) != set(fixture()), case
    messages = hits(g,name,target)
    assert any(phrase.lower() in m.lower() for m in messages),(case,messages)


def test_positive_fixture_meets_explicit_shacl_properties_without_inference():
    """Static property audit only; real pySHACL is mandatory in CI."""
    from rdflib.collection import Collection
    from rdflib import URIRef, BNode, Literal
    shapes, data = load(SHAPES), fixture()
    for name in SHAPE_TERMS:
        shape = Namespace('urn:effo:financial-networks:phase2:')[name+'Shape']
        target_class=shapes.value(shape,SH.targetClass)
        for subject in data.subjects(RDF.type,target_class):
            for ps in shapes.objects(shape,SH.property):
                path=shapes.value(ps,SH.path)
                vals=list(data.objects(subject,path))
                lo=shapes.value(ps,SH.minCount)
                hi=shapes.value(ps,SH.maxCount)
                if lo is not None: assert len(vals) >= int(lo),(subject,path)
                if hi is not None: assert len(vals) <= int(hi),(subject,path)
                c=shapes.value(ps,SH['class'])
                dt=shapes.value(ps,SH.datatype)
                minimum=shapes.value(ps,SH.minLength)
                options=shapes.value(ps,SH['in'])
                for val in vals:
                    if c is not None: assert (val,RDF.type,c) in data,(subject,path,c)
                    if dt is not None: assert isinstance(val,Literal) and val.datatype==dt
                    if minimum is not None: assert len(str(val)) >= int(minimum)
                    if options is not None: assert val in set(Collection(shapes,options))


def test_optional_explicit_payment_link_does_not_follow_from_a_model_record():
    g=fixture()
    payment=X.syntheticAttestedPayment
    g.add((payment,RDF.type,E.PaymentActivity))
    g.add((payment,E.paymentFrom,X.bankB))
    g.add((payment,E.paymentTo,X.bankC))
    g.add((payment,E.paymentRelatedObligation,X.obligationBC))
    g.add((X.modelDeferredBC,E.financialNetworkSettlementRecordPayment,payment))
    assert hits(g,'FinancialNetworkSettlementRecord',X.modelDeferredBC) == []
    assert (X.modelDeferredBC,RDF.type,E.PaymentActivity) not in g
    assert (X.networkEntryBC,RDF.type,E.FinancialDebtObligation) not in g


def test_direct_profile_root_and_source_locks():
    from scripts.check_financial_network_foundations_profile import check
    row = json.loads((ROOT/LOCK).read_text(encoding='utf-8'))
    assert row['module'] == 'https://w3id.org/effo/ontology/domains/financial-network-foundations'
    assert row['consumer'] == 'https://w3id.org/effo/ontology/profiles/effo-financial-networks'
    assert row['opt_in'] is True
    for flag in ('historical_ontology_modified', 'source_authenticity_implies_truth',
                 'automatic_default_inference','actual_payment_asserted','release_ready'):
        assert row[flag] is False
    for relative,digest in row['sha256'].items():
        assert sha256(historical_bytes(ROOT, relative)).hexdigest()==digest,relative
    assert check()['closure_documents'] == 13


@pytest.fixture
def independent_consumer_copy(tmp_path):
    row=json.loads((ROOT/LOCK).read_text(encoding='utf-8'))
    rels=set(row['expected_closure_paths']) | set(row['sha256']) | set(row['phase1_dependencies']) | {
        LOCK, row['historical_phase9_path']}
    for rel in sorted(rels):
        destination=tmp_path/rel
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/rel,destination)
    return tmp_path


def test_independent_profile_can_be_validated_without_specialist_domains(independent_consumer_copy):
    from scripts.check_financial_network_foundations_profile import check
    result=check(independent_consumer_copy)
    assert result['closure_documents']==13
    assert not (independent_consumer_copy/'ontology/domains/game-theory').exists()
    assert not (independent_consumer_copy/'ontology/domains/accounting').exists()


def test_changed_profile_bytes_rejected(independent_consumer_copy):
    from scripts.check_financial_network_foundations_profile import check
    profile=independent_consumer_copy/PROFILE
    profile.write_text(profile.read_text()+'\n# unreviewed change\n',encoding='utf-8')
    with pytest.raises(ValueError,match='source bytes changed'):
        check(independent_consumer_copy)


def test_unreviewed_profile_identity_cannot_hide_behind_updated_hash(independent_consumer_copy):
    from scripts.check_financial_network_foundations_profile import check
    profile=independent_consumer_copy/PROFILE
    graph=Graph().parse(profile,format='turtle')
    graph.add((X.modelOnly,OWL.sameAs,X.actualEconomicEvent))
    graph.serialize(profile,format='turtle')
    locked=independent_consumer_copy/LOCK
    row=json.loads(locked.read_text(encoding='utf-8'))
    row['sha256'][PROFILE]=sha256(profile.read_bytes()).hexdigest()
    locked.write_text(json.dumps(row),encoding='utf-8')
    with pytest.raises(ValueError,match='additional semantic axioms'):
        check(independent_consumer_copy)


def test_dependency_scope_injection_is_rejected_even_if_bytes_relocked(independent_consumer_copy):
    from scripts.check_financial_network_foundations_profile import check
    module=independent_consumer_copy/ONTOLOGY
    g=Graph().parse(module,format='turtle')
    ont=next(g.subjects(RDF.type,OWL.Ontology))
    g.add((ont,OWL.imports,Namespace('urn:effo:unapproved:')['specialist']))
    g.serialize(module,format='turtle')
    locked=independent_consumer_copy/LOCK
    row=json.loads(locked.read_text(encoding='utf-8'))
    row['sha256'][ONTOLOGY]=sha256(module.read_bytes()).hexdigest()
    locked.write_text(json.dumps(row),encoding='utf-8')
    with pytest.raises(ValueError,match='direct import chain changed'):
        check(independent_consumer_copy)


def test_historical_phase9_byte_changes_still_rejected(independent_consumer_copy):
    from scripts.check_financial_network_foundations_profile import check
    old=independent_consumer_copy/'ontology/profiles/effo-accounting-phase9-closure.ttl'
    old.write_text(old.read_text()+'\n# modified history\n',encoding='utf-8')
    with pytest.raises(ValueError,match='historical Phase 9 profile changed'):
        check(independent_consumer_copy)


def real_pyshacl(data):
    from pyshacl import validate  # mandatory in CI, never skipped or mocked
    result, _, report = validate(data_graph=data,shacl_graph=load(SHAPES),
                                 inference='none',advanced=True,allow_infos=False,
                                 allow_warnings=False,abort_on_first=False)
    return bool(result),str(report)


def test_real_pyshacl_positive_cross_domain_network():
    valid,report=real_pyshacl(fixture())
    assert valid,report


@pytest.mark.parametrize('case',[*RULE_CASES,*PROPERTY_CASES])
def test_real_pyshacl_rejects_unsafe_network_records(case):
    g,_,_=altered(case)
    valid,report=real_pyshacl(g)
    assert not valid,(case,report)
