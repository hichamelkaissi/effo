"""Behavioural boundaries of the second vocabulary migration."""

from collections import Counter
import json

from owlrl import DeductiveClosure, RDFS_Semantics
from pyshacl import validate
import pytest
from rdflib import Graph, Literal, Namespace, OWL, RDF, URIRef, XSD
from rdflib.namespace import DCTERMS, SH

from scripts.ontology_consolidation_v1 import REGISTRY, ROOT, canonical_iri, migrate_vocabulary_round_two_graph


E = Namespace('https://w3id.org/effo/')
CASE = Namespace('urn:effo:round-two-test:')


def test_round_two_declarations_and_reviewed_holds():
    review = json.loads((ROOT / REGISTRY).read_text())['vocabulary_removal_round_two']
    decisions = review['classes'] + review['predicates']
    retired = {URIRef(row['iri']) for row in decisions}
    assert len(decisions) == len(retired) == 62
    declarations = Counter()
    migration_baseline = Counter()
    later_shared_vocabulary = {
        ROOT / "ontology/extensions/epistemology/shared-reference-properties.ttl",
        ROOT / "ontology/extensions/epistemology/accounting-framework-query-mappings.ttl",
    }
    for path in (ROOT / 'ontology').rglob('*.ttl'):
        graph = Graph().parse(path)
        assert all(retired.isdisjoint(triple) for triple in graph), path
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
            terms = [(kind, term) for term in graph.subjects(RDF.type, kind)
                     if isinstance(term, URIRef) and str(term).startswith(str(E))]
            declarations.update(terms)
            # The reviewed migration inventory predates this vocabulary and these domains.
            if path in later_shared_vocabulary:
                continue
            if not {'energy-natural-resource-economics', 'real-estate-urban-economics', 'health-economics', 'household-finance', 'entrepreneurial-finance', 'political-economy', 'law-and-economics', 'information-economics-and-mechanism-design', 'economic-geography-and-spatial-economics', 'systemic-risk-and-financial-contagion'}.intersection(path.parts):
                migration_baseline.update(terms)

    assert Counter(kind for kind, _ in migration_baseline) == {
        OWL.Class: 1638, OWL.ObjectProperty: 5059, OWL.DatatypeProperty: 251,
    }
    for row in decisions:
        assert declarations[OWL[row['kind']], URIRef(row['replacement'])] == 1
    for iri in review['deferred']:
        assert declarations[OWL.Class, URIRef(iri)] == 1
    assert canonical_iri(ROOT, E.financialNetworkStrategicRepaymentModelMechanism) == E.financialNetworkModelMechanism
    assert canonical_iri(ROOT, E.ramseyCandidateStatus) == E.macroEquilibriumCandidateStatus
    assert canonical_iri(ROOT, E.sequentialEquilibriumAssessmentSEStatus) == E.sequentialEquilibriumAssessmentStatus
    assert (OWL.DatatypeProperty, E.sequentialRationalityAssessmentStatus) in declarations


@pytest.mark.parametrize(('name', 'shape', 'legacy_class', 'path'), [
    ('fm7-fixed-income-term-structures', E.FM7RegulatoryScopePrompt, E.FinancialRateBenchmarkReview,
     E.financialRateBenchmarkReviewContext),
    ('fm8-portfolio-risk-stochastic-control', E.FM8RegulatoryContextPrompt, E.FinancialDecisionRegulatoryReview,
     E.financialMathematicalRegulatoryAssessmentContext),
    ('fm9-numerical-calibration-simulation', E.FM9RegulatoryScopePrompt, E.FinancialComputationalRegulatoryAssessment,
     E.financialMathematicalRegulatoryAssessmentContext),
])
def test_missing_regulatory_context_still_selects_its_specialist_review(name, shape, legacy_class, path):
    shapes = Graph().parse(ROOT / f'constraints/domains/financial-mathematics/{name}.shacl.ttl')
    legacy = Graph()
    legacy.add((CASE.review, RDF.type, legacy_class))
    legacy.add((CASE.unfamiliar, RDF.type, E.FinancialMathematicalRegulatoryAssessment))
    data = migrate_vocabulary_round_two_graph(legacy)
    assert (CASE.review, DCTERMS.requires, shape) in data
    conforms, report, _ = validate(data, shacl_graph=shapes, advanced=True)
    assert not conforms
    assert set(report.objects(None, SH.focusNode)) == {CASE.review}
    assert (None, SH.resultPath, path) in report
    data.add((CASE.review, path, CASE.context))
    assert validate(data, shacl_graph=shapes, advanced=True)[0]


