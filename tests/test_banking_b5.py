"""B5: contextual risk responses under economic, epistemic and scientific pluralism.

OWL/RDFS checks are deliberately bounded; SPARQL checks documented graph joins;
opt-in SHACL checks documentary inspection only. None establishes causal efficacy,
banking regulation, the truth of a source or successful intervention.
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
B4 = Namespace('urn:effo:banking:b4:bank:')
B5 = Namespace('urn:effo:banking:b5:bank:')
U1 = Namespace('urn:effo:banking:b1:unseen:')
U4 = Namespace('urn:effo:banking:b4:unseen:')
U5 = Namespace('urn:effo:banking:b5:unseen:')
P = Namespace('urn:effo:banking-b5:review:')
MODULE = Path('ontology/domains/banking/banking-risk-response.ttl')
SHAPES = Path('constraints/domains/banking/banking-risk-response-review.ttl')
CONTRACT = Path('docs/specifications/domains/banking-b5-competencies.json')
FIX = Path('tests/fixtures/domains/banking')
BANK = tuple(FIX / f'b{i}_{name}.ttl' for i, name in (
    (1, 'intermediation'), (2, 'banking_arrangement'),
    (3, 'banking_liquidity'), (4, 'banking_risk_transmission'),
    (5, 'banking_response')))
NOVEL = tuple(FIX / f'b{i}_{name}.ttl' for i, name in (
    (1, 'unseen_intermediary'), (2, 'unseen_arrangement'),
    (3, 'unseen_liquidity'), (4, 'unseen_risk_transmission'),
    (5, 'unseen_response')))
CORE = tuple(Path(n) for n in (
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
))
NEW_CLASS = E.RiskResponseSpecification
PROPERTIES = {E[n] for n in (
    'responseSubject', 'responseTrigger', 'responseSituation',
    'responseAlternative', 'responsePlan', 'responseCondition',
    'responseExpectedEffect', 'responseAssessment', 'responseContext',
    'responseSource', 'responseModel',
)}


def graph(path):
    return Graph().parse(ROOT / path, format='turtle')


def combine(*paths):
    result = Graph()
    for path in paths:
        result += graph(path)
    return result


def copy(g):
    cloned = Graph()
    cloned += g
    return cloned


@pytest.fixture(scope='module')
def bank():
    return combine(*BANK)


@pytest.fixture(scope='module')
def novel():
    return combine(*NOVEL)


@pytest.fixture(scope='module')
def schema():
    return combine(*CORE, MODULE)


@pytest.fixture(scope='module')
def shapes():
    return graph(SHAPES)


# This is a relational join, NOT a derivation that an intervention works.
ALIGNED_JOIN = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?response ?trigger ?subject ?alternative WHERE {
  ?response a e:RiskResponseSpecification ; e:responseSubject ?subject ;
    e:responseTrigger ?trigger ; e:responseSituation ?decision ;
    e:responseAlternative ?alternative ; e:responseContext ?context ;
    e:responseSource ?source .
  ?decision a e:DecisionSituation ; e:decisionScope ?context ;
    e:feasibleAlternative ?alternative .
  ?trigger a e:RiskTransmissionSpecification ;
    e:riskTransmissionContext ?context ; e:riskTransmissionSource ?source .
}'''

# A subject can be a wetland even when a separate agent makes the decision.
SUBJECT_PATH = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?response ?subject ?trigger WHERE {
  ?response a e:RiskResponseSpecification ; e:responseSubject ?subject ;
    e:responseTrigger ?trigger ; e:responseContext ?context .
  ?trigger a e:RiskTransmissionSpecification ; e:riskTransmissionFrom ?subject ;
    e:riskTransmissionContext ?context .
}'''


def aligned(g):
    return set(map(tuple, g.query(ALIGNED_JOIN)))


def primary_aligned(g):
    return {row for row in aligned(g) if row[0] == B5.proposedFundingResponse}


def subject_paths(g):
    return set(map(tuple, g.query(SUBJECT_PATH)))


def rdfs_types(tbox, data):
    """Finite RDFS domain/range/subclass closure, not general OWL 2 DL reasoning."""
    result = set(data.subject_objects(RDF.type))
    for sub, pred, obj in data:
        for cls in tbox.objects(pred, RDFS.domain):
            result.add((sub, cls))
        if isinstance(obj, (URIRef, BNode)):
            for cls in tbox.objects(pred, RDFS.range):
                result.add((obj, cls))
    parent = {}
    for child, ancestor in tbox.subject_objects(RDFS.subClassOf):
        parent.setdefault(child, set()).add(ancestor)
    frontier = list(result)
    while frontier:
        subject, cls = frontier.pop()
        for ancestor in parent.get(cls, ()):
            item = subject, ancestor
            if item not in result:
                result.add(item)
                frontier.append(item)
    return result


def review_violations(data, shape_graph, focus):
    selects = [str(shape_graph.value(node, SH.select)).replace('$this', '?focus')
               for node in shape_graph.objects(P.RiskResponseInspectionShape, SH.sparql)]
    assert len(selects) == 3
    return sum(len(list(data.query(query, initBindings={'focus': focus})))
               for query in selects)


def test_b5_contract_is_precise_and_reuse_first():
    contract = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert contract['stage'] == 'B5' and contract['domain'] == 'banking'
    assert 'reuse-before-minting' in contract['policy']
    assert 'open-world' in contract['policy']
    assert 'opt-in-review-only' in contract['policy']
    assert contract['ontology_module'] == str(MODULE)
    assert contract['optional_review'] == str(SHAPES)
    assert contract['owl_imports'] == [str(E['ontology/core/decisions'])]
    assert set(contract['new_vocabulary']['classes']) == {'RiskResponseSpecification'}
    assert {E[n] for n in contract['new_vocabulary']['properties']} == PROPERTIES
    assert set(contract['instance_graphs']) == {str(BANK[-1]), str(NOVEL[-1])}
    assert len(contract['competencies']) == 12
    assert len({c['id'] for c in contract['competencies']}) == 12
    assert all(c['question'] and c['boundary'] for c in contract['competencies'])
    for path in (contract['ontology_module'], contract['optional_review'],
                 *contract['instance_graphs'], *contract['reused_graphs']):
        p = Path(path)
        assert not p.is_absolute() and '..' not in p.parts and (ROOT / p).is_file(), path
    assert {'causal_effectiveness', 'empirical_truth', 'decision_execution',
            'unseen_paper_understanding'} <= set(contract['not_established'])


def test_owl_module_has_only_minimal_nonrestrictive_vocabulary():
    g = graph(MODULE)
    iri = E['ontology/domains/banking-risk-response']
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {iri}
    assert set(g.objects(iri, OWL.imports)) == {E['ontology/core/decisions']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {NEW_CLASS}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == PROPERTIES
    assert (NEW_CLASS, RDFS.subClassOf, E.InformationContent) in g
    assert (E.responseSubject, RDFS.range, E.Entity) in g
    assert (E.responseTrigger, RDFS.range, E.InformationContent) in g
    assert (E.responsePlan, RDFS.range, E.ActivityPlan) in g
    assert (E.responseAlternative, RDFS.range, E.DecisionAlternative) in g
    for predicate in PROPERTIES:
        assert (predicate, RDFS.domain, NEW_CLASS) in g
        assert len(set(g.objects(predicate, RDFS.range))) == 1
    # Only assert that *this optional module* omits restrictive axioms.
    for axiom in (OWL.equivalentClass, OWL.disjointWith, OWL.someValuesFrom,
                  OWL.allValuesFrom, OWL.oneOf, OWL.hasKey, OWL.cardinality,
                  OWL.qualifiedCardinality, OWL.propertyChainAxiom):
        assert not list(g.triples((None, axiom, None)))
    assert not list(g.subjects(RDF.type, OWL.FunctionalProperty))


@pytest.mark.parametrize('path', [BANK[-1], NOVEL[-1]])
def test_fixtures_are_kg_examples_not_additional_owl_axioms(path):
    g = graph(path)
    assert len(g) >= 15
    for type_ in (OWL.Ontology, OWL.Class, OWL.ObjectProperty,
                  OWL.DatatypeProperty):
        assert not list(g.subjects(RDF.type, type_))
    assert not list(g.triples((None, OWL.sameAs, None)))


def test_b1_to_b5_banking_alignment_is_source_and_context_specific(bank):
    assert primary_aligned(bank) == {
        (B5.proposedFundingResponse, B4.transmission, B1.mutual, B1.reserveOption),
        (B5.proposedFundingResponse, B4.transmission, B1.mutual, B1.marketFundingOption),
    }
    assert (B5.competingResponse, B4.alternative, B1.mutual,
            B5.alternativeFacility) in aligned(bank)
    assert (B5.competingResponse, E.responseSource, B1.alternativeReport) in bank


def test_b1_to_b5_unfamiliar_cooperative_alignment(novel):
    assert aligned(novel) == {
        (U5.cooperativeResponse, U4.transmission, U1.waterTrust, U1.rationing),
        (U5.cooperativeResponse, U4.transmission, U1.waterTrust, U1.novelOption),
    }


def test_ecological_path_does_not_require_agent_subject_or_banking(novel, schema):
    assert (U5.ecologicalResponse, U4.upstreamWetland, U4.ecologicalPath) in subject_paths(novel)
    assert (U5.ecologicalDecision, E.decisionMaker, U1.waterTrust) in novel
    types = rdfs_types(schema, novel)
    assert (U4.upstreamWetland, E.Entity) in types
    assert (U4.upstreamWetland, E.EconomicAgent) not in types
    assert (U5.ecologicalResponse, E.InformationContent) in types
    assert not list(novel.subjects(RDF.type, E.Bank))


def test_changing_response_context_breaks_only_affected_join(bank):
    changed = copy(bank)
    changed.set((B5.proposedFundingResponse, E.responseContext, B1.futureContext))
    assert primary_aligned(changed) == set()
    assert (B5.proposedFundingResponse, E.responseExpectedEffect,
            B5.potentialFundingRelief) in changed
    assert (B4.transmission, E.riskTransmissionSource, B1.researchReport) in changed
    assert (B1.reportedArgument, E.assertsContent, B1.riskClaim) in changed


def test_changing_response_source_breaks_join_without_erasing_model(bank):
    changed = copy(bank)
    changed.set((B5.proposedFundingResponse, E.responseSource, B1.alternativeReport))
    assert primary_aligned(changed) == set()
    assert (B5.proposedFundingResponse, E.responseModel, B2.balanceSheetModel) in changed


def test_one_removed_candidate_is_not_global_negation(bank):
    changed = copy(bank)
    changed.remove((B5.proposedFundingResponse, E.responseAlternative, B1.reserveOption))
    assert primary_aligned(changed) == {
        (B5.proposedFundingResponse, B4.transmission, B1.mutual, B1.marketFundingOption)}
    assert (B5.reportedSelection, E.selectedAlternative, B1.reserveOption) in changed
    assert (B5.competingResponse, RDF.type, NEW_CLASS) in changed


def test_recorded_choice_and_plan_do_not_entail_execution(schema, bank, novel):
    for g, response, plan in ((bank, B5.proposedFundingResponse, B1.proposedReallocation),
                              (novel, U5.ecologicalResponse, U5.ecologicalPlan)):
        types = rdfs_types(schema, g)
        assert (response, E.InformationContent) in types
        assert (plan, E.ActivityPlan) in types
        for forbidden in (E.PaymentActivity, E.SettlementActivity,
                          E.EconomicTransaction, E.FinancialLossEvent,
                          E.RealisedOutcomeRecord):
            assert (response, forbidden) not in types
            assert (plan, forbidden) not in types
    assert (B5.reportedSelection, RDF.type, E.ObservedChoiceRecord) in bank
    assert not list(bank.objects(B5.reportedSelection, E.choiceOccurrence))


def test_untyped_response_gets_rdfs_domain_range_but_not_bank_role(schema):
    bare = Graph()
    x = URIRef('urn:effo:b5:future:response')
    y = URIRef('urn:effo:b5:future:option')
    bare.add((x, E.responseAlternative, y))
    t = rdfs_types(schema, bare)
    assert (x, NEW_CLASS) in t
    assert (x, E.InformationContent) in t
    assert (y, E.DecisionAlternative) in t
    assert (x, E.EconomicAgent) not in t
    assert (y, E.FinancialInstrument) not in t


def test_new_external_terms_can_enrich_unseen_kg_without_ontology_changes(novel):
    before = aligned(novel)
    ext = Namespace('urn:external:unknown-research:')
    expanded = copy(novel)
    expanded.add((U5.restoreConnectivity, ext.proposedActionUnder, ext.hydrologyModel))
    expanded.add((ext.hydrologyModel, RDF.type, ext.LocalHydrologyTheory))
    assert aligned(expanded) == before
    assert (U5.ecologicalResponse, E.responseAlternative, U5.restoreConnectivity) in expanded


def test_incomplete_future_response_is_permitted(schema, novel, shapes):
    types = rdfs_types(schema, novel)
    assert (U5.incompleteModelResponse, NEW_CLASS) in types
    assert (U5.hypotheticalSubject, E.Entity) in types
    assert (U5.hypotheticalSubject, E.EconomicAgent) not in types
    assert not list(shapes.triples((None, SH.targetClass, NEW_CLASS)))
    assert not list(novel.triples((U5.incompleteModelResponse, E.responsePlan, None)))


def test_all_effo_instance_terms_are_declared_in_live_schemas(schema):
    defined = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual}
    for path in (BANK[-1], NOVEL[-1]):
        g = graph(path)
        for sub, predicate, obj in g:
            if str(predicate).startswith(str(E)):
                assert any((predicate, RDF.type, x) in schema for x in defined), predicate
            if predicate == RDF.type and str(obj).startswith(str(E)):
                assert (obj, RDF.type, OWL.Class) in schema, obj


def test_opt_in_review_shape_contains_no_global_closure_or_values(shapes):
    assert set(shapes.subjects(SH.targetClass, P.ReadyForRiskResponseReview)) == {
        P.RiskResponseInspectionShape}
    assert not list(shapes.triples((None, SH.closed, None)))
    selects = [str(shapes.value(node, SH.select))
               for node in shapes.objects(P.RiskResponseInspectionShape, SH.sparql)]
    assert len(selects) == 3
    assert all('VALUES' not in q.upper() for q in selects)
    assert all('$this' in q for q in selects)


def test_review_queries_accept_bank_and_unfamiliar_examples(bank, novel, shapes):
    assert review_violations(bank, shapes, B5.inspection) == 0
    assert review_violations(novel, shapes, U5.inspection) == 0


def test_review_detects_wrong_source_or_source_context(bank, shapes):
    changed = copy(bank)
    changed.set((B5.inspection, P.source, B1.alternativeReport))
    assert review_violations(changed, shapes, B5.inspection) >= 1
    changed2 = copy(bank)
    changed2.set((B5.inspection, P.context, B1.futureContext))
    assert review_violations(changed2, shapes, B5.inspection) >= 1


def test_review_detects_alternative_not_in_selected_response(bank, shapes):
    changed = copy(bank)
    changed.set((B5.inspection, P.alternative, B1.otherOption))
    assert review_violations(changed, shapes, B5.inspection) >= 1


def test_review_detects_alternative_not_feasible_in_reviewed_decision(bank, shapes):
    changed = copy(bank)
    changed.set((B5.inspection, P.alternative, B5.alternativeFacility))
    changed.add((B5.proposedFundingResponse, E.responseAlternative, B5.alternativeFacility))
    assert review_violations(changed, shapes, B5.inspection) >= 1


def test_review_detects_wrong_selected_plan(novel, shapes):
    changed = copy(novel)
    changed.set((U5.inspection, P.plan, U5.ecologicalPlan))
    assert review_violations(changed, shapes, U5.inspection) >= 1


def test_actual_pyshacl_review_accepts_and_rejects_adversarial_cases(bank, novel, shapes):
    """Requires pinned pySHACL in GitHub CI; no skip/xfail in the strict runner."""
    from pyshacl import validate

    def valid(data):
        success, _, report = validate(data, shacl_graph=shapes,
                                      inference='none', advanced=True)
        assert 'Validation Failure' not in str(report), str(report)
        return success

    assert valid(bank)
    assert valid(novel)
    wrong = copy(bank)
    wrong.set((B5.inspection, P.source, B1.alternativeReport))
    assert not valid(wrong)
    wrong = copy(novel)
    wrong.set((U5.inspection, P.alternative, U1.exchange))
    assert not valid(wrong)
    partial = copy(novel)
    partial.add((U5.otherUnreviewedResponse, RDF.type, NEW_CLASS))
    assert valid(partial)
