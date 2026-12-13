"""PET1-PET7 offline HermiT manifest using the existing ModularCompetencyChecks.

No new TBox assertions, knowledge-graph individuals, online imports, fiscal
presumptions or regulatory compliance rules. All cases select the PET7 closure.
The Java checker verifies OWL2DL, consistency, coherence, positive domain/range
and superclass entailments and non-entailment of unwarranted positive types.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS
from scripts.inspect_ontology_modules import inventory, plan

BASE = 'https://w3id.org/effo/'
E = Namespace(BASE)
D = BASE + 'ontology/domains/public-economics/'
ROOT = D + 'public-economics-integration-profile'
PHASES = ('public-finance-arrangements', 'collective-provision-assessments',
          'tax-incidence-assessments', 'expenditure-distribution-assessments',
          'fiscal-positions-and-scenarios', 'fiscal-governance-policy-evaluation')
# (subject alias, object property, target alias, inferred domain, inferred range,
#  inferred superclass of subject, *not positively entailed* subject class)
# These checks are about the logical classification of a described thing,
# NOT about the truth of fiscal propositions linked to it.
LINKS = (
    ('arrangement','publicFinanceSource','source','PublicFinanceArrangementSpecification','SourceVersion','InformationContent','PaymentActivity'),
    ('provision','provisionFiscalAccount','arrangement','CollectiveProvisionAssessmentSpecification','PublicFinanceArrangementSpecification','InformationContent','PaymentActivity'),
    ('incidence','incidenceFiscalAccount','arrangement','TaxIncidenceAssessmentSpecification','PublicFinanceArrangementSpecification','InformationContent','PaymentActivity'),
    ('distribution','distributionIncidenceAccount','incidence','ExpenditureDistributionAssessmentSpecification','TaxIncidenceAssessmentSpecification','InformationContent','PaymentActivity'),
    ('distribution','distributionProvisionAccount','provision','ExpenditureDistributionAssessmentSpecification','CollectiveProvisionAssessmentSpecification','InformationContent','MarketTransaction'),
    ('position','fiscalPositionExpenditureAccount','distribution','FiscalPositionAssessmentSpecification','ExpenditureDistributionAssessmentSpecification','InformationContent','PaymentActivity'),
    ('position','fiscalPositionDebtInstrument','instrument','FiscalPositionAssessmentSpecification','DebtInstrument','InformationContent','PaymentActivity'),
    ('position','fiscalPositionNationalAccount','national_account','FiscalPositionAssessmentSpecification','NationalAccount','InformationContent','PaymentActivity'),
    ('governance','fiscalGovernancePositionAccount','position','FiscalGovernanceEvaluationSpecification','FiscalPositionAssessmentSpecification','InformationContent','PaymentActivity'),
    ('governance','fiscalGovernanceOversightAccount','oversight','FiscalGovernanceEvaluationSpecification','InstitutionalOversightSpecification','InformationContent','ObservedChoiceRecord'),
    ('governance','fiscalGovernanceDecision','decision','FiscalGovernanceEvaluationSpecification','DecisionSituation','InformationContent','ObservedChoiceRecord'),
    ('governance','fiscalGovernanceAlternative','alternative','FiscalGovernanceEvaluationSpecification','SocialAlternativeSpecification','InformationContent','PaymentActivity'),
    ('governance','fiscalGovernanceWelfareAccount','welfare','FiscalGovernanceEvaluationSpecification','WelfareEvaluationSpecification','InformationContent','PaymentActivity'),
    ('governance','fiscalGovernanceRule','rule','FiscalGovernanceEvaluationSpecification','InstitutionalRule','InformationContent','LegalApplicabilityRecord'),
    ('governance','fiscalGovernanceProposition','claim','FiscalGovernanceEvaluationSpecification','Proposition','InformationContent','PaymentActivity'),
    ('governance','fiscalGovernanceSource','report','FiscalGovernanceEvaluationSpecification','SourceVersion','InformationContent','ObservedChoiceRecord'),
)
# A broad case exercises all six PET phases once. A separate, small PET1
# case tests the epistemic information/event boundary without loading the
# entire cross-domain macroeconomic closure a second time.
PET1_LINKS = (
    LINKS[0],
    ('arrangement', 'publicFinanceProposition', 'claim',
     'PublicFinanceArrangementSpecification', 'Proposition', 'InformationContent', 'PaymentActivity'),
    ('arrangement', 'publicFinanceContext', 'scope',
     'PublicFinanceArrangementSpecification', 'Context', 'InformationContent', 'PaymentActivity'),
)
CASES = {
    'pet-cross-domain-owl': (ROOT, LINKS),
    'pet-minimal-open-world-owl': (D + PHASES[0], PET1_LINKS),
}


def check_contracts(schema: Graph, links: tuple) -> None:
    for _, pn, _, domain, range_, superclass, forbidden in links:
        prop = E[pn]
        for c in (domain, range_, superclass, forbidden):
            if (E[c], RDF.type, OWL.Class) not in schema:
                raise ValueError(f'Undeclared class {c} in PET HermiT plan')
        for triple in ((prop, RDF.type, OWL.ObjectProperty),
                       (prop, RDFS.domain, E[domain]), (prop, RDFS.range, E[range_])):
            if triple not in schema:
                raise ValueError(f'Missing PET property contract: {triple}')
        if superclass != domain and E[superclass] not in set(schema.transitive_objects(E[domain], RDFS.subClassOf)):
            raise ValueError(f'Missing inferred superclass: {domain} -> {superclass}')
        if domain == forbidden:
            raise ValueError(f'Forbidden term cannot be same as inferred domain: {pn}')


def prepare(repo: Path):
    modules = inventory(repo)
    entries_full = plan(modules, [ROOT])
    iri_set = {e['iri'] for e in entries_full}
    required = {ROOT} | {D + name for name in PHASES}
    if not required <= iri_set:
        raise ValueError(f'Incomplete PET1-PET7 closure: {sorted(required-iri_set)}')
    results = {}
    for name, (case_root, links) in CASES.items():
        entries = plan(modules, [case_root])
        schema = Graph()
        for entry in entries:
            path = repo / entry['path']
            if not path.is_file() or not path.resolve().is_relative_to((repo / 'ontology').resolve()):
                raise ValueError(f'Unsafe ontology path: {entry["path"]}')
            schema.parse(path, format='turtle')
        if name == 'pet-cross-domain-owl':
            if (E.FiscalGovernanceEvaluationSpecification, RDFS.subClassOf, E.InformationContent) not in schema:
                raise ValueError('PET6 appraisal not typed as informational content')
        check_contracts(schema, links)
        results[name] = (case_root, entries, links)
    return results


def manifest(entries: list, case: str, root: str, links: tuple) -> str:
    rows = [('case', case)]
    rows += [('module', e['iri'], e['path']) for e in entries]
    rows += [('root', root)]
    rows += [('link', *l, 'false') for l in links]
    if any(not isinstance(x, str) or any(c in x for c in '\t\r\n') for row in rows for x in row):
        raise ValueError('Invalid PET OWL manifest field')
    return ''.join('\t'.join(r) + '\n' for r in rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    dest = args.output.resolve()
    if dest.exists() and any(dest.iterdir()):
        p.error('Output must be new or empty')
    selected = prepare(args.repo.resolve())
    dest.mkdir(parents=True, exist_ok=True)
    for name, (case_root, entries, links) in selected.items():
        (dest / f'{name}.tsv').write_text(manifest(entries, name, case_root, links), encoding='utf-8')
        print(f'PASS: {name}: {len(entries)} local imports, {len(links)} reasoning contracts')
    print('PASS: PET manifests prepared; independent OWL checks occur in Java HermiT, not Python')


if __name__ == '__main__':
    main()
