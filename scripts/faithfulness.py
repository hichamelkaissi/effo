"""Amanah: consume independent, scoped reviews; never infer fidelity from truth."""
from rdflib import Namespace, RDF, URIRef
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:faithfulness:')


def assess(graph, target, reference, context):
    reviews = []
    for node in graph.subjects(E.assessmentTarget, target):
        if (node, RDF.type, E.FaithfulnessAssessment) not in graph:
            continue
        if set(graph.objects(node, E.assessmentReference)) != {reference} or set(graph.objects(node, E.epistemicContext)) != {context}:
            continue
        verdicts = set(graph.objects(node, E.assessmentConclusion))
        modes = set(graph.objects(node, E.assessmentFailureMode))
        valid = (set(graph.objects(node, E.assessmentTarget)) == {target}
                 and len(verdicts) == 1 and verdicts <= {F.faithful, F.unfaithful, F.unresolved}
                 and len(set(graph.objects(node, E.assessmentMethod))) == 1
                 and bool(set(graph.objects(node, E.hasEvidence)))
                 and modes <= {F.addition, F.omission, F.distortion}
                 and bool(modes) == (verdicts == {F.unfaithful}))
        reviews.append({'record': str(node), 'verdict': str(next(iter(verdicts))).split(':')[-1] if valid else 'unresolved', 'modes': sorted(map(str, modes))})
    states = {r['verdict'] for r in reviews}
    return {'status': next(iter(states)) if len(states) == 1 else 'conflicting' if states else 'unassessed', 'reviews': sorted(reviews, key=lambda r:r['record'])}


def review_gate(graph, result, record, scope):
    # Exact target/reference/context only. Do not globally invalidate unrelated routes.
    check = assess(graph, record, scope, scope)
    result['encoding_faithfulness'] = check
    if check['status'] in {'unfaithful', 'conflicting'} and result['decision'].startswith('allow-'):
        result['decision'] = 'unresolved'
        result['reason'] = 'Material encoding faithfulness review requires resolution.'
        result['grounds'] = sorted(set(result.get('grounds', [])) | {r['record'] for r in check['reviews']})
    return result


def reporting(omitted, absent, matched=True):
    if not matched or absent:
        return {'status':'unassessed', 'modes':[], 'affected': sorted(absent)}
    return {'status':'unfaithful' if omitted else 'faithful', 'modes':[str(F.omission)] if omitted else [], 'affected':sorted(omitted)}
