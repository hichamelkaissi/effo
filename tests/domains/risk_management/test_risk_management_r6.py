"""R6: reuse-first risk response/governance and epistemic acceptance tests.

Synthetic KG data only. No actual transaction, legal compliance, causal effect, risk
reduction or knowledge follows from a proposed hedge, observed choice or report.
"""
from __future__ import annotations
import json
from pathlib import Path
import sys
import pytest
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL, SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:r6:finance:')
U = Namespace('urn:effo:r6:unseen:')
R5F = Namespace('urn:effo:r5:finance:')
R5U = Namespace('urn:effo:r5:unseen:')
BASE = Path('tests/fixtures/domains/risk-management')
POLICY = Path('constraints/domains/risk-management/risk-response-governance-review.ttl')
REGISTER = Path('docs/specifications/domains/risk-management-r6-competencies.json')
RISK = Path('ontology/domains/risk-management')


def read(path):
    return Graph().parse(str(ROOT / path), format='turtle')


@pytest.fixture(scope='module')
def finance():
    g = read(BASE / 'r5_financial.ttl')
    g += read(BASE / 'r6_financial.ttl')
    return g


@pytest.fixture(scope='module')
def unseen():
    g = read(BASE / 'r5_unseen.ttl')
    g += read(BASE / 'r6_unseen.ttl')
    return g


@pytest.fixture(scope='module')
def policy():
    return read(POLICY)


@pytest.mark.parametrize('path', [BASE / 'r6_financial.ttl', BASE / 'r6_unseen.ttl', POLICY])
def test_valid_turtle(path):
    assert len(read(path)) >= 12


def test_reuse_only_no_canonical_module_in_package():
    assert not (ROOT / RISK / 'risk-response-governance.ttl').exists()
    assert (ROOT / RISK / 'risk-situations.ttl').exists()


def test_three_distinct_response_alternatives(finance):
    assert set(finance.objects(F.situation, E.feasibleAlternative)) == {
        F.hedge, F.fundingAdjustment, F.processControl, F.holdRisk}
    assert (F.hedgeResponse, E.responseAlternative, F.hedge) in finance
    assert (F.fundingResponse, E.responseAlternative, F.fundingAdjustment) in finance
    assert (F.controlResponse, E.responseAlternative, F.processControl) in finance


def test_financial_join_spans_r1_to_r5_and_decisions(finance):
    # R5 risk situations and stress/aggregation share the same subject and model.
    query = '''PREFIX e: <https://w3id.org/effo/>
    SELECT DISTINCT ?response WHERE {
      ?agg a e:RiskAggregationSpecification ; e:riskAggregationSubject ?bank ;
          e:riskAggregationComponent ?risk ; e:riskAggregationModel ?model .
      ?stress a e:StressAnalysisSpecification ; e:stressAnalysisRisk ?risk ;
          e:stressAnalysisModel ?model .
      ?response e:responseSubject ?bank ; e:responseTrigger ?stress ;
          e:responseModel ?model ; e:responseSituation ?choice .
      ?oversight e:oversightDecision ?choice ; e:oversightSubject ?bank .
    }'''
    assert {row.response for row in finance.query(query)} == {F.hedgeResponse}
    removed = Graph(); removed += finance
    removed.remove((F.hedgeResponse, E.responseModel, R5F.modelA))
    assert not list(removed.query(query))


def test_choice_is_not_execution(finance):
    assert (F.choice, RDF.type, E.ObservedChoiceRecord) in finance
    assert (F.choice, E.selectedAlternative, F.fundingAdjustment) in finance
    assert (F.choice, E.choiceOccurrence, None) not in finance
    assert not list(finance.objects(F.choice, E.choiceOccurrence))
    assert not list(finance.subjects(RDF.type, E.Payment))
    assert not list(finance.subjects(RDF.type, E.EconomicActivity))


def test_governance_not_certification(finance):
    assert (F.oversight, RDF.type, E.InstitutionalOversightSpecification) in finance
    assert (F.oversight, E.oversightGovernance, F.limit) in finance
    assert (F.oversight, E.oversightDecision, F.situation) in finance
    assert (F.oversight, E.oversightAssessment, F.assessment) in finance
    assert not list(finance.subjects(RDF.type, E.RegulatoryCompliance))
    assert not list(finance.subjects(RDF.type, E.ComplianceDetermination))


def test_expected_and_recorded_outcome_distinct(finance):
    assert (F.hedgeResponse, E.responseExpectedEffect, F.predictedHedgeEffect) in finance
    assert (F.observedOutcome, RDF.type, E.RealisedOutcomeRecord) in finance
    assert (F.observedOutcome, E.outcomeSource, F.sourceB) in finance
    assert not (F.predictedHedgeEffect, RDF.type, E.RealisedOutcomeRecord) in finance
    assert not (F.observedOutcome, E.resultContent, F.predictedHedgeEffect) in finance


def test_competing_models_and_sources(finance):
    assert (F.hedgeResponse, E.responseModel, R5F.modelA) in finance
    assert (F.fundingResponse, E.responseModel, R5F.modelB) in finance
    assert (F.oversight, E.oversightModel, R5F.modelA) in finance
    assert (F.fundingResponse, E.responseSource, F.sourceB) in finance
    assert (F.oversight, E.oversightSource, F.sourceA) in finance


