"""B3: conservative banking balance-sheet/liquidity semantics and KG competencies.

The ontology is an optional information model, not a financial calculator, an
accounting identity, a scientific truth oracle, or a numerical solvency test.
Tests distinguish direct RDF queries, bounded RDFS type entailment and opt-in
pySHACL inspection. The existing OWL CI separately checks reasoner closure.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
B1 = Namespace('urn:effo:banking:b1:bank:')
B2 = Namespace('urn:effo:banking:b2:bank:')
B3 = Namespace('urn:effo:banking:b3:bank:')
U1 = Namespace('urn:effo:banking:b1:unseen:')
U2 = Namespace('urn:effo:banking:b2:unseen:')
U3 = Namespace('urn:effo:banking:b3:unseen:')
P = Namespace('urn:effo:banking-b3:review:')

MODULE = Path('ontology/domains/banking/banking-balance-sheet-liquidity.ttl')
POLICY = Path('constraints/domains/banking/banking-balance-sheet-liquidity-review.ttl')
CONTRACT = Path('docs/specifications/domains/banking-b3-competencies.json')
FIX = Path('tests/fixtures/domains/banking')
BANK = ('b1_intermediation.ttl', 'b2_banking_arrangement.ttl', 'b3_banking_liquidity.ttl')
NOVEL = ('b1_unseen_intermediary.ttl', 'b2_unseen_arrangement.ttl', 'b3_unseen_liquidity.ttl')
CORE = (
    'ontology/foundations/entity.ttl',
    'ontology/foundations/relation.ttl',
    'ontology/foundations/epistemology.ttl',
    'ontology/foundations/context.ttl',
    'ontology/core/agents.ttl',
    'ontology/core/resources.ttl',
    'ontology/core/rights-obligations.ttl',
    'ontology/core/value-money.ttl',
    'ontology/core/activities.ttl',
    'ontology/core/financial-instruments.ttl',
    'ontology/core/measurement.ttl',
    'ontology/core/decisions.ttl',
)
CLASSES = {E.PositionCompositionSpecification, E.FundingLiquidityScenarioSpecification}
PROPERTIES = {E[name] for name in (
    'positionCompositionSubject', 'positionCompositionPosition',
    'positionCompositionMeasurement', 'positionCompositionContext',
    'positionCompositionSource', 'positionCompositionModel',
    'liquidityScenarioSubject', 'liquidityScenarioComposition',
    'liquidityScenarioCondition', 'liquidityScenarioFlow',
    'liquidityScenarioAssessment', 'liquidityScenarioContext',
    'liquidityScenarioSource', 'liquidityScenarioModel',
)}


def read(path: str | Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def combine(*paths: str | Path) -> Graph:
    result = Graph()
    for path in paths:
        result += read(path)
    return result


def clone(g: Graph) -> Graph:
    copy = Graph()
    copy += g
    return copy


@pytest.fixture(scope='module')
def bank():
    return combine(*(FIX / name for name in BANK))


@pytest.fixture(scope='module')
def unseen():
    return combine(*(FIX / name for name in NOVEL))


@pytest.fixture(scope='module')
def schema():
    return combine(*(Path(name) for name in CORE), MODULE,
                   Path('ontology/domains/banking/banking-intermediation.ttl'))


@pytest.fixture(scope='module')
def shapes():
    return read(POLICY)


def rdfs_types(tbox: Graph, data: Graph) -> set[tuple]:
    """Only subclass/domain/range chaining; not the full RDFS or OWL semantics."""
    result = set(data.subject_objects(RDF.type))
    for subject, predicate, obj in data:
        for domain in tbox.objects(predicate, RDFS.domain):
            result.add((subject, domain))
        if isinstance(obj, (URIRef, BNode)):
            for range_ in tbox.objects(predicate, RDFS.range):
                result.add((obj, range_))
    parents: dict = {}
    for child, parent in tbox.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(parent)
    todo = list(result)
    while todo:
        subject, current = todo.pop()
        for parent in parents.get(current, ()):
            next_type = (subject, parent)
            if next_type not in result:
                result.add(next_type)
                todo.append(next_type)
    return result


JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?view ?scenario ?arr ?agent ?position ?src WHERE {
    ?view a e:PositionCompositionSpecification ;
          e:positionCompositionSubject ?agent ;
          e:positionCompositionPosition ?position ;
          e:positionCompositionContext ?ctx ;
          e:positionCompositionSource ?src .
    ?scenario a e:FundingLiquidityScenarioSpecification ;
          e:liquidityScenarioComposition ?view ;
          e:liquidityScenarioContext ?ctx ;
          e:liquidityScenarioSource ?src .
    ?arr e:intermediationIntermediary ?agent ;
         e:intermediationFundingPosition ?position ;
         e:intermediationContext ?ctx ;
         e:intermediationSource ?src .
    ?position e:positionBearer ?agent ; e:positionContext ?ctx .
}'''


def related(g: Graph) -> set[tuple]:
    return set(map(tuple, g.query(JOIN)))


def test_machine_contract_paths_scope_and_reuse():
    spec = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert (spec['stage'], spec['domain']) == ('B3', 'banking')
    assert 'reuse-before-minting' in spec['policy']
    assert spec['ontology_module'] == str(MODULE)
    assert spec['optional_review'] == str(POLICY)
    assert spec['owl_imports'] == [str(E['ontology/core/measurement'])]
    assert {E[n] for n in spec['new_vocabulary']['classes']} == CLASSES
    assert {E[n] for n in spec['new_vocabulary']['properties']} == PROPERTIES
    for name in [str(MODULE), str(POLICY), *spec['reused_graphs'], *spec['instance_graphs']]:
        path = Path(name)
        assert not path.is_absolute() and '..' not in path.parts
        assert (ROOT / path).is_file(), path
    cases = spec['competencies']
    assert len(cases) >= 10
    assert len({c['id'] for c in cases}) == len(cases)
    assert all(c['question'] and c['boundary'] for c in cases)
    assert {'scientific_truth', 'real_world_liquidity', 'accounting_recognition',
            'financial_solvency', 'regulatory_compliance'} <= set(spec['not_established'])


def test_module_is_a_small_theory_neutral_optional_ontology():
    g = read(MODULE)
    iri = E['ontology/domains/banking-balance-sheet-liquidity']
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {iri}
    assert set(g.objects(iri, OWL.imports)) == {E['ontology/core/measurement']}
    assert set(g.subjects(RDF.type, OWL.Class)) == CLASSES
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == PROPERTIES
    for cls in CLASSES:
        assert (cls, RDFS.subClassOf, E.InformationContent) in g
    for prop in PROPERTIES:
        assert len(list(g.objects(prop, RDFS.domain))) == 1
        assert len(list(g.objects(prop, RDFS.range))) == 1
    assert (E.positionCompositionPosition, RDFS.range, E.FinancialPosition) in g
    assert (E.positionCompositionMeasurement, RDFS.range, E.EconomicMeasurementRecord) in g
    assert (E.liquidityScenarioFlow, RDFS.range, E.ContractualCashFlow) in g
    for axiom in (OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
                  OWL.someValuesFrom, OWL.allValuesFrom, OWL.oneOf,
                  OWL.hasKey, OWL.cardinality, OWL.qualifiedCardinality):
        assert not list(g.triples((None, axiom, None)))
    assert not list(g.subjects(RDF.type, OWL.FunctionalProperty))


@pytest.mark.parametrize('name', [BANK[-1], NOVEL[-1]])
def test_instances_contain_no_new_tbox_or_identity_axioms(name):
    g = read(FIX / name)
    assert len(g) > 15
    for type_ in (OWL.Ontology, OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        assert not list(g.subjects(RDF.type, type_))
    assert not list(g.triples((None, OWL.sameAs, None)))


def test_b1_b2_b3_composition_is_context_and_source_qualified(bank, unseen):
    assert related(bank) == {(B3.composition, B3.scenario, B2.intermediation,
                              B1.mutual, B1.depositLiability, B1.researchReport)}
    assert related(unseen) == {(U3.composition, U3.scenario, U2.intermediation,
                                U1.waterTrust, U1.trustPosition, U1.studySource)}


@pytest.mark.parametrize('subject,predicate,replacement', [
    (B3.scenario, E.liquidityScenarioContext, B1.futureContext),
    (B3.scenario, E.liquidityScenarioSource, B1.alternativeReport),
    (B3.composition, E.positionCompositionPosition, B1.householdDepositAsset),
    (B2.intermediation, E.intermediationFundingPosition, B1.householdDepositAsset),
])
def test_mutated_context_source_position_blocks_join_but_preserves_claim(
        bank, subject, predicate, replacement):
    g = clone(bank)
    g.remove((subject, predicate, None))
    g.add((subject, predicate, replacement))
    assert not related(g)
    assert (B1.reportedArgument, E.assertsContent, B1.riskClaim) in g
    assert (B1.assessment, E.assessmentConclusion, E.Inconclusive) in g


def test_composition_is_neither_balance_sheet_equality_nor_actual_liquidity(bank, unseen):
    for graph, view, sc in ((bank, B3.composition, B3.scenario),
                            (unseen, U3.composition, U3.scenario)):
        assert (view, RDF.type, E.PositionCompositionSpecification) in graph
        assert (sc, RDF.type, E.FundingLiquidityScenarioSpecification) in graph
        assert (sc, RDF.type, E.PaymentActivity) not in graph
        assert (sc, RDF.type, E.SettlementActivity) not in graph
        assert (sc, RDF.type, E.FinancialLossEvent) not in graph
        assert (view, RDF.type, E.AccountingFinancialStatement) not in graph
    assert (B1.reportedDepositStock, E.measurementSubject, B1.depositLiability) in bank
    assert B1.reportedDepositStock != B1.depositLiability
    assert (B3.scenario, E.liquidityScenarioFlow, B1.promisedWithdrawal) in bank
    assert (B1.promisedWithdrawal, RDF.type, E.ContingentCashFlow) in bank
    assert not list(bank.subjects(RDF.type, E.PaymentActivity))


def test_unfamiliar_domain_does_not_need_deposit_or_complete_balance_sheet(unseen):
    assert (U3.composition, E.positionCompositionPosition, U1.trustPosition) in unseen
    assert not list(unseen.objects(U3.composition, E.positionCompositionMeasurement))
    assert not list(unseen.objects(U3.scenario, E.liquidityScenarioFlow))
    assert (U1.conditionalCover, RDF.type, E.FinancialInstrument) in unseen
    assert (U1.conditionalCover, RDF.type, E.DepositInstrument) not in unseen
    assert not list(unseen.subjects(RDF.type, E.Firm))
    assert (U3.changedContextScenario, E.liquidityScenarioContext, U1.changedSeason) in unseen
    assert (U1.targetAssessment, E.assessmentConclusion, E.Inconclusive) in unseen


def test_bounded_symbolic_rdfs_inference(schema, bank, unseen):
    bank_types = rdfs_types(schema, bank)
    unseen_types = rdfs_types(schema, unseen)
    for inference in [
        (B3.composition, E.InformationContent),
        (B3.scenario, E.InformationContent),
        (B1.reportedDepositStock, E.EconomicMeasurementRecord),
        (B1.depositLiability, E.FinancialPosition),
        (B1.promisedWithdrawal, E.ContractualCashFlow),
    ]:
        assert inference in bank_types, inference
    for inference in [
        (U3.composition, E.InformationContent),
        (U3.scenario, E.InformationContent),
        (U1.trustPosition, E.FinancialPosition),
        (U1.waterTrust, E.EconomicAgent),
    ]:
        assert inference in unseen_types, inference
    # The domains/ranges add useful types to entirely new RDF instances.
    new_data = Graph()
    view = URIRef('urn:effo:banking:b3:unknown-composition')
    position = URIRef('urn:effo:banking:b3:unknown-position')
    scenario = URIRef('urn:effo:banking:b3:unknown-scenario')
    measurement = URIRef('urn:effo:banking:b3:unknown-measurement')
    new_data.add((view, E.positionCompositionPosition, position))
    new_data.add((view, E.positionCompositionMeasurement, measurement))
    new_data.add((scenario, E.liquidityScenarioComposition, view))
    types = rdfs_types(schema, new_data)
    for inferred in [
        (view, E.PositionCompositionSpecification),
        (view, E.InformationContent),
        (scenario, E.FundingLiquidityScenarioSpecification),
        (scenario, E.InformationContent),
        (position, E.FinancialPosition),
        (measurement, E.EconomicMeasurementRecord),
    ]:
        assert inferred in types, inferred
    for forbidden in (E.PaymentActivity, E.FinancialLossEvent, E.Bank,
                      E.AccountingFinancialStatement, E.RealisedOutcomeRecord):
        assert (scenario, forbidden) not in types
        assert (view, forbidden) not in types


def test_every_reused_effo_iri_is_declared_in_canonical_schema(schema):
    term_kinds = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
                  OWL.NamedIndividual}
    for filename in (BANK[-1], NOVEL[-1]):
        data = read(FIX / filename)
        for subject, predicate, value in data:
            if str(predicate).startswith(str(E)):
                assert any((predicate, RDF.type, kind) in schema for kind in term_kinds), predicate
            if predicate == RDF.type and str(value).startswith(str(E)):
                assert any((value, RDF.type, kind) in schema for kind in term_kinds), value


def test_review_is_opt_in_and_not_closed_world(shapes):
    assert set(shapes.subjects(SH.targetClass, P.ReadyForFundingLiquidityReview))
    for cls in CLASSES:
        assert not list(shapes.triples((None, SH.targetClass, cls)))
    assert not list(shapes.triples((None, SH.closed, None)))
    assert len(list(shapes.objects(P.FundingLiquidityInspectionShape, SH.sparql))) == 2


def test_review_sparql_witnesses_detect_wrong_links(bank, unseen, shapes):
    selects = [str(shapes.value(node, SH.select)).replace('$this', '?focus')
               for node in shapes.objects(P.FundingLiquidityInspectionShape, SH.sparql)]

    def problems(g: Graph, target: URIRef) -> int:
        return sum(len(list(g.query(query, initBindings={'focus': target})))
                   for query in selects)

    assert problems(bank, B3.inspection) == 0
    assert problems(unseen, U3.inspection) == 0
    for pred, bad in [
        (P.position, B1.householdDepositAsset),
        (P.measurement, B1.bankLoanAsset),
        (P.flow, B1.depositLiability),
        (P.source, B1.alternativeReport),
        (P.context, B1.futureContext),
    ]:
        mutated = clone(bank)
        mutated.set((B3.inspection, pred, bad))
        assert problems(mutated, B3.inspection), pred


def test_real_pyshacl_positive_adversarial_and_unreviewed_instances(bank, unseen, shapes):
    from pyshacl import validate
    for data in (bank, unseen):
        valid, _, report = validate(data_graph=data, shacl_graph=shapes,
                                    inference='none', advanced=True)
        assert valid, str(report)
    for predicate, bad in [
        (P.position, B1.householdDepositAsset),
        (P.measurement, B1.bankLoanAsset),
        (P.flow, B1.depositLiability),
        (P.source, B1.alternativeReport),
        (P.context, B1.futureContext),
    ]:
        changed = clone(bank)
        changed.set((B3.inspection, predicate, bad))
        valid, _, _ = validate(data_graph=changed, shacl_graph=shapes,
                               inference='none', advanced=True)
        assert not valid, predicate
    unreviewed = clone(bank)
    unreviewed.add((B3.unreviewed, RDF.type, E.FundingLiquidityScenarioSpecification))
    unreviewed.add((B3.unreviewed, E.liquidityScenarioCondition, B1.alternativeRiskClaim))
    valid, _, report = validate(data_graph=unreviewed, shacl_graph=shapes,
                                inference='none', advanced=True)
    assert valid, str(report)
