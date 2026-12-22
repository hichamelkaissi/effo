"""Check the two opt-in profiles with asserted input and representative counterexamples."""

from pathlib import Path
from unittest import TestCase

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS
from rdflib.namespace import SH, XSD

ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
ADOPT = Namespace("urn:effo:empirical-adoption:")
REVIEW = Namespace("urn:effo:contextual-applicability-review:")
SUPPORT = Namespace("urn:effo:supported-transfer-asserted-evidence:")
GROUNDS = Namespace("urn:effo:contextual-review-recorded-grounds:")
EX = Namespace("urn:example:transfer-validation:")


def _value(value):
    return Literal(value, datatype=XSD.string)


def _graph(*triples):
    graph = Graph()
    for triple in triples:
        graph.add(triple)
    return graph


def _changed(graph, *, remove=(), add=()):
    changed = Graph() + graph
    for triple in remove:
        changed.remove(triple)
    for triple in add:
        changed.add(triple)
    return changed


def _supported_transfer():
    return _graph(
        (EX.transfer, RDF.type, E.ContextTransferAssessment),
        (EX.transfer, E.empiricalTransferStatus, _value("supported")),
        (EX.transfer, ADOPT.targetProposition, EX.target),
        (EX.transfer, E.epistemicContext, EX.evaluation),
        (EX.transfer, E.empiricalTransferPremise, EX.premise),
        (EX.transfer, E.transferBridgePremise, EX.bridge),
        (EX.transfer, E.empiricalTransferWarrant, EX.warrant),
        (EX.transfer, E.hasEvidence, EX.evidence),
        (EX.target, RDF.type, E.Proposition),
        (EX.premise, RDF.type, E.Proposition),
        (EX.bridge, RDF.type, E.Proposition),
        (EX.evaluation, RDF.type, E.EpistemicEvaluationContext),
        (EX.evaluation, E.evaluationQuestion, _value("Does the premise transport?")),
        (EX.warrant, RDF.type, E.GuardianInferenceWarrant),
        (EX.warrant, E.guardianWarrantConclusion, EX.target),
        (EX.warrant, E.guardianWarrantContext, EX.evaluation),
        (EX.warrant, E.guardianWarrantPremise, EX.premise),
        (EX.warrant, E.guardianWarrantPremise, EX.bridge),
        (EX.warrant, E.guardianWarrantEvidence, EX.evidence),
        (EX.warrant, E.guardianWarrantDisposition, _value("supported")),
        (EX.evidence, RDF.type, E.EvidenceItem),
        (EX.evidence, E.evidenceSource, EX.source),
        (EX.source, RDF.type, EX.ArchivedEdition),
        (EX.ArchivedEdition, RDFS.subClassOf, E.SourceVersion),
    )


def _independent_review():
    return _graph(
        (EX.review, RDF.type, REVIEW.ContextApplicationReview),
        (EX.review, REVIEW.reviewOutcome, _value("ready-for-human-review")),
        (EX.review, REVIEW.transferDisposition, _value("challenged")),
        (EX.review, REVIEW.independentDisposition, _value("supported")),
        (EX.review, REVIEW.originalProposition, EX.sourceClaim),
        (EX.review, REVIEW.targetProposition, EX.target),
        (EX.review, REVIEW.originalContext, EX.sourceContext),
        (EX.review, REVIEW.targetContext, EX.evaluation),
        (EX.review, REVIEW.contextChangeNote, _value("The target has its own evaluated material.")),
        (EX.review, REVIEW.originalWarrant, EX.sourceWarrant),
        (EX.review, REVIEW.transferWarrant, EX.challengedWarrant),
        (EX.review, REVIEW.targetWarrant, EX.targetWarrant),
        (EX.review, REVIEW.openDefeater, EX.challenge),
        (EX.challenge, RDF.type, E.GuardianInferenceChallenge),
        (EX.challenge, E.guardianChallengeWarrant, EX.challengedWarrant),
        (EX.sourceContext, RDF.type, E.EpistemicEvaluationContext),
        (EX.evaluation, RDF.type, E.EpistemicEvaluationContext),
        (EX.sourceClaim, RDF.type, E.Proposition),
        (EX.target, RDF.type, E.Proposition),
        (EX.sourcePremise, RDF.type, E.Proposition),
        (EX.transferPremise, RDF.type, E.Proposition),
        (EX.targetPremise, RDF.type, E.Proposition),
        (EX.sourceWarrant, RDF.type, E.GuardianInferenceWarrant),
        (EX.sourceWarrant, E.guardianWarrantConclusion, EX.sourceClaim),
        (EX.sourceWarrant, E.guardianWarrantContext, EX.sourceContext),
        (EX.sourceWarrant, E.guardianWarrantPremise, EX.sourcePremise),
        (EX.challengedWarrant, RDF.type, E.GuardianInferenceWarrant),
        (EX.challengedWarrant, E.guardianWarrantConclusion, EX.target),
        (EX.challengedWarrant, E.guardianWarrantContext, EX.evaluation),
        (EX.challengedWarrant, E.guardianWarrantPremise, EX.transferPremise),
        (EX.challengedWarrant, E.guardianWarrantEvidence, EX.challengedEvidence),
        (EX.challengedWarrant, E.guardianWarrantDisposition, _value("supported")),
        (EX.targetWarrant, RDF.type, E.GuardianInferenceWarrant),
        (EX.targetWarrant, E.guardianWarrantConclusion, EX.target),
        (EX.targetWarrant, E.guardianWarrantContext, EX.evaluation),
        (EX.targetWarrant, E.guardianWarrantPremise, EX.targetPremise),
        (EX.targetWarrant, E.guardianWarrantEvidence, EX.targetEvidence),
        (EX.targetWarrant, E.guardianWarrantDisposition, _value("supported")),
        (EX.challengedEvidence, RDF.type, E.EvidenceItem),
        (EX.challengedEvidence, E.evidenceSource, EX.sharedPublication),
        (EX.targetEvidence, RDF.type, E.EvidenceItem),
        (EX.targetEvidence, E.evidenceSource, EX.sharedPublication),
        (EX.sharedPublication, RDF.type, E.SourceVersion),
    )


