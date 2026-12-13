"""Prepare strict, offline local-import HermiT reasoning cases for MEC1-MEC7.

The plan validates vocabulary declarations and import closure; the independent
OWLAPI/HermiT Java checker evaluates OWL 2 DL, consistency, coherence,
domain/range/superclass entailment and specified non-entailments.
"""
from __future__ import annotations
import argparse
from pathlib import Path
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS, OWL
from scripts.inspect_ontology_modules import inventory, plan

E = Namespace('https://w3id.org/effo/')
D = 'https://w3id.org/effo/ontology/domains/monetary-economics/'
PHASES = ('monetary-arrangements','monetary-creation-accounts','central-bank-operations',
          'monetary-transmission-assessments','monetary-policy-frameworks','liquidity-support-stability')
PROFILE = D + 'monetary-economics-integration-profile'
# subject, property, object, domain, range, superclass of domain, non-entailed class
# Separate aliases for the same object only when their identity is explicitly intended.
LINKS = (
 ('arrangement','monetarySource','source','MonetaryArrangementSpecification','SourceVersion','InformationContent','PaymentActivity'),
 ('arrangement','monetaryModel','model','MonetaryArrangementSpecification','ModelSpecification','InformationContent','MarketTransaction'),
 ('account','moneyAccountArrangement','arrangement','MonetaryCreationAccountingSpecification','MonetaryArrangementSpecification','InformationContent','PaymentActivity'),
 ('account','moneyAccountAssetPosition','asset','MonetaryCreationAccountingSpecification','FinancialPosition','InformationContent','MarketTransaction'),
 ('operation','centralOperationMoneyAccount','account','CentralBankOperationAssessmentSpecification','MonetaryCreationAccountingSpecification','InformationContent','PaymentActivity'),
 ('operation','centralOperationPolicyDecision','choice','CentralBankOperationAssessmentSpecification','DecisionSituation','InformationContent','ObservedChoiceRecord'),
 ('transmission','transmissionOperation','operation','MonetaryTransmissionAssessmentSpecification','CentralBankOperationAssessmentSpecification','InformationContent','PaymentActivity'),
 ('transmission','transmissionExpectation','expectation','MonetaryTransmissionAssessmentSpecification','EconomicExpectationRecord','InformationContent','RealisedOutcomeRecord'),
 ('framework','policyFrameworkTransmission','transmission','MonetaryPolicyFrameworkAssessmentSpecification','MonetaryTransmissionAssessmentSpecification','InformationContent','PaymentActivity'),
 ('framework','policyFrameworkMandate','mandate','MonetaryPolicyFrameworkAssessmentSpecification','InstitutionalRule','InformationContent','ObservedChoiceRecord'),
 ('support','liquiditySupportOperation','operation','LiquiditySupportStabilityAssessmentSpecification','CentralBankOperationAssessmentSpecification','InformationContent','PaymentActivity'),
 ('support','liquiditySupportFramework','framework','LiquiditySupportStabilityAssessmentSpecification','MonetaryPolicyFrameworkAssessmentSpecification','InformationContent','MarketTransaction'),
 ('support','liquiditySupportFundingScenario','stress','LiquiditySupportStabilityAssessmentSpecification','FundingLiquidityScenarioSpecification','InformationContent','PaymentActivity'),
 ('support','liquiditySupportNetworkAccount','network','LiquiditySupportStabilityAssessmentSpecification','FinancialNetworkSnapshot','InformationContent','MarketTransaction'),
 ('support','liquiditySupportPrudentialAccount','prudential','LiquiditySupportStabilityAssessmentSpecification','PrudentialAssessmentSpecification','InformationContent','PaymentActivity'),
 ('support','liquiditySupportFiscalPosition','fiscal','LiquiditySupportStabilityAssessmentSpecification','FiscalPositionAssessmentSpecification','InformationContent','PaymentActivity'),
 ('support','liquiditySupportProposition','claim','LiquiditySupportStabilityAssessmentSpecification','Proposition','InformationContent','ObservedChoiceRecord'),
 ('support','liquiditySupportEvidenceAssessment','evidence','LiquiditySupportStabilityAssessmentSpecification','EvidenceAssessment','InformationContent','PaymentActivity'),
)
# Small case permits independent rechecking of the earliest monetary descriptions.
MINIMAL = LINKS[:3]
CASES = {'mec-six-phase-owl': (PROFILE, LINKS), 'mec-foundation-owl': (D + PHASES[1], MINIMAL)}

def check_contracts(g, links):
 for _,pn,_,domain,range_,parent,forbidden in links:
  for name in (domain,range_,parent,forbidden):
   if (E[name],RDF.type,OWL.Class) not in g:
    raise ValueError(f'Undeclared class {name} in MEC OWL plan')
  for t in ((E[pn],RDF.type,OWL.ObjectProperty),
            (E[pn],RDFS.domain,E[domain]),(E[pn],RDFS.range,E[range_])):
   if t not in g:raise ValueError(f'Missing MEC property contract: {t}')
  if parent!=domain and E[parent] not in set(g.transitive_objects(E[domain],RDFS.subClassOf)):
   raise ValueError(f'Missing inferred superclass: {domain} -> {parent}')
  if domain==forbidden:raise ValueError('Forbidden class equals domain')

def prepare(repo):
 modules=inventory(repo)
 closure=plan(modules,[PROFILE])
 needed={PROFILE}|{D+p for p in PHASES}
 if not needed<=set(x['iri'] for x in closure):
  raise ValueError('Incomplete MEC1-MEC7 import closure')
 results={}
 for name,(root,links) in CASES.items():
  entries=plan(modules,[root]);g=Graph()
  for entry in entries:
   path=(repo/entry['path']).resolve()
   if not path.is_relative_to((repo/'ontology').resolve()):
    raise ValueError('Non-ontology file within import closure')
   g.parse(path,format='turtle')
  check_contracts(g,links)
  if (E.LiquiditySupportStabilityAssessmentSpecification,RDFS.subClassOf,E.InformationContent) not in g and root==PROFILE:
   raise ValueError('Liquidity support must remain informational content')
  results[name]=(root,entries,links)
 return results

def manifest(name,root,entries,links):
 rows=[('case',name)]
 rows.extend(('module',entry['iri'],entry['path']) for entry in entries)
 rows.append(('root',root))
 rows.extend(('link',*link,'false') for link in links)
 if any(not isinstance(s,str) or any(c in s for c in '\t\r\n') for row in rows for s in row):
  raise ValueError('Invalid MEC HermiT manifest field')
 return ''.join('\t'.join(row)+'\n' for row in rows)

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1])
 ap.add_argument('--output',type=Path,required=True)
 args=ap.parse_args()
 out=args.output.resolve()
 if out.exists() and any(out.iterdir()):ap.error('Output directory must be new or empty')
 cases=prepare(args.repo.resolve());out.mkdir(parents=True,exist_ok=True)
 for name,(root,entries,links) in cases.items():
  (out/(name+'.tsv')).write_text(manifest(name,root,entries,links),encoding='utf-8')
  print(f'PASS: {name}: {len(entries)} selected local imports, {len(links)} OWL inference contracts')
 print('PASS: prepared MEC manifests for independent HermiT acceptance')

if __name__=='__main__':main()
