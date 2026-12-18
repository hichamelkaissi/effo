"""Phase 8: opt-in causal identification and counterfactual non-promotion.

RDFLib executes the actual policy SPARQL controls. Real pySHACL execution is
mandatory in GitHub CI and is deliberately not skipped or replaced by mocks.
No source authority, hypothetical intervention or graphical assumption proves
an actual financial loss was caused by reliance on a rating.
"""
from hashlib import sha256
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL, SH, XSD

from scripts.ontology_consolidation_v1 import historical_bytes

ROOT = Path(__file__).resolve().parents[1]
I = Namespace('urn:effo:guardian-identification:phase8:')
C = Namespace('urn:effo:guardian-consequences:phase7:')
E = Namespace('https://w3id.org/effo/')
X = Namespace('urn:effo:guardian-review-phase5-fixture:')
SHAPES = 'constraints/profiles/epistemology/guardian-causal-identification-phase8.ttl'
FIXTURE = 'tests/fixtures/epistemology/guardian_causal_identification_phase8.ttl'
POLICY = 'registry/governance/guardian-causal-identification-phase8.json'
PREDECESSOR_FILES = (
    'tests/fixtures/epistemology/guardian_evidence_review_phase5.ttl',
    'tests/fixtures/epistemology/guardian_reassessment_accountability_phase6.ttl',
    'tests/fixtures/epistemology/guardian_decision_consequences_phase7.ttl',
)


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def fixture():
    data = Graph()
    for path in (*PREDECESSOR_FILES, FIXTURE):
        data.parse(ROOT / path, format='turtle')
    return data


def controls():
    shapes = load(SHAPES)
    rules = [(str(shapes.value(node, SH.message)), str(shapes.value(node, SH.select)))
             for node in shapes.objects(I.CausalIdentificationReviewShape, SH.sparql)]
    assert len(rules) == 11, 'A Phase 8 mandatory causal-identification control disappeared'
    return rules


def hits(graph, review):
    return [message for message, query in controls()
            if list(graph.query(query, initBindings={'this': review}))]


def changed_data(case):
    data = fixture()
    review = X.conditionalIdentification
    if case == 'query-graph-mismatch':
        data.set((X.effectQuery, E.queryGraph, X.anotherGraph))
    elif case == 'query-mode-missing':
        data.remove((X.effectQuery, E.queryMode, None))
    elif case == 'identical-exposure-outcome':
        data.set((review, I.outcomeVariable, X.ratingRelianceVariable))
    elif case == 'review-before-predecessor':
        data.set((review, I.asOf, Literal('2026-12-09', datatype=XSD.date)))
    elif case == 'conditioned-on-unassessed-review':
        data.set((review, I.consequenceReview, X.unassessedCase))
    elif case == 'conditional-no-strategy':
        data.remove((review, I.identificationStrategy, None))
    elif case == 'conditional-no-assumption':
        data.remove((review, I.assumption, None))
    elif case == 'conditional-no-assumption-evidence':
        data.remove((review, I.assumptionEvidence, None))
    elif case == 'conditional-unattributed-assumption-evidence':
        data.remove((X.identificationEvidence, E.evidenceSource, None))
    elif case == 'unidentified-with-strategy':
        review = X.unidentifiedReview
        data.add((review, I.identificationStrategy, Literal('backdoor', datatype=XSD.string)))
    elif case == 'unidentified-with-estimate':
        review = X.unidentifiedReview
        data.set((review, I.counterfactualScenario, X.conditionalCounterfactual))
    elif case == 'conditional-unresolved-confounder':
        data.set((X.addressedSelectionBias, I.confounderStatus, Literal('unresolved', datatype=XSD.string)))
    elif case == 'addressed-confounder-no-evidence':
        data.remove((X.addressedSelectionBias, I.confounderEvidence, None))
    elif case == 'addressed-confounder-unknown-source':
        data.remove((X.selectionReviewEvidence, E.evidenceSource, None))
    elif case == 'missing-competing-review':
        data.remove((review, I.alternativeReview, None))
    elif case == 'competing-review-different-mechanism':
        data.set((X.examinedAlternative, I.reviewedMechanism, X.proposedCausalMechanism))
    elif case == 'competing-review-unresolved':
        data.set((X.examinedAlternative, I.alternativeStatus, Literal('unresolved', datatype=XSD.string)))
    elif case == 'competing-review-no-evidence':
        data.remove((X.examinedAlternative, I.alternativeEvidence, None))
    elif case == 'competing-review-unattributed-evidence':
        data.remove((X.alternativeEvidence, E.evidenceSource, None))
    elif case == 'counterfactual-no-observation':
        data.remove((X.counterfactualQuery, E.queryObservation, None))
    elif case == 'counterfactual-wrong-mode':
        data.set((X.counterfactualQuery, E.queryMode, E.ObservationalQuery))
    elif case == 'counterfactual-wrong-graph':
        data.set((X.counterfactualQuery, E.queryGraph, X.anotherGraph))
    elif case == 'counterfactual-wrong-intervention':
        data.set((X.conditionalCounterfactual, I.scenarioIntervention, X.observedLoanSelection))
    elif case == 'counterfactual-no-assumption':
        data.remove((X.conditionalCounterfactual, I.scenarioAssumption, None))
    elif case == 'counterfactual-no-estimate-evidence':
        data.remove((X.conditionalCounterfactual, I.scenarioEstimateEvidence, None))
    elif case == 'counterfactual-unattributed-estimate':
        data.remove((X.counterfactualEvidence, E.evidenceSource, None))
    elif case == 'counterfactual-same-as-observed':
        data.add((X.conditionalCounterfactual, OWL.sameAs, X.portfolioObservation))
    elif case == 'counterfactual-observed-same-as':
        data.add((X.portfolioObservation, OWL.sameAs, X.conditionalCounterfactual))
    elif case == 'counterfactual-actual-outcome-type':
        data.add((X.conditionalCounterfactual, RDF.type, E.RealisedOutcomeRecord))
    elif case == 'false-identification-status':
        data.set((review, I.identificationStatus, Literal('causal-effect-proven', datatype=XSD.string)))
    elif case == 'false-counterfactual-status':
        data.set((X.conditionalCounterfactual, I.scenarioStatus, Literal('historical-fact', datatype=XSD.string)))
    elif case == 'missing-identification-review-source':
        data.remove((review, I.reviewSource, None))
    elif case == 'missing-identification-limitations':
        data.remove((review, I.limitations, None))
    elif case == 'invalid-asof-date':
        data.set((review, I.asOf, Literal('yesterday', datatype=XSD.string)))
    elif case == 'multiple-strategies':
        data.add((review, I.identificationStrategy, Literal('frontdoor', datatype=XSD.string)))
    elif case == 'false-confounder-status':
        data.set((X.addressedSelectionBias, I.confounderStatus, Literal('no-confounding-proven', datatype=XSD.string)))
    elif case == 'literal-review-query':
        data.set((review, I.query, Literal('causal correlation', datatype=XSD.string)))
    elif case == 'literal-estimate-source':
        data.set((X.conditionalCounterfactual, I.scenarioSource, Literal('trustworthy model', datatype=XSD.string)))
    else:
        raise AssertionError('Unrecognised Phase 8 adversarial case: ' + case)
    return data, review


