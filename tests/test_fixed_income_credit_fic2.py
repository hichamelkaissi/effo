"""FIC2: one optional flow-to-obligation bridge, no debt-product taxonomy.

The examples are synthetic knowledge graphs. Explicit SPARQL is documentary
retrieval; bounded RDFS closure is a restricted set of type entailments, not a
full OWL 2 DL reasoner, a legal verdict, a financial performance assertion or
scientific evidence that a model is true. SHACL checks are opt-in data reviews.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fic2:finance:')
U = Namespace('urn:effo:fic2:unseen:')
R = Namespace('urn:effo:fic2:review:')
FIC1 = Namespace('urn:effo:fic1:bond:')
MODULE = Path('ontology/domains/fixed-income-credit/debt-cash-flow-obligations.ttl')
SHAPES = Path('constraints/domains/fixed-income-credit/debt-cash-flow-obligations-review.ttl')
SPEC = Path('docs/specifications/domains/fixed-income-credit-fic2-competencies.json')
FINANCE = Path('tests/fixtures/domains/fixed-income-credit/fic2_debt_cash_flow_obligations.ttl')
UNSEEN = Path('tests/fixtures/domains/fixed-income-credit/fic2_unseen_obligations.ttl')
PREVIOUS = Path('tests/fixtures/domains/fixed-income-credit/fic1_bond_credit_research.ttl')
ONTOLOGY_IRI = URIRef('https://w3id.org/effo/ontology/domains/fixed-income-credit/debt-cash-flow-obligations')


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def copy_graph(g: Graph) -> Graph:
    copy = Graph()
    copy += g
    return copy


def rows(graph: Graph, query: str) -> set[tuple]:
    return {tuple(item) for item in graph.query(query)}


@pytest.fixture(scope='module')
def contract() -> dict:
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def finance() -> Graph:
    return load(FINANCE)


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return load(UNSEEN)


@pytest.fixture(scope='module')
def tbox(contract) -> Graph:
    g = Graph()
    for p in [*contract['reused_ontology'], str(MODULE)]:
        g += load(Path(p))
    return g


def rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """Only the RDFS domain/range/subclass fragment; no OWL property chains."""
    types = set(data.subject_objects(RDF.type))
    for subject, prop, obj in data:
        types.update((subject, kind) for kind in schema.objects(prop, RDFS.domain))
        if isinstance(obj, (URIRef, BNode)):
            types.update((obj, kind) for kind in schema.objects(prop, RDFS.range))
    superclasses = {}
    for child, parent in schema.subject_objects(RDFS.subClassOf):
        superclasses.setdefault(child, set()).add(parent)
    pending = list(types)
    while pending:
        subject, cls = pending.pop()
        for ancestor in superclasses.get(cls, ()):  # finite closure
            candidate = (subject, ancestor)
            if candidate not in types:
                types.add(candidate)
                pending.append(candidate)
    return types


EXACT_DUTY = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?flow ?duty ?claim ?instrument WHERE {
  ?flow e:cashFlowObligation ?duty ; e:cashFlowInstrument ?instrument ;
        e:cashFlowTerms ?terms .
  ?instrument e:instrumentAgreement ?agreement ; e:instrumentTerms ?terms .
  ?agreement e:agreementObligation ?duty ; e:agreementClaim ?claim .
  ?claim e:correspondingObligation ?duty ; e:claimCounterparty ?issuer ;
         e:rightHolder ?holder .
  ?duty e:obligor ?issuer ; e:obligationTerms ?terms .
}'''

NAIVE_DUTY = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?duty WHERE {
  <urn:effo:fic2:finance:futureCoupon> e:cashFlowInstrument ?instrument .
  ?instrument e:instrumentAgreement ?agreement .
  ?agreement e:agreementObligation ?duty .
}'''

SCHEDULED = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?flow ?duty WHERE {
  ?flow a e:ScheduledCashFlow ; e:cashFlowObligation ?duty ;
        e:cashFlowDue ?due ; e:cashFlowAmount ?amount .
  ?amount e:quantityUnit ?unit .
  ?unit e:unitDimension e:MoneyDimension .
}'''

PAYMENT_ASSOCIATION = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?flow ?payment WHERE {
  ?flow e:cashFlowRelatedPayment ?payment .
  ?payment a e:PaymentActivity .
}'''

AMENDMENT_SOURCES = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?report ?source ?stance WHERE {
  ?report a e:AssertionRecord ; e:assertsContent ?claim ; e:stance ?stance ;
      e:hasProvenance/e:sourceVersion ?source .
  ?claim a e:Proposition .
}'''

NONFINANCIAL = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?financial ?habitat ?flow WHERE {
  ?agreement e:agreementObligation ?financial, ?habitat .
  ?financial a e:FinancialDebtObligation .
  ?habitat a e:EconomicObligation .
  ?flow e:cashFlowObligation ?financial .
  FILTER (?financial != ?habitat)
}'''


def review_results(data: Graph) -> list[set[URIRef]]:
    """Exercise the review queries as plain SPARQL, not a SHACL validity proof."""
    shapes = load(SHAPES)
    queries = list(shapes.objects(None, SH.select))
    assert len(queries) == 3
    return [
        {row[0] for row in data.query(str(query).replace('$this', '?this'))}
        for query in queries
    ]


def rename_node(g: Graph, old: URIRef, new: URIRef) -> Graph:
    duplicate = Graph()
    for s, p, o in g:
        duplicate.add((new if s == old else s, p, new if o == old else o))
    return duplicate


def test_specification_is_gap_driven_and_complete(contract):
    assert contract['stage'] == 'FIC2'
    assert contract['workstream'] == 'fixed-income-credit'
    assert contract['baseline_commit'].startswith('7a97d621')
    assert contract['replaces_existing_files'] is False
    assert contract['module'] == str(MODULE)
    assert contract['optional_review'] == str(SHAPES)
    assert contract['new_vocabulary'] == {'classes': [], 'properties': ['cashFlowObligation']}
    assert {'open-world', 'theory-neutral', 'source-qualified', 'cross-domain'} <= set(contract['policy'].split('; '))
    assert len(contract['competencies']) == 28
    assert len({item['id'] for item in contract['competencies']}) == 28
    assert all(c['question'] and c['boundary'] for c in contract['competencies'])
    assert len(contract['reference_basis']) >= 7
    assert all(r['work'] and r['sections'] and r['status'] for r in contract['reference_basis'])
    for path in [str(MODULE), str(SHAPES), *contract['fixtures'], contract['reused_fixture'],
                 contract['reused_contract'], *contract['reused_ontology']]:
        rel = Path(path)
        assert not rel.is_absolute() and '..' not in rel.parts and (ROOT / rel).is_file(), path


@pytest.mark.parametrize('forbidden', [
    'payment_from_contractual_flow', 'default_from_due_date',
    'full_discharge_from_partial_payment', 'legal_enforceability',
    'realised_recovery', 'current_terms_from_proposed_terms',
    'unique_instrument_obligation_mapping', 'all_products_are_bonds',
    'model_truth', 'empirical_truth_from_source',
    'complete_OWL_DL_proof_from_RDFS',
])
def test_explicit_epistemic_boundaries(contract, forbidden):
    assert forbidden in contract['not_established']


def test_single_reusable_property_is_not_a_new_taxonomy():
    graph = load(MODULE)
    assert (ONTOLOGY_IRI, RDF.type, OWL.Ontology) in graph
    assert set(graph.objects(ONTOLOGY_IRI, OWL.imports)) == {
        URIRef('https://w3id.org/effo/ontology/core/financial-instruments')}
    assert set(graph.subjects(RDF.type, OWL.ObjectProperty)) == {E.cashFlowObligation}
    assert not list(graph.subjects(RDF.type, OWL.Class))
    assert set(graph.objects(E.cashFlowObligation, RDFS.domain)) == {E.ContractualCashFlow}
    assert set(graph.objects(E.cashFlowObligation, RDFS.range)) == {E.EconomicObligation}
    assert set(graph.objects(E.cashFlowObligation, RDFS.label))
    assert set(graph.objects(E.cashFlowObligation, RDFS.comment))
    assert list(graph.objects(ONTOLOGY_IRI, OWL.versionIRI))


def test_no_cardinality_identity_or_restriction_axioms():
    g = load(MODULE)
    for p in (OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs,
              OWL.disjointWith, OWL.propertyChainAxiom, OWL.hasKey,
              OWL.minCardinality, OWL.maxCardinality, OWL.cardinality):
        assert not list(g.triples((None, p, None)))
    for cls in (OWL.FunctionalProperty, OWL.InverseFunctionalProperty,
                OWL.SymmetricProperty, OWL.TransitiveProperty, OWL.Restriction):
        assert not list(g.subjects(RDF.type, cls))
    assert not list(g.triples((None, OWL.imports, E.BondInstrument)))


def test_no_existing_declaration_duplicate(contract):
    for path in contract['reused_ontology']:
        assert (E.cashFlowObligation, RDF.type, OWL.ObjectProperty) not in load(Path(path))


@pytest.mark.parametrize('flow,expected', [
    (F.futureCoupon, E.ScheduledCashFlow),
    (F.principalFlow, E.ScheduledCashFlow),
    (F.conditionalCoupon, E.ContingentCashFlow),
    (F.loanFlow, E.ScheduledCashFlow),
])
def test_bounded_rdfs_infers_named_superclasses(tbox, finance, flow, expected):
    types = rdfs_types(tbox, finance)
    assert (flow, expected) in types
    assert (flow, E.ContractualCashFlow) in types
    assert (flow, E.InformationContent) in types
    assert (flow, E.PaymentActivity) not in types
    assert (flow, E.MarketTransaction) not in types


def test_property_domain_range_inference_on_untyped_nodes(tbox):
    data = Graph()
    data.add((F.unknownFlow, E.cashFlowObligation, F.unknownDuty))
    types = rdfs_types(tbox, data)
    assert (F.unknownFlow, E.ContractualCashFlow) in types
    assert (F.unknownFlow, E.InformationContent) in types
    assert (F.unknownDuty, E.EconomicObligation) in types
    assert (F.unknownFlow, E.ScheduledCashFlow) not in types
    assert (F.unknownFlow, E.PaymentActivity) not in types
    assert (F.unknownDuty, E.FinancialDebtObligation) not in types


def test_financial_debt_subclass_and_loan_is_not_forced_bond(tbox, finance):
    types = rdfs_types(tbox, finance)
    for duty in (F.couponDuty, F.principalDuty, F.loanDuty):
        assert (duty, E.EconomicObligation) in types
    assert (F.loan, E.DebtInstrument) in types
    assert (F.loan, E.FinancialInstrument) in types
    assert (F.loan, E.BondInstrument) not in types


def test_explicit_duty_claim_join_is_exact(finance):
    result = rows(finance, EXACT_DUTY)
    expected = {
        (F.futureCoupon, F.couponDuty, F.couponClaim, F.bond),
        (F.pastCoupon, F.couponDuty, F.couponClaim, F.bond),
        (F.principalFlow, F.principalDuty, F.principalClaim, F.bond),
        (F.conditionalCoupon, F.couponDuty, F.couponClaim, F.bond),
        (F.loanFlow, F.loanDuty, F.loanClaim, F.loan),
    }
    assert result == expected
    assert all(row[0] != F.proposedCoupon for row in result)
    assert all(row[0] != F.unresolvedFlow for row in result)


def test_naive_join_cannot_disambiguate_coupon_and_principal(finance):
    assert rows(finance, NAIVE_DUTY) == {(F.couponDuty,), (F.principalDuty,)}
    exact = {row[1] for row in rows(finance, EXACT_DUTY) if row[0] == F.futureCoupon}
    assert exact == {F.couponDuty}
    assert F.principalDuty not in exact


@pytest.mark.parametrize('flow,duty', [
    (F.futureCoupon, F.couponDuty),
    (F.pastCoupon, F.couponDuty),
    (F.principalFlow, F.principalDuty),
    (F.conditionalCoupon, F.couponDuty),
    (F.loanFlow, F.loanDuty),
])
def test_flow_obligation_link_is_needed_for_exact_join(finance, flow, duty):
    graph = copy_graph(finance)
    graph.remove((flow, E.cashFlowObligation, duty))
    assert not any(row[0] == flow for row in rows(graph, EXACT_DUTY))
    assert any(row[0] == flow for row in rows(finance, EXACT_DUTY))


@pytest.mark.parametrize('flow,subject,object_', [
    (F.futureCoupon, E.cashFlowInstrument, F.bond),
    (F.futureCoupon, E.cashFlowTerms, F.baseTerms),
    (F.futureCoupon, E.cashFlowObligation, F.couponDuty),
    (F.bond, E.instrumentAgreement, F.indenture),
    (F.indenture, E.agreementObligation, F.couponDuty),
    (F.couponClaim, E.correspondingObligation, F.couponDuty),
    (F.couponDuty, E.obligor, F.issuer),
    (F.couponDuty, E.obligationTerms, F.baseTerms),
])
def test_exact_contractual_join_needs_all_relevant_identifiers(finance, flow, subject, object_):
    changed = copy_graph(finance)
    changed.remove((flow, subject, object_))
    assert not any(row[0] == F.futureCoupon for row in rows(changed, EXACT_DUTY))


def test_existing_contractual_flow_links_not_affected_by_new_optional_property(finance):
    assert (F.unresolvedFlow, RDF.type, E.ContractualCashFlow) in finance
    assert (F.unresolvedFlow, E.cashFlowInstrument, F.bond) in finance
    assert not list(finance.objects(F.unresolvedFlow, E.cashFlowObligation))
    assert F.unresolvedFlow not in {item[0] for item in rows(finance, EXACT_DUTY)}
    assert (F.unresolvedFlow, RDF.type, E.ContractualCashFlow) in finance


def test_amounts_and_scheduled_flows_are_not_payment_records(finance):
    scheduled = rows(finance, SCHEDULED)
    assert (F.futureCoupon, F.couponDuty) in scheduled
    assert (F.pastCoupon, F.couponDuty) in scheduled
    assert (F.principalFlow, F.principalDuty) in scheduled
    assert (F.loanFlow, F.loanDuty) in scheduled
    assert F.conditionalCoupon not in {x[0] for x in scheduled}
    assert (F.futureCoupon, RDF.type, E.PaymentActivity) not in finance
    assert (F.futureCoupon, E.cashFlowRelatedPayment, None) not in finance


def test_only_one_payment_association_and_it_is_partial(finance):
    assert rows(finance, PAYMENT_ASSOCIATION) == {(F.pastCoupon, F.partialPayment)}
    amount_due = next(finance.objects(F.couponAmount, E.quantityNumber))
    amount_paid = next(finance.objects(F.paidPart, E.quantityNumber))
    assert amount_paid.toPython() < amount_due.toPython()
    assert not list(finance.triples((F.futureCoupon, E.cashFlowRelatedPayment, None)))
    assert not list(finance.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(finance.subjects(RDF.type, E.RealisedLossRecord))


def test_proposed_contractual_revision_does_not_change_asserted_terms(finance):
    assert (F.proposedCoupon, E.cashFlowTerms, F.proposalTerms) in finance
    assert (F.bond, E.instrumentTerms, F.proposalTerms) not in finance
    assert F.proposedCoupon not in {row[0] for row in rows(finance, EXACT_DUTY)}
    assert (F.bond, E.instrumentTerms, F.baseTerms) in finance
    assert not list(finance.subjects(RDF.type, E.EconomicTransaction))


def test_explicitly_adding_new_terms_changes_join_not_event(finance):
    changed = copy_graph(finance)
    changed.add((F.bond, E.instrumentTerms, F.proposalTerms))
    changed.add((F.couponDuty, E.obligationTerms, F.proposalTerms))
    changed.add((F.proposedCoupon, E.cashFlowPayer, F.issuer))
    assert (F.proposedCoupon, F.couponDuty, F.couponClaim, F.bond) in rows(changed, EXACT_DUTY)
    assert not list(changed.subjects(RDF.type, E.MarketTransaction))


def test_contradictory_reports_remain_separately_attributed(finance):
    assert rows(finance, AMENDMENT_SOURCES) == {
        (F.proposalReport, F.proposedTermsSource, E.Affirmed),
        (F.otherReport, F.otherSource, E.Denied),
    }
    assert (F.amendmentProposition, RDF.type, E.Proposition) in finance
    assert (F.amendmentProposition, RDF.type, E.EconomicActivity) not in finance


def test_changing_provenance_source_does_not_change_scheduled_duty(finance):
    changed = copy_graph(finance)
    changed.remove((F.proposedTrail, E.sourceVersion, F.proposedTermsSource))
    changed.add((F.proposedTrail, E.sourceVersion, F.otherSource))
    assert (F.proposalReport, F.proposedTermsSource, E.Affirmed) not in rows(changed, AMENDMENT_SOURCES)
    assert (F.proposalReport, F.otherSource, E.Affirmed) in rows(changed, AMENDMENT_SOURCES)
    assert rows(finance, EXACT_DUTY) == rows(changed, EXACT_DUTY)


def test_untaken_condition_does_not_become_observed_event(finance):
    assert (F.conditionalCoupon, RDF.type, E.ContingentCashFlow) in finance
    assert (F.conditionalCoupon, E.cashFlowCondition, F.conditionalPremise) in finance
    assert (F.conditionalCoupon, E.cashFlowObligation, F.couponDuty) in finance
    assert not list(finance.triples((F.conditionalCoupon, E.cashFlowRelatedPayment, None)))
    assert not list(finance.subjects(RDF.type, E.FinancialLossEvent))


def test_unseen_cooperative_and_ecological_duties_are_distinct(tbox, unseen):
    types = rdfs_types(tbox, unseen)
    assert (U.unknownCertificate, E.FinancialInstrument) in types
    assert (U.unknownCertificate, E.BondInstrument) not in types
    assert (U.financialDuty, E.EconomicObligation) in types
    assert (U.habitatDuty, E.EconomicObligation) in types
    assert (U.habitatDuty, E.FinancialDebtObligation) not in types
    assert (U.futureRebate, E.ContractualCashFlow) in types
    assert (U.deliveryPlan, E.PaymentActivity) not in types
    assert rows(unseen, NONFINANCIAL) == {(U.financialDuty, U.habitatDuty, U.futureRebate)}
    assert not list(unseen.triples((U.futureRebate, E.cashFlowObligation, U.habitatDuty)))


def test_unseen_exact_obligation_claim_instrument_join(unseen):
    assert rows(unseen, EXACT_DUTY) == {
        (U.futureRebate, U.financialDuty, U.rebateClaim, U.unknownCertificate)
    }
    assert (U.habitatDuty, RDF.type, E.EconomicObligation) in unseen


def test_unseen_incomplete_cashflow_is_admissible(unseen, tbox):
    types = rdfs_types(tbox, unseen)
    assert (U.incompleteAlternative, E.ContractualCashFlow) in types
    assert not list(unseen.triples((U.incompleteAlternative, E.cashFlowObligation, None)))
    assert (U.incompleteAlternative, E.ScheduledCashFlow) not in types


def test_scientific_provenance_does_not_assert_resource_delivery(unseen):
    assert (U.scientificReport, E.assertsContent, U.ecologyClaim) in unseen
    assert (U.scienceTrail, E.sourceVersion, U.scienceSource) in unseen
    assert not list(unseen.subjects(RDF.type, E.ResourceTransfer))
    assert not list(unseen.subjects(RDF.type, E.PaymentActivity))
    assert not list(unseen.subjects(RDF.type, E.FinancialLossEvent))


def test_unseen_identity_renaming_preserves_joins(unseen):
    renamed = rename_node(unseen, U.unknownCertificate, U.futureInstrument999)
    assert rows(renamed, EXACT_DUTY) == {
        (U.futureRebate, U.financialDuty, U.rebateClaim, U.futureInstrument999)}
    assert not list(renamed.triples((U.futureInstrument999, RDF.type, E.BondInstrument)))


def test_unseen_new_scientific_claim_does_not_modify_cash_flow_join(unseen):
    changed = copy_graph(unseen)
    changed.add((U.newScientificClaim, RDF.type, E.Proposition))
    changed.add((U.newScientificClaim, E.hasApplicability, U.conditionScope))
    assert rows(unseen, EXACT_DUTY) == rows(changed, EXACT_DUTY)


def test_schema_accepts_both_fixed_income_and_nonfinancial_examples(tbox, finance, unseen):
    both = copy_graph(finance)
    both += unseen
    types = rdfs_types(tbox, both)
    assert (F.bond, E.DebtInstrument) in types
    assert (F.loan, E.DebtInstrument) in types
    assert (U.habitatDuty, E.EconomicObligation) in types
    assert (U.unknownCertificate, E.FinancialInstrument) in types
    assert (U.unknownCertificate, E.BondInstrument) not in types


def test_older_fic1_fixture_remains_valid_without_new_relation():
    old = load(PREVIOUS)
    assert (FIC1.bond, RDF.type, E.BondInstrument) in old
    assert (FIC1.futureCoupon, RDF.type, E.ScheduledCashFlow) in old
    assert (FIC1.futureCoupon, E.cashFlowObligation, None) not in old
    assert (FIC1.bond, E.instrumentAgreement, FIC1.indenture) in old
    assert (FIC1.futureCoupon, E.cashFlowInstrument, FIC1.bond) in old


def test_earlier_asset_pricing_payoff_semantics_survive_optional_bridge():
    old = load(PREVIOUS)
    old += load(MODULE)
    query = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?flow WHERE {
    ?value e:valuationPayoff ?payoff ; e:valuationSpecification ?model .
    ?payoff e:payoffContractualFlow ?flow ; e:payoffSubject ?instrument .
    ?flow e:cashFlowInstrument ?instrument .
}'''
    assert {(FIC1.futureCoupon,), (FIC1.contingentRedemption,)} <= rows(old, query)


def test_opt_in_review_shape_is_not_a_universal_owl_constraint():
    shapes = load(SHAPES)
    assert (R.DebtFlowReviewShape, RDF.type, SH.NodeShape) in shapes
    assert (R.DebtFlowReviewShape, SH.targetClass, R.ReadyForDebtFlowReview) in shapes
    assert len(list(shapes.objects(None, SH.select))) == 3
    assert not list(shapes.triples((None, SH.closed, None)))
    assert not list(shapes.triples((None, SH.rule, None)))
    assert not list(shapes.triples((None, SH.targetSubjectsOf, None)))
    assert not list(shapes.triples((None, SH.targetObjectsOf, None)))
    for path in (R.flow, R.obligation, R.instrument, R.agreement, R.terms):
        assert (None, SH.path, path) in shapes
    for query in shapes.objects(None, SH.select):
        assert '$this a r:ReadyForDebtFlowReview' in str(query)
        assert 'FILTER NOT EXISTS' in str(query)


@pytest.mark.parametrize('topic', ['finance', 'unseen'])
def test_positive_review_queries_are_satisfied(topic, finance, unseen):
    data = finance if topic == 'finance' else unseen
    assert review_results(data) == [set(), set(), set()]


@pytest.mark.parametrize('change', ['flow', 'agreement', 'terms'])
def test_review_detects_exact_selected_link_mismatch(change, finance):
    changed = copy_graph(finance)
    if change == 'flow':
        changed.remove((F.futureCoupon, E.cashFlowObligation, F.couponDuty))
    elif change == 'agreement':
        changed.remove((F.indenture, E.agreementObligation, F.couponDuty))
    else:
        changed.remove((F.futureCoupon, E.cashFlowTerms, F.baseTerms))
    results = review_results(changed)
    assert F.couponReview in set().union(*results)
    assert F.principalReview not in set().union(*results)
    assert not all(not result for result in results)


def test_review_flags_are_explicitly_opt_in(finance):
    changed = copy_graph(finance)
    changed.remove((F.futureCoupon, E.cashFlowObligation, F.couponDuty))
    changed.remove((F.couponReview, RDF.type, R.ReadyForDebtFlowReview))
    assert review_results(changed) == [set(), set(), set()]


def test_no_review_failure_after_adding_irrelevant_new_duty(finance):
    changed = copy_graph(finance)
    changed.add((F.indenture, E.agreementObligation, F.thirdDuty))
    changed.add((F.thirdDuty, RDF.type, E.EconomicObligation))
    assert review_results(changed) == [set(), set(), set()]
    assert rows(changed, EXACT_DUTY) == rows(finance, EXACT_DUTY)


def test_unseen_review_detects_incorrect_ecology_link(unseen):
    changed = copy_graph(unseen)
    changed.remove((U.futureRebate, E.cashFlowObligation, U.financialDuty))
    changed.add((U.futureRebate, E.cashFlowObligation, U.habitatDuty))
    assert U.review in set().union(*review_results(changed))
    assert rows(changed, EXACT_DUTY) == set()


@pytest.mark.parametrize('source', ['finance', 'unseen'])
def test_real_pyshacl_accepts_voluntary_positive_cases_when_installed(source, finance, unseen):
    pyshacl = pytest.importorskip('pyshacl')
    valid, report, message = pyshacl.validate(
        data_graph=finance if source == 'finance' else unseen,
        shacl_graph=load(SHAPES), inference='none', advanced=True,
    )
    assert valid, str(message)[:3000]


@pytest.mark.parametrize('change', ['flow', 'agreement', 'terms'])
def test_real_pyshacl_reports_selected_mismatch_when_installed(change, finance):
    pyshacl = pytest.importorskip('pyshacl')
    changed = copy_graph(finance)
    if change == 'flow':
        changed.remove((F.futureCoupon, E.cashFlowObligation, F.couponDuty))
    elif change == 'agreement':
        changed.remove((F.indenture, E.agreementObligation, F.couponDuty))
    else:
        changed.remove((F.futureCoupon, E.cashFlowTerms, F.baseTerms))
    valid, report, message = pyshacl.validate(
        data_graph=changed, shacl_graph=load(SHAPES), inference='none', advanced=True,
    )
    assert not valid
    assert list(report.subjects(SH.focusNode, F.couponReview))


def test_real_pyshacl_does_not_target_unreviewed_broken_records_when_installed(finance):
    pyshacl = pytest.importorskip('pyshacl')
    changed = copy_graph(finance)
    changed.remove((F.futureCoupon, E.cashFlowObligation, F.couponDuty))
    changed.remove((F.couponReview, RDF.type, R.ReadyForDebtFlowReview))
    valid, report, message = pyshacl.validate(
        data_graph=changed, shacl_graph=load(SHAPES), inference='none', advanced=True,
    )
    assert valid, str(message)[:2000]
