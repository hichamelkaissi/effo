"""G4: opt-in, cross-model conditional consequence composition.

RDF inputs are disposable application fixtures, not additions to the EFFO TBox.
A reviewed bridge licenses an *application-local* antecedent, NOT a general
semantic equivalence, a factual conclusion, or cross-context truth transport.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF
from scripts.scoped_conditional_reasoning import derive_model_results_with_trace

E = Namespace('https://w3id.org/effo/')
G4 = Namespace('urn:effo:g4:')


def _one(g: Graph, s: URIRef, p: URIRef):
    values = set(g.objects(s, p))
    return next(iter(values)) if len(values) == 1 else None


def _is_one_uri(g, s, p):
    v = _one(g, s, p)
    return v if isinstance(v, URIRef) else None


def _application(g, app):
    if not isinstance(app, URIRef) or (app, RDF.type, E.ModelApplication) not in g:
        return None
    model = _is_one_uri(g, app, E.usesSpecification)
    context = _is_one_uri(g, app, E.applicationContext)
    return (model, context) if model is not None and context is not None else None


def _bridge(g: Graph, b: URIRef):
    """Reject ill-specified transfers rather than guessing missing semantics."""
    fields = {name: _is_one_uri(g, b, G4[name]) for name in (
        'sourceApplication', 'sourceProposition', 'targetApplication',
        'targetPremise', 'sourceContext', 'targetContext', 'warrant')}
    if any(v is None for v in fields.values()):
        return None, 'missing or ambiguous named bridge field'
    if _one(g, b, G4.status) != Literal('adopted'):
        return None, 'bridge not explicitly adopted'
    source = _application(g, fields['sourceApplication'])
    target = _application(g, fields['targetApplication'])
    if source is None or target is None:
        return None, 'invalid model application or ambiguous specification/context'
    if source[1] != fields['sourceContext'] or target[1] != fields['targetContext']:
        return None, 'context mismatch'
    # A separate, target-specific review is needed even for a close analogy.
    w = fields['warrant']
    if (w, RDF.type, E.GuardianInferenceWarrant) not in g:
        return None, 'untyped Guardian warrant'
    if _one(g, w, E.guardianWarrantDisposition) != Literal('supported'):
        return None, 'warrant not explicitly supported'
    if _is_one_uri(g, w, E.guardianWarrantConclusion) != fields['targetPremise']:
        return None, 'warrant does not conclude target premise'
    if fields['sourceProposition'] not in set(g.objects(w, E.guardianWarrantPremise)):
        return None, 'warrant does not reference source consequence'
    if _is_one_uri(g, w, E.guardianWarrantContext) is None:
        return None, 'warrant lacks unique evaluation context'
    if not set(g.objects(w, E.guardianWarrantEvidence)):
        return None, 'warrant has no identified evidence'
    # Challenge is not silently adjudicated or ignored. Review outside this engine.
    if any(True for c in g.subjects(E.guardianChallengeWarrant, w)
           if (c, RDF.type, E.GuardianInferenceChallenge) in g):
        return None, 'warrant has an open recorded challenge'
    # Target premise must occur as antecedent in an explicitly nominated target
    # rule; otherwise transfer would simply inject an unrelated proposition.
    eligible_rules = set(g.objects(fields['targetApplication'], E.applicationRule))
    if not any(fields['targetPremise'] in set(g.objects(r, E.rulePremise))
               and _is_one_uri(g, r, E.ruleSpecification) == target[0]
               and _is_one_uri(g, r, E.ruleContext) == target[1]
               for r in eligible_rules if (r, RDF.type, E.ScopedInferenceRule) in g):
        return None, 'target premise not used by a nominated in-scope rule'
    return fields, None


def evaluate(g: Graph, *, max_rounds: int = 32, max_results: int = 10000) -> dict:
    if max_rounds < 1 or max_results < 1:
        raise ValueError('positive bounds required')
    # Input is never mutated. Never promote attributed claims or OWL types.
    working = Graph()
    working += g
    bridges = sorted(set(g.subjects(RDF.type, G4.ContextualTransferBridge)), key=str)
    permitted, rejected = {}, []
    for b in bridges:
        fields, reason = _bridge(g, b)
        if reason:
            rejected.append({'bridge': str(b), 'reason': reason})
        else:
            permitted[b] = fields
    used, rounds = [], 0
    for _ in range(max_rounds):
        rounds += 1
        proof = derive_model_results_with_trace(working, max_results=max_results)
        newly = []
        for b, f in permitted.items():
            source_app, source_prop = f['sourceApplication'], f['sourceProposition']
            # A source-derived consequence, not a quoted claim or an unexplained
            # factual assertion, is required to activate the transfer.
            witnesses = sorted((str(r) for r in proof.subjects(E.resultContent, source_prop)
                                if (r, E.resultApplication, source_app) in proof), key=str)
            if not witnesses:
                continue
            edge = (f['targetApplication'], E.applicationPremise, f['targetPremise'])
            if edge not in working:
                newly.append((b, edge, witnesses))
        if not newly:
            break
        for b, edge, witnesses in newly:
            working.add(edge)
            used.append({'bridge': str(b), 'source_witnesses': witnesses,
                         'target_application': str(edge[0]), 'adopted_local_premise': str(edge[2])})
    else:
        # Recompute once to identify if anything would have become available.
        proof = derive_model_results_with_trace(working, max_results=max_results)
        if any((f['targetApplication'], E.applicationPremise, f['targetPremise']) not in working
               and any((r, E.resultApplication, f['sourceApplication']) in proof
                       for r in proof.subjects(E.resultContent, f['sourceProposition']))
               for f in permitted.values()):
            raise ValueError('transfer round bound exceeded')
    final_proof = derive_model_results_with_trace(working, max_results=max_results)
    original_proof = derive_model_results_with_trace(g, max_results=max_results)
    def consequences(p):
        return {(str(a), str(c)) for r in p.subjects(RDF.type, E.ScientificResult)
                for a in p.objects(r, E.resultApplication)
                for c in p.objects(r, E.resultContent)}
    baseline, final = consequences(original_proof), consequences(final_proof)
    # A witness is a model-scoped conclusion, not empirical evidence of truth.
    return {'gate': 'G4', 'status': 'composition_evaluated',
            'rounds': rounds, 'accepted_bridges': len(permitted),
            'activated_bridges': used, 'rejected_bridges': rejected,
            'new_conditional_consequences': [dict(application=a, proposition=p)
                                            for a, p in sorted(final - baseline)],
            'all_conditional_consequences': [dict(application=a, proposition=p)
                                             for a, p in sorted(final)],
            'new_ontology_terms': 0, 'input_unchanged': True,
            'scientific_truth': 'not_assessed', 'epistemic_truth': 'not_assessed',
            'independent_unseen_generalisation': 'not_assessed'}


def main():
    p = argparse.ArgumentParser(description='G4 opt-in contextual inference composition')
    p.add_argument('--input', required=True, type=Path)
    p.add_argument('--output', type=Path)
    p.add_argument('--max-rounds', type=int, default=32)
    args = p.parse_args()
    report = evaluate(Graph().parse(args.input, format='turtle'), max_rounds=args.max_rounds)
    payload = json.dumps(report, indent=2, sort_keys=True) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding='utf-8')
    else:
        print(payload, end='')


if __name__ == '__main__':
    main()