def test_shared_fields_preserve_legacy_subject_types_and_attribution_on_a_joint_review():
    legacy = Graph()
    legacy.add((CASE.review, E.financialDynamicRegulatoryAssessmentModel, CASE.dynamicModel))
    legacy.add((CASE.review, E.financialDerivativeRegulatoryReviewClaim, CASE.derivativeModel))
    legacy.add((CASE.review, E.financialRateBenchmarkReviewSource, CASE.benchmarkVersion))
    legacy.add((CASE.review, E.financialDecisionRegulatoryReviewSource, CASE.riskGovernanceVersion))
    migrated = migrate_vocabulary_round_two_graph(legacy)
    assert (CASE.review, RDF.type, E.FinancialMathematicalRegulatoryAssessment) in migrated
    assert (CASE.dynamicModel, RDF.type, E.FinancialDynamicModelAccount) in migrated
    assert (CASE.derivativeModel, RDF.type, E.FinancialContingentClaimModelAccount) in migrated
    assert (CASE.review, E.financialMathematicalRegulatoryAssessmentSubject, CASE.derivativeModel) in migrated
    assert (CASE.review, E.financialMathematicalRegulatoryAssessmentProposition, CASE.derivativeModel) not in migrated
    assert set(migrated.objects(CASE.review, DCTERMS.requires)) == {
        E.FM7RegulatoryScopePrompt, E.FM8RegulatoryContextPrompt,
    }
    source = E.financialMathematicalRegulatoryAssessmentSource
    assert set(migrated.objects(CASE.review, source)) == {CASE.benchmarkVersion, CASE.riskGovernanceVersion}
    assert {(migrated.value(statement, RDF.object), migrated.value(statement, DCTERMS.identifier))
            for statement in migrated.subjects(RDF.predicate, source)} == {
        (CASE.benchmarkVersion, Literal(str(E.financialRateBenchmarkReviewSource))),
        (CASE.riskGovernanceVersion, Literal(str(E.financialDecisionRegulatoryReviewSource))),
    }
    assert migrated.isomorphic(migrate_vocabulary_round_two_graph(migrated))


def test_shared_transfer_paths_preserve_direction_context_and_unadopted_bridge():
    legacy = Graph()
    legacy.add((CASE.walletReview, E.digitalMoneyGeneralisationSource, CASE.walletDesign))
    legacy.add((CASE.walletReview, E.digitalMoneyGeneralisationTarget, CASE.otherPayment))
    legacy.add((CASE.fireWatchReview, E.ledgerGeneralisationSource, CASE.sharedRegister))
    legacy.add((CASE.fireWatchReview, E.riskTransferTarget, CASE.watchSchedule))
    legacy.add((CASE.fireWatchReview, E.transferTargetContext, CASE.watchRegion))
    legacy.add((CASE.fireWatchReview, E.transferBridgePremise, CASE.volunteerAccess))
    data = migrate_vocabulary_round_two_graph(legacy)
    data.parse(ROOT / 'ontology/extensions/epistemology/epistemic-evaluation.ttl')
    DeductiveClosure(RDFS_Semantics).expand(data)
    rows = set(data.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?review ?origin ?target WHERE {
          ?review a e:ContextTransferAssessment ; e:transferSourceEntity ?origin ; e:transferTargetEntity ?target .
        }'''))
    assert rows == {(CASE.walletReview, CASE.walletDesign, CASE.otherPayment),
                    (CASE.fireWatchReview, CASE.sharedRegister, CASE.watchSchedule)}
    assert (CASE.fireWatchReview, E.transferTargetContext, CASE.watchRegion) in data
    assert (CASE.watchSchedule, RDF.type, E.Context) not in data
    assert (CASE.fireWatchReview, E.applicationPremise, CASE.volunteerAccess) not in data


def test_shared_string_fields_preserve_model_and_temporal_reference_types():
    legacy = Graph()
    parameter = Literal('delta', datatype=XSD.string)
    label = Literal('2026-12-31', datatype=XSD.string)
    legacy.add((CASE.solow, E.solowParameterName, parameter))
    legacy.add((CASE.ramsey, E.ramseyParameterName, parameter))
    legacy.add((CASE.observation, E.statisticalReferenceInstantLabel, label))
    legacy.add((CASE.interval, E.statisticalReferencePeriodLabel, label))
    data = migrate_vocabulary_round_two_graph(legacy)
    assert {(s, o) for s, o in data.subject_objects(E.modelParameterName)} == {
        (CASE.solow, parameter), (CASE.ramsey, parameter),
    }
    assert set(data.subject_objects(E.statisticalReferenceLabel)) == {(CASE.observation, label), (CASE.interval, label)}
    assert (CASE.solow, RDF.type, E.SolowGrowthParameter) in data
    assert (CASE.ramsey, RDF.type, E.RamseyParameter) in data
    assert (CASE.observation, RDF.type, E.StatisticalReferenceInstant) in data
    assert (CASE.interval, RDF.type, E.StatisticalReferencePeriod) in data
    assert (CASE.observation, RDF.type, E.StatisticalReferencePeriod) not in data
    assert (CASE.interval, RDF.type, E.StatisticalReferenceInstant) not in data