RULE_CASES = {
    'query-graph-mismatch': 'causal query must use',
    'query-mode-missing': 'causal query must use',
    'identical-exposure-outcome': 'causal query must use',
    'review-before-predecessor': 'may not predate',
    'conditioned-on-unassessed-review': 'previously reviewed causal hypothesis',
    'conditional-no-strategy': 'previously reviewed causal hypothesis',
    'conditional-no-assumption': 'previously reviewed causal hypothesis',
    'conditional-no-assumption-evidence': 'previously reviewed causal hypothesis',
    'conditional-unattributed-assumption-evidence': 'previously reviewed causal hypothesis',
    'unidentified-with-strategy': 'unidentified review cannot carry',
    'unidentified-with-estimate': 'unidentified review cannot carry',
    'conditional-unresolved-confounder': 'unresolved declared confounder',
    'addressed-confounder-no-evidence': 'confounder marked addressed',
    'addressed-confounder-unknown-source': 'confounder marked addressed',
    'missing-competing-review': 'each competing mechanism',
    'competing-review-different-mechanism': 'each competing mechanism',
    'competing-review-unresolved': 'each competing mechanism',
    'competing-review-no-evidence': 'each competing mechanism',
    'competing-review-unattributed-evidence': 'each competing mechanism',
    'counterfactual-no-observation': 'counterfactual scenarios require',
    'counterfactual-wrong-mode': 'counterfactual scenarios require',
    'counterfactual-wrong-graph': 'counterfactual scenarios require',
    'counterfactual-wrong-intervention': 'counterfactual scenarios require',
    'counterfactual-no-assumption': 'counterfactual scenarios require',
    'counterfactual-no-estimate-evidence': 'model-estimated counterfactual must',
    'counterfactual-unattributed-estimate': 'model-estimated counterfactual must',
    'counterfactual-same-as-observed': 'directly equated',
    'counterfactual-observed-same-as': 'directly equated',
    'counterfactual-actual-outcome-type': 'directly equated',
}
STRUCTURAL_CASES = (
    'false-identification-status', 'false-counterfactual-status',
    'missing-identification-review-source', 'missing-identification-limitations',
    'invalid-asof-date', 'multiple-strategies', 'false-confounder-status',
    'literal-review-query', 'literal-estimate-source',
)