def test_qualified_assessment_is_not_effectiveness(finance):
    assert (F.assessment, E.assessmentTarget, F.predictedHedgeEffect) in finance
    assert (F.evidence, E.evidenceSource, F.sourceA) in finance
    assert not (F.predictedHedgeEffect, RDF.type, E.EconomicActivity) in finance


def test_nonfinancial_case(unseen):
    assert (U.response, E.responseSubject, R5U.system) in unseen
    assert (U.response, E.responseTrigger, R5U.contaminationScenario) in unseen
    assert (U.response, E.responseAlternative, U.containment) in unseen
    assert (U.choice, E.selectedAlternative, U.monitoring) in unseen
    assert not list(unseen.subjects(RDF.type, E.EconomicActivity))
    assert not list(unseen.subjects(RDF.type, E.OptionArrangement))


def test_nonfinancial_oversight_and_provenance(unseen):
    assert (U.oversight, E.oversightSubject, R5U.system) in unseen
    assert (U.oversight, E.oversightDecision, U.decision) in unseen
    assert (U.oversight, E.oversightSource, U.source) in unseen
    assert (U.response, E.responseSource, U.source) in unseen


def test_rdfs_positive_bridge_from_r1_finance(finance):
    tbox = read(RISK / 'risk-situations.ttl')
    assert (E.riskResponse, RDFS.domain, E.RiskSituationSpecification) in tbox
    assert (E.riskResponse, RDFS.range, E.Entity) in tbox
    d = Graph(); d += finance
    d.add((R5F.funding, E.riskResponse, F.fundingResponse))
    # RDFS domain and range entailment, no truth or effectiveness.
    inferred = {(s, t) for s, p, o in d for t in tbox.objects(p, RDFS.domain)}
    inferred |= {(o, t) for s, p, o in d for t in tbox.objects(p, RDFS.range)}
    assert (R5F.funding, E.RiskSituationSpecification) in inferred
    assert (F.fundingResponse, E.Entity) in inferred
    assert (F.fundingResponse, E.EconomicActivity) not in inferred


def test_warning_only_review_selects_explicit_mismatch(finance, unseen, policy):
    assert len(list(policy.subjects(RDF.type, SH.NodeShape))) == 1
    assert (None, SH.severity, SH.Violation) not in policy
    selects = list(policy.objects(None, SH.select))
    assert len(selects) == 2
    for select in selects:
        query = str(select).replace('$this', '?this')
        flagged = {r[0] for r in finance.query(query)}
        assert F.fundingResponse in flagged
        assert F.hedgeResponse not in flagged
        assert not list(unseen.query(query))


def test_warning_does_not_infer_failure_or_breach(finance, policy):
    assert (None, E.hasViolation, None) not in finance
    assert (None, E.causes, None) not in finance
    assert all('FILTER' in str(q) for q in policy.objects(None, SH.select))


def test_kgs_round_trip(finance, unseen):
    for g in (finance, unseen):
        copy = Graph().parse(data=g.serialize(format='nt'), format='nt')
        assert len(copy) == len(g)


def test_model_scoped_deduction(finance):
    path = ROOT / 'scripts/scoped_conditional_reasoning.py'
    if not path.is_file():
        pytest.skip('Full EFFO model-scoped reasoner not available in staging')
    sys.path.insert(0, str(ROOT))
    from scripts.scoped_conditional_reasoning import derive_model_results
    result = derive_model_results(finance)
    assert (None, E.resultContent, F.conditionalReview) in result
    assert (None, E.resultSpecification, R5F.modelA) in result
    assert not (None, E.resultApplication, F.wrongModelApp) in result
    changed = Graph(); changed += finance
    changed.remove((F.app, E.applicationPremise, F.premiseFeasibility))
    assert not (None, E.resultContent, F.conditionalReview) in derive_model_results(changed)
    assert not (F.conditionalReview, RDF.type, E.EconomicActivity) in finance


def test_full_repo_imports_remain_resolvable():
    planner = ROOT / 'scripts/inspect_ontology_modules.py'
    if not planner.is_file():
        pytest.skip('Full ontology import planner unavailable in staging')
    sys.path.insert(0, str(ROOT))
    from scripts.inspect_ontology_modules import inventory, plan
    modules = inventory(ROOT)
    plan(modules, modules)
    for name in ('risk-situations', 'risk-measurement', 'risk-aggregation', 'stress-analysis'):
        assert 'https://w3id.org/effo/ontology/domains/risk-management/' + name in modules


def test_optional_pyshacl(finance):
    try:
        from pyshacl import validate
    except ImportError:
        pytest.skip('pySHACL unavailable in staging')
    conforms, _, _ = validate(finance, shacl_graph=read(POLICY), advanced=True,
                               allow_warnings=True)
    assert conforms


def test_reference_register():
    register = json.loads((ROOT / REGISTER).read_text(encoding='utf-8'))
    assert register['phase'] == 'R6'
    assert len(register['references']) == 7
    assert all(r['location'] and r['use'] and r['limitations'] for r in register['references'])
    assert len(register['competency_questions']) >= 20
    assert register['ontology_policy']['canonical_new_classes'] == 0
    assert register['ontology_policy']['canonical_new_properties'] == 0
