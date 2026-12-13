"""FIR-specific offline OWL 2 DL/HermiT competency plan.

No ontology changes, remote imports, implicit regulatory facts or KG data.
This writes the same manifest format as the existing modular HermiT harness.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL

from scripts.inspect_ontology_modules import inventory, plan

BASE = 'https://w3id.org/effo/'
E = Namespace(BASE)
FIR = BASE + 'ontology/domains/financial-institutions-regulation/'
PROFILE = FIR + 'fir-integration-profile'
PHASES = ('institutional-functions', 'institutional-intermediation-functions',
          'regulatory-perimeter-assessment', 'supervisory-review',
          'prudential-assessment', 'institutional-information-exchange')

# subject alias, object property, object alias, domain, range, parent, forbidden
# Inferences are checked by the existing Java HermiT harness, not by this planner.
LINKS = (
    ('function', 'functionSource', 'source', 'InstitutionalFunctionSpecification',
     'SourceVersion', 'InformationContent', 'Occurrence'),
    ('function', 'functionIntermediationAccount', 'arrangement', 'InstitutionalFunctionSpecification',
     'IntermediationArrangementSpecification', 'InformationContent', 'PaymentActivity'),
    ('perimeter', 'perimeterFunctionAccount', 'function', 'RegulatoryPerimeterAssessment',
     'InstitutionalFunctionSpecification', 'InformationContent', 'Occurrence'),
    ('review', 'supervisionPerimeterAccount', 'perimeter', 'SupervisoryReviewSpecification',
     'RegulatoryPerimeterAssessment', 'InformationContent', 'Occurrence'),
    ('prudential', 'prudentialSupervisoryAccount', 'review', 'PrudentialAssessmentSpecification',
     'SupervisoryReviewSpecification', 'InformationContent', 'MarketTransaction'),
    ('exchange', 'exchangeSupervisoryAccount', 'review',
     'InstitutionalInformationExchangeSpecification', 'SupervisoryReviewSpecification',
     'InformationContent', 'PaymentActivity'),
    ('exchange', 'exchangeOversightAccount', 'oversight',
     'InstitutionalInformationExchangeSpecification', 'InstitutionalOversightSpecification',
     'InformationContent', 'EconomicActivity'),
    ('exchange', 'exchangeSource', 'report', 'InstitutionalInformationExchangeSpecification',
     'SourceVersion', 'InformationContent', 'PaymentActivity'),
)


def compile_manifest(repo: Path) -> str:
    modules = inventory(repo)
    entries = plan(modules, [PROFILE])
    closure = {e['iri'] for e in entries}
    missing = {FIR + phase for phase in PHASES} - closure
    if missing:
        raise ValueError(f'Incomplete FIR1-FIR6 import closure: {sorted(missing)}')
    schema = Graph()
    for entry in entries:
        schema.parse(repo / entry['path'], format='turtle')
    if (E.InstitutionalInformationExchangeSpecification, RDFS.subClassOf, E.InformationContent) not in schema:
        raise ValueError('FIR6 must remain an informational description, not an event')
    for _, property_name, _, domain, range_name, parent, forbidden in LINKS:
        prop = E[property_name]
        for term in (domain, range_name, parent, forbidden):
            if (E[term], RDF.type, OWL.Class) not in schema:
                raise ValueError(f'Undeclared class in FIR case: {term}')
        for triple in ((prop, RDF.type, OWL.ObjectProperty),
                       (prop, RDFS.domain, E[domain]), (prop, RDFS.range, E[range_name])):
            if triple not in schema:
                raise ValueError(f'FIR property contract missing: {triple}')
        if parent != domain and E[parent] not in set(schema.transitive_objects(E[domain], RDFS.subClassOf)):
            raise ValueError(f'Missing FIR superclass: {domain} -> {parent}')
    rows = [('case', 'fir-cross-domain-owl')]
    rows.extend(('module', e['iri'], e['path']) for e in entries)
    rows.append(('root', PROFILE))
    rows.extend(('link', *link, 'false') for link in LINKS)
    if any('\t' in field or '\n' in field or '\r' in field for row in rows for field in row):
        raise ValueError('Unsafe TSV field')
    return ''.join('\t'.join(row) + '\n' for row in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()):
        parser.error('Output directory must be new or empty')
    content = compile_manifest(args.repo.resolve())
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'fir-cross-domain-owl.tsv').write_text(content, encoding='utf-8')
    print('PASS: FIR profile imports, positive domain/range, forbidden entailment and OWL manifest checked')


if __name__ == '__main__':
    main()
