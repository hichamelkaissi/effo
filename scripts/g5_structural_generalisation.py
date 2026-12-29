"""G5: finite, opt-in, structure-based candidate discovery and qualified inference.

This is NOT general theorem induction, automatic model validation, or a truth oracle.
Conjunctive Horn rule patterns are matched against *application-scoped* RDF facts.
Structural matches are proposed by default; only explicitly adopted applications
with a supported Guardian warrant can yield scoped, reified scientific results.
Original graphs, OWL TBox and published source claims are never modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, Literal, BNode
from rdflib.namespace import RDF

E = Namespace('https://w3id.org/effo/')
G5 = Namespace('urn:effo:g5:')


def _one(graph, subject, property_):
    items = set(graph.objects(subject, property_))
    return next(iter(items)) if len(items) == 1 else None


def _uri_one(graph, subject, property_):
    v = _one(graph, subject, property_)
    return v if isinstance(v, URIRef) else None


def _term(term):
    if isinstance(term, URIRef):
        return {'iri': str(term)}
    if isinstance(term, Literal):
        return {'literal': str(term), 'language': term.language, 'datatype': str(term.datatype) if term.datatype else None}
    raise ValueError('Unsupported fact term; stable IRI or literal required')


def _identity(row):
    return json.dumps(row, sort_keys=True, separators=(',', ':'))


def _patterns(g, rule):
    items = sorted(set(g.objects(rule, G5.premisePattern)), key=str)
    if not items or len(items) > 12:
        return None
    out = []
    for n in items:
        s, p, o = (_one(g, n, G5[k]) for k in ('subject', 'predicate', 'object'))
        if not isinstance(p, URIRef) or not isinstance(s, URIRef) or not isinstance(o, (URIRef, Literal)):
            return None
        out.append((s, p, o))
    return out


def _conclusion(g, rule):
    n = _uri_one(g, rule, G5.conclusionPattern)
    if n is None:
        return None
    s, p, o = (_one(g, n, G5[k]) for k in ('subject', 'predicate', 'object'))
    if not isinstance(s, URIRef) or not isinstance(p, URIRef) or not isinstance(o, (URIRef, Literal)):
        return None
    return s, p, o


def _variables(g, patterns, conclusion):
    v = {t for x in patterns for t in (x[0], x[2]) if (t, RDF.type, G5.Variable) in g}
    v.update(t for t in (conclusion[0], conclusion[2]) if (t, RDF.type, G5.Variable) in g)
    if not v or not {t for t in (conclusion[0], conclusion[2]) if t in v} <= {t for x in patterns for t in (x[0], x[2]) if t in v}:
        return None
    return v


def _application(g, app):
    if (app, RDF.type, E.ModelApplication) not in g:
        return None
    model = _uri_one(g, app, E.usesSpecification)
    context = _uri_one(g, app, E.applicationContext)
    return (model, context) if model is not None and context is not None else None


def _valid_warrant(g, w):
    if (w, RDF.type, E.GuardianInferenceWarrant) not in g:
        return False
    if _one(g, w, E.guardianWarrantDisposition) != Literal('supported'):
        return False
    if not _uri_one(g, w, E.guardianWarrantContext):
        return False
    if not set(g.objects(w, E.guardianWarrantEvidence)):
        return False
    if any((c, RDF.type, E.GuardianInferenceChallenge) in g
           for c in g.subjects(E.guardianChallengeWarrant, w)):
        return False
    return True


def _aligned_predicates(g, app, context):
    # Explicit, supported and adopted one-way equivalence *for matching only*.
    # Never assert global subPropertyOf/equivalentProperty or transform the TBox.
    result = {}
    for a in sorted(set(g.subjects(RDF.type, G5.PredicateAlignment)), key=str):
        left = _uri_one(g, a, G5.sourcePredicate)
        right = _uri_one(g, a, G5.targetPredicate)
        w = _uri_one(g, a, G5.warrant)
        if (left and right and w and _one(g, a, G5.status) == Literal('adopted')
                and _valid_warrant(g, w)
                and _uri_one(g, w, G5.reviewedSourcePredicate) == left
                and _uri_one(g, w, G5.reviewedTargetPredicate) == right
                and _uri_one(g, a, G5.targetApplication) == app
                and _uri_one(g, a, G5.targetContext) == context
                and _uri_one(g, w, G5.reviewedApplication) == app
                and _uri_one(g, w, G5.reviewedTargetContext) == context):
            result.setdefault(left, set()).add(right)
    return result


def _facts(g, app):
    found = set()
    for n in g.subjects(G5.factApplication, app):
        if (n, RDF.type, G5.ApplicationFact) not in g or _uri_one(g, n, G5.factApplication) != app:
            continue
        s, p, o = (_one(g, n, G5[k]) for k in ('subject', 'predicate', 'object'))
        if isinstance(s, URIRef) and isinstance(p, URIRef) and isinstance(o, (URIRef, Literal)):
            found.add((s, p, o))
    return found


def _unify(pattern, fact, bindings, variables):
    b = dict(bindings)
    for x, y in ((pattern[0], fact[0]), (pattern[2], fact[2])):
        if x in variables:
            if x in b and b[x] != y:
                return None
            b[x] = y
        elif x != y:
            return None
    return b


def _matches(patterns, facts, variables, alignments, *, max_matches):
    # Plain finite conjunctive pattern matching, with no negation-as-failure.
    states = [({}, ())]
    for pattern in patterns:
        allowed = {pattern[1]} | alignments.get(pattern[1], set())
        next_states = []
        for b, support in states:
            for fact in sorted(facts, key=lambda x: tuple(map(str, x))):
                if fact[1] not in allowed:
                    continue
                updated = _unify(pattern, fact, b, variables)
                if updated is not None:
                    next_states.append((updated, support + (fact,)))
                    if len(next_states) > max_matches:
                        raise ValueError('G5 match bound exceeded')
        states = next_states
        if not states:
            break
    return states


def _instantiate(template, bindings, variables):
    result = []
    for item in template:
        if item in variables:
            if item not in bindings:
                return None
            result.append(bindings[item])
        else:
            result.append(item)
    if not isinstance(result[0], URIRef) or not isinstance(result[1], URIRef) or not isinstance(result[2], (URIRef, Literal)):
        return None
    return tuple(result)


def evaluate(g: Graph, *, max_rounds=16, max_matches=1000):
    if max_rounds < 1 or max_matches < 1:
        raise ValueError('G5 limits must be positive')
    original = set(g)
    applications = sorted(set(g.subjects(RDF.type, G5.StructuralApplication)), key=str)
    configs, rejected = [], []
    for a in applications:
        rule, app, ctx = (_uri_one(g, a, G5[k]) for k in ('rule', 'targetApplication', 'targetContext'))
        if not rule or not app or not ctx or (rule, RDF.type, G5.StructuralRule) not in g:
            rejected.append({'application': str(a), 'reason': 'missing or ill-typed rule/application/context'})
            continue
        scope = _application(g, app)
        if not scope or scope[1] != ctx:
            rejected.append({'application': str(a), 'reason': 'target context mismatch'})
            continue
        p, c = _patterns(g, rule), _conclusion(g, rule)
        if p is None or c is None:
            rejected.append({'application': str(a), 'reason': 'unsafe or incomplete rule patterns'})
            continue
        variables = _variables(g, p, c)
        if variables is None:
            rejected.append({'application': str(a), 'reason': 'unbound conclusion variables or no structural variables'})
            continue
        declared = _one(g, a, G5.status)
        if declared not in (Literal('proposed'), Literal('adopted')):
            rejected.append({'application': str(a), 'reason': 'not explicitly proposed or adopted'})
            continue
        warrant = _uri_one(g, a, G5.warrant)
        approved = (declared == Literal('adopted') and warrant is not None
                    and _valid_warrant(g, warrant)
                    and _uri_one(g, warrant, G5.reviewedRule) == rule
                    and _uri_one(g, warrant, G5.reviewedApplication) == app
                    and _uri_one(g, warrant, G5.reviewedTargetContext) == ctx)
        if declared == Literal('adopted') and not approved:
            rejected.append({'application': str(a), 'reason': 'adoption lacks supported unchallenged Guardian warrant'})
        configs.append((a, app, p, c, variables, approved))
    facts = {app: _facts(g, app) for _, app, *_ in configs}
    scoped_alignments = {app: _aligned_predicates(g, app, _application(g, app)[1]) for app in facts}
    initial_facts = {app: set(rows) for app, rows in facts.items()}
    inferred = {}
    candidates = {}
    for round_idx in range(max_rounds):
        changes = 0
        for cfg, app, patterns, conclusion, variables, approved in configs:
            for bindings, supports in _matches(patterns, facts[app], variables, scoped_alignments[app], max_matches=max_matches):
                triple = _instantiate(conclusion, bindings, variables)
                if triple is None:
                    continue
                serial = {'application': str(app), 'rule_application': str(cfg),
                          'subject': _term(triple[0]), 'predicate': str(triple[1]), 'object': _term(triple[2]),
                          'witnesses': [[_term(s), str(p), _term(o)] for s,p,o in supports]}
                key = _identity({k:v for k,v in serial.items() if k != 'witnesses'})
                if approved:
                    if triple in initial_facts[app]:
                        continue
                    if key not in inferred:
                        inferred[key] = serial
                        if triple not in facts[app]:
                            facts[app].add(triple)
                            changes += 1
                elif key not in candidates:
                    candidates[key] = serial
                if len(inferred) + len(candidates) > max_matches:
                    raise ValueError('G5 conclusion bound exceeded')
        if not changes:
            break
    else:
        raise ValueError('G5 fixed-point round bound exceeded')
    # Report only reified scoped outputs; no original RDF assertions are asserted.
    ordered_inferred = [inferred[k] for k in sorted(inferred)]
    ordered_candidates = [candidates[k] for k in sorted(candidates)]
    assert set(g) == original
    return {'gate': 'G5', 'status': 'finite_structural_evaluation',
            'candidate_conclusions': ordered_candidates, 'conditional_results': ordered_inferred,
            'rejected_applications': rejected, 'new_ontology_terms': 0,
            'input_unchanged': True, 'derived_world_facts': False,
            'unseen_paper_generality': 'unassessed', 'independent_gold_review': 'unassessed',
            'epistemic_truth': 'not_assessed'}


def main():
    parser = argparse.ArgumentParser(description='G5 structural pattern pilot, read-only')
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--max-rounds', type=int, default=16)
    args = parser.parse_args()
    g = Graph().parse(args.input, format='turtle')
    report = evaluate(g, max_rounds=args.max_rounds)
    blob = json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(blob, encoding='utf-8')
    else:
        print(blob, end='')


if __name__ == '__main__':
    main()
