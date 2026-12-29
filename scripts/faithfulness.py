"""Amanah: consume independent, scoped reviews; never infer fidelity from truth."""
from rdflib import Namespace, RDF, URIRef
from scripts.assessment_records import metadata
from scripts.validate_expressions import iri
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:faithfulness:')


def assess(graph, target, reference, context):
    reviews = []
    for node in graph.subjects(E.assessmentTarget, target):
        if (node, RDF.type, E.FaithfulnessAssessment) not in graph:
            continue
        references = set(graph.objects(node, E.assessmentReference))
        contexts = set(graph.objects(node, E.epistemicContext))
        if ((references and all(map(iri, references)) and reference not in references)
                or (contexts and all(map(iri, contexts)) and context not in contexts)):
            continue
        verdicts = set(graph.objects(node, E.assessmentConclusion))
        modes = set(graph.objects(node, E.assessmentFailureMode))
        valid = (references == {reference} and contexts == {context}
                 and all(map(iri, (node, target, reference, context)))
                 and set(graph.objects(node, E.assessmentTarget)) == {target}
                 and len(verdicts) == 1 and verdicts <= {F.faithful, F.unfaithful, F.unresolved}
                 and metadata(graph, node) is not None
                 and modes <= {F.addition, F.omission, F.distortion}
                 and bool(modes) == (verdicts == {F.unfaithful}))
        reviews.append({'record': str(node), 'verdict': str(next(iter(verdicts))).split(':')[-1] if valid else None,
                        'valid': valid, 'modes': sorted(map(str, modes))})
    states = {review['verdict'] for review in reviews if review['valid']}
    if {'faithful', 'unfaithful'} <= states:
        status = 'conflicting'
    elif 'unfaithful' in states:
        status = 'unfaithful'
    elif reviews and (None in {review['verdict'] for review in reviews} or 'unresolved' in states):
        status = 'unresolved'
    else:
        status = 'faithful' if states else 'unassessed'
    return {'status': status, 'reviews': sorted(reviews, key=lambda review: review['record'])}


def review_gate(graph, result, record, scope, context=None):
    # Exact target/reference/context only. Do not globally invalidate unrelated routes.
    check = assess(graph, record, scope, context if context is not None else scope)
    result['encoding_faithfulness'] = check
    if check['status'] in {'unfaithful', 'conflicting', 'unresolved'} and result['decision'].startswith('allow-'):
        result['decision'] = 'unresolved'
        result['reason'] = 'Material encoding faithfulness review requires resolution.'
        result['grounds'] = sorted(set(result.get('grounds', [])) | {r['record'] for r in check['reviews']})
    return result


def reporting(omitted, absent, matched=True):
    if not matched or absent:
        return {'status':'unassessed', 'modes':[], 'affected': sorted(absent)}
    return {'status':'unfaithful' if omitted else 'faithful', 'modes':[str(F.omission)] if omitted else [], 'affected':sorted(omitted)}
