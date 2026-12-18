"""RR1 pre-commit counterexamples: no world-fact promotion, safe RDFS.

These tests enforce ontology-side semantics only, not independent scientific
validation or complete OWL 2 DL import-closure consistency.
"""
from rdflib import Graph, Dataset
from rdflib.namespace import RDF, RDFS, OWL, SH
from scripts.rr1_referent_acceptance import (
    ROOT, E, H, BASE, PROFILE, closure, comparison_evidence_assessment,
    comparison_metadata_diagnostic,
)

ABOUTNESS = {E.measurementSubject, E.valueSubject, E.externalRelationSubject,
             E.internationalExposureDescriptionBearer, E.disturbanceDescriptionSubject,
             E.adjustmentDescriptionSubject, E.policyInterventionDescriptionTarget}
ATTRIBUTION = {E.externalRelationSource, E.scopedNetworkViewDescriptionSource, E.scopedNetworkLinkDescriptionSource,
               E.scopedMechanismHypothesisSource, E.interdisciplinaryScenarioDescriptionSource}
PROPOSITION = {E.externalRelationProposition, E.scopedMechanismHypothesisPremise,
               E.scopedMechanismHypothesisConclusion}


def schema():
    return Graph().parse(ROOT/BASE, format='turtle') + Graph().parse(ROOT/PROFILE,format='turtle')


def test_every_alignment_is_allowlisted_and_unidirectional():
    s = schema()
    expected = {(x, E.representationAbout) for x in ABOUTNESS}
    expected |= {(x, E.representationSource) for x in ATTRIBUTION}
    expected |= {(x, E.representationProposition) for x in PROPOSITION}
    expected |= {(E.representsActualAgent, E.representationDenotes),
                 (E.representationDenotes, E.representationAbout)}
    actual = {(a,b) for a,b in s.subject_objects(RDFS.subPropertyOf)}
    assert expected == actual, {'unexpected': actual-expected, 'missing':expected-actual}
    for a,b in expected:
        if a != E.representationDenotes:
            assert (b,RDFS.subPropertyOf,a) not in s


def test_generic_relation_properties_have_no_implicit_domain_classification():
    s = schema()
    for p in (E.relationParticipantFrom, E.relationParticipantTo, E.relationScopeContext):
        assert not list(s.objects(p,RDFS.domain)), 'RDFS domain would coerce descriptive edges into RelationOccurrence'
        assert (p,RDF.type,OWL.ObjectProperty) in s
    bad = Graph()
    bad.add((H.careLink,RDF.type,E.ScopedNetworkLinkDescription))
    bad.add((H.careLink,E.relationParticipantFrom,H.clinic))
    bad.add((H.careLink,E.relationParticipantTo,H.distributor))
    bad.add((H.careLink,E.relationScopeContext,H.careContext))
    out = closure(s,bad)
    assert (H.careLink,RDF.type,E.RelationOccurrence) not in out
    assert (H.careLink,RDF.type,E.PaymentActivity) not in out
    assert (H.careLink,RDF.type,E.Occurrence) not in out
    assert (H.clinic,RDF.type,E.Entity) in out
    assert (H.careContext,RDF.type,E.Context) in out


def test_denotation_entails_aboutness_not_identity_or_world_fact():
    g = Graph()
    g.add((H.text,E.representationDenotes,H.paymentX))
    out = closure(schema(),g)
    assert (H.text,E.representationAbout,H.paymentX) in out
    assert (H.text,RDF.type,E.InformationContent) in out
    assert (H.paymentX,RDF.type,E.Entity) in out
    assert (H.paymentX,RDF.type,E.PaymentActivity) not in out
    assert (H.text,OWL.sameAs,H.paymentX) not in out
    assert (H.paymentX,RDF.type,E.Occurrence) not in out


def test_source_and_premise_are_not_denotations():
    g=Graph()
    g.add((H.note,E.externalRelationSource,H.source))
    g.add((H.hyp,E.scopedMechanismHypothesisPremise,H.claim))
    result=closure(schema(),g)
    assert (H.note,E.representationSource,H.source) in result
    assert (H.hyp,E.representationProposition,H.claim) in result
    assert (H.note,E.representationDenotes,H.source) not in result
    assert (H.hyp,E.representationDenotes,H.claim) not in result
    assert (H.claim,RDF.type,E.PaymentActivity) not in result


def test_hypothetical_payment_type_is_not_external_observation():
    d = Dataset()
    d.parse(ROOT/'tests/fixtures/representation-referent/hypothetical_referents.trig', format='trig')
    hypothetical=d.graph('urn:effo:rr1:graph:hypothetical')
    observations=d.graph('urn:effo:rr1:graph:observations')
    assert (H.fictionalPayment,RDF.type,E.PaymentActivity) in hypothetical
    assert (H.fictionalPayment,RDF.type,E.PaymentActivity) not in observations
    out=closure(schema(),observations)
    assert (H.fictionalPayment,RDF.type,E.PaymentActivity) not in out
    # Open-world monotonic OWL cannot by itself certify real-world occurrence.
    assert (H.fictionalPayment,E.paymentFrom,H.fictionalA) not in out


