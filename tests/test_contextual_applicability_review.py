"""Cross-context reasoning records: an application is not its conclusion.

These cases test optional record-level SHACL contracts, never scientific truth.
New/unseen research and domain-local propositions are allowed without TBox edits.
"""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import OWL, RDF, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
P = Namespace('urn:effo:contextual-applicability-review:')
F = Namespace('urn:effo:context-case:finance:')
U = Namespace('urn:effo:context-case:novel-engineering:')
R = Namespace('urn:effo:context-case:novel-transport:')
PROFILE = 'constraints/profiles/epistemology/contextual-applicability-review.ttl'
FINANCE = 'tests/fixtures/epistemology/contextual-applicability-finance.ttl'
UNSEEN = 'tests/fixtures/epistemology/contextual-applicability-unseen.ttl'
ROBUST = 'tests/fixtures/epistemology/contextual-applicability-robust.ttl'


def load(path):
    return Graph().parse(ROOT / path, format='turtle')


def local_check(data):
    """Evaluate the exact profile property checks and SPARQL queries.

    This is not full pySHACL. Check agreement with real pySHACL in CI.
    """
    shapes = load(PROFILE)
    target_shape = P.ContextApplicationReviewShape
    reviews = set(data.subjects(RDF.type, P.ContextApplicationReview))
    assert (target_shape, RDF.type, SH.NodeShape) in shapes
    assert set(shapes.objects(target_shape, SH.targetClass)) == {P.ContextApplicationReview}
    for review in reviews:
        for prop in shapes.objects(target_shape, SH.property):
            path = shapes.value(prop, SH.path)
            values = list(data.objects(review, path))
            low, high = shapes.value(prop, SH.minCount), shapes.value(prop, SH.maxCount)
            if low is not None and len(values) < int(low):
                return False
            if high is not None and len(values) > int(high):
                return False
            for value in values:
                kind = shapes.value(prop, SH.nodeKind)
                if kind == SH.BlankNodeOrIRI and isinstance(value, Literal):
                    return False
                datatype = shapes.value(prop, SH.datatype)
                if datatype and not (isinstance(value, Literal) and value.datatype == datatype):
                    return False
                cls = shapes.value(prop, SH['class'])
                if cls is not None and (value, RDF.type, cls) not in data:
                    return False
                allowed = shapes.value(prop, SH['in'])
                if allowed and value not in set(shapes.items(allowed)):
                    return False
                shortest = shapes.value(prop, SH.minLength)
                if shortest is not None and len(str(value)) < int(shortest):
                    return False
    for sparql in shapes.objects(target_shape, SH.sparql):
        q = str(shapes.value(sparql, SH.select)).replace('$this', '?this')
        if {r[0] for r in data.query(q)} & reviews:
            return False
    return True


def check(data):
    if importlib.util.find_spec('pyshacl') is None:
        return local_check(data)
    from pyshacl import validate
    ok, _, report = validate(data_graph=data, shacl_graph=load(PROFILE),
                             inference='none', advanced=True)
    assert bool(ok) == local_check(data), str(report)
    return bool(ok)


def set_status(g, node, path, status):
    g.set((node, path, Literal(status, datatype=XSD.string)))


def test_profile_is_optional_and_does_not_mint_canonical_vocabulary():
    g = load(PROFILE)
    assert len(list(g.objects(P.ContextApplicationReviewShape, SH.sparql))) == 8
    for term in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Ontology):
        assert not list(g.subjects(RDF.type, term))
    assert not list(g.triples((None, OWL.imports, None)))
    assert not list(g.triples((None, OWL.equivalentClass, None)))
    assert not list(g.triples((None, SH.closed, None)))


@pytest.mark.parametrize('path,expected', [(FINANCE, True), (UNSEEN, True), (ROBUST, True)])
def test_synthetic_profiles_conform(path, expected):
    assert check(load(path)) is expected


