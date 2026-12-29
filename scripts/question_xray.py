"""Audit independently reviewed question interpretations, not arbitrary prose."""
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, RDF, URIRef, Literal, XSD
from scripts.assessment_records import metadata
from scripts.validate_expressions import iri

E = Namespace('https://w3id.org/effo/')
ADVISORY = {'normative-framing', 'alternative-framing', 'completeness'}
DEFECTS = {'ambiguity', 'scope', 'presupposition-unresolved', 'presupposition-challenged', 'underidentified'}


def audit(graph, question, context, original, review=None, decide=None, *, require_complete=False):
    out = dict(original=original, disposition='unassessed', findings=[], grounds=[],
               answerability='unassessed', reformulation=None, conditions=[])
    if not isinstance(original, str) or not original.strip():
        raise ValueError('Original question must be nonempty text')
    texts = set(graph.objects(question, E.questionText))
    if ((question, RDF.type, E.QuestionRecord) not in graph or len(texts) != 1
            or not any(isinstance(text, Literal) and text.datatype in {None, XSD.string}
                       and not text.language and str(text) == original for text in texts)):
        return out
    if not isinstance(review, dict):
        return out
    record = review.get('record')
    if not isinstance(record, str) or not iri(URIRef(record)):
        return out
    node = URIRef(record)
    if ((node, RDF.type, E.QuestionAssessment) not in graph
        or set(graph.objects(node, E.assessmentTarget)) != {question}
        or set(graph.objects(node, E.epistemicContext)) != {context}
        or (context, RDF.type, E.EpistemicEvaluationContext) not in graph):
        return out
    grounds = metadata(graph, node)
    verdict = set(graph.objects(node, E.assessmentConclusion))
    if not grounds or len(verdict) != 1 or not verdict <= {E.Supports, E.Challenges, E.Inconclusive}:
        return out
    out['grounds'] = sorted(map(str, grounds))
    if review.get('original') != original or review.get('coverage') != 'reviewed':
        return out
    commitments = review.get('commitments', [])
    if not isinstance(commitments, list) or any(not isinstance(item, dict) for item in commitments):
        raise ValueError('Reviewed commitments must be an array of objects')
    covered = set()
    # The catalogue is independently reviewed input, not an agent proposal.
    for item in commitments:
        role = item.get('role')
        identifier = item.get('proposition')
        prop = URIRef(identifier) if isinstance(identifier, str) else None
        if (role not in {'presupposition','assumption','hypothetical','inquiry'}
                or item.get('origin') not in {'explicit','inferred'} or not iri(prop)
                or (prop,RDF.type,E.Proposition) not in graph
                or (question,E.representationProposition,prop) not in graph):
            raise ValueError('Invalid reviewed commitment')
        if require_complete and prop in covered:
            raise ValueError('A represented proposition needs exactly one reviewed role')
        covered.add(prop)
        if role == 'inquiry':
            continue
        if role != 'presupposition':
            out['conditions'].append(item)
            continue
        request = item.get('gate')
        result = None
        if request is not None and (not isinstance(request, dict) or
                any(not isinstance(request.get(key), str) for key in ('use', 'scope', 'record'))):
            raise ValueError('A presupposition gate needs a use, scope and record')
        if request and request.get('scope') != str(context):
            result = dict(decision='unresolved', reason='The presupposition warrant belongs to a different context.')
        elif request and decide:
            result = decide(graph, request['use'], prop, URIRef(request['scope']), URIRef(request['record']), explain=True)
        if not result or result['decision'] not in {'allow-as-reviewed', 'allow-as-corroborated', 'allow-as-observed', 'allow-as-association'}:
            kind = 'presupposition-challenged' if result and result['decision'].startswith('blocked-') else 'presupposition-unresolved'
            out['findings'].append(dict(kind=kind, proposition=str(prop), origin=item['origin'], gate=result, blocking=True))
    if require_complete and covered != set(graph.objects(question, E.representationProposition)):
        out['findings'].append(dict(kind='incomplete-interpretation', blocking=True,
                                    reason='A represented question commitment has no reviewed role.'))
    if require_complete:
        conflicts = []
        for candidate in set(graph.subjects(E.assessmentTarget, question)) - {node}:
            if ((candidate, RDF.type, E.QuestionAssessment) in graph
                    and context in set(graph.objects(candidate, E.epistemicContext))
                    and set(graph.objects(candidate, E.assessmentConclusion)) != {E.Supports}):
                conflicts.append(str(candidate))
        if conflicts:
            out['findings'].append(dict(kind='competing-interpretation', blocking=True,
                                        grounds=sorted(conflicts)))
    findings = review.get('findings', [])
    if not isinstance(findings, list) or any(not isinstance(item, dict) for item in findings):
        raise ValueError('Reviewed findings must be an array of objects')
    for item in findings:
        kind = item.get('kind')
        grounds = item.get('grounds')
        if (not isinstance(kind, str) or kind not in ADVISORY | DEFECTS or not item.get('reason')
                or not isinstance(grounds, list) or not grounds or any(not isinstance(ground, str) for ground in grounds)
                or not set(grounds) <= set(out['grounds'])):
            raise ValueError('Finding needs reviewed grounds and recognised kind')
        out['findings'].append(dict(item, blocking=kind in DEFECTS - {'underidentified'}, advisory=kind in ADVISORY))
    answerability = review.get('answerability','unassessed')
    if answerability not in {'unassessed','answerable','unresolved','underidentified'}:
        raise ValueError('Invalid answerability')
    if answerability == 'underidentified' and not any(f['kind']=='underidentified' for f in out['findings']):
        raise ValueError('Underidentification requires reviewed grounds')
    out['answerability'] = answerability
    alternative = review.get('reformulation')
    if alternative:
        if not all(isinstance(alternative.get(k),str) and alternative[k].strip() for k in ('text','reason','intent')):
            raise ValueError('Reformulation requires text, reason and preserved intent')
        out['reformulation'] = dict(alternative, status='proposed')
    out['disposition'] = ('hold' if verdict != {E.Supports} or any(f['blocking'] for f in out['findings'])
                          else 'conditional' if out['conditions'] else 'well-posed')
    return out


def main():
    from scripts.epistemic_gate import decide
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('snapshot','catalogue','question_text'):
        p.add_argument(name,type=Path)
    p.add_argument('question',type=URIRef); p.add_argument('context',type=URIRef)
    a=p.parse_args()
    result=audit(Graph().parse(a.snapshot,format='turtle'),a.question,a.context,a.question_text.read_text(),json.loads(a.catalogue.read_text()),decide)
    print(json.dumps(result,indent=2))
    return 0 if result['disposition'] in {'well-posed','conditional'} else 1

if __name__=='__main__':
    raise SystemExit(main())
