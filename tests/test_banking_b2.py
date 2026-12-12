"""B2 banking: conservative intermediation-arrangement semantics and competencies.

This is a modular OWL/RDF addition, not a banking ontology replacement.
Python tests use direct RDF/SPARQL, a declared bounded RDFS closure, and an
optional pySHACL inspection policy. HermiT/OWL CI supplies separate validation.
No fixture claims a bank is real, an economic proposition true, or one banking
mechanism empirically or causally established.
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
U1 = Namespace('urn:effo:banking:b1:unseen:')
B2 = Namespace('urn:effo:banking:b2:bank:')
U2 = Namespace('urn:effo:banking:b2:unseen:')
P = Namespace('urn:effo:banking-b2:review:')
MODULE = Path('ontology/domains/banking/banking-intermediation.ttl')
POLICY = Path('constraints/domains/banking/banking-intermediation-review.ttl')
CONTRACT = Path('docs/specifications/domains/banking-b2-competencies.json')
B1_BANK = Path('tests/fixtures/domains/banking/b1_intermediation.ttl')
B1_UNSEEN = Path('tests/fixtures/domains/banking/b1_unseen_intermediary.ttl')
B2_BANK = Path('tests/fixtures/domains/banking/b2_banking_arrangement.ttl')
B2_UNSEEN = Path('tests/fixtures/domains/banking/b2_unseen_arrangement.ttl')

# Canonical module paths are mandatory in the full repository. No CI skips.
FOUNDATION_CORE = [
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
]
NEW_CLASS = E.IntermediationArrangementSpecification
NEW_PROPERTIES = {
    E.intermediationIntermediary,
    E.intermediationFundingPosition,
    E.intermediationDeploymentPosition,
    E.intermediationContext,
    E.intermediationSource,
    E.intermediationProposition,
    E.intermediationModel,
}


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def merged(*paths: Path) -> Graph:
    g = Graph()
    for path in paths:
        g += load(path)
    return g


@pytest.fixture(scope='module')
def bank():
    return merged(B1_BANK, B2_BANK)


@pytest.fixture(scope='module')
def novel():
    return merged(B1_UNSEEN, B2_UNSEEN)


@pytest.fixture(scope='module')
def schema():
    return merged(*(Path(p) for p in FOUNDATION_CORE), MODULE)


@pytest.fixture(scope='module')
def shapes():
    return load(POLICY)


def copy_graph(g: Graph) -> Graph:
    new = Graph()
    new += g
    return new


def bounded_rdfs_types(tbox: Graph, data: Graph) -> set[tuple]:
    """Sound subclass/domain/range fragment, NOT full RDFS or OWL 2 DL."""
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
    agenda = list(result)
    while agenda:
        subject, current = agenda.pop()
        for parent in parents.get(current, ()):
            new = (subject, parent)
            if new not in result:
                result.add(new)
                agenda.append(new)
    return result


# An explicit, context-sensitive graph query; it does not invent causal
# connections between the two sides of any arrangement.
COMPOSITION_QUERY = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?arr ?intermediary ?funding ?deployment ?source WHERE {
  ?arr a e:IntermediationArrangementSpecification ;
       e:intermediationIntermediary ?intermediary ;
       e:intermediationFundingPosition ?funding ;
       e:intermediationContext ?ctx ;
       e:intermediationSource ?source .
  ?role e:roleBearer ?intermediary ; e:roleType e:IntermediaryRole ;
        e:assignmentContext ?ctx .
  ?funding e:positionBearer ?intermediary ; e:positionContext ?ctx .
  OPTIONAL { ?arr e:intermediationDeploymentPosition ?deployment . }
  FILTER(!BOUND(?deployment) || EXISTS {
     ?deployment e:positionBearer ?intermediary ; e:positionContext ?ctx .
  })
}'''


def composed(g):
    return set(map(tuple, g.query(COMPOSITION_QUERY)))


def test_b2_contract_is_additive_machine_readable_and_non_prescriptive():
    d = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert d['stage'] == 'B2' and d['domain'] == 'banking'
    assert 'reuse-before-minting' in d['policy']
    assert d['ontology_module'] == str(MODULE)
    assert d['optional_review'] == str(POLICY)
    assert set(d['new_vocabulary']['classes']) == {'IntermediationArrangementSpecification'}
    assert {E[name] for name in d['new_vocabulary']['properties']} == NEW_PROPERTIES
    assert d['owl_imports'] == ['https://w3id.org/effo/ontology/core/financial-instruments']
    ids = [item['id'] for item in d['competencies']]
    assert len(ids) >= 8 and len(ids) == len(set(ids))
    assert all(item['question'] and item['boundary'] for item in d['competencies'])
    for path in [d['ontology_module'], d['optional_review'], *d['instance_graphs'], *d['reused_graphs']]:
        p = Path(path)
        assert not p.is_absolute() and '..' not in p.parts and (ROOT / p).is_file(), path
    assert {'scientific_truth', 'empirical_model_validity',
            'bank_licensing_or_legal_status'} <= set(d['not_established'])


def test_owl_module_is_standalone_optional_and_theory_neutral():
    g = load(MODULE)
    iri = E['ontology/domains/banking-intermediation']
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {iri}
    assert set(g.objects(iri, OWL.imports)) == {
        E['ontology/core/financial-instruments']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {NEW_CLASS}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == NEW_PROPERTIES
    assert (NEW_CLASS, RDFS.subClassOf, E.InformationContent) in g
    for pred in NEW_PROPERTIES:
        assert (pred, RDFS.domain, NEW_CLASS) in g
        assert list(g.objects(pred, RDFS.range)), pred
    assert (E.intermediationIntermediary, RDFS.range, E.Entity) in g
    assert (E.intermediationFundingPosition, RDFS.range, E.FinancialPosition) in g
    assert (E.intermediationDeploymentPosition, RDFS.range, E.FinancialPosition) in g
    # These axioms are not prohibited globally; B2 deliberately does not need
    # closed-world assumptions, compulsory banking models or cardinality claims.
    for axiom in (OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
                  OWL.someValuesFrom, OWL.allValuesFrom, OWL.oneOf,
                  OWL.hasKey, OWL.cardinality, OWL.qualifiedCardinality):
        assert not list(g.triples((None, axiom, None))), axiom
    assert not list(g.subjects(RDF.type, OWL.FunctionalProperty))


@pytest.mark.parametrize('path', [B2_BANK, B2_UNSEEN])
def test_new_examples_are_kg_data_not_canonical_ontology_axioms(path):
    g = load(path)
    assert len(g) >= 15
    assert not list(g.subjects(RDF.type, OWL.Ontology))
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        assert not list(g.subjects(RDF.type, kind))
    assert not list(g.triples((None, OWL.sameAs, None)))


def test_same_graph_query_works_with_bank_and_incomplete_unseen_intermediary(bank, novel):
    assert composed(bank) == {
        (B2.intermediation, B1.mutual, B1.depositLiability,
         B1.bankLoanAsset, B1.researchReport)}
    assert composed(novel) == {
        (U2.intermediation, U1.waterTrust, U1.trustPosition,
         None, U1.studySource)}


def test_changing_context_rejects_a_join_without_erasing_its_claim(bank):
    changed = copy_graph(bank)
    changed.set((B2.intermediation, E.intermediationContext, B1.futureContext))
    assert composed(changed) == set()
    assert (B2.intermediation, E.intermediationProposition, B1.riskClaim) in changed
    assert (B1.reportedArgument, E.assertsContent, B1.riskClaim) in changed
    assert (B1.depositLiability, E.positionInstrument, B1.customerDeposit) in changed


def test_changing_deployment_bearer_rejects_an_incompatible_join(bank):
    changed = copy_graph(bank)
    changed.set((B1.bankLoanAsset, E.positionBearer, B1.enterprise))
    assert not composed(changed)
    assert (B2.intermediation, E.intermediationDeploymentPosition,
            B1.bankLoanAsset) in changed


def test_b2_no_necessary_two_sidedness_or_bank_licence(novel):
    assert not list(novel.objects(U2.intermediation, E.intermediationDeploymentPosition))
    assert (U1.conditionalCover, RDF.type, E.FinancialInstrument) in novel
    assert (U1.conditionalCover, RDF.type, E.DepositInstrument) not in novel
    assert (U1.waterTrust, RDF.type, E.Firm) not in novel
    assert (U2.alternativeModelArrangement, E.intermediationIntermediary,
            U2.agentRepresentation) in novel
    assert (U2.agentRepresentation, RDF.type, E.ModelAgentRepresentation) in novel


def test_real_symbolic_inference_from_existing_schema_hierarchy(schema, bank, novel):
    bank_types = bounded_rdfs_types(schema, bank)
    unseen_types = bounded_rdfs_types(schema, novel)
    for inferred in [
        (B2.intermediation, E.InformationContent),
        (B2.alternative, E.InformationContent),
        (B1.depositLiability, E.FinancialPosition),
        (B1.customerDeposit, E.FinancialInstrument),
        (B1.mutual, E.EconomicAgent),
        (B2.balanceSheetModel, E.InformationContent),
    ]:
        assert inferred in bank_types, inferred
    for inferred in [
        (U2.intermediation, E.InformationContent),
        (U2.alternativeModelArrangement, E.InformationContent),
        (U1.conditionalCover, E.FinancialInstrument),
        (U1.waterTrust, E.EconomicAgent),
        (U2.agentRepresentation, E.InformationContent),
    ]:
        assert inferred in unseen_types, inferred
    # Assert domain/range entailments even when the new instance is untyped.
    untyped = Graph()
    temp = URIRef('urn:effo:banking:b2:untyped-arrangement')
    candidate = URIRef('urn:effo:banking:b2:untyped-position')
    untyped.add((temp, E.intermediationFundingPosition, candidate))
    types = bounded_rdfs_types(schema, untyped)
    assert (temp, NEW_CLASS) in types
    assert (temp, E.InformationContent) in types
    assert (candidate, E.FinancialPosition) in types


def test_model_intermediary_is_not_inferred_to_be_a_real_economic_agent(schema, novel):
    types = bounded_rdfs_types(schema, novel)
    assert (U2.agentRepresentation, E.Entity) in types
    assert (U2.agentRepresentation, E.ModelAgentRepresentation) in types
    assert (U2.agentRepresentation, E.EconomicAgent) not in types
    assert (U2.agentRepresentation, E.Organisation) not in types
    assert (U2.agentRepresentation, E.Firm) not in types


def test_inferences_never_assert_actual_payment_loss_or_certified_truth(schema, bank, novel):
    for graph, arrangement in ((bank, B2.intermediation), (novel, U2.intermediation)):
        entailed = bounded_rdfs_types(schema, graph)
        for forbidden in (E.PaymentActivity, E.SettlementActivity,
                          E.FinancialLossEvent, E.RealisedOutcomeRecord,
                          E.EconomicTransaction):
            assert (arrangement, forbidden) not in entailed
    assert (B1.assessment, E.assessmentConclusion, E.Inconclusive) in bank
    assert (U1.targetAssessment, E.assessmentConclusion, E.Inconclusive) in novel
    assert (B2.alternative, E.intermediationProposition, B1.alternativeRiskClaim) in bank


def test_all_effo_terms_used_in_new_kg_examples_are_declared(schema):
    kinds = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual}
    for path in (B2_BANK, B2_UNSEEN):
        g = load(path)
        for s, p, o in g:
            if str(p).startswith(str(E)):
                assert any((p, RDF.type, k) in schema for k in kinds), p
            if p == RDF.type and str(o).startswith(str(E)):
                assert any((o, RDF.type, k) in schema for k in kinds), o


def test_optional_shapes_do_not_target_all_arrangements(shapes):
    assert set(shapes.subjects(SH.targetClass, P.ReadyForIntermediationReview))
    assert not list(shapes.triples((None, SH.targetClass, NEW_CLASS)))
    assert not list(shapes.triples((None, SH.closed, None)))
    for node in shapes.subjects(SH.targetClass, P.ReadyForIntermediationReview):
        assert (node, RDF.type, SH.NodeShape) in shapes


def test_sparql_review_controls_accept_positive_and_detect_mutations(bank, novel, shapes):
    """Independent lightweight SELECT check; pySHACL below is authoritative."""
    queries = [str(shapes.value(n, SH.select)).replace('$this', '?focus')
               for n in shapes.objects(P.IntermediationInspectionShape, SH.sparql)]
    assert len(queries) == 2

    def violations(graph, focus):
        return sum(len(list(graph.query(q, initBindings={'focus': focus}))) for q in queries)

    assert violations(bank, B2.inspection) == 0
    assert violations(novel, U2.inspection) == 0
    wrong_source = copy_graph(bank)
    wrong_source.set((B2.intermediation, E.intermediationSource, B1.alternativeReport))
    assert violations(wrong_source, B2.inspection)
    wrong_position = copy_graph(bank)
    wrong_position.set((B2.inspection, P.fundingPosition, B1.householdDepositAsset))
    assert violations(wrong_position, B2.inspection)


def test_actual_pyshacl_review_is_opt_in_and_adversarial(bank, novel, shapes):
    from pyshacl import validate

    def conforms(g):
        result, _, report = validate(data_graph=g, shacl_graph=shapes,
                                     advanced=True, inference='none')
        return bool(result), str(report)

    for g in (bank, novel):
        valid, report = conforms(g)
        assert valid, report
    mismatched = copy_graph(bank)
    mismatched.set((B2.inspection, P.source, B1.alternativeReport))
    assert not conforms(mismatched)[0]
    bad = copy_graph(novel)
    bad.remove((U2.inspection, P.source, U1.studySource))
    assert not conforms(bad)[0]
    # Removing the voluntary review marking leaves an incomplete or contested
    # description representable; SHACL does NOT police all ontology instances.
    bad.remove((U2.inspection, RDF.type, P.ReadyForIntermediationReview))
    assert conforms(bad)[0]
