"""FIR1: reusable institutional functions and attributed, contextual oversight.

These are bounded RDF/RDFS/SPARQL competencies, not legal opinions or an
assertion that source-reported rules are valid, applicable or obeyed.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fir1:financial:')
U = Namespace('urn:effo:fir1:unseen:')
MODULE = Path('ontology/domains/financial-institutions-regulation/institutional-functions.ttl')
REVIEW = Path('constraints/domains/financial-institutions-regulation/institutional-functions-review.ttl')
FIN = Path('tests/fixtures/domains/financial-institutions-regulation/fir1_financial.ttl')
UNSEEN = Path('tests/fixtures/domains/financial-institutions-regulation/fir1_unseen.ttl')
REGISTER = Path('docs/specifications/domains/financial-institutions-regulation-fir1-competencies.json')
IRI = URIRef('https://w3id.org/effo/ontology/domains/financial-institutions-regulation/institutional-functions')
IMPORTS = {
 'https://w3id.org/effo/ontology/domains/banking-intermediation',
 'https://w3id.org/effo/ontology/domains/banking-institutional-oversight',
}
PROPS = {
 'functionSubject': E.Entity,
 'functionRoleAssignment': E.RoleAssignment,
 'functionArrangement': E.InformationContent,
 'functionPlan': E.ActivityPlan,
 'functionProposition': E.Proposition,
 'functionContext': E.Context,
 'functionSource': E.SourceVersion,
 'functionModel': E.ModelSpecification,
 'functionAssessment': E.EvidenceAssessment,
}


def read_graph(path):
    return Graph().parse(ROOT / path, format='turtle')


@pytest.fixture(scope='module')
def schema():
    return read_graph(MODULE)


@pytest.fixture(scope='module')
def financial():
    return read_graph(FIN)


@pytest.fixture(scope='module')
def unseen():
    return read_graph(UNSEEN)


@pytest.fixture(scope='module')
def register():
    return json.loads((ROOT / REGISTER).read_text(encoding='utf-8'))


def shallow_rdfs(schema_graph, data):
    """Bounded positive class/domain/range closure for supplied triples only."""
    out = schema_graph + data
    for _ in range(8):
        before = len(out)
        for sub, _, parent in list(out.triples((None, RDFS.subClassOf, None))):
            for subject in list(out.subjects(RDF.type, sub)):
                out.add((subject, RDF.type, parent))
        for prop, _, cls in list(out.triples((None, RDFS.domain, None))):
            for subject in list(out.subjects(prop, None)):
                out.add((subject, RDF.type, cls))
        for prop, _, cls in list(out.triples((None, RDFS.range, None))):
            for obj in list(out.objects(None, prop)):
                if isinstance(obj, URIRef):
                    out.add((obj, RDF.type, cls))
        if len(out) == before:
            break
    return out


def count_matches(graph, query):
    return len(list(graph.query(query)))


def test_fir1_ontology_identity(schema):
    assert list(schema.subjects(RDF.type, OWL.Ontology)) == [IRI]
    assert (IRI, OWL.versionIRI, URIRef(str(IRI) + '/0.1.0-alpha.1')) in schema


def test_fir1_reuses_existing_imports(schema):
    assert {str(o) for o in schema.objects(IRI, OWL.imports)} == IMPORTS


def test_fir1_one_minimal_class(schema):
    assert set(schema.subjects(RDF.type, OWL.Class)) == {E.InstitutionalFunctionSpecification}
    assert (E.InstitutionalFunctionSpecification, RDFS.subClassOf, E.InformationContent) in schema


def test_fir1_exactly_nine_properties(schema):
    assert set(schema.subjects(RDF.type, OWL.ObjectProperty)) == {E[name] for name in PROPS}
    assert not list(schema.subjects(RDF.type, OWL.DatatypeProperty))


@pytest.mark.parametrize('name,range_iri', list(PROPS.items()))
def test_fir1_properties_have_safe_domains_and_ranges(schema, name, range_iri):
    prop = E[name]
    assert (prop, RDFS.domain, E.InstitutionalFunctionSpecification) in schema
    assert (prop, RDFS.range, range_iri) in schema
    assert list(schema.objects(prop, RDFS.comment))
    assert list(schema.objects(prop, RDFS.label))


def test_fir1_has_no_canonical_kg(schema):
    classes = set(schema.subjects(RDF.type, OWL.Class))
    props = set(schema.subjects(RDF.type, OWL.ObjectProperty))
    assert all(str(p).startswith(str(E)) for p in classes | props)
    assert not any(str(s).startswith('urn:effo:fir1:') for s in schema.subjects())
    assert not list(schema.subjects(RDF.type, OWL.NamedIndividual))


def test_fir1_no_closed_world_or_rigid_cardinality(schema):
    forbidden = {OWL.disjointWith, OWL.equivalentClass, OWL.inverseOf,
                 OWL.FunctionalProperty, OWL.allValuesFrom, OWL.someValuesFrom,
                 OWL.cardinality, OWL.minCardinality, OWL.maxCardinality}
    assert not any(p in forbidden for _, p, _ in schema)
    assert not list(schema.triples((None, RDF.type, OWL.Restriction)))


def test_fir1_financial_shared_institution_has_function_and_oversight(financial):
    q = '''PREFIX e: <https://w3id.org/effo/>
    SELECT ?function ?oversight WHERE {
      ?function a e:InstitutionalFunctionSpecification; e:functionSubject ?institution .
      ?oversight a e:InstitutionalOversightSpecification; e:oversightSubject ?institution .
    }'''
    pairs = set(financial.query(q))
    assert (F.deposit_function, F.oversight_uk) in pairs
    assert (F.deposit_function, F.oversight_old) in pairs
    assert (F.insurance_function, F.oversight_eu) in pairs
    assert (F.insurance_function, F.oversight_uk) not in pairs


def test_fir1_regulatory_scopes_are_separate(financial):
    q = '''PREFIX e: <https://w3id.org/effo/>
    SELECT ?r WHERE {
       ?r e:oversightSubject <urn:effo:fir1:financial:entity_alpha> ;
          e:oversightContext <urn:effo:fir1:financial:uk_context_2025> .
    }'''
    assert {row.r for row in financial.query(q)} == {F.oversight_uk}


def test_fir1_oversight_revisions_remain_distinct(financial):
    assert (F.oversight_uk, E.oversightRule, F.rule_uk_2025) in financial
    assert (F.oversight_old, E.oversightRule, F.rule_uk_2024) in financial
    assert (F.oversight_uk, E.oversightSource, F.regulator_publication_2025) in financial
    assert (F.oversight_old, E.oversightSource, F.regulator_publication_2024) in financial


def test_fir1_unverified_rule_applicability_is_a_proposition(financial):
    assert (F.claim_rule_applies, RDF.type, E.Proposition) in financial
    assert (F.oversight_uk, E.oversightApplicability, F.claim_rule_applies) in financial
    assert (F.claim_rule_applies, RDF.type, E.InstitutionalApplicability) not in financial


def test_fir1_no_automatic_licence_or_compliance(financial, schema):
    inferred = shallow_rdfs(schema, financial)
    for cls in (E.InstitutionalApplicability, E.LegalRule, E.MarketTransaction,
                E.PaymentActivity, E.EconomicActivity, E.Organisation):
        assert (F.entity_alpha, RDF.type, cls) not in inferred
    assert (F.claim_rule_applies, RDF.type, E.EvidenceAssessment) not in inferred


def test_fir1_positive_domain_inference(schema, financial):
    data = Graph()
    data.add((F.new_function, E.functionSource, F.source_without_type))
    inferred = shallow_rdfs(schema, data)
    assert (F.new_function, RDF.type, E.InstitutionalFunctionSpecification) in inferred
    assert (F.source_without_type, RDF.type, E.SourceVersion) in inferred


def test_fir1_positive_class_inference(schema, financial):
    inferred = shallow_rdfs(schema, financial)
    assert (F.deposit_function, RDF.type, E.InformationContent) in inferred
    assert (F.insurance_function, RDF.type, E.InformationContent) in inferred


def test_fir1_unseen_domain_uses_same_class(unseen, schema):
    assert (U.habitat_resource_manager, RDF.type, E.InstitutionalFunctionSpecification) in unseen
    assert (U.habitat_resource_manager, E.functionSubject, U.habitat_collective) in unseen
    assert (U.water_pool, RDF.type, E.IntermediationArrangementSpecification) in unseen
    assert (U.habitat_resource_manager, RDF.type, E.InformationContent) in shallow_rdfs(schema, unseen)


def test_fir1_unseen_competing_rule_versions(unseen):
    a = (U.rule_review, E.oversightRule, U.allocation_rule)
    b = (U.alternative_review, E.oversightRule, U.alternative_rule)
    assert a in unseen and b in unseen
    assert (U.rule_review, E.oversightSource, U.scenario_v2) in unseen
    assert (U.alternative_review, E.oversightSource, U.scenario_v3) in unseen


def test_fir1_unseen_context_join_excludes_alternative(unseen):
    q = '''PREFIX e: <https://w3id.org/effo/>
    SELECT ?review WHERE {
       ?fun a e:InstitutionalFunctionSpecification; e:functionSubject ?target;
            e:functionContext ?ctx .
       ?review a e:InstitutionalOversightSpecification; e:oversightSubject ?target;
            e:oversightContext ?ctx .
    }'''
    assert {r.review for r in unseen.query(q)} == {U.rule_review}


def test_fir1_no_automatic_legal_status_in_unseen(schema, unseen):
    inferred = shallow_rdfs(schema, unseen)
    assert (U.habitat_collective, RDF.type, E.Organisation) not in inferred
    assert (U.claim_rule_relevant, RDF.type, E.InstitutionalApplicability) not in inferred
    assert (U.habitat_collective, RDF.type, E.EconomicAgent) not in inferred


def test_fir1_multiple_function_claims_can_coexist(financial):
    assert (F.deposit_function, E.functionProposition, F.claim_deposit_service) in financial
    assert (F.insurance_function, E.functionProposition, F.claim_insurance_service) in financial
    assert (F.proposed_digital_function, E.functionPlan, F.future_plan) in financial
    assert (F.future_plan, RDF.type, E.EconomicActivity) not in financial


def test_fir1_legal_and_economic_records_are_distinct(financial):
    assert (F.intermediation_alpha, RDF.type, E.IntermediationArrangementSpecification) in financial
    assert (F.oversight_uk, RDF.type, E.InstitutionalOversightSpecification) in financial
    assert (F.deposit_function, RDF.type, E.InstitutionalFunctionSpecification) in financial
    assert len({F.intermediation_alpha, F.oversight_uk, F.deposit_function}) == 3


def test_fir1_sources_are_independent_of_truth(financial):
    assert (F.regulator_publication_2025, RDF.type, E.SourceVersion) in financial
    assert (F.compliance_assessment_inconclusive, RDF.type, E.EvidenceAssessment) in financial
    assert (F.rule_uk_2025, RDF.type, E.LegalRule) not in financial


def test_fir1_review_constraints_are_advisory():
    g = read_graph(REVIEW)
    shapes = list(g.subjects(RDF.type, SH.NodeShape))
    assert len(shapes) == 3
    assert all((s, SH.severity, SH.Warning) in g for s in shapes)
    assert all(list(g.objects(s, SH.sparql)) for s in shapes)
    assert not list(g.triples((None, SH.closed, None)))
    assert not list(g.triples((None, SH.minCount, None)))


def test_fir1_competency_register_traceability(register):
    assert register['phase'] == 'FIR1'
    questions = register['competency_questions']
    assert len(questions) >= 30
    assert len({q['id'] for q in questions}) == len(questions)
    for q in questions:
        assert q['question'].strip()
        assert q['test'].startswith('test_')
        assert q['sources']
        assert all(k in register['sources'] for k in q['sources'])
        assert q['test'] in globals(), q['test']


def test_fir1_registered_sources_are_specific(register):
    assert len(register['sources']) >= 5
    assert all(s['location'] and s['supports'] for s in register['sources'].values())


def test_fir1_fixture_roundtrip(financial, unseen):
    for g in (financial, unseen):
        text = g.serialize(format='turtle')
        h = Graph().parse(data=text, format='turtle')
        assert len(h) == len(g)


def test_fir1_full_repository_import_planner_if_available():
    try:
        from scripts.inspect_ontology_modules import inventory, plan
    except ImportError:
        pytest.skip('Only isolated FIR1 package staged')
    modules = inventory(ROOT)
    closure = plan(modules, [str(IRI)])
    assert closure[-1]['iri'] == str(IRI)
    assert IMPORTS <= {item['iri'] for item in closure}


def test_fir1_pyshacl_advisory_validation_if_available(financial, unseen):
    try:
        from pyshacl import validate
    except ImportError:
        pytest.skip('pySHACL unavailable in isolated staging')
    shapes = read_graph(REVIEW)
    for data in (financial, unseen):
        conforms, _, _ = validate(data, shacl_graph=shapes, advanced=True, allow_warnings=True)
        assert conforms


def test_fir1_scoped_deduction_not_world_fact_if_available():
    try:
        from scripts.scoped_conditional_reasoning import derive_model_results
    except ImportError:
        pytest.skip('Full repository scoped reasoner unavailable in isolated staging')
    g = Graph()
    app, rule, model, context = [URIRef('urn:effo:fir1:proof:' + x) for x in ('app','rule','model','scope')]
    p, q, conclusion = [URIRef('urn:effo:fir1:proof:' + x) for x in ('premise1','premise2','conclusion')]
    g.add((app, RDF.type, E.ModelApplication))
    g.add((app, E.usesSpecification, model))
    g.add((app, E.applicationContext, context))
    g.add((app, E.applicationRule, rule))
    g.add((rule, RDF.type, E.ScopedInferenceRule))
    g.add((rule, E.ruleSpecification, model))
    g.add((rule, E.ruleContext, context))
    g.add((rule, E.rulePremise, p))
    g.add((rule, E.rulePremise, q))
    g.add((rule, E.ruleConclusion, conclusion))
    g.add((app, E.applicationPremise, p))
    assert not list(derive_model_results(g).objects(None, E.resultContent))
    g.add((app, E.applicationPremise, q))
    out = derive_model_results(g)
    assert list(out.objects(None, E.resultContent)) == [conclusion]
    assert (conclusion, RDF.type, E.Proposition) not in g
    g.remove((rule, E.ruleContext, context))
    g.add((rule, E.ruleContext, URIRef('urn:effo:fir1:proof:other-scope')))
    assert not list(derive_model_results(g).objects(None, E.resultContent))