def test_metadata_identity_is_not_certified_compatibility():
    g=Graph()
    for p in (E.measurementBasis,E.measurementContext,E.measurementTime):
        g.add((H.m1,p,H.same))
        g.add((H.m2,p,H.same))
    a=comparison_evidence_assessment(g,H.m1,H.m2)
    assert a['result']=='undetermined'
    assert all(x=='same_identifier' for x in a['metadata']['fields'].values())


def test_metadata_disagreement_is_not_automatic_incompatibility():
    g=Graph()
    g.add((H.m1,E.measurementTime,H.t1))
    g.add((H.m2,E.measurementTime,H.t2))
    a=comparison_evidence_assessment(g,H.m1,H.m2,fields=(E.measurementTime,))
    assert a['result']=='undetermined'
    assert next(iter(a['metadata']['fields'].values()))=='different_identifiers_review_required'


def test_explicit_three_way_comparison_requires_reviewed_rationale():
    g=Graph()
    keys=[str(E.measurementBasis),str(E.measurementContext)]
    records={key:{'decision':'compatible','rationale':'reviewed under test comparison convention'} for key in keys}
    assert comparison_evidence_assessment(g,H.m1,H.m2,
        fields=(E.measurementBasis,E.measurementContext),adjudications=records)['result']=='compatible'
    records[keys[1]]={'decision':'incompatible','rationale':'conversion rule unavailable under this comparison contract'}
    assert comparison_evidence_assessment(g,H.m1,H.m2,
        fields=(E.measurementBasis,E.measurementContext),adjudications=records)['result']=='incompatible'
    del records[keys[1]]
    assert comparison_evidence_assessment(g,H.m1,H.m2,
        fields=(E.measurementBasis,E.measurementContext),adjudications=records)['result']=='undetermined'
    records[keys[1]]={'decision':'incompatible','rationale':''}
    assert comparison_evidence_assessment(g,H.m1,H.m2,
        fields=(E.measurementBasis,E.measurementContext),adjudications=records)['result']=='undetermined'


def test_no_new_ontology_reality_classes_or_world_kgs():
    b=Graph().parse(ROOT/BASE,format='turtle')
    p=Graph().parse(ROOT/PROFILE,format='turtle')
    assert not list(b.subjects(RDF.type, OWL.Class))
    assert not list(p.subjects(RDF.type, OWL.Class))
    assert not list(b.subjects(RDF.type,OWL.NamedIndividual))
    assert not list(p.subjects(RDF.type,OWL.NamedIndividual))
    assert not list(b.triples((None,OWL.propertyChainAxiom,None)))
    assert not list(p.triples((None,OWL.propertyChainAxiom,None)))


def test_one_explicitly_rejected_necessary_facet_blocks_proposed_comparison():
    outcome=comparison_evidence_assessment(Graph(),H.m1,H.m2,
        fields=(E.measurementBasis,E.measurementTime),
        adjudications={str(E.measurementBasis):{'decision':'incompatible',
         'rationale':'independently documented violation of this example comparison contract'}})
    assert outcome['result']=='incompatible'
    assert outcome['judgments'][str(E.measurementTime)]=='undetermined'


def test_every_proposed_alignment_infers_only_its_generic_relation():
    s=schema()
    cases = [(p, E.representationAbout) for p in ABOUTNESS]
    cases += [(p, E.representationSource) for p in ATTRIBUTION]
    cases += [(p, E.representationProposition) for p in PROPOSITION]
    cases += [(E.representsActualAgent, E.representationDenotes)]
    for i,(predicate, generic) in enumerate(cases):
        subject = H[f'example_{i}']
        referent = H[f'referent_{i}']
        data = Graph()
        data.add((subject,predicate,referent))
        entailed = closure(s,data)
        assert (subject,generic,referent) in entailed, predicate
        assert (subject,RDF.type,E.PaymentActivity) not in entailed, predicate
        assert (subject,RDF.type,E.RelationOccurrence) not in entailed, predicate
        assert (subject,E.relationParticipantFrom,referent) not in entailed, predicate
        if generic not in (E.representationDenotes,):
            assert (subject,E.representationDenotes,referent) not in entailed, predicate


def test_financial_economic_and_biological_aboutness_same_contract():
    s=schema()
    for category in ('financial','production','biological'):
        g=Graph()
        description=H[category+'_description']
        referent=H[category+'_entity']
        g.add((description,E.representationAbout,referent))
        out=closure(s,g)
        assert (description,RDF.type,E.InformationContent) in out
        assert (referent,RDF.type,E.Entity) in out
        for forbidden_type in (E.EconomicTransaction,E.PaymentActivity,E.RelationOccurrence,
                               E.FinancialNetworkStressTransmissionHypothesis):
            assert (description,RDF.type,forbidden_type) not in out
            assert (referent,RDF.type,forbidden_type) not in out


def test_advisory_relation_use_shape_never_hard_fails():
    shapes=Graph().parse(ROOT/'constraints/foundations/representation-referent-review.ttl',format='turtle')
    shape=E.RR1DirectedRelationUseReview
    assert (shape,RDF.type,SH.NodeShape) in shapes
    assert (shape,SH.severity,SH.Warning) in shapes
    assert (shape,SH['class'],E.RelationOccurrence) in shapes
    assert set(shapes.objects(shape,SH.targetSubjectsOf)) == {
        E.relationParticipantFrom,E.relationParticipantTo,E.relationScopeContext}
    assert not list(shapes.triples((None,SH.Violation,None)))
