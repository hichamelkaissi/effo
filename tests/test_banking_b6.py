"""B6: open-world, source-qualified institutional oversight and governance.

RDFS tests demonstrate bounded logical classification, while SPARQL tests
inspect specific graph joins. SHACL is an opt-in documentary consistency
review; none of these checks proves that a rule applies, is obeyed or is law.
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
B5 = Namespace('urn:effo:banking:b5:bank:')
B6 = Namespace('urn:effo:banking:b6:bank:')
U1 = Namespace('urn:effo:banking:b1:unseen:')
U2 = Namespace('urn:effo:banking:b2:unseen:')
U4 = Namespace('urn:effo:banking:b4:unseen:')
U5 = Namespace('urn:effo:banking:b5:unseen:')
U6 = Namespace('urn:effo:banking:b6:unseen:')
P = Namespace('urn:effo:banking-b6:review:')

MODULE = Path('ontology/domains/banking/banking-institutional-oversight.ttl')
SHAPES = Path('constraints/domains/banking/banking-institutional-oversight-review.ttl')
CONTRACT = Path('docs/specifications/domains/banking-b6-competencies.json')
GOVERNANCE = Path('ontology/domains/corporate-finance/corporate-finance-governance.ttl')
FIX = Path('tests/fixtures/domains/banking')
BANK = tuple(FIX / f'b{i}_{name}.ttl' for i, name in (
    (1, 'intermediation'), (2, 'banking_arrangement'),
    (3, 'banking_liquidity'), (4, 'banking_risk_transmission'),
    (5, 'banking_response'), (6, 'banking_oversight')))
NOVEL = tuple(FIX / f'b{i}_{name}.ttl' for i, name in (
    (1, 'unseen_intermediary'), (2, 'unseen_arrangement'),
    (3, 'unseen_liquidity'), (4, 'unseen_risk_transmission'),
    (5, 'unseen_response'), (6, 'unseen_oversight')))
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
PROPERTIES = {E[n] for n in (
    'oversightSubject', 'oversightAuthority', 'oversightRule',
    'oversightApplicability', 'oversightGovernance', 'oversightDecision',
    'oversightAssessment', 'oversightProposition', 'oversightContext',
    'oversightSource', 'oversightModel')}


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def combine(*paths):
    g = Graph()
    for p in paths:
        g += load(p)
    return g


def clone(g):
    out = Graph()
    out += g
    return out


@pytest.fixture(scope='module')
def bank():
    return combine(*BANK)


@pytest.fixture(scope='module')
def unseen():
    return combine(*NOVEL)


@pytest.fixture(scope='module')
def schema():
    return combine(*CORE, GOVERNANCE, MODULE)


@pytest.fixture(scope='module')
def shapes():
    return load(SHAPES)


ALIGNMENT = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?oversight ?response ?governance ?subject WHERE {
  ?oversight a e:InstitutionalOversightSpecification ;
    e:oversightSubject ?subject ; e:oversightDecision ?decision ;
    e:oversightGovernance ?governance ;
    e:oversightSource ?source ; e:oversightContext ?context .
  ?governance a e:GovernanceArrangementSpecification ;
    e:governanceDecision ?decision ;
    e:governanceParticipant ?subject ;
    e:governanceContext ?context ; e:governanceSource ?source .
  ?response a e:RiskResponseSpecification ;
    e:responseSubject ?subject ; e:responseSituation ?decision ;
    e:responseContext ?context ; e:responseSource ?source .
}'''

APPLICABILITY = '''PREFIX e: <https://w3id.org/effo/>
SELECT DISTINCT ?oversight ?applicability ?subject ?rule WHERE {
  ?oversight a e:InstitutionalOversightSpecification ;
    e:oversightSubject ?subject ; e:oversightRule ?rule ;
    e:oversightApplicability ?applicability .
  ?applicability a e:InstitutionalApplicability ;
    e:institutionalParticipant ?subject ;
    e:applicableInstitutionalRule ?rule .
}'''


def rows(g, query):
    return set(map(tuple, g.query(query)))


def types_with_rdfs(schema_graph, data_graph):
    """Finite RDFS domain/range/subclass closure, NOT complete OWL 2 DL."""
    discovered = set(data_graph.subject_objects(RDF.type))
    for subject, predicate, obj in data_graph:
        for cls in schema_graph.objects(predicate, RDFS.domain):
            discovered.add((subject, cls))
        if isinstance(obj, (URIRef, BNode)):
            for cls in schema_graph.objects(predicate, RDFS.range):
                discovered.add((obj, cls))
    parent = {}
    for sub, sup in schema_graph.subject_objects(RDFS.subClassOf):
        parent.setdefault(sub, set()).add(sup)
    queue = list(discovered)
    while queue:
        subj, kind = queue.pop()
        for ancestor in parent.get(kind, ()):
            pair = (subj, ancestor)
            if pair not in discovered:
                discovered.add(pair)
                queue.append(pair)
    return discovered


def review_violations(data_graph, shapes_graph, focus):
    selects = [str(shapes_graph.value(node, SH.select)).replace('$this', '?focus')
               for node in shapes_graph.objects(P.InstitutionalOversightInspectionShape, SH.sparql)]
    assert len(selects) == 3
    return sum(len(list(data_graph.query(q, initBindings={'focus': focus}))) for q in selects)


def test_contract_is_closed_on_paths_but_not_on_domain_knowledge():
    d = json.loads((ROOT / CONTRACT).read_text(encoding='utf-8'))
    assert d['stage'] == 'B6' and d['domain'] == 'banking'
    for key in ('reuse-before-minting', 'open-world', 'theory-neutral', 'opt-in-review-only'):
        assert key in d['policy']
    assert d['ontology_module'] == str(MODULE)
    assert d['optional_review'] == str(SHAPES)
    assert d['owl_imports'] == [str(E['ontology/core/decisions'])]
    assert d['new_vocabulary']['classes'] == ['InstitutionalOversightSpecification']
    assert {E[name] for name in d['new_vocabulary']['properties']} == PROPERTIES
    assert set(d['instance_graphs']) == {str(BANK[-1]), str(NOVEL[-1])}
    assert len(d['competencies']) == 12
    assert len({c['id'] for c in d['competencies']}) == 12
    assert all(c['question'] and c['boundary'] for c in d['competencies'])
    for path in [d['ontology_module'], d['optional_review'], *d['instance_graphs'],
                 *d['reused_graphs']]:
        f = Path(path)
        assert not f.is_absolute() and '..' not in f.parts and (ROOT / f).is_file(), path
    assert {'regulatory_compliance', 'empirical_truth', 'legal_jurisdiction_or_authority',
            'unseen_paper_understanding'} <= set(d['not_established'])


def test_only_one_minimal_owl_class_and_no_globally_closed_axioms():
    g = load(MODULE)
    iri = E['ontology/domains/banking-institutional-oversight']
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {iri}
    assert set(g.objects(iri, OWL.imports)) == {E['ontology/core/decisions']}
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.InstitutionalOversightSpecification}
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == PROPERTIES
    assert (E.InstitutionalOversightSpecification, RDFS.subClassOf, E.InformationContent) in g
    for prop in PROPERTIES:
        assert set(g.objects(prop, RDFS.domain)) == {E.InstitutionalOversightSpecification}
        assert len(set(g.objects(prop, RDFS.range))) == 1
    assert (E.oversightSubject, RDFS.range, E.Entity) in g
    assert (E.oversightAuthority, RDFS.range, E.Entity) in g
    assert (E.oversightRule, RDFS.range, E.InstitutionalRule) in g
    assert (E.oversightGovernance, RDFS.range, E.InformationContent) in g
    assert (E.oversightApplicability, RDFS.range, E.Entity) in g
    for axiom in (OWL.equivalentClass, OWL.disjointWith, OWL.someValuesFrom,
                  OWL.allValuesFrom, OWL.oneOf, OWL.hasKey, OWL.cardinality,
                  OWL.qualifiedCardinality, OWL.propertyChainAxiom):
        assert not list(g.triples((None, axiom, None)))
    assert not list(g.subjects(RDF.type, OWL.FunctionalProperty))


@pytest.mark.parametrize('path', [BANK[-1], NOVEL[-1]])
def test_fixture_is_kg_data_not_an_ontology_schema(path):
    g = load(path)
    assert len(g) >= 18
    for kind in (OWL.Ontology, OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        assert not list(g.subjects(RDF.type, kind))
    assert not list(g.triples((None, OWL.sameAs, None)))


@pytest.mark.parametrize('path,term', [(BANK[-1], B6.oversight),
                                       (NOVEL[-1], U6.cooperativeOversight),
                                       (NOVEL[-1], U6.ecologicalOversight)])
def test_new_instances_are_descriptions_not_real_actions(schema, path, term):
    inferred = types_with_rdfs(schema, load(path))
    assert (term, E.InformationContent) in inferred
    for forbidden in (E.PaymentActivity, E.SettlementActivity,
                      E.FinancialLossEvent, E.EconomicTransaction,
                      E.RealisedOutcomeRecord):
        assert (term, forbidden) not in inferred


def test_property_domain_range_give_real_bounded_rdfs_inference(schema):
    g = Graph()
    unknown = URIRef('urn:effo:b6:unseen-specification')
    new_rule = URIRef('urn:effo:b6:unseen-practice')
    g.add((unknown, E.oversightRule, new_rule))
    inferred = types_with_rdfs(schema, g)
    assert (unknown, E.InstitutionalOversightSpecification) in inferred
    assert (unknown, E.InformationContent) in inferred
    assert (new_rule, E.InstitutionalRule) in inferred
    assert (new_rule, E.InformationContent) in inferred
    assert (new_rule, E.LegalRule) not in inferred


def test_bank_b1_to_b6_contextual_governance_and_response_join(bank):
    assert rows(bank, ALIGNMENT) == {
        (B6.oversight, B5.proposedFundingResponse,
         B6.governanceDescription, B1.mutual)
    }
    assert rows(bank, APPLICABILITY) == {
        (B6.oversight, B6.contextualApplication, B1.mutual, B6.fundingPolicy)
    }


def test_changed_source_breaks_only_affected_join_not_recorded_claim(bank):
    altered = clone(bank)
    altered.set((B6.oversight, E.oversightSource, B1.alternativeReport))
    assert not rows(altered, ALIGNMENT)
    assert (B6.oversight, E.oversightProposition, B1.riskClaim) in altered
    assert (B5.proposedFundingResponse, E.responseSource, B1.researchReport) in altered
    assert (B6.futureOversight, E.oversightSource, B1.alternativeReport) in altered


def test_changed_governance_context_breaks_join_not_oversight_record(bank):
    altered = clone(bank)
    altered.set((B6.governanceDescription, E.governanceContext, B1.futureContext))
    assert not rows(altered, ALIGNMENT)
    assert (B6.oversight, E.oversightContext, B1.operatingContext) in altered


def test_changed_applicability_rule_breaks_specific_application_join(bank):
    altered = clone(bank)
    altered.set((B6.contextualApplication, E.applicableInstitutionalRule, B6.futurePolicy))
    assert rows(altered, APPLICABILITY) == set()
    assert rows(altered, ALIGNMENT)
    assert (B6.oversight, E.oversightRule, B6.fundingPolicy) in altered


def test_alternative_rule_oversight_remains_distinct(bank):
    assert (B6.futureOversight, RDF.type, E.InstitutionalOversightSpecification) in bank
    assert (B6.futureOversight, E.oversightRule, B6.futurePolicy) in bank
    assert (B6.futureOversight, E.oversightSource, B1.alternativeReport) in bank
    assert (B6.oversight, E.oversightSource, B1.researchReport) in bank
    assert B6.futurePolicy != B6.fundingPolicy
    assert not list(bank.triples((None, OWL.sameAs, None)))


def test_unfamiliar_cooperative_and_ecological_application(unseen):
    assert rows(unseen, ALIGNMENT) == {
        (U6.cooperativeOversight, U5.cooperativeResponse,
         U6.cooperativeGovernance, U1.waterTrust)
    }
    assert rows(unseen, APPLICABILITY) == {
        (U6.cooperativeOversight, U6.cooperativeApplication,
         U1.waterTrust, U6.cooperativeConvention)
    }
    assert (U6.ecologicalOversight, E.oversightSubject, U4.upstreamWetland) in unseen
    assert (U6.unreviewedModelProposal, E.oversightAuthority,
            U2.agentRepresentation) in unseen


def test_unfamiliar_subject_is_not_inferred_to_be_bank_regulator_or_actual_agent(schema, unseen):
    inferred = types_with_rdfs(schema, unseen)
    for item in (U4.upstreamWetland, U6.unknownSystem):
        assert (item, E.EconomicAgent) not in inferred
        assert (item, E.Organisation) not in inferred
    assert (U2.agentRepresentation, E.ModelAgentRepresentation) in inferred
    assert (U2.agentRepresentation, E.EconomicAgent) not in inferred
    assert (U6.cooperativeConvention, E.InstitutionalRule) in inferred
    assert (U6.cooperativeConvention, E.LegalRule) not in inferred


def test_unfamiliar_terms_are_allowed_without_owl_schema_rewrite(unseen):
    assert (U6.unreviewedModelProposal, U6.externalProtocol, U6.unknownTechnology) in unseen
    assert not list(unseen.triples((None, OWL.equivalentClass, None)))
    assert not list(unseen.triples((None, OWL.sameAs, None)))


def test_all_canonical_effo_vocabulary_in_examples_is_declared(schema):
    kinds = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual)
    for fixture in (BANK[-1], NOVEL[-1]):
        g = load(fixture)
        for _, predicate, obj in g:
            if str(predicate).startswith(str(E)):
                assert any((predicate, RDF.type, k) in schema for k in kinds), predicate
            if predicate == RDF.type and str(obj).startswith(str(E)):
                assert any((obj, RDF.type, k) in schema for k in kinds), obj


def test_optional_review_never_targets_every_oversight_record(shapes):
    assert set(shapes.subjects(SH.targetClass, P.ReadyForInstitutionalOversightReview))
    assert not list(shapes.triples((None, SH.targetClass, E.InstitutionalOversightSpecification)))
    assert not list(shapes.triples((None, SH.closed, None)))
    for node in shapes.subjects(SH.targetClass, P.ReadyForInstitutionalOversightReview):
        assert (node, RDF.type, SH.NodeShape) in shapes
    selects = [str(shapes.value(s, SH.select))
               for s in shapes.objects(P.InstitutionalOversightInspectionShape, SH.sparql)]
    assert len(selects) == 3
    assert all('VALUES ' not in s.upper() for s in selects)


@pytest.mark.parametrize('which,focus', [('bank', B6.inspection), ('unseen', U6.inspection)])
def test_documentary_review_sparql_accepts_stated_positive_cases(bank, unseen, shapes,
                                                                 which, focus):
    data = bank if which == 'bank' else unseen
    assert review_violations(data, shapes, focus) == 0


def test_review_rejects_source_context_rule_and_applicability_mutations(bank, shapes):
    wrong_source = clone(bank)
    wrong_source.set((B6.oversight, E.oversightSource, B1.alternativeReport))
    assert review_violations(wrong_source, shapes, B6.inspection) > 0
    wrong_context = clone(bank)
    wrong_context.set((B6.inspection, P.context, B1.futureContext))
    assert review_violations(wrong_context, shapes, B6.inspection) > 0
    wrong_rule = clone(bank)
    wrong_rule.set((B6.inspection, P.rule, B6.futurePolicy))
    assert review_violations(wrong_rule, shapes, B6.inspection) > 0
    wrong_applicability = clone(bank)
    wrong_applicability.set((B6.contextualApplication,
                             E.applicableInstitutionalRule, B6.futurePolicy))
    assert review_violations(wrong_applicability, shapes, B6.inspection) > 0


def test_optional_pyshacl_runs_both_positive_and_negative_review(schema, bank, unseen, shapes):
    from pyshacl import validate

    for data in (bank, unseen):
        conforms, report, _ = validate(data_graph=data, shacl_graph=shapes,
                                       ont_graph=schema, inference='rdfs',
                                       advanced=True)
        assert conforms, report.serialize(format='turtle')
    changed = clone(bank)
    changed.set((B6.oversight, E.oversightSource, B1.alternativeReport))
    conforms, _, _ = validate(data_graph=changed, shacl_graph=shapes,
                              ont_graph=schema, inference='rdfs', advanced=True)
    assert not conforms


def test_incomplete_unreviewed_records_do_not_trigger_closed_world_failure(unseen, shapes):
    assert (U6.unreviewedModelProposal, RDF.type,
            E.InstitutionalOversightSpecification) in unseen
    assert not list(unseen.subjects(RDF.type, E.PaymentActivity))
    assert not list(unseen.subjects(RDF.type, E.FinancialLossEvent))
    assert (U6.unreviewedModelProposal, RDF.type,
            P.ReadyForInstitutionalOversightReview) not in unseen
    assert review_violations(unseen, shapes, U6.unreviewedModelProposal) == 0