def test_original_inference_survives_unresolved_target():
    g = load(UNSEEN)
    assert str(g.value(U.originalWarrant, E.guardianWarrantDisposition)) == 'supported'
    assert str(g.value(U.review, P.transferDisposition)) == 'unresolved'
    assert str(g.value(U.review, P.independentDisposition)) == 'unresolved'
    assert check(g)
    set_status(g, U.review, P.reviewOutcome, 'ready-for-human-review')
    assert not check(g)
    # Unsupported transfer never becomes a refutation of the source claim.
    assert not list(g.triples((U.heatTransferPrediction, E.stance, None)))


def test_independent_target_evidence_supports_same_conclusion_with_challenged_transfer():
    """The decisive case: correct conclusion, invalid original justification."""
    g = load(UNSEEN)
    # An original transfer is now explicitly challenged at the inferential step.
    g.add((U.transferWarrant, RDF.type, E.GuardianInferenceWarrant))
    g.add((U.transferWarrant, E.guardianWarrantConclusion, U.heatTransferPrediction))
    g.add((U.transferWarrant, E.guardianWarrantPremise, U.calibratedEnvironment))
    g.add((U.transferWarrant, E.guardianWarrantContext, U.targetInquiry))
    set_status(g, U.transferWarrant, E.guardianWarrantDisposition, 'challenged')
    g.add((U.review, P.transferWarrant, U.transferWarrant))
    g.add((U.targetDefeater, RDF.type, E.GuardianInferenceChallenge))
    g.add((U.targetDefeater, E.guardianChallengeWarrant, U.transferWarrant))
    g.add((U.review, P.openDefeater, U.targetDefeater))
    set_status(g, U.review, P.transferDisposition, 'challenged')
    # Later field study independently supports the identical target proposition.
    g.add((U.fieldSource, RDF.type, E.SourceVersion))
    g.add((U.fieldEvidence, RDF.type, E.EvidenceItem))
    g.add((U.fieldEvidence, E.evidenceSource, U.fieldSource))
    g.add((U.fieldPremise, RDF.type, E.Proposition))
    g.add((U.fieldWarrant, RDF.type, E.GuardianInferenceWarrant))
    g.add((U.fieldWarrant, E.guardianWarrantConclusion, U.heatTransferPrediction))
    g.add((U.fieldWarrant, E.guardianWarrantContext, U.targetInquiry))
    g.add((U.fieldWarrant, E.guardianWarrantPremise, U.fieldPremise))
    g.add((U.fieldWarrant, E.guardianWarrantEvidence, U.fieldEvidence))
    set_status(g, U.fieldWarrant, E.guardianWarrantDisposition, 'supported')
    g.add((U.review, P.targetWarrant, U.fieldWarrant))
    g.add((U.review, P.contextChangeNote, Literal('Independent field evidence supports the same proposition; transfer remains challenged.', datatype=XSD.string)))
    set_status(g, U.review, P.independentDisposition, 'supported')
    set_status(g, U.review, P.reviewOutcome, 'ready-for-human-review')
    assert check(g)
    # A defeater directed at the independent new warrant, not merely transfer,
    # should prevent its path from being treated as ready.
    g.add((U.newDefeater, RDF.type, E.GuardianInferenceChallenge))
    g.add((U.newDefeater, E.guardianChallengeWarrant, U.fieldWarrant))
    g.add((U.review, P.openDefeater, U.newDefeater))
    assert not check(g)


def test_changed_but_immaterial_feature_allows_supported_transfer():
    g = load(ROBUST)
    assert R.sourceApplicability != R.fieldApplicability
    assert (R.transferWarrant, E.guardianWarrantPremise, R.materialResponseMechanismStable) in g
    assert (R.bridgeWarrant, E.guardianWarrantConclusion, R.materialResponseMechanismStable) in g
    assert check(g)


