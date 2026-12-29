"""G6: reproducible *authored* structural generalisation stress test for G5.

No scientific-paper understanding or independently blinded expert evaluation is claimed.
Candidate inference, warranted conditional consequence, and world truth remain distinct.
Uses G5's actual RDF matcher, with an independent two-edge graph oracle and
contrastive perturbations of new names, edge direction, contextual isolation,
missing premises and challenged warrants. No authoritative TBox mutation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF

from scripts.g5_structural_generalisation import E, G5, evaluate

DOMAIN_LABELS = ('banking', 'clinical_cold_chain', 'coastal_ecology',
                 'power_distribution', 'public_administration',
                 'software_dependencies', 'research_collaboration',
                 'unknown_domain')
NAMESPACE_ROOT = 'urn:effo:g6:case:'


def uri(value: str) -> dict:
    return {'iri': value}


def _stable_case_seed(seed: int, domain: str) -> int:
    digest = hashlib.sha256(f'{seed}:{domain}'.encode()).hexdigest()
    return int(digest[:15], 16)


def make_case(domain: str, seed: int, variant: str = 'baseline', *,
              adoption: str = 'proposed', witness: str = 'supported'):
    """Generate a novel application graph; oracle sees only generated edges.

    The abstract mechanism is a deliberately modest finite implication:
    R(x,y) and R(y,z) => S(x,z) under an adopted interpretation.
    This is NOT a general theorem asserting transitivity of R.
    """
    if variant not in ('baseline', 'renamed', 'reversed', 'missing',
                       'split_application', 'unmapped', 'cross_context'):
        raise ValueError('Unknown adversarial variant')
    if adoption not in ('proposed', 'adopted') or witness not in ('supported', 'challenged', 'missing_evidence'):
        raise ValueError('Unknown warrant state')
    r = random.Random(_stable_case_seed(seed, domain))
    ns = Namespace(f'{NAMESPACE_ROOT}{domain}:{seed}:{variant}:')
    g = Graph()
    app, model, ctx, rule, use = (ns[k] for k in ('application', 'model', 'context', 'rule', 'use'))
    for triple in ((app, RDF.type, E.ModelApplication), (app, E.usesSpecification, model),
                   (app, E.applicationContext, ctx), (rule, RDF.type, G5.StructuralRule),
                   (use, RDF.type, G5.StructuralApplication),
                   (use, G5.rule, rule), (use, G5.targetApplication, app),
                   (use, G5.targetContext, ctx), (use, G5.status, Literal(adoption))):
        g.add(triple)
    x, y, z = [ns[k] for k in ('variable_x', 'variable_y', 'variable_z')]
    for v in (x, y, z):
        g.add((v, RDF.type, G5.Variable))
    relationship = ns['requires']
    alternate = ns['locally_requires']
    conclusion = ns['conditional_indirect_requirement']
    for idx, (s, p, o) in enumerate(((x, relationship, y), (y, relationship, z))):
        node = ns[f'pattern_{idx}']
        g.add((rule, G5.premisePattern, node))
        for prop, term in (('subject', s), ('predicate', p), ('object', o)):
            g.add((node, G5[prop], term))
    g.add((rule, G5.conclusionPattern, ns['conclusion']))
    for prop, term in (('subject', x), ('predicate', conclusion), ('object', z)):
        g.add((ns['conclusion'], G5[prop], term))

    # Completely unseen entity IRIs; labels never determine a deduction.
    nodes = [ns['entity_' + ''.join(r.choices('abcdef0123456789', k=16))] for _ in range(6)]
    # Multiple supports and near-misses, including disconnected and reversed links.
    edges = [(nodes[0], nodes[1]), (nodes[1], nodes[2]),
             (nodes[0], nodes[3]), (nodes[3], nodes[2]),
             (nodes[4], nodes[1]), (nodes[5], nodes[4])]
    if variant == 'reversed':
        edges = [(a,b) if i != 1 else (b,a) for i,(a,b) in enumerate(edges)]
    if variant == 'missing':
        edges = [pair for i,pair in enumerate(edges) if i != 1]
    facts_for_oracle = set()
    for idx, (s,o) in enumerate(edges):
        fact = ns[f'fact_{idx}']
        predicate = alternate if variant == 'unmapped' else relationship
        target = ns['other_application'] if variant == 'split_application' and idx == 1 else app
        for p, value in ((RDF.type, G5.ApplicationFact), (G5.factApplication, target),
                         (G5.subject, s), (G5.predicate, predicate), (G5.object, o)):
            g.add((fact, p, value))
        if target == app and predicate == relationship:
            facts_for_oracle.add((s,o))
    if variant == 'cross_context':
        g.set((use, G5.targetContext, ns['different_context']))

    warrant = ns['warrant']
    if adoption == 'adopted':
        for p,v in ((RDF.type, E.GuardianInferenceWarrant),
                    (E.guardianWarrantDisposition, Literal('supported')),
                    (E.guardianWarrantContext, ns['review_context']),
                    (G5.reviewedRule, rule), (G5.reviewedApplication, app),
                    (G5.reviewedTargetContext, ctx)):
            g.add((warrant, p, v))
        g.add((use, G5.warrant, warrant))
        if witness != 'missing_evidence':
            g.add((warrant, E.guardianWarrantEvidence, ns['review_evidence']))
        if witness == 'challenged':
            g.add((ns['challenge'], RDF.type, E.GuardianInferenceChallenge))
            g.add((ns['challenge'], E.guardianChallengeWarrant, warrant))

    # Independent oracle: enumerate ordered directed paths from *scoped* facts,
    # not the rule matcher or result format. A direct edge is not required to be
    # logically equivalent to an indirect edge in the real world.
    expected = {(a,c) for (a,b) in facts_for_oracle for (b2,c) in facts_for_oracle if b == b2}
    eligible = variant != 'cross_context'
    if adoption == 'adopted' and witness == 'supported' and eligible:
        channel = 'conditional_results'
    else:
        channel = 'candidate_conclusions'
    if not eligible:
        expected = set()
    return g, {'namespace':str(ns), 'application':str(app), 'predicate':str(conclusion),
               'expected':expected, 'channel':channel, 'domain':domain, 'variant':variant,
               'adoption':adoption, 'witness':witness}


def _outcomes(report: dict, meta: dict, channel: str):
    result = set()
    for row in report[channel]:
        if row['application'] != meta['application'] or row['predicate'] != meta['predicate']:
            continue
        sub, obj = row['subject'], row['object']
        if set(sub) != {'iri'} or set(obj) != {'iri'}:
            raise AssertionError('Unexpected value in structural benchmark output')
        result.add((URIRef(sub['iri']), URIRef(obj['iri'])))
    return result


def run_case(domain: str, seed: int, variant='baseline', *, adoption='proposed', witness='supported'):
    g, meta = make_case(domain, seed, variant, adoption=adoption, witness=witness)
    previous = set(g)
    report = evaluate(g)
    if previous != set(g) or not report['input_unchanged'] or report['derived_world_facts']:
        raise AssertionError('Evaluator mutated source graph or claimed world fact')
    got = _outcomes(report, meta, meta['channel'])
    other = 'candidate_conclusions' if meta['channel'] == 'conditional_results' else 'conditional_results'
    leaked = _outcomes(report, meta, other)
    return {
        'domain':domain, 'variant':variant, 'adoption':adoption, 'witness':witness,
        'expected': len(meta['expected']), 'predicted': len(got),
        'true_positive':len(got & meta['expected']),
        'false_positive':len(got - meta['expected']),
        'false_negative':len(meta['expected'] - got),
        'wrong_channel':len(leaked),
        'matched':got == meta['expected'] and not leaked,
        'rejected_count':len(report['rejected_applications']),
    }


def evaluate_suite(seed: int=20261213, domains=DOMAIN_LABELS):
    if not isinstance(seed,int) or seed < 0:
        raise ValueError('seed must be non-negative integer')
    entries=[]
    for domain in domains:
        if not isinstance(domain,str) or not domain or '/' in domain or ':' in domain:
            raise ValueError('Invalid domain identifier')
        for variant in ('baseline','renamed','reversed','missing','split_application','unmapped','cross_context'):
            entries.append(run_case(domain, seed, variant))
        entries.append(run_case(domain, seed, 'baseline', adoption='adopted'))
        entries.append(run_case(domain, seed, 'baseline', adoption='adopted', witness='challenged'))
        entries.append(run_case(domain, seed, 'baseline', adoption='adopted', witness='missing_evidence'))
    tp = sum(x['true_positive'] for x in entries)
    fp = sum(x['false_positive'] + x['wrong_channel'] for x in entries)
    fn = sum(x['false_negative'] for x in entries)
    p = tp/(tp+fp) if tp+fp else None
    r = tp/(tp+fn) if tp+fn else None
    return {
        'gate':'G6', 'evaluation_type':'authored_synthetic_development_stress_test',
        'independent_paper_gold':'not_assessed', 'source_paper_semantic_fidelity':'not_assessed',
        'blinded_unseen_problem_performance':'not_assessed',
        'rule_discovery':'not_assessed', 'external_validity':'not_assessed',
        'seed':seed, 'case_count':len(entries), 'domains':list(domains),
        'true_positive':tp, 'false_positive':fp,'false_negative':fn,
        'precision':p,'recall':r,'passed_cases':sum(x['matched'] for x in entries),
        'all_cases_passed':all(x['matched'] for x in entries),
        'new_ontology_terms':0, 'asserted_real_world_facts':False,
        'cases':entries,
    }


def main():
    parser=argparse.ArgumentParser(description='G6 read-only development suite, NOT a blind paper benchmark')
    parser.add_argument('--seed',type=int,default=20261213)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--strict',action='store_true')
    args=parser.parse_args()
    result=evaluate_suite(args.seed)
    rendered=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(rendered,encoding='utf-8')
    else:
        print(rendered,end='')
    if args.strict and not result['all_cases_passed']:
        raise SystemExit(1)


if __name__=='__main__':
    main()