class StrictTransferValidationProfiles(TestCase):
    @classmethod
    def setUpClass(cls):
        def load(path):
            return Graph().parse(ROOT / "constraints" / path, format="turtle")

        cls.empirical_baseline = load("extensions/epistemology/epistemic-evaluation.ttl")
        cls.empirical_strict = cls.empirical_baseline + load(
            "profiles/epistemology/supported-transfer-asserted-evidence.ttl"
        )
        cls.contextual_baseline = load("profiles/epistemology/contextual-applicability-review.ttl")
        cls.contextual_strict = cls.contextual_baseline + load(
            "profiles/epistemology/contextual-review-recorded-grounds.ttl"
        )

    def _conforms(self, data, shapes):
        ok, _, _ = validate(data, shacl_graph=shapes, inference="none")
        self.assertTrue(ok)

    def _assert_stricter(self, data, baseline, strict, node, shape):
        self._conforms(data, baseline)
        ok, report, _ = validate(data, shacl_graph=strict, inference="none")
        self.assertFalse(ok)
        self.assertTrue(any(
            (result, SH.focusNode, node) in report
            and (result, SH.sourceShape, shape) in report
            for result in report.subjects(RDF.type, SH.ValidationResult)
        ))

    def test_supported_transfer_accepts_the_asserted_source_subclass(self):
        self._conforms(_supported_transfer(), self.empirical_strict)

    def test_unresolved_transfer_and_held_contextual_review_neither_need_warrants(self):
        self._conforms(
            _graph((EX.transfer, E.empiricalTransferStatus, _value("unresolved"))),
            self.empirical_strict,
        )
        self._conforms(
            _graph(
                (EX.review, RDF.type, REVIEW.ContextApplicationReview),
                (EX.review, REVIEW.reviewOutcome, _value("hold")),
                (EX.review, REVIEW.independentDisposition, _value("unresolved")),
                (EX.review, REVIEW.transferDisposition, _value("unresolved")),
            ),
            self.contextual_strict,
        )

    def test_baseline_acceptance_is_not_a_substitute_for_asserted_witness_typing(self):
        model = Graph().parse(ROOT / "ontology/foundations/context.ttl", format="turtle")
        cases = (
            (
                _changed(
                    _supported_transfer(),
                    remove=((EX.evidence, E.evidenceSource, EX.source),),
                    add=((EX.evidence, E.evidenceSource, EX.evaluation),),
                ),
                (E.evidenceSource, RDFS.range, E.SourceVersion),
            ),
            (
                _changed(_supported_transfer(), remove=((EX.target, RDF.type, E.Proposition),)),
                (E.guardianWarrantConclusion, RDFS.range, E.Proposition),
            ),
        )
        guardian = Graph().parse(ROOT / "ontology/extensions/epistemology/epistemic-guardian.ttl", format="turtle")
        for data, range_axiom in cases:
            with self.subTest(range_axiom=range_axiom):
                self._assert_stricter(
                    data, self.empirical_baseline, self.empirical_strict,
                    EX.transfer, SUPPORT.SupportedAdoptionTypedWitnessShape,
                )
                self.assertIn(range_axiom, model + guardian)
                # The same graph can pass the SHACL type check when the ontology
                # derives precisely the type that the asserted-input stage needs.
                ok, _, _ = validate(
                    data, shacl_graph=self.empirical_strict,
                    ont_graph=_graph(range_axiom), inference="rdfs",
                )
                self.assertTrue(ok)

    def test_warrant_conclusion_cannot_be_its_own_premise_in_supported_transfer(self):
        data = _changed(
            _supported_transfer(), add=((EX.warrant, E.guardianWarrantPremise, EX.target),),
        )
        self._assert_stricter(
            data, self.empirical_baseline, self.empirical_strict,
            EX.transfer, SUPPORT.SupportedAdoptionTypedWitnessShape,
        )

    def test_distinct_evidence_items_can_be_documented_in_one_source_version(self):
        self._conforms(_independent_review(), self.contextual_strict)

    def test_an_extra_premise_does_not_make_reused_evidence_independent(self):
        data = _changed(
            _independent_review(),
            remove=(
                (EX.targetWarrant, E.guardianWarrantEvidence, EX.targetEvidence),
                (EX.targetWarrant, E.guardianWarrantPremise, EX.targetPremise),
            ),
            add=(
                (EX.targetWarrant, E.guardianWarrantEvidence, EX.challengedEvidence),
                (EX.targetWarrant, E.guardianWarrantPremise, EX.transferPremise),
                (EX.targetWarrant, E.guardianWarrantPremise, EX.unrelatedPremise),
                (EX.unrelatedPremise, RDF.type, E.Proposition),
            ),
        )
        self._assert_stricter(
            data, self.contextual_baseline, self.contextual_strict,
            EX.review, GROUNDS.IndependentRecordedEvidenceShape,
        )

    def test_warrant_conclusion_cannot_be_its_own_premise_in_independent_review(self):
        data = _changed(
            _independent_review(), add=((EX.targetWarrant, E.guardianWarrantPremise, EX.target),),
        )
        self._assert_stricter(
            data, self.contextual_baseline, self.contextual_strict,
            EX.review, GROUNDS.IndependentWarrantPremiseShape,
        )