@pytest.mark.parametrize('case', [
    'no_bridge', 'bridge_without_evidence', 'bridge_without_source',
    'bridge_wrong_inquiry', 'bridge_challenged', 'transfer_does_not_use_bridge',
    'transfer_wrong_target', 'transfer_unsourced', 'source_unsupported',
    'no_context_comparison', 'defeater_bridge', 'defeater_transfer',
    'defeater_source', 'duplicate_transfer_status', 'missing_original_warrant',
    'wrong_original_inquiry', 'wrong_target_inquiry', 'false_target_kind',
])
def test_supported_transfer_requires_target_scoped_bridge(case):
    g = load(ROBUST)
    if case == 'no_bridge':
        g.remove((R.review, P.bridgeWarrant, None))
    elif case == 'bridge_without_evidence':
        g.remove((R.bridgeWarrant, E.guardianWarrantEvidence, None))
    elif case == 'bridge_without_source':
        g.remove((R.bridgeEvidence, E.evidenceSource, None))
    elif case == 'bridge_wrong_inquiry':
        g.set((R.bridgeWarrant, E.guardianWarrantContext, R.sourceContext))
    elif case == 'bridge_challenged':
        set_status(g, R.bridgeWarrant, E.guardianWarrantDisposition, 'challenged')
    elif case == 'transfer_does_not_use_bridge':
        g.remove((R.transferWarrant, E.guardianWarrantPremise, R.materialResponseMechanismStable))
    elif case == 'transfer_wrong_target':
        g.set((R.transferWarrant, E.guardianWarrantConclusion, R.originalResult))
    elif case == 'transfer_unsourced':
        g.remove((R.transferWarrant, E.guardianWarrantEvidence, None))
    elif case == 'source_unsupported':
        set_status(g, R.sourceWarrant, E.guardianWarrantDisposition, 'unresolved')
    elif case == 'no_context_comparison':
        g.remove((R.review, P.contextChangeNote, None))
    elif case in ('defeater_bridge', 'defeater_transfer', 'defeater_source'):
        target = dict(defeater_bridge=R.bridgeWarrant, defeater_transfer=R.transferWarrant,
                      defeater_source=R.sourceWarrant)[case]
        g.add((R.objection, RDF.type, E.GuardianInferenceChallenge))
        g.add((R.objection, E.guardianChallengeWarrant, target))
        g.add((R.review, P.openDefeater, R.objection))
    elif case == 'duplicate_transfer_status':
        g.add((R.review, P.transferDisposition, Literal('unresolved', datatype=XSD.string)))
    elif case == 'missing_original_warrant':
        g.remove((R.review, P.originalWarrant, None))
    elif case == 'wrong_original_inquiry':
        g.set((R.sourceWarrant, E.guardianWarrantContext, R.fieldContext))
    elif case == 'wrong_target_inquiry':
        g.set((R.transferWarrant, E.guardianWarrantContext, R.sourceContext))
    elif case == 'false_target_kind':
        g.set((R.review, P.targetProposition, Literal('a conclusion'))) 
    assert not check(g), case


@pytest.mark.parametrize('case', [
    'target_wrong_claim', 'target_wrong_context', 'no_target_evidence',
    'target_bad_source', 'target_challenged', 'double_target_status',
    'target_missing_premise', 'no_target_context', 'no_comparison',
    'defeater_target', 'no_original_claim',
])
def test_independent_target_support_checks_its_own_warrant(case):
    g = load(FINANCE)
    if case == 'target_wrong_claim':
        g.set((F.targetWarrant, E.guardianWarrantConclusion, F.fixedCashflows))
    elif case == 'target_wrong_context':
        g.set((F.targetWarrant, E.guardianWarrantContext, F.originalInquiry))
    elif case == 'no_target_evidence':
        g.remove((F.targetWarrant, E.guardianWarrantEvidence, None))
    elif case == 'target_bad_source':
        g.remove((F.targetEvidence, E.evidenceSource, None))
    elif case == 'target_challenged':
        set_status(g, F.targetWarrant, E.guardianWarrantDisposition, 'challenged')
    elif case == 'double_target_status':
        g.add((F.targetWarrant, E.guardianWarrantDisposition, Literal('withdrawn', datatype=XSD.string)))
    elif case == 'target_missing_premise':
        g.remove((F.targetWarrant, E.guardianWarrantPremise, None))
    elif case == 'no_target_context':
        g.remove((F.review, P.targetContext, None))
    elif case == 'no_comparison':
        g.remove((F.review, P.contextChangeNote, None))
    elif case == 'defeater_target':
        g.add((F.challenge, RDF.type, E.GuardianInferenceChallenge))
        g.add((F.challenge, E.guardianChallengeWarrant, F.targetWarrant))
        g.add((F.review, P.openDefeater, F.challenge))
    elif case == 'no_original_claim':
        g.remove((F.review, P.originalProposition, None))
    assert not check(g), case


