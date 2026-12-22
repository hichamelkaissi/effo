"""G2: offline, read-only, externally grounded generalisation *pilot* for EFFO.

The published references are independently authored, but the formal challenge
cards were written by the evaluator and have NOT received blinded expert
adjudication. A PASS establishes exact closure for those explicit finite Horn
rules and source-preservation boundaries, not theorem reconstruction, scientific
truth or an independent unseen-paper success rate.

No ontology TBox is mutated and no real-world KG is populated. The RDF graph
created in memory is solely a disposable evaluation instance graph.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from time import perf_counter

from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, OWL

from scripts.scoped_conditional_reasoning import derive_model_results_with_trace

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = Path('docs/specifications/evaluation/g2-research-challenges.json')
SOURCE_FIXTURE = Path('validation/examples/evaluation/g2_published_source_records.ttl')
G1_CODE = Path('scripts/scoped_conditional_reasoning.py')
G1_SCHEMA = Path('ontology/extensions/reasoning/scoped-conditional-inference.ttl')
E = Namespace('https://w3id.org/effo/')
S = Namespace('urn:effo:g2:sources:')
NAME = re.compile(r'^[a-z][a-z0-9_]*$')


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_registry(root: Path = ROOT) -> dict:
    return json.loads((root / REGISTRY).read_text(encoding='utf-8'))


def validate_registry(data: dict) -> None:
    if data.get('schema_version') != 1 or data.get('gate') != 'G2':
        raise ValueError('Unexpected G2 registry schema')
    sources = data.get('sources')
    cases = data.get('cases')
    if not isinstance(sources, list) or len(sources) < 4 or not isinstance(cases, list) or len(cases) < 5:
        raise ValueError('Insufficient source/case register')
    sids = [x.get('id') for x in sources]
    if len(set(sids)) != len(sids) or any(not isinstance(x, str) or not NAME.fullmatch(x) for x in sids):
        raise ValueError('Invalid or duplicate source identifiers')
    if any(not str(x.get('doi', '')).startswith('10.') or not str(x.get('url', '')).startswith('https://')
           or not x.get('access_basis') or not x.get('limitations') for x in sources):
        raise ValueError('Unverifiable source metadata')
    ids = [x.get('id') for x in cases]
    if len(set(ids)) != len(ids) or any(not isinstance(x, str) or not NAME.fullmatch(x) for x in ids):
        raise ValueError('Invalid or duplicate case identifiers')
    for c in cases:
        srcs = c.get('source_ids')
        seeds = c.get('adopted_premises')
        rules = c.get('rules')
        positive = c.get('expected_new_conclusions')
        negative = c.get('expected_not_entailed')
        if not isinstance(srcs, list) or not srcs or len(srcs) != len(set(srcs)) or not set(srcs) <= set(sids):
            raise ValueError('Unknown or duplicated case source: ' + c['id'])
        if not isinstance(c.get('domains'), list) or not c['domains'] or not c.get('mode'):
            raise ValueError('No declared cross-disciplinary scope')
        if not isinstance(seeds, list) or not seeds or not isinstance(rules, list) or not rules:
            raise ValueError('Missing adopted premise or conditional rule')
        if not isinstance(positive, list) or not positive or not isinstance(negative, list) or not negative:
            raise ValueError('Missing expected positive/non-entailment checks')
        if len(seeds) != len(set(seeds)) or len(positive) != len(set(positive)) or len(negative) != len(set(negative)):
            raise ValueError('Duplicate proposition names')
        rids = [r.get('id') for r in rules]
        if len(rids) != len(set(rids)):
            raise ValueError('Duplicate rule identifier')
        names = seeds + positive + negative + [c.get('critical_premise')]
        for r in rules:
            pre = r.get('premises')
            if not isinstance(pre, list) or not pre or len(pre) != len(set(pre)):
                raise ValueError('Empty or duplicate rule premises')
            names.extend(pre)
            names.append(r.get('conclusion'))
            if not isinstance(r.get('id'), str) or not NAME.fullmatch(r['id']):
                raise ValueError('Invalid rule identifier')
        if any(not isinstance(n, str) or not NAME.fullmatch(n) for n in names):
            raise ValueError('Invalid proposition identifier')
        if not set(positive).isdisjoint(seeds + negative):
            raise ValueError('Positive outcome is an adopted premise or forbidden')
        if c['critical_premise'] not in seeds:
            raise ValueError('Unknown critical premise')
        if not set(positive) <= {r['conclusion'] for r in rules}:
            raise ValueError('Expected derived proposition has no rule')
    if not any(len(c['source_ids']) >= 4 and len(c['domains']) >= 4 for c in cases):
        raise ValueError('No true multi-source cross-domain pilot case')
    if not any('non-financial' in c['domains'] for c in cases):
        raise ValueError('No non-financial transfer case')
    if 'NOT blinded' not in data.get('independence_status', ''):
        raise ValueError('Pilot cannot claim independent adjudication')


def case_namespace(case_id: str) -> Namespace:
    return Namespace(f'urn:effo:g2:case:{case_id}:')


def case_graph(case: dict, source_graph: Graph | None = None) -> tuple[Graph, URIRef]:
    """Materialise only hypothetical, application-scoped inputs in a fresh graph."""
    t = case_namespace(case['id'])
    g = Graph()
    if source_graph is not None:
        g += source_graph
    app, model, context = t['application'], t['model'], t['context']
    g.add((app, RDF.type, E.ModelApplication))
    g.add((app, E.usesSpecification, model))
    g.add((app, E.applicationContext, context))
    g.add((model, RDF.type, E.ModelSpecification))
    g.add((context, RDF.type, E.Context))
    # Bibliographic inputs are INFORMATION COMPONENTS of a model description,
    # not silently adopted premises or endorsements of these papers' conclusions.
    for source_id in case['source_ids']:
        g.add((model, E.specificationComponent, S[source_id + '_assertion']))
    symbols = set(case['adopted_premises'])
    for name in case['adopted_premises']:
        g.add((app, E.applicationPremise, t[name]))
    for row in case['rules']:
        rule = t[row['id']]
        g.add((app, E.applicationRule, rule))
        g.add((rule, RDF.type, E.ScopedInferenceRule))
        g.add((rule, E.ruleSpecification, model))
        g.add((rule, E.ruleContext, context))
        g.add((rule, E.ruleConclusion, t[row['conclusion']]))
        symbols.add(row['conclusion'])
        for name in row['premises']:
            symbols.add(name)
            g.add((rule, E.rulePremise, t[name]))
    for name in symbols:
        g.add((t[name], RDF.type, E.Proposition))
    return g, app


def oracle_conclusions(case: dict, *, max_atoms: int = 14) -> set[str]:
    """Independent exhaustive finite model-enumeration oracle, not G1 closure.

    Every 0/1 valuation satisfying adopted premises and the explicitly named
    implications is enumerated. The intersection of true atoms in all models
    contains exactly the positive propositional Horn consequences.
    """
    seeds = set(case['adopted_premises'])
    rules = [(set(r['premises']), r['conclusion']) for r in case['rules']]
    atoms = sorted(seeds | set(case['expected_not_entailed']) |
                   {x for p, c in rules for x in (*p, c)})
    if len(atoms) > max_atoms:
        raise ValueError('Model enumeration bound exceeded')
    models = 0
    required = set(atoms)
    for values in itertools.product((False, True), repeat=len(atoms)):
        world = dict(zip(atoms, values))
        if not all(world[s] for s in seeds):
            continue
        if any(all(world[p] for p in premises) and not world[c] for premises, c in rules):
            continue
        models += 1
        required &= {a for a in atoms if world[a]}
    if not models:
        raise ValueError('No consistent model for positive Horn input')
    return required - seeds


def actual_conclusions(case: dict, graph: Graph | None = None) -> tuple[set[str], Graph]:
    g, app = case_graph(case) if graph is None else (graph, case_namespace(case['id'])['application'])
    result = derive_model_results_with_trace(g)
    base = str(case_namespace(case['id']))
    values = set()
    for record in result.subjects(E.resultApplication, app):
        prop = next(iter(result.objects(record, E.resultContent)), None)
        if not isinstance(prop, URIRef) or not str(prop).startswith(base):
            raise ValueError('Unscoped or malformed result proposition')
        values.add(str(prop)[len(base):])
    return values - set(case['adopted_premises']), result


def source_fixture(root: Path = ROOT) -> Graph:
    return Graph().parse(root / SOURCE_FIXTURE, format='turtle')


def assert_sources(data: dict, g: Graph) -> None:
    for s in data['sources']:
        source = S[s['id']]
        if (source, RDF.type, E.SourceVersion) not in g:
            raise ValueError('Missing SourceVersion: ' + s['id'])
        if (source, E.sourceIdentifier, Literal('doi:' + s['doi'])) not in g:
            raise ValueError('DOI mismatch: ' + s['id'])
        provenance = {p for p in g.subjects(E.sourceVersion, source)
                      if (p, RDF.type, E.ProvenanceRecord) in g}
        quotes = {q for p in provenance for q in g.subjects(E.hasProvenance, p)
                  if (q, RDF.type, E.AssertionRecord) in g and any(g.objects(q, E.assertsContent))}
        if not provenance or not quotes:
            raise ValueError('Missing attributed source claim: ' + s['id'])
        for q in quotes:
            if not any((obj, RDF.type, E.Proposition) in g for obj in g.objects(q, E.assertsContent)):
                raise ValueError('Quoted content is not a proposition: ' + s['id'])
    if len({S[s['id']] for s in data['sources']}) != len(data['sources']):
        raise ValueError('Source identities collapsed')
    if any(True for _ in g.triples((None, OWL.sameAs, None))):
        raise ValueError('Unexpected source identity assertion')


def verify_frozen_engine(root: Path, data: dict) -> dict:
    fingerprints = data.get('baseline_sha256', {})
    result = {}
    for rel in (G1_CODE, G1_SCHEMA):
        target = root / rel
        if not target.is_file():
            raise ValueError('Missing frozen G1 dependency: ' + str(rel))
        expected = fingerprints.get(rel.as_posix())
        if not isinstance(expected, str) or len(expected) != 64:
            raise ValueError('Missing G1 freeze digest')
        got = digest(target)
        if got != expected:
            raise ValueError('G1 baseline changed; version and re-adjudicate G2 benchmark first: ' + str(rel))
        result[str(rel)] = got
    return result


def verify_tbox_terms(root: Path, graphs: list[Graph]) -> dict:
    """Require all evaluation terms to be declared in the *full* local TBox.

    This is intentionally a release-level check: partial ZIP staging is not a
    substitute for a full checkout. All RDF fixture individuals are non-canonical.
    """
    ontology = root / 'ontology'
    files = sorted(ontology.rglob('*.ttl'))
    required = {
        'ontology/foundations/entity.ttl',
        'ontology/foundations/context.ttl',
        'ontology/core/resources.ttl',
        'ontology/domains/financial-networks/financial-network-foundations.ttl',
        'ontology/domains/monetary-economics/liquidity-support-stability.ttl',
        'ontology/extensions/reasoning/scoped-conditional-inference.ttl',
    }
    missing_paths = sorted(rel for rel in required if not (root / rel).is_file())
    if missing_paths:
        raise ValueError('Full-repository TBox inventory unavailable: ' + ', '.join(missing_paths))
    declared = set()
    for path in files:
        g = Graph().parse(path, format='turtle')
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
            declared.update(g.subjects(RDF.type, kind))
    used = {node for g in graphs for s, p, o in g for node in (p, o if p == RDF.type else None)
            if isinstance(node, URIRef) and str(node).startswith(str(E))}
    missing = sorted((str(node) for node in used if node not in declared))
    if missing:
        raise ValueError('G2 fixture refers to undeclared EFFO terms: ' + ', '.join(missing))
    return {'checked_modules':len(files),'required_modules_verified':sorted(required),
            'reused_declared_vocabulary_terms':len(used),'new_ontology_terms':0}


def evaluate(root: Path = ROOT, *, full_tbox: bool = False) -> dict:
    """Return explicit, bounded pilot evidence without modifying repository files."""
    root = Path(root).resolve()
    data = load_registry(root)
    validate_registry(data)
    frozen = verify_frozen_engine(root, data)
    evidence = source_fixture(root)
    assert_sources(data, evidence)
    started = perf_counter()
    results, graphs = [], [evidence]
    for case in data['cases']:
        graph, app = case_graph(case, evidence)
        graphs.append(graph)
        actual, traces = actual_conclusions(case, graph)
        oracle = oracle_conclusions(case)
        gold = set(case['expected_new_conclusions'])
        forbidden = set(case['expected_not_entailed'])
        # Test-owned source assertions do not become applicationPremises.
        source_props = set(evidence.objects(None, E.assertsContent))
        adopted = set(graph.objects(app, E.applicationPremise))
        if adopted & source_props:
            raise ValueError('Quoted study proposition promoted into premises: ' + case['id'])
        wrong = actual & forbidden
        unexpected = actual - oracle
        missing = gold - actual
        oracle_disagreement = actual != oracle or gold != oracle
        rule_coverage = all(any(traces.objects(r, E.resultAppliedRule))
                            for r in traces.subjects(E.resultApplication, app))
        status = ('passed' if not(wrong or unexpected or missing or oracle_disagreement)
                  and rule_coverage else 'failed')
        results.append({'id':case['id'],'status':status,'declared_domains':case['domains'],
                        'source_ids':case['source_ids'],'mode':case['mode'],
                        'derived':sorted(actual),'oracle_entailed':sorted(oracle),
                        'expected_derived':sorted(gold),'not_entailed_checked':sorted(forbidden),
                        'unexpected':sorted(unexpected),'missing':sorted(missing),
                        'forbidden_entailments':sorted(wrong),'proof_witnesses':len(set(traces.subjects(RDF.type,E.ScientificResult)))})
    tbox = verify_tbox_terms(root, graphs) if full_tbox else {'status':'not_checked_partial_checkout'}
    return {'gate':'G2','benchmark_kind':'evaluator-authored externally grounded pilot, not blinded independent validation',
            'status':'pilot_passed' if all(x['status']=='passed' for x in results) else 'pilot_failed',
            'frozen_g1_commit':data['frozen_ontology_commit'],'frozen_g1_sha256':frozen,
            'source_records_checked':len(data['sources']),'case_count':len(results),
            'cross_paper_cases':sum(len(x['source_ids'])>1 for x in results),
            'out_of_domain_cases':sum('non-financial' in x['declared_domains'] for x in results),
            'pilot_logical_cases_passed':sum(x['status']=='passed' for x in results),
            'forbidden_entailment_count':sum(len(x['forbidden_entailments']) for x in results),
            'new_ontology_terms':0,'ontology_vocabulary_validation':tbox,
            'independent_semantic_fidelity':'unassessed','unseen_paper_generalisation':'unassessed',
            'empirical_or_causal_truth':'unassessed','elapsed_seconds':round(perf_counter()-started,4),
            'cases':results}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--output', type=Path)
    p.add_argument('--full-tbox', action='store_true', help='Reject partial ontology checkout and undeclared EFFO vocabulary')
    p.add_argument('--strict', action='store_true', help='Fail on any authored-pilot logical acceptance failure')
    args = p.parse_args(argv)
    report = evaluate(args.root, full_tbox=args.full_tbox)
    encoded = json.dumps(report, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding='utf-8')
    else:
        print(encoded)
    if args.strict and report['status'] != 'pilot_passed':
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
