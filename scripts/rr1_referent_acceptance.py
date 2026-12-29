"""RR1 finite, auditable RDFS lower-bound: explicit aboutness vs world facts.

A description does not become an event/contract/relation because it refers to
one. This diagnostic does not perform OWL 2 DL consistency, causal inference,
source authentication, or independent evaluation of unseen research.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
H = Namespace('urn:effo:rr1:example:')
BASE = Path('ontology/extensions/epistemology/representation-referent-bridges.ttl')
PROFILE = Path('ontology/profiles/effo-representation-referent-integration.ttl')
DESCRIPTIONS = Path('validation/examples/representation-referent/qualified_descriptions.ttl')
REFERENTS = Path('validation/examples/representation-referent/separately_asserted_referents.ttl')


def closure(schema: Graph, data: Graph) -> Graph:
    """Small RDFS domain/range/subclass/subproperty fixed point; NOT full OWL."""
    out = Graph()
    out += data
    subclass = list(schema.subject_objects(RDFS.subClassOf))
    subprop = list(schema.subject_objects(RDFS.subPropertyOf))
    domain = list(schema.subject_objects(RDFS.domain))
    ranges = list(schema.subject_objects(RDFS.range))
    for _ in range(len(schema) + 3):
        prev = len(out)
        for s, p, o in tuple(out):
            for child, parent in subprop:
                if p == child:
                    out.add((s, parent, o))
            for predicate, cls in domain:
                if p == predicate:
                    out.add((s, RDF.type, cls))
            for predicate, cls in ranges:
                if p == predicate:
                    out.add((o, RDF.type, cls))
            if p == RDF.type:
                for child, parent in subclass:
                    if o == child:
                        out.add((s, RDF.type, parent))
        if len(out) == prev:
            return out
    raise RuntimeError('RDFS fixed point did not converge')


def assess(root: Path = ROOT) -> dict:
    root = Path(root)
    schema = Graph().parse(root / BASE, format='turtle')
    schema += Graph().parse(root / PROFILE, format='turtle')
    source = Graph().parse(root / DESCRIPTIONS, format='turtle')
    separately_asserted = Graph().parse(root / REFERENTS, format='turtle')
    old_source, old_facts = set(source), set(separately_asserted)
    from_source = closure(schema, source)
    with_referents = closure(schema, source + separately_asserted)

    positive = {
      'aboutness_from_ief': (H.paymentNarrative, E.representationAbout, H.institutionA),
      'source_attribution': (H.paymentNarrative, E.representationSource, H.sourceVersionA),
      'proposition_ref': (H.paymentNarrative, E.representationProposition, H.reportedPaymentClaim),
      'source_for_link': (H.possibleLink, E.representationSource, H.sourceVersionA),
      'care_disturbance_about': (H.disturbance, E.representationAbout, H.clinic),
      'hypothesis_premise_ref': (H.hypothesis, E.representationProposition, H.assumedShortage),
      'hypothesis_conclusion_ref': (H.hypothesis, E.representationProposition, H.predictedShortfall),
      'measurement_about': (H.measured, E.representationAbout, H.institutionA),
      'model_agent_denotes': (H.representative, E.representationDenotes, H.institutionA),
    }
    negative = {
      'narrative_not_payment': (H.paymentNarrative, RDF.type, E.PaymentActivity),
      'narrative_not_real_relation': (H.paymentNarrative, RDF.type, E.RelationOccurrence),
      'narrative_not_scientific_result': (H.paymentNarrative, RDF.type, E.ScientificResult),
      'edge_not_real_relation': (H.possibleLink, RDF.type, E.RelationOccurrence),
      'edge_not_event': (H.possibleLink, RDF.type, E.Occurrence),
      'no_real_relation_direction': (H.possibleLink, E.relationParticipantFrom, H.institutionA),
      'no_payment_a_priori': (H.paymentA, RDF.type, E.PaymentActivity),
      'no_referent_denotation_a_priori': (H.paymentNarrative, E.representationDenotes, H.paymentA),
      'no_generic_contagion': (H.possibleLink, RDF.type, E.FinancialNetworkStressTransmissionHypothesis),
      'no_healthcare_financial': (H.careLink, RDF.type, E.InternationalFinancialFlowDescription),
      'no_truth_from_source': (H.hypothesis, RDF.type, E.ScientificResult),
      'no_identified_relation_from_description': (H.supplyRelationship, RDF.type, E.RelationOccurrence),
    }
    added_positive = {
      'payment_type_asserted_separately': (H.paymentA, RDF.type, E.PaymentActivity),
      'description_points_to_separate_payment': (H.paymentNarrative, E.representationAbout, H.paymentA),
      'explicit_identified_relation': (H.supplyRelationship, RDF.type, E.RelationOccurrence),
      'explicit_identified_relation_from': (H.supplyRelationship, E.relationParticipantFrom, H.clinic),
      'explicit_identified_relation_to': (H.supplyRelationship, E.relationParticipantTo, H.distributor),
      'identified_relation_context': (H.supplyRelationship, E.relationScopeContext, H.careContext),
    }
    failures = [f'expected absent: {k}' for k, t in positive.items() if t not in from_source]
    failures += [f'forbidden derived: {k}' for k, t in negative.items() if t in from_source]
    failures += [f'expected combined absent: {k}' for k, t in added_positive.items() if t not in with_referents]
    if old_source != set(source) or old_facts != set(separately_asserted):
        failures.append('input graph mutated')
    if (H.possibleLink, E.relationParticipantFrom, H.institutionA) in with_referents:
        failures.append('described edge promoted to a real relation direction')
    if (H.paymentNarrative, RDF.type, E.PaymentActivity) in with_referents:
        failures.append('description promoted to PaymentActivity')
    # Even direct misuse of a generic relation field on a descriptive edge
    # must not infer that the edge is an identified RelationOccurrence.
    misuse = Graph()
    misuse.add((H.possibleLink, RDF.type, E.ScopedNetworkLinkDescription))
    misuse.add((H.possibleLink, E.relationParticipantFrom, H.institutionA))
    if (H.possibleLink, RDF.type, E.RelationOccurrence) in closure(schema, misuse):
        failures.append('relation domain silently coerces described edge to RelationOccurrence')

    return {'status': 'passed' if not failures else 'failed', 'stage': 'RR1',
      'positive_checks': len(positive), 'forbidden_checks': len(negative),
      'explicit_referent_checks': len(added_positive), 'failures': failures,
      'inputs_unchanged': set(source)==old_source and set(separately_asserted)==old_facts,
      'full_owl_2_dl_validation': 'unassessed',
      'independent_unseen_paper_generalisation': 'unassessed',
      'scope': 'synthetic open-world RDFS lower-bound; separately asserted referents do not demonstrate empirical occurrence'}


def comparison_metadata_diagnostic(g: Graph, a, b, fields=None) -> dict:
    """Context metadata inspection, not a decision that two quantities can be added.

    Different reference periods are often *intended* in longitudinal research,
    so mismatch means 'review the alignment', not invalid comparison.
    """
    fields = tuple(fields) if fields is not None else (
        E.measurementBasis, E.measurementContext, E.measurementTime)
    details = {}
    for prop in fields:
        aa, bb = set(g.objects(a, prop)), set(g.objects(b, prop))
        if len(aa) != 1 or len(bb) != 1:
            state = 'missing_or_ambiguous'
        elif aa == bb:
            state = 'same_identifier'
        else:
            state = 'different_identifiers_review_required'
        details[str(prop)] = state
    return {'comparison_kind': 'metadata_only', 'fields': details,
      'interpretation': 'no numerical compatibility, causal validity, equal measurement, or factual truth inferred'}



def comparison_evidence_assessment(g: Graph, a, b, *, fields=None, adjudications=None) -> dict:
    """Explicitly *reported* three-valued comparability, never automatic truth.

    Each required metadata field must have a reviewer-supplied judgment with a
    nonempty rationale: {field_iri: {'decision':'compatible'|'incompatible',
    'rationale':'...'}}. No external verification of these warrants is claimed.
    A missing/conflicting judgment is undetermined, not incompatible; identical
    metadata identifiers do not certify compatibility, and different identifiers
    do not force incompatibility. Incompatibility for one required field blocks
    the proposed comparison only *under this supplied comparison contract*.
    """
    metadata = comparison_metadata_diagnostic(g, a, b, fields)
    required = tuple(metadata['fields'])
    reports = adjudications if isinstance(adjudications, dict) else {}
    judgments = {}
    for key in required:
        record = reports.get(key)
        if not isinstance(record, dict):
            judgments[key] = 'undetermined'
        elif (record.get('decision') in {'compatible', 'incompatible'}
              and isinstance(record.get('rationale'), str)
              and record['rationale'].strip()):
            judgments[key] = record['decision']
        else:
            judgments[key] = 'undetermined'
    if any(j == 'incompatible' for j in judgments.values()):
        result = 'incompatible'
    elif required and all(j == 'compatible' for j in judgments.values()):
        result = 'compatible'
    else:
        result = 'undetermined'
    return {'result': result, 'basis': 'explicit caller-supplied reviewed judgments only',
            'required_fields': list(required), 'judgments': judgments, 'metadata': metadata,
            'independent_warrant_validation': 'not_performed',
            'world_fact_or_model_truth': 'not_inferred'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--output', type=Path)
    p.add_argument('--strict', action='store_true')
    a=p.parse_args()
    result=assess(a.root)
    s=json.dumps(result, indent=2, sort_keys=True)+'\n'
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(s,encoding='utf-8')
    print(s)
    if a.strict and result['status'] != 'passed':
        raise SystemExit(1)


if __name__=='__main__':
    main()