def test_change_in_applicability_not_all_features_need_match():
    g = load(FINANCE)
    g.set((F.review, P.targetContext, F.originalInquiry))
    g.set((F.targetWarrant, E.guardianWarrantContext, F.originalInquiry))
    g.remove((F.review, P.contextChangeNote, None))
    assert not check(g)  # application environment, even if inquiry same
    g.add((F.review, P.contextChangeNote, Literal('Application conditions differ', datatype=XSD.string)))
    assert check(g)


def test_reformulation_and_unforeseen_premise_permitted():
    g = load(FINANCE)
    g.add((F.newClaim, RDF.type, E.Proposition))
    g.set((F.review, P.targetProposition, F.newClaim))
    g.set((F.targetWarrant, E.guardianWarrantConclusion, F.newClaim))
    g.add((F.newPremise, RDF.type, E.Proposition))
    g.add((F.targetWarrant, E.guardianWarrantPremise, F.newPremise))
    g.add((F.review, F.localResearchNote, Literal('Additional model information', datatype=XSD.string)))
    assert check(g)


def test_new_external_domain_symbolic_subclasses():
    g = load(UNSEEN)
    g.remove((U.heatTransferPrediction, RDF.type, E.Proposition))
    g.remove((U.heatTransferPrediction, RDF.type, U.NovelEngineeringPrediction))
    g.add((U.UnanticipatedNewClaim, RDF.type, OWL.Class))
    g.add((U.UnanticipatedNewClaim, RDFS.subClassOf, U.NovelEngineeringPrediction))
    g.add((U.heatTransferPrediction, RDF.type, U.UnanticipatedNewClaim))
    q = '''PREFIX e: <https://w3id.org/effo/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?candidate WHERE { ?candidate a/rdfs:subClassOf+ e:Proposition }'''
    assert U.heatTransferPrediction in {x[0] for x in g.query(q)}


def test_repository_vocabulary_contract_when_checkout_available():
    needed = [
        'ontology/foundations/context.ttl',
        'ontology/foundations/epistemology.ttl',
        'ontology/extensions/epistemology/epistemic-evaluation.ttl',
        'ontology/extensions/epistemology/epistemic-guardian.ttl',
    ]
    if not all((ROOT / name).exists() for name in needed):
        pytest.skip('Standalone ZIP fixture check; GitHub CI must verify full ontology')
    ont = Graph()
    for path in needed:
        ont += load(path)
    for name in ('Proposition', 'EpistemicEvaluationContext', 'ApplicabilityContext',
                 'EvidenceItem', 'SourceVersion', 'GuardianInferenceWarrant',
                 'GuardianInferenceChallenge'):
        assert (E[name], RDF.type, OWL.Class) in ont, name
    for name in ('guardianWarrantPremise', 'guardianWarrantEvidence',
                 'guardianChallengeWarrant', 'guardianWarrantConclusion',
                 'guardianWarrantContext', 'evidenceSource'):
        assert (E[name], RDF.type, OWL.ObjectProperty) in ont, name
    assert (E.guardianWarrantDisposition, RDF.type, OWL.DatatypeProperty) in ont


