"""G2: independent OWL 2 DL / HermiT cross-domain type-boundary plan.

This tests existing EFFO TBox entailments only. Conditional Horn derivation and
source/proposition fidelity are tested by a distinct G2 Python evaluator.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL
from scripts.inspect_ontology_modules import inventory, plan

E = Namespace('https://w3id.org/effo/')
R = 'https://w3id.org/effo/ontology/'
ROOTS = (
    R + 'domains/monetary-economics/monetary-economics-integration-profile',
    R + 'extensions/scoped-conditional-inference',
    R + 'core/resources',
)
# subject, property, object, domain, range, superclass of subject, NOT entailed
# A named property target does not imply that its source is an actual payment.
LINKS = (
    ('support', 'liquiditySupportNetworkAccount', 'financial_network',
     'LiquiditySupportStabilityAssessmentSpecification', 'FinancialNetworkSnapshot', 'InformationContent', 'PaymentActivity'),
    ('support', 'liquiditySupportFundingScenario', 'funding_case',
     'LiquiditySupportStabilityAssessmentSpecification', 'FundingLiquidityScenarioSpecification', 'InformationContent', 'PaymentActivity'),
    ('support', 'liquiditySupportContext', 'joint_context',
     'LiquiditySupportStabilityAssessmentSpecification', 'Context', 'InformationContent', 'PaymentActivity'),
    ('financial_network', 'financialNetworkSnapshotSource', 'en_source',
     'FinancialNetworkSnapshot', 'SourceVersion', 'InformationContent', 'PaymentActivity'),
    ('funding_case', 'liquidityScenarioSource', 'bp_source',
     'FundingLiquidityScenarioSpecification', 'SourceVersion', 'InformationContent', 'PaymentActivity'),
    ('transmission', 'transmissionSource', 'km_source',
     'MonetaryTransmissionAssessmentSpecification', 'SourceVersion', 'InformationContent', 'PaymentActivity'),
    ('application', 'applicationRule', 'conditional_rule',
     'ModelApplication', 'ScopedInferenceRule', 'Occurrence', 'PaymentActivity'),
    ('conditional_rule', 'ruleConclusion', 'model_conclusion',
     'ScopedInferenceRule', 'Proposition', 'InformationContent', 'PaymentActivity'),
    ('resource_use', 'usedResource', 'electricity',
     'ResourceUseRecord', 'EconomicResource', 'Entity', 'FinancialPosition'),
)
CASE_NAME = 'g2-cross-domain-owl'


def prepare(repo: Path):
    modules = inventory(repo)
    entries = plan(modules, ROOTS)
    g = Graph()
    for entry in entries:
        g.parse(repo / entry['path'], format='turtle')
    for s, prop, o, domain, range_, parent, forbidden in LINKS:
        if (E[prop], RDF.type, OWL.ObjectProperty) not in g:
            raise ValueError('Undeclared G2 predicate: ' + prop)
        if ((E[prop], RDFS.domain, E[domain]) not in g or
                (E[prop], RDFS.range, E[range_]) not in g):
            raise ValueError('Incorrect domain/range: ' + prop)
        for cls in (domain, range_, parent, forbidden):
            if (E[cls], RDF.type, OWL.Class) not in g:
                raise ValueError('Undeclared G2 class: ' + cls)
        if E[parent] not in set(g.transitive_objects(E[domain], RDFS.subClassOf)):
            raise ValueError('No applicable subject superclass: ' + domain)
    return entries


def manifest(entries) -> str:
    lines = [('case', CASE_NAME)]
    lines.extend(('module', entry['iri'], entry['path']) for entry in entries)
    lines.extend(('root', root) for root in ROOTS)
    lines.extend(('link', *link, 'false') for link in LINKS)
    if any('\t' in val or '\n' in val for row in lines for val in row):
        raise ValueError('Unsafe G2 TSV field')
    return ''.join('\t'.join(row) + '\n' for row in lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args(argv)
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        ap.error('Output directory must be empty or new')
    entries = prepare(args.repo.resolve())
    out.mkdir(parents=True, exist_ok=True)
    (out / (CASE_NAME + '.tsv')).write_text(manifest(entries), encoding='utf-8')
    print(f'PASS: {CASE_NAME}: {len(entries)} local TBox documents and {len(LINKS)} OWL boundary contracts')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
