"""FIC4: open-world credit performance, reported default and recovery boundaries.

The fixtures are deliberately synthetic. SPARQL retrieves stated information;
bounded RDFS is only domain/range/subclass inference, not a complete OWL
reasoner. A reviewed or source-attributed proposition is not thereby true.
SHACL is opt-in and never defines universal financial or legal defaults.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:fic4:bond:')
U = Namespace('urn:effo:fic4:unseen:')
R = Namespace('urn:effo:fic4:review:')
MODULE = Path('ontology/domains/fixed-income-credit/obligation-performance-assessments.ttl')
SHAPES = Path('constraints/domains/fixed-income-credit/obligation-performance-review.ttl')
SPEC = Path('docs/specifications/domains/fixed-income-credit-fic4-competencies.json')
FINANCE = Path('tests/fixtures/domains/fixed-income-credit/fic4_credit_performance.ttl')
UNSEEN = Path('tests/fixtures/domains/fixed-income-credit/fic4_unseen_performance.ttl')
ONTOLOGY_IRI = URIRef('https://w3id.org/effo/ontology/domains/fixed-income-credit/obligation-performance-assessments')
PROPERTIES = {
    'performanceCashFlow': E.ContractualCashFlow,
    'performanceActivity': E.Entity,
    'performanceExposure': E.FinancialExposureRecord,
    'performanceContext': E.Context,
    'performanceTime': E.TemporalContext,
    'performanceSource': E.SourceVersion,
}


def load(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def copy_graph(g: Graph) -> Graph:
    clone = Graph()
    clone += g
    return clone


def rows(g: Graph, query: str) -> set[tuple]:
    return {tuple(r) for r in g.query(query)}


def rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """RDFS typing fragment: NOT full OWL and NOT closed-world reasoning."""
    inferred = set(data.subject_objects(RDF.type))
    for s, p, o in data:
        inferred |= {(s, c) for c in schema.objects(p, RDFS.domain)}
        if isinstance(o, (URIRef, BNode)):
            inferred |= {(o, c) for c in schema.objects(p, RDFS.range)}
    supers: dict = {}
    for child, parent in schema.subject_objects(RDFS.subClassOf):
        supers.setdefault(child, set()).add(parent)
    pending = list(inferred)
    while pending:
        node, kind = pending.pop()
        for parent in supers.get(kind, ()):
            nxt = (node, parent)
            if nxt not in inferred:
                inferred.add(nxt)
                pending.append(nxt)
    return inferred


ASSESSMENT = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?review ?obligation ?source ?context ?claim WHERE {
    ?review a e:ObligationPerformanceAssessment ;
            e:assessmentTarget ?obligation ; e:performanceSource ?source ;
            e:performanceContext ?context ; e:assessmentConclusion ?claim .
}'''
FLOW = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?review ?flow ?obligation WHERE {
    ?review e:performanceCashFlow ?flow ; e:assessmentTarget ?obligation .
    ?flow e:cashFlowObligation ?obligation .
}'''
PAYMENT = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?review ?payment ?obligation WHERE {
    ?review e:performanceActivity ?payment ; e:assessmentTarget ?obligation .
    ?payment a e:PaymentActivity ; e:paymentRelatedObligation ?obligation .
}'''
SOURCED_PROPOSITIONS = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?report ?claim ?source WHERE {
    ?report a e:AssertionRecord ; e:assertsContent ?claim ;
            e:hasProvenance/e:sourceVersion ?source .
}'''
RISK = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?risk ?exposure ?hypothesis ?method ?horizon WHERE {
    ?risk a e:FinancialRiskEstimate ; e:riskExposure ?exposure ;
          e:riskOutcome ?hypothesis ; e:riskMethod ?method ; e:riskHorizon ?horizon .
}'''


@pytest.fixture(scope='module')
def spec():
    return json.loads((ROOT / SPEC).read_text(encoding='utf8'))


@pytest.fixture(scope='module')
def schema(spec):
    g = Graph()
    for path in [*spec['reused_ontology'], str(MODULE)]:
        g += load(Path(path))
    return g


@pytest.fixture(scope='module')
def finance():
    return load(FINANCE)


@pytest.fixture(scope='module')
def unseen():
    return load(UNSEEN)


def test_specification_complete_and_no_class_proliferation(spec):
    assert spec['stage'] == 'FIC4'
    assert len(spec['competency_questions']) >= 25
    assert spec['new_vocabulary']['classes'] == ['ObligationPerformanceAssessment']
    assert set(spec['new_vocabulary']['properties']) == set(PROPERTIES)
    assert len(spec['new_vocabulary']['properties']) == 6
    assert len(spec['fixtures']) == 2
    assert len(spec['non_entailments']) >= 10
    assert spec['acceptance']['requires_financial_instrument'] is False
    assert spec['acceptance']['requires_payment'] is False


def test_sources_and_previous_phase_paths_exist(spec):
    for p in [str(MODULE), str(SHAPES), *spec['fixtures'], *spec['reused_ontology'], *spec['reused_fixtures']]:
        assert (ROOT / p).is_file(), p
    assert len(spec['references']) >= 5


def test_module_ontology_metadata_and_import():
    g = load(MODULE)
    assert set(g.subjects(RDF.type, OWL.Ontology)) == {ONTOLOGY_IRI}
    assert set(g.objects(ONTOLOGY_IRI, OWL.imports)) == {
        E['ontology/domains/fixed-income-credit/debt-cash-flow-obligations']
    }
    assert set(g.objects(ONTOLOGY_IRI, OWL.versionIRI)) == {
        E['ontology/domains/fixed-income-credit/obligation-performance-assessments/0.1.0-alpha.1']
    }


def test_only_new_assessment_class():
    g = load(MODULE)
    assert set(g.subjects(RDF.type, OWL.Class)) == {E.ObligationPerformanceAssessment}
    assert set(g.objects(E.ObligationPerformanceAssessment, RDFS.subClassOf)) == {E.EvidenceAssessment}


def test_only_six_optional_properties():
    g = load(MODULE)
    assert set(g.subjects(RDF.type, OWL.ObjectProperty)) == {E[k] for k in PROPERTIES}
    assert not list(g.subjects(RDF.type, OWL.DatatypeProperty))
    for name, rng in PROPERTIES.items():
        p = E[name]
        assert set(g.objects(p, RDFS.domain)) == {E.ObligationPerformanceAssessment}
        assert set(g.objects(p, RDFS.range)) == {rng}
        assert (p, RDFS.label, None) in g and (p, RDFS.comment, None) in g


@pytest.mark.parametrize('forbidden', [
    OWL.FunctionalProperty, OWL.InverseFunctionalProperty, OWL.TransitiveProperty,
    OWL.SymmetricProperty, OWL.Restriction, OWL.NamedIndividual,
])
def test_no_restrictive_schema_individuals(forbidden):
    assert not list(load(MODULE).subjects(RDF.type, forbidden))


@pytest.mark.parametrize('predicate', [
    OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty,
    OWL.propertyChainAxiom, OWL.hasKey, OWL.oneOf, OWL.allValuesFrom,
    OWL.someValuesFrom, OWL.maxCardinality, OWL.minCardinality, OWL.cardinality,
    OWL.disjointWith,
])
def test_no_automatic_identity_or_cardinality_axioms(predicate):
    assert not list(load(MODULE).triples((None, predicate, None)))


def test_sources_and_claims_remain_independently_attributed(finance):
    assert rows(finance, SOURCED_PROPOSITIONS) == {
        (F.noticeAssertion, F.reportedNonPayment, F.noticeSource),
        (F.bankAssertion, F.reportedLatePayment, F.bankStatementSource),
    }
    assert F.noticeSource != F.bankStatementSource


def test_explicit_credit_assessments_retrieve_separate_obligations(finance):
    got = rows(finance, ASSESSMENT)
    assert got == {
        (F.noticeAssessment, F.couponDuty, F.noticeSource, F.contractContext, F.reportedNonPayment),
        (F.bankAssessment, F.couponDuty, F.bankStatementSource, F.contractContext, F.reportedLatePayment),
        (F.scenarioAssessment, F.principalDuty, F.analysisSource, F.scenarioContext, F.disputedPrincipalStatus),
        (F.recoveryAssessment, F.principalDuty, F.recoveryStatementSource, F.reportContext, F.recoveryProposition),
        (F.incomeCouponReview, F.conditionalInterestDuty, F.indentureSource, F.contractContext, F.earningsCondition),
    }


def test_correct_duty_selection_without_agreement_cross_product(finance):
    assert rows(finance, FLOW) == {
        (F.noticeAssessment, F.couponFlow, F.couponDuty),
        (F.bankAssessment, F.couponFlow, F.couponDuty),
        (F.incomeCouponReview, F.incomeInterestFlow, F.conditionalInterestDuty),
    }
    assert (F.couponFlow, E.cashFlowObligation, F.principalDuty) not in finance
    assert (F.principalFlow, E.cashFlowObligation, F.couponDuty) not in finance


def test_performance_activity_link_does_not_infer_an_actual_occurrence(schema):
    g=Graph()
    assessment=URIRef('urn:effo:fic4:future:assessment')
    candidate=URIRef('urn:effo:fic4:future:reported-transfer')
    g.add((assessment,E.performanceActivity,candidate))
    inferred=rdfs_types(schema,g)
    assert (candidate,E.Entity) in inferred
    for cls in [E.EconomicActivity,E.PaymentActivity,E.Occurrence]:
        assert (candidate,cls) not in inferred


def test_partial_payment_and_separately_observed_recovery_are_not_discharge(finance):
    assert rows(finance, PAYMENT) == {
        (F.bankAssessment, F.latePayment, F.couponDuty),
        (F.recoveryAssessment, F.recoveryPayment, F.principalDuty),
    }
    for o in [F.latePayment, F.recoveryPayment]:
        assert (o, RDF.type, E.PaymentActivity) in finance
    assert not list(finance.subjects(RDF.type, E.SettlementActivity))
    assert not list(finance.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(finance.subjects(RDF.type, E.RealisedLossRecord))


def test_risk_estimate_is_a_hypothesis_not_default(finance):
    assert rows(finance, RISK) == {
        (F.riskEstimate, F.exposure, F.defaultHypothesis, F.defaultMethod, F.horizon)
    }
    assert not list(finance.subjects(RDF.type, E.FinancialLossEvent))
    assert not list(finance.subjects(RDF.type, E.DefaultEvent))
    assert (F.riskEstimate, E.riskProbability, F.probabilityQuantity) in finance


def test_income_bond_cash_flow_is_conditional_not_actual_default(finance):
    assert (F.incomeInterestFlow, RDF.type, E.ContingentCashFlow) in finance
    assert (F.incomeInterestFlow, E.cashFlowCondition, F.earningsCondition) in finance
    assert not list(finance.subjects(RDF.type, E.DefaultEvent))
    assert not list(finance.objects(F.incomeCouponReview, E.performanceActivity))
    assert not list(finance.objects(F.incomeCouponReview, E.performanceExposure))


def test_bounded_rdfs_entails_evidence_assessment_not_occurrence(schema, finance):
    t = rdfs_types(schema, finance)
    for assessment in [F.noticeAssessment, F.bankAssessment, F.scenarioAssessment, F.recoveryAssessment]:
        assert (assessment, E.ObligationPerformanceAssessment) in t
        assert (assessment, E.EvidenceAssessment) in t
        assert (assessment, E.PaymentActivity) not in t
        assert (assessment, E.FinancialLossEvent) not in t
    assert (F.couponDuty, E.EconomicObligation) in t
    assert (F.couponFlow, E.ContractualCashFlow) in t


@pytest.mark.parametrize('prop,kind', list(PROPERTIES.items()))
def test_property_range_type_inference(schema, prop, kind):
    g = Graph()
    report = URIRef('urn:effo:fic4:inference:report')
    obj = URIRef('urn:effo:fic4:inference:object')
    g.add((report, E[prop], obj))
    t = rdfs_types(schema, g)
    assert (report, E.ObligationPerformanceAssessment) in t
    assert (report, E.EvidenceAssessment) in t
    assert (obj, kind) in t


@pytest.mark.parametrize('change,old,new', [
    ('notice source', (F.noticeAssessment,E.performanceSource,F.noticeSource), (F.noticeAssessment,E.performanceSource,F.analysisSource)),
    ('notice context', (F.noticeAssessment,E.performanceContext,F.contractContext), (F.noticeAssessment,E.performanceContext,F.scenarioContext)),
    ('notice duty', (F.noticeAssessment,E.assessmentTarget,F.couponDuty), (F.noticeAssessment,E.assessmentTarget,F.principalDuty)),
    ('bank source', (F.bankAssessment,E.performanceSource,F.bankStatementSource), (F.bankAssessment,E.performanceSource,F.analysisSource)),
    ('recovery source', (F.recoveryAssessment,E.performanceSource,F.recoveryStatementSource), (F.recoveryAssessment,E.performanceSource,F.noticeSource)),
    ('recovery context', (F.recoveryAssessment,E.performanceContext,F.reportContext), (F.recoveryAssessment,E.performanceContext,F.scenarioContext)),
])
def test_source_context_duty_mutations_are_visible(finance,change,old,new):
    g=copy_graph(finance)
    before=rows(g,ASSESSMENT)
    assert old in g
    g.remove(old);g.add(new)
    after=rows(g,ASSESSMENT)
    assert before != after,change
    assert (F.noticeAssessment,F.couponDuty,F.noticeSource,F.contractContext,F.reportedNonPayment) not in after if change.startswith('notice') else True


@pytest.mark.parametrize('old,new', [
    ((F.couponFlow,E.cashFlowObligation,F.couponDuty),(F.couponFlow,E.cashFlowObligation,F.principalDuty)),
    ((F.incomeInterestFlow,E.cashFlowObligation,F.conditionalInterestDuty),(F.incomeInterestFlow,E.cashFlowObligation,F.principalDuty)),
    ((F.noticeAssessment,E.performanceCashFlow,F.couponFlow),(F.noticeAssessment,E.performanceCashFlow,F.principalFlow)),
])
def test_wrong_flow_duty_breaks_exact_join(finance,old,new):
    g=copy_graph(finance)
    before=rows(g,FLOW)
    g.remove(old);g.add(new)
    assert rows(g,FLOW) != before


@pytest.mark.parametrize('old,new', [
    ((F.latePayment,E.paymentRelatedObligation,F.couponDuty),(F.latePayment,E.paymentRelatedObligation,F.principalDuty)),
    ((F.recoveryPayment,E.paymentRelatedObligation,F.principalDuty),(F.recoveryPayment,E.paymentRelatedObligation,F.couponDuty)),
    ((F.bankAssessment,E.performanceActivity,F.latePayment),(F.bankAssessment,E.performanceActivity,F.recoveryPayment)),
])
def test_wrong_payment_duty_breaks_exact_join(finance,old,new):
    g=copy_graph(finance)
    before=rows(g,PAYMENT)
    g.remove(old);g.add(new)
    assert rows(g,PAYMENT) != before


def test_sourced_report_change_does_not_rewrite_obligation(finance):
    g=copy_graph(finance)
    g.remove((F.noticeProvenance,E.sourceVersion,F.noticeSource))
    g.add((F.noticeProvenance,E.sourceVersion,F.analysisSource))
    assert (F.couponDuty,RDF.type,E.FinancialDebtObligation) in g
    assert (F.noticeAssertion,F.reportedNonPayment,F.analysisSource) in rows(g,SOURCED_PROPOSITIONS)
    assert (F.noticeAssessment,E.performanceSource,F.noticeSource) in g
    # A reader must not silently assume the separately attributed records agree.


def test_unseen_scientific_and_ecological_assessments(unseen,schema):
    got=rows(unseen, ASSESSMENT)
    assert (U.inspection,U.restorationObligation,U.surveySource,U.ecologicalContext,U.reportedDeficiency) in got
    assert (U.followup,U.restorationObligation,U.fieldSource,U.ecologicalContext,U.reportedProgress) in got
    types=rdfs_types(schema,unseen)
    assert (U.inspection,E.EvidenceAssessment) in types
    assert (U.restorationObligation,E.EconomicObligation) in types
    for cls in [E.FinancialDebtObligation,E.BondInstrument,E.FinancialExposureRecord,E.FinancialLossEvent,E.PaymentActivity]:
        assert (U.restorationObligation,cls) not in types
        assert (U.inspection,cls) not in types
    assert not list(unseen.subjects(RDF.type,E.FinancialInstrument))


def test_incomplete_unknown_assessment_has_no_completeness_requirement(unseen):
    assert set(unseen.predicate_objects(U.initialReview)) == {
        (RDF.type,E.ObligationPerformanceAssessment),
        (E.assessmentTarget,U.algorithmicAuditObligation),
    }
    extended=copy_graph(unseen)
    extended.add((U.initialReview,E.performanceContext,U.ecologicalContext))
    assert (U.initialReview,E.performanceContext,U.ecologicalContext) in extended
    assert not list(extended.objects(U.initialReview,E.performanceSource))


def test_temporal_join_is_explicit_and_scoped(finance):
    query = '''PREFIX e: <https://w3id.org/effo/>
SELECT ?assessment WHERE {
  ?assessment e:assessmentTarget <urn:effo:fic4:bond:couponDuty> ;
              e:performanceTime <urn:effo:fic4:bond:couponDate> ;
              e:performanceSource <urn:effo:fic4:bond:noticeSource> .
}'''
    assert rows(finance,query) == {(F.noticeAssessment,)}
    g=copy_graph(finance)
    g.remove((F.noticeAssessment,E.performanceTime,F.couponDate))
    g.add((F.noticeAssessment,E.performanceTime,F.horizon))
    assert not rows(g,query)


def test_optional_review_targets_only_flagged_records():
    g=load(SHAPES)
    targets=set(g.objects(None,SH.targetClass))
    assert targets=={R.ReadyForPerformanceReview,R.ReadyForFlowReview,R.ReadyForPaymentReview}
    assert not list(g.triples((None,SH.closed,None)))
    assert not list(g.triples((None,SH.rule,None)))
    assert not list(g.triples((None,SH.maxCount,None)))
    assert not list(g.triples((None,SH['in'],None)))
    assert len(list(g.triples((None,SH.select,None))))==3


def review_violations(data:Graph,shape:URIRef) -> set[tuple]:
    g=load(SHAPES)
    return {row for sparql in g.objects(shape,SH.sparql) for row in rows(data,str(g.value(sparql,SH.select)))}


@pytest.mark.parametrize('fixture', [FINANCE,UNSEEN])
def test_direct_sparql_review_queries_are_clean(fixture):
    g=load(fixture)
    for shape in (R.PerformanceReviewShape,R.FlowReviewShape,R.PaymentReviewShape):
        assert not review_violations(g,shape)


@pytest.mark.parametrize('shape,old,new', [
    (R.PerformanceReviewShape,(F.noticeAssessment,E.performanceSource,F.noticeSource),(F.noticeAssessment,E.performanceSource,F.analysisSource)),
    (R.PerformanceReviewShape,(F.noticeAssessment,E.performanceContext,F.contractContext),(F.noticeAssessment,E.performanceContext,F.scenarioContext)),
    (R.PerformanceReviewShape,(F.noticeAssessment,E.performanceTime,F.couponDate),(F.noticeAssessment,E.performanceTime,F.horizon)),
    (R.PerformanceReviewShape,(F.noticeAssessment,E.assessmentTarget,F.couponDuty),(F.noticeAssessment,E.assessmentTarget,F.principalDuty)),
    (R.PerformanceReviewShape,(F.recoveryAssessment,E.performanceSource,F.recoveryStatementSource),(F.recoveryAssessment,E.performanceSource,F.noticeSource)),
    (R.FlowReviewShape,(F.couponFlow,E.cashFlowObligation,F.couponDuty),(F.couponFlow,E.cashFlowObligation,F.principalDuty)),
    (R.FlowReviewShape,(F.noticeAssessment,E.performanceCashFlow,F.couponFlow),(F.noticeAssessment,E.performanceCashFlow,F.principalFlow)),
    (R.PaymentReviewShape,(F.latePayment,E.paymentRelatedObligation,F.couponDuty),(F.latePayment,E.paymentRelatedObligation,F.principalDuty)),
    (R.PaymentReviewShape,(F.recoveryAssessment,E.performanceActivity,F.recoveryPayment),(F.recoveryAssessment,E.performanceActivity,F.latePayment)),
])
def test_review_detects_wrong_documentary_link(finance,shape,old,new):
    g=copy_graph(finance)
    assert not review_violations(g,shape)
    g.remove(old);g.add(new)
    assert review_violations(g,shape)


def test_review_is_explicitly_opt_in(finance):
    g=copy_graph(finance)
    g.remove((F.couponFlow,E.cashFlowObligation,F.couponDuty))
    assert review_violations(g,R.FlowReviewShape)
    g.remove((F.noticeFlowReview,RDF.type,R.ReadyForFlowReview))
    assert not review_violations(g,R.FlowReviewShape)


@pytest.mark.parametrize('fixture',[FINANCE,UNSEEN])
def test_pyshacl_positive_documentary_review(fixture):
    pyshacl=pytest.importorskip('pyshacl')
    valid,_,report=pyshacl.validate(load(fixture),shacl_graph=load(SHAPES),
            inference='none',advanced=False,abort_on_first=False)
    assert valid,report


@pytest.mark.parametrize('shape,old,new',[ 
    (R.PerformanceReviewShape,(F.noticeAssessment,E.performanceSource,F.noticeSource),(F.noticeAssessment,E.performanceSource,F.analysisSource)),
    (R.FlowReviewShape,(F.couponFlow,E.cashFlowObligation,F.couponDuty),(F.couponFlow,E.cashFlowObligation,F.principalDuty)),
    (R.PaymentReviewShape,(F.latePayment,E.paymentRelatedObligation,F.couponDuty),(F.latePayment,E.paymentRelatedObligation,F.principalDuty)),
])
def test_pyshacl_rejects_wrong_flagged_relationship(finance,shape,old,new):
    pyshacl=pytest.importorskip('pyshacl')
    g=copy_graph(finance)
    g.remove(old);g.add(new)
    valid,_,report=pyshacl.validate(g,shacl_graph=load(SHAPES),inference='none',advanced=False)
    assert not valid,report


def test_unseen_no_financial_requirements_on_opt_in_review(unseen):
    assert not review_violations(unseen,R.PerformanceReviewShape)
    assert not list(unseen.triples((None,E.performanceExposure,None)))
    assert not list(unseen.triples((None,E.performanceCashFlow,None)))
    assert set(unseen.subject_objects(E.performanceActivity)) == {(U.followup,U.restorationActivity)}


def test_existing_fic_module_links_and_old_data_are_unchanged(spec):
    old_module=load(Path('ontology/domains/fixed-income-credit/debt-cash-flow-obligations.ttl'))
    assert (E.cashFlowObligation,RDF.type,OWL.ObjectProperty) in old_module
    old3=load(Path('ontology/domains/fixed-income-credit/interest-rate-term-structures.ttl'))
    assert (E.TermStructureSpecification,RDF.type,OWL.Class) in old3
    g=load(FINANCE)
    assert (F.couponFlow,E.cashFlowObligation,F.couponDuty) in g
    assert (F.riskEstimate,E.riskExposure,F.exposure) in g


def test_review_shapes_cannot_infer_actual_loss_or_legal_default(finance):
    before=set(finance)
    for shape in (R.PerformanceReviewShape,R.FlowReviewShape,R.PaymentReviewShape):
        assert not review_violations(finance,shape)
    assert set(finance)==before
    assert not list(finance.triples((None,E.legalApplicabilityValidity,None)))
    assert not list(finance.subjects(RDF.type,E.FinancialLossEvent))