def test_phase8_opt_in_non_generative_and_not_causal_certification():
    shape = load(SHAPES)
    assert set(shape.objects(I.CausalIdentificationReviewShape, SH.targetClass)) == {I.CausalIdentificationReview}
    for forbidden in (SH.rule, SH.construct, OWL.sameAs, OWL.equivalentClass, OWL.equivalentProperty):
        assert not list(shape.triples((None, forbidden, None)))
    assert not list(shape.triples((None, RDF.type, OWL.Class)))
    assert not list(shape.triples((None, RDF.type, OWL.ObjectProperty)))
    assert len(controls()) == 11


def test_phase8_valid_records_preserve_uncertainty_and_hypothetical_status():
    data = fixture()
    for subject in (X.conditionalIdentification, X.unidentifiedReview):
        assert hits(data, subject) == [], (subject, hits(data, subject))
    assert data.value(X.conditionalIdentification, I.identificationStatus) == Literal('conditionally-identified', datatype=XSD.string)
    assert data.value(X.unidentifiedReview, I.identificationStatus) == Literal('not-identified', datatype=XSD.string)
    assert data.value(X.conditionalCounterfactual, I.scenarioStatus) == Literal('model-estimate-under-review', datatype=XSD.string)
    assert data.value(X.hypotheticalCounterfactual, I.scenarioStatus) == Literal('hypothetical-not-estimated', datatype=XSD.string)
    assert data.value(X.causalCase, C.assessmentStatus) == Literal('causal-hypothesis-under-review', datatype=XSD.string)
    assert not list(data.triples((None, OWL.sameAs, None)))
    assert (X.conditionalCounterfactual, RDF.type, E.RealisedOutcomeRecord) not in data
    assert not list(data.triples((X.conditionalCounterfactual, RDFS.subClassOf, None)))


@pytest.mark.parametrize('case,fragment', list(RULE_CASES.items()), ids=list(RULE_CASES))
def test_each_negative_case_triggers_intended_sparql_control(case, fragment):
    original = fixture()
    changed, target = changed_data(case)
    assert set(original) != set(changed), case
    actual = hits(changed, target)
    assert any(fragment in message.lower() for message in actual), (case, actual)


def test_preexisting_rating_authenticity_is_not_independence_or_identification():
    data = fixture()
    assert (X.ratingAssertion, RDF.type, E.AssertionRecord) in data
    assert (X.conditionalIdentification, I.assumptionEvidence, X.identificationEvidence) in data
    assert (X.conditionalIdentification, I.confounderReview, X.addressedSelectionBias) in data
    assert (X.conditionalIdentification, I.reviewSource, X.independentAudit) in data
    assert not list(data.triples((X.ratingAssertion, OWL.sameAs, X.portfolioObservation)))


def test_phase8_registry_fingerprints_historical_predecessors_and_release_gate():
    contract = json.loads((ROOT / POLICY).read_text(encoding='utf-8'))
    assert contract['shapes'] == SHAPES and contract['fixture'] == FIXTURE
    assert contract['control_count'] == 11
    assert contract['identification_statuses'] == ['not-identified', 'conditionally-identified']
    assert contract['counterfactual_statuses'] == ['hypothetical-not-estimated', 'model-estimate-under-review']
    assert contract['prerequisite_fixtures'] == list(PREDECESSOR_FILES)
    for key in ('historical_ontology_changed', 'shacl_rules_enabled',
                'causal_effect_certified', 'counterfactual_realisation_asserted',
                'automatic_truth_promotion', 'release_ready'):
        assert contract[key] is False
    for path, digest in contract['sha256'].items():
        assert sha256(historical_bytes(ROOT, path)).hexdigest() == digest, path


def real_shacl(graph):
    from pyshacl import validate  # mandatory; fail if missing, never importorskip
    conforms, _, report = validate(
        data_graph=graph, shacl_graph=load(SHAPES),
        inference='none', advanced=True, allow_infos=False,
        allow_warnings=False, abort_on_first=False,
    )
    return bool(conforms), str(report)


def test_real_pyshacl_valid_identification_and_unidentified_controls():
    conforms, report = real_shacl(fixture())
    assert conforms, report


@pytest.mark.parametrize('case', [*RULE_CASES, *STRUCTURAL_CASES], ids=[*RULE_CASES, *STRUCTURAL_CASES])
def test_real_pyshacl_rejects_unsafe_identification_and_counterfactual(case):
    data, _ = changed_data(case)
    conforms, report = real_shacl(data)
    assert not conforms, (case, report)