@pytest.mark.parametrize('mode,expected', [
    ('direct', True), ('disconnected', False), ('intermediate', True),
    ('wrong_intermediate_conclusion', False), ('withdrawn_intermediate', False),
    ('cyclic_intermediate', False), ('unrelated_inquiry', False),
    ('bridge_self_only', False), ('second_conclusion', False),
])
def test_transfer_depends_on_the_source_result(mode, expected):
    g = load(ROBUST)
    if mode not in {'direct', 'bridge_self_only', 'second_conclusion'}:
        g.remove((R.transferWarrant, E.guardianWarrantPremise, R.originalResult))
    if mode in {'intermediate', 'wrong_intermediate_conclusion', 'withdrawn_intermediate',
                'cyclic_intermediate', 'unrelated_inquiry'}:
        g.add((R.intermediateClaim, RDF.type, E.Proposition))
        g.add((R.transferWarrant, E.guardianWarrantPremise, R.intermediateClaim))
        g.add((R.transferWarrant, P.premiseWarrant, R.step))
        g.add((R.step, RDF.type, E.GuardianInferenceWarrant))
        g.add((R.step, E.guardianWarrantConclusion, R.intermediateClaim))
        g.add((R.step, E.guardianWarrantPremise, R.originalResult))
        g.add((R.step, E.guardianWarrantEvidence, R.bridgeEvidence))
        g.add((R.step, E.guardianWarrantContext, R.fieldContext))
        set_status(g, R.step, E.guardianWarrantDisposition, 'supported')
    if mode == 'wrong_intermediate_conclusion':
        g.set((R.step, E.guardianWarrantConclusion, R.changedExteriorPaint))
    elif mode == 'withdrawn_intermediate':
        set_status(g, R.step, E.guardianWarrantDisposition, 'withdrawn')
    elif mode == 'cyclic_intermediate':
        g.add((R.step, P.premiseWarrant, R.transferWarrant))
        g.add((R.step, E.guardianWarrantPremise, R.fieldResult))
    elif mode == 'unrelated_inquiry':
        g.set((R.step, E.guardianWarrantContext, R.sourceContext))
    elif mode == 'bridge_self_only':
        g.set((R.bridgeWarrant, E.guardianWarrantPremise, R.materialResponseMechanismStable))
    elif mode == 'second_conclusion':
        g.add((R.transferWarrant, E.guardianWarrantConclusion, R.changedExteriorPaint))
    assert check(g) is expected


@pytest.mark.parametrize('mode,expected', [
    ('same_warrant', False), ('copied_warrant', False), ('hidden_one_step_down', False),
    ('copied_challenged_route', False), ('same_publisher_new_observations', True),
])
def test_independent_confirmation_requires_its_own_route(mode, expected):
    g = load(ROBUST)
    set_status(g, R.review, P.independentDisposition, 'supported')
    g.add((R.review, P.targetWarrant, R.transferWarrant if mode == 'same_warrant' else R.newWarrant))
    if mode != 'same_warrant':
        for predicate, obj in list(g.predicate_objects(R.transferWarrant)):
            g.add((R.newWarrant, predicate, obj))
    if mode in {'hidden_one_step_down', 'same_publisher_new_observations'}:
        g.add((R.fieldObservation, RDF.type, E.Proposition))
        g.add((R.fieldEvidence, RDF.type, E.EvidenceItem))
        g.add((R.fieldEvidence, E.evidenceSource, R.independentMechanismSource))
        g.set((R.newWarrant, E.guardianWarrantPremise, R.fieldObservation))
        g.set((R.newWarrant, E.guardianWarrantEvidence, R.fieldEvidence))
    if mode == 'hidden_one_step_down':
        for predicate, obj in list(g.predicate_objects(R.bridgeWarrant)):
            g.add((R.step, predicate, obj))
        g.set((R.step, E.guardianWarrantConclusion, R.fieldObservation))
        g.set((R.step, E.guardianWarrantPremise, R.materialResponseMechanismStable))
        g.add((R.newWarrant, P.premiseWarrant, R.step))
    elif mode == 'copied_challenged_route':
        set_status(g, R.review, P.transferDisposition, 'challenged')
        set_status(g, R.transferWarrant, E.guardianWarrantDisposition, 'challenged')
        g.remove((R.review, P.bridgeProposition, None))
    assert check(g) is expected
