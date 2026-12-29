"""G7: read-only, bounded abductive gap diagnostics for unfamiliar RDF application graphs.

Find rule-shaped *hypotheses* by matching known premise structures and proposing
missing ground facts. No proposed assumption is asserted, adopted, or mistaken
for an entailment. This is structural abduction, not theorem/rule induction,
autonomous reading of papers, or empirical truth assessment.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from rdflib import Graph, URIRef, Literal, Namespace
from rdflib.namespace import RDF
G7 = Namespace("urn:effo:g7:")

from scripts.g5_structural_generalisation import (
    E, G5, _application, _patterns, _conclusion, _variables,
    _facts, _aligned_predicates, _unify, _instantiate, _term, evaluate as g5_evaluate,
)


def _stable(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def _triple(row):
    return [_term(row[0]), str(row[1]), _term(row[2])]


def _ground(pattern, bindings, variables):
    """Ground a premise only when all its variables already have witnesses."""
    return _instantiate(pattern, bindings, variables)


def _partial_bindings(patterns, facts, variables, alignments, *, max_states, initial=None):
    """Enumerate partial embeddings, excluding speculative variable invention."""
    states = [(dict(initial or {}), tuple(), tuple())]
    for idx, pattern in enumerate(patterns):
        allowed = {pattern[1]} | alignments.get(pattern[1], set())
        choices = [(None, None)]
        for fact in sorted(facts, key=lambda t: tuple(map(str, t))):
            if fact[1] in allowed:
                choices.append((fact, fact))
        updated = []
        for binding, witnesses, absent in states:
            for fact, _ in choices:
                if fact is None:
                    updated.append((binding, witnesses, absent + (idx,)))
                else:
                    match = _unify(pattern, fact, binding, variables)
                    if match is not None:
                        updated.append((match, witnesses + ((idx, fact),), absent))
                if len(updated) > max_states:
                    raise ValueError('G7 partial-match bound exceeded')
        states = updated
    return states


def _questions(g, use, variables):
    """Explicit target questions anchor otherwise unknown variables."""
    queries=[]
    declared=sorted(set(g.subjects(G7.forRuleApplication,use)),key=str)
    for q in declared:
        if (q,RDF.type,G7.TargetQuestion) not in g:
            continue
        assignments={}
        valid=True
        for bn in g.objects(q,G7.variableBinding):
            keys=set(g.objects(bn,G7.variable))
            vals=set(g.objects(bn,G7.value))
            if len(keys)!=1 or len(vals)!=1:
                valid=False;break
            variable=next(iter(keys)); value=next(iter(vals))
            if variable not in variables or not isinstance(value,(URIRef,Literal)) or variable in assignments:
                valid=False;break
            assignments[variable]=value
        if valid and assignments:
            queries.append((str(q),assignments))
    return queries if declared else [(None,{})]


def discover(g: Graph, *, max_missing=1, max_states=10000, max_hypotheses=1000):
    """Report candidate premise repairs with exact scope and witness paths.

    A candidate must have at least one observed premise, have all missing
    premise variables grounded in observed facts, and lack a supported
    full-rule match in the same application. Results are *questions to test*.
    """
    if max_missing < 1 or max_states < 1 or max_hypotheses < 1:
        raise ValueError('Positive resource bounds required')
    before = set(g)
    hypotheses = {}
    skipped = []
    for use in sorted(set(g.subjects(RDF.type, G5.StructuralApplication)), key=str):
        rule, app, ctx = (set(g.objects(use, G5[k])) for k in ('rule','targetApplication','targetContext'))
        if any(len(x) != 1 for x in (rule,app,ctx)):
            skipped.append({'rule_application':str(use),'reason':'ambiguous scope'})
            continue
        rule, app, ctx = next(iter(rule)), next(iter(app)), next(iter(ctx))
        if not all(isinstance(v, URIRef) for v in (rule,app,ctx)) or (rule,RDF.type,G5.StructuralRule) not in g or _application(g,app) is None or _application(g,app)[1] != ctx:
            skipped.append({'rule_application':str(use),'reason':'invalid model/application/context'})
            continue
        if set(g.objects(use,G5.status)) not in ({Literal('proposed')},{Literal('adopted')}):
            skipped.append({'rule_application':str(use),'reason':'not explicitly proposed/adopted'})
            continue
        patterns, head = _patterns(g,rule), _conclusion(g,rule)
        if patterns is None or head is None:
            skipped.append({'rule_application':str(use),'reason':'invalid rule pattern'})
            continue
        variables = _variables(g,patterns,head)
        if variables is None:
            skipped.append({'rule_application':str(use),'reason':'unsafe variable pattern'})
            continue
        facts = _facts(g,app)
        align = _aligned_predicates(g,app,ctx)
        for question, initial in _questions(g,use,variables):
          for binding, supports, missing_ids in _partial_bindings(patterns,facts,variables,align,max_states=max_states,initial=initial):
            if not supports or not missing_ids or len(missing_ids)>max_missing:
                continue
            head_value = _ground(head,binding,variables)
            if head_value is None:
                continue
            missing = [_ground(patterns[i],binding,variables) for i in missing_ids]
            if any(m is None for m in missing):
                continue
            # Missing pattern cannot already be witnessed by a scoped fact,
            # including an adopted one-way predicate alignment.
            if any(any(f[0] == m[0] and f[2] == m[2] and
                           f[1] in ({m[1]} | align.get(m[1],set())) for f in facts) for m in missing):
                continue
            output = {
                'question':question, 'rule_application':str(use), 'rule':str(rule), 'application':str(app),
                'model':str(_application(g,app)[0]), 'context':str(ctx),
                'hypothetical_conclusion':_triple(head_value),
                'observed_premises':[_triple(fact) for _,fact in supports],
                'missing_premises':[_triple(m) for m in missing],
                'matched_premise_count':len(supports),
                'missing_premise_count':len(missing),
                'status':'proposed_for_investigation',
                'interpretation':'neither entailment nor finding of truth',
            }
            key = _stable((output['question'],output['rule_application'],output['hypothetical_conclusion'], sorted(map(_stable,output['missing_premises']))))
            if key not in hypotheses or _stable(output) < _stable(hypotheses[key]):
                hypotheses[key] = output
            if len(hypotheses)>max_hypotheses:
                raise ValueError('G7 hypothesis bound exceeded')
    # Compatibility with G5 is checked without changing source knowledge.
    g5 = g5_evaluate(g)
    findings = sorted(hypotheses.values(), key=lambda row: (_stable(row['hypothetical_conclusion']), _stable(row['missing_premises']), row['rule_application']))
    report = {
        'gate':'G7', 'status':'candidate_gap_diagnostics',
        'hypotheses':findings, 'rejected_rule_applications':skipped,
        'g5_existing_candidate_count':len(g5['candidate_conclusions']),
        'g5_existing_conditional_result_count':len(g5['conditional_results']),
        'input_unchanged':set(g)==before, 'new_ontology_terms':0,
        'new_rules_learned':0, 'premises_adopted':0,
        'independent_unseen_paper_validation':'unassessed',
        'scientific_truth':'not_assessed',
    }
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',required=True,type=Path)
    ap.add_argument('--output',type=Path)
    ap.add_argument('--max-missing',type=int,default=1)
    args = ap.parse_args()
    g = Graph().parse(args.input,format='turtle')
    result=discover(g,max_missing=args.max_missing)
    out=json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+'\n'
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(out,encoding='utf-8')
    else:
        print(out,end='')


if __name__=='__main__':
    main()
