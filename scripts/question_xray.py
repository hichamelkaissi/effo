"""Audit independently reviewed question interpretations, not arbitrary prose."""
import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, RDF, URIRef, Literal
from scripts.assessment_records import metadata

E = Namespace('https://w3id.org/effo/')
ADVISORY = {'normative-framing', 'alternative-framing', 'completeness'}
DEFECTS = {'ambiguity', 'scope', 'presupposition-unresolved', 'presupposition-challenged', 'underidentified'}


def audit(graph, question, context, original, review=None, decide=None):
    out = dict(original=original, disposition='unassessed', findings=[], grounds=[],
               answerability='unassessed', reformulation=None, conditions=[])
    if not isinstance(original, str) or not original.strip():
        raise ValueError('Original question must be nonempty text')
    if (question, RDF.type, E.QuestionRecord) not in graph or set(graph.objects(question, E.questionText)) != {Literal(original)}:
        return out
    if not isinstance(review, dict):
        return out
    node = URIRef(review.get('record', ''))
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
    # The catalogue is independently reviewed input, not an agent proposal.
    for item in review.get('commitments', []):
        role = item.get('role')
        prop = URIRef(item.get('proposition',''))
        if role not in {'presupposition','assumption','hypothetical'} or item.get('origin') not in {'explicit','inferred'} or (prop,RDF.type,E.Proposition) not in graph or (question,E.representationProposition,prop) not in graph:
            raise ValueError('Invalid reviewed commitment')
        if role != 'presupposition':
            out['conditions'].append(item)
            continue
        request = item.get('gate')
        result = None
        if request and request.get('scope') != str(context):
            result = dict(decision='unresolved', reason='The presupposition warrant belongs to a different context.')
        elif request and decide:
            result = decide(graph, request['use'], prop, URIRef(request['scope']), URIRef(request['record']), explain=True)
        if not result or result['decision'] not in {'allow-as-reviewed', 'allow-as-corroborated', 'allow-as-observed', 'allow-as-association'}:
            kind = 'presupposition-challenged' if result and result['decision'].startswith('blocked-') else 'presupposition-unresolved'
            out['findings'].append(dict(kind=kind, proposition=str(prop), origin=item['origin'], gate=result, blocking=True))
    for item in review.get('findings', []):
        kind = item.get('kind')
        if kind not in ADVISORY | DEFECTS or not item.get('reason') or not item.get('grounds') or not set(item['grounds']) <= set(out['grounds']):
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
