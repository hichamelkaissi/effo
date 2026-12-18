"""Phase 9: explicit, independent competency selections; no ontology mutation.

Uses the accepted Phase 7 local import planner. Emits per-case TSV plans for
HermiT and validates the actual declared vocabulary before reasoning.
"""
import argparse
from dataclasses import dataclass
from pathlib import Path

from rdflib import Graph, Namespace, RDF, RDFS, OWL
from scripts.inspect_ontology_modules import inventory, plan

NS = 'https://w3id.org/effo/'
E = Namespace(NS)
D = NS + 'ontology/domains/'
P = NS + 'ontology/profiles/'
MICRO = D + 'microeconomics-welfare-social-choice'
GAME = D + 'game-theory'
MACRO = D + 'macroeconomic-models'
ACCOUNTING = P + 'effo-accounting'
NETWORK = P + 'effo-financial-networks'
CLEARING = D + 'financial-network-clearing'
STRATEGIC = D + 'financial-network-strategic-repayment'
SUPPORT = D + 'contingent-financial-support'
HISTORIC = P + 'effo-full-specialised-reasoning'


@dataclass(frozen=True)
class Link:
    subject: str
    property: str
    object: str
    domain: str
    range: str
    parent: str
    forbidden: str = 'Occurrence'
    disjoint: bool = False


@dataclass(frozen=True)
class Case:
    name: str
    roots: tuple
    excluded: tuple
    links: tuple


WELFARE = Link('evaluation', 'welfareEvaluationSpecificationAlternative', 'alternative',
               'WelfareEvaluationSpecification', 'SocialAlternativeSpecification', 'InformationContent')
PLAYER = Link('participant', 'gameParticipantAttributionActualAgent', 'agent',
              'GameParticipantAttribution', 'EconomicAgent', 'InformationContent')
MACRO_MODEL = Link('macro', 'macroeconomicModelCaseSource', 'source',
                   'MacroeconomicModelCase', 'SourceVersion', 'ModelSpecification')
ACCOUNT = Link('mapping', 'accountingTaxonomyMappingSource', 'source',
               'AccountingTaxonomyMapping', 'SourceVersion', 'InformationContent')
DEBTOR = Link('entry', 'financialNetworkLiabilityEntryDebtor', 'agent',
              'FinancialNetworkLiabilityEntry', 'EconomicAgent', 'InformationContent', 'PaymentActivity')
NETWORK_SOURCE = Link('entry', 'financialNetworkLiabilityEntrySource', 'source',
                      'FinancialNetworkLiabilityEntry', 'SourceVersion', 'InformationContent', 'PaymentActivity')
EN = Link('mechanical', 'financialNetworkENCandidateModel', 'en-model',
          'FinancialNetworkENCandidate', 'FinancialNetworkENModel', 'InformationContent', 'PaymentActivity', True)
SR = Link('strategic', 'financialNetworkStrategicCandidateSRCandidateModel', 'sr-model',
          'FinancialNetworkStrategicCandidate', 'FinancialNetworkStrategicRepaymentModel', 'InformationContent', 'PaymentActivity', True)
DECISION = Link('decision', 'financialNetworkStrategicNodeDecisionSRDecisionAgent', 'agent',
                'FinancialNetworkStrategicNodeDecision', 'EconomicAgent', 'InformationContent', 'PaymentActivity', True)
FACILITY = Link('facility', 'contingentFinancialSupportSpecificationBeneficiary', 'agent',
                'ContingentFinancialSupportSpecification', 'EconomicAgent', 'InformationContent', 'PaymentActivity', True)
FACILITY_SOURCE = Link('facility', 'contingentFinancialSupportSpecificationSource', 'source',
                       'ContingentFinancialSupportSpecification', 'SourceVersion', 'InformationContent', 'PaymentActivity', True)

# The older economics chain has declared prerequisites (e.g. game imports
# welfare). Do not falsely require its legacy imports to be independent.
NEW_FINANCE = (NETWORK, CLEARING, STRATEGIC, SUPPORT)
LEGACY_CASES = (
    Case('microeconomics', (MICRO,), NEW_FINANCE + (ACCOUNTING, HISTORIC, GAME, MACRO), (WELFARE,)),
    Case('game-theory', (GAME,), NEW_FINANCE + (ACCOUNTING, HISTORIC, MACRO), (PLAYER,)),
    Case('macroeconomics', (MACRO,), NEW_FINANCE + (ACCOUNTING, HISTORIC), (MACRO_MODEL,)),
    Case('accounting', (ACCOUNTING,), NEW_FINANCE + (HISTORIC, GAME, MACRO), (ACCOUNT,)),
    Case('financial-networks', (NETWORK,), (CLEARING, STRATEGIC, SUPPORT, ACCOUNTING, GAME, MACRO, HISTORIC), (DEBTOR, NETWORK_SOURCE)),
    Case('mechanical-clearing', (CLEARING,), (STRATEGIC, SUPPORT, ACCOUNTING, GAME, MACRO, HISTORIC), (EN,)),
    Case('strategic-repayment', (STRATEGIC,), (CLEARING, SUPPORT, ACCOUNTING, GAME, MACRO, HISTORIC), (SR, DECISION)),
    Case('contingent-support', (SUPPORT,), (NETWORK, CLEARING, STRATEGIC, ACCOUNTING, GAME, MACRO, HISTORIC), (FACILITY,)),
    Case('compare-clearing-theories', (CLEARING, STRATEGIC), (SUPPORT, ACCOUNTING, GAME, MACRO, HISTORIC), (EN, SR)),
    Case('strategic-support-game', (STRATEGIC, SUPPORT, GAME), (CLEARING, ACCOUNTING, MACRO, HISTORIC), (SR, DECISION, FACILITY, PLAYER)),
    Case('accounting-network-support', (ACCOUNTING, NETWORK, SUPPORT), (CLEARING, STRATEGIC, GAME, MACRO, HISTORIC), (ACCOUNT, DEBTOR, NETWORK_SOURCE, FACILITY, FACILITY_SOURCE)),
    Case('macro-accounting', (MACRO, ACCOUNTING), NEW_FINANCE + (HISTORIC,), (MACRO_MODEL, ACCOUNT)),
)


# E2 and E3 extend only the statistical branch. Existing cases must not
# accidentally acquire either new module. E3 can be selected independently
# of every economic domain, and combined explicitly with other modules.
STAT_DATA = D + 'statistical-data'
STAT_ESTIMATION = D + 'statistical-estimation'
EPISTEMIC = NS + 'ontology/epistemic-evaluation'
DATUM = Link('datum', 'statisticalDatumVariable', 'variable', 'StatisticalDatum',
             'StatisticalVariable', 'InformationContent', 'Occurrence')
SAMPLE = Link('sample', 'statisticalSamplePopulation', 'population', 'StatisticalSample',
              'StatisticalPopulation', 'Entity', 'StatisticalDataset')
STAT_MODEL = Link('model', 'statisticalModelSpecificationVariable', 'variable', 'StatisticalModelSpecification',
                  'StatisticalVariable', 'ModelSpecification', 'Occurrence', True)
ESTIMAND = Link('target', 'statisticalEstimandPopulation', 'population', 'StatisticalEstimand',
                'StatisticalPopulation', 'InformationContent', 'Occurrence', True)
ESTIMATOR = Link('estimator', 'statisticalEstimatorRule', 'rule', 'StatisticalEstimator',
                 'MathematicalFunction', 'InformationContent', 'Occurrence', True)
ESTIMATE = Link('estimate', 'statisticalEstimateEstimand', 'target', 'StatisticalEstimate',
                'StatisticalEstimand', 'InformationContent', 'Occurrence')
ESTIMATE_RUN = Link('estimate', 'statisticalEstimateApplication', 'run', 'StatisticalEstimate',
                    'ModelApplication', 'InformationContent', 'Occurrence')
PROCEDURE = Link('procedure', 'statisticalInferenceEstimator', 'estimator', 'StatisticalInference',
                 'StatisticalEstimator', 'InformationContent', 'Occurrence')
ESTIMATE_NOT_TARGET = Link('estimate', 'statisticalEstimateEstimand', 'target', 'StatisticalEstimate',
                           'StatisticalEstimand', 'InformationContent', 'StatisticalEstimand')
ESTIMATE_SOURCE = Link('estimate', 'statisticalEstimateSource', 'source', 'StatisticalEstimate',
                       'SourceVersion', 'InformationContent', 'AssertionRecord')
PROCEDURE_NOT_RUN = Link('procedure', 'statisticalInferenceEstimator', 'estimator', 'StatisticalInference',
                         'StatisticalEstimator', 'InformationContent', 'ModelApplication')
STATS = (DATUM, SAMPLE, STAT_MODEL, ESTIMAND, ESTIMATOR, ESTIMATE, ESTIMATE_RUN, PROCEDURE,
         ESTIMATE_NOT_TARGET, ESTIMATE_SOURCE, PROCEDURE_NOT_RUN)
E3_CASES = tuple(Case(c.name, c.roots, c.excluded + (STAT_DATA, STAT_ESTIMATION), c.links)
              for c in LEGACY_CASES) + (
    Case('statistical-data', (STAT_DATA,), NEW_FINANCE + (ACCOUNTING, GAME, MICRO, MACRO, HISTORIC, EPISTEMIC, STAT_ESTIMATION), (DATUM, SAMPLE)),
    Case('statistical-estimation', (STAT_ESTIMATION,), NEW_FINANCE + (ACCOUNTING, GAME, MICRO, MACRO, HISTORIC, EPISTEMIC), STATS),
    Case('estimation-financial-networks', (STAT_ESTIMATION, NETWORK), (CLEARING, STRATEGIC, SUPPORT, ACCOUNTING, GAME, MACRO, HISTORIC, EPISTEMIC), STATS + (DEBTOR,)),
    Case('estimation-epistemic-evaluation', (STAT_ESTIMATION, EPISTEMIC), NEW_FINANCE + (ACCOUNTING, GAME, MICRO, MACRO, HISTORIC), STATS),
)


# E4: method-neutral inference. The existing HermiT harness checks both
# positive typing and absence of inappropriate type entailments.
STAT_INFERENCE = D + 'statistical-inference'
RESULT = Link('result', 'statisticalInferenceResultProcedure', 'procedure', 'StatisticalInferenceResult',
              'StatisticalInference', 'InformationContent', 'Occurrence', True)
RESULT_SOURCE = Link('result', 'statisticalInferenceResultSource', 'source', 'StatisticalInferenceResult',
                     'SourceVersion', 'InformationContent', 'Proposition')
RESULT_ASSERTION = Link('result', 'statisticalInferenceResultAssertion', 'assertion', 'StatisticalInferenceResult',
                        'AssertionRecord', 'InformationContent', 'AssertionRecord')
RESULT_REPRESENTATION = Link('result', 'statisticalInferenceResultRepresentation', 'estimate', 'StatisticalInferenceResult',
                             'InformationContent', 'InformationContent', 'EvidenceAssessment')
RESULT_APPLICATION = Link('result', 'statisticalInferenceResultApplication', 'run', 'StatisticalInferenceResult',
                          'ModelApplication', 'InformationContent', 'ModelApplication')
UNCERTAINTY_SOURCE = Link('uncertainty', 'uncertaintyDescriptionSource', 'source', 'UncertaintyDescription',
                          'SourceVersion', 'InformationContent', 'AssertionRecord')
HYPOTHESIS = Link('procedure', 'statisticalInferenceHypothesis', 'hypothesis', 'StatisticalInference',
                  'Proposition', 'InformationContent', 'ModelApplication')
UNCERTAINTY = Link('uncertainty', 'uncertaintyDescriptionProcedure', 'procedure', 'UncertaintyDescription',
                   'StatisticalInference', 'InformationContent', 'EvidenceAssessment')
UNCERTAINTY_TARGET = Link('uncertainty', 'uncertaintyDescriptionRepresentation', 'uncertainty-output',
                          'UncertaintyDescription', 'InformationContent', 'InformationContent', 'Proposition')
ASSERTION_CONTENT = Link('assertion', 'assertsContent', 'hypothesis', 'AssertionRecord',
                         'Proposition', 'InformationContent', 'Occurrence')
ASSESSMENT = Link('assessment', 'assessmentTarget', 'result', 'EvidenceAssessment',
                  'Entity', 'Entity', 'Proposition')
DEFEATER = Link('defeater', 'defeaterTargetAssessment', 'assessment', 'DefeaterAssessment',
                'EvidenceAssessment', 'EvidenceAssessment', 'Proposition')
INFERENCE_LINKS = (RESULT, RESULT_SOURCE, RESULT_ASSERTION, RESULT_REPRESENTATION,
                   RESULT_APPLICATION, HYPOTHESIS, UNCERTAINTY, UNCERTAINTY_TARGET, UNCERTAINTY_SOURCE, ASSERTION_CONTENT, ASSESSMENT)
E4_CASES = tuple(Case(c.name, c.roots, c.excluded + (STAT_INFERENCE,), c.links) for c in E3_CASES) + (
    Case('statistical-inference', (STAT_INFERENCE,), NEW_FINANCE + (ACCOUNTING, GAME, MICRO, MACRO, HISTORIC, EPISTEMIC, STAT_DATA, STAT_ESTIMATION), INFERENCE_LINKS),
    Case('inference-estimation', (STAT_INFERENCE, STAT_ESTIMATION), NEW_FINANCE + (ACCOUNTING, GAME, MICRO, MACRO, HISTORIC, EPISTEMIC), INFERENCE_LINKS + STATS),
    Case('inference-epistemic-evaluation', (STAT_INFERENCE, EPISTEMIC), NEW_FINANCE + (ACCOUNTING, GAME, MICRO, MACRO, HISTORIC, STAT_DATA, STAT_ESTIMATION), INFERENCE_LINKS + (DEFEATER,)),
)

STAT_IDENTIFICATION = D + 'causal-identification'
IDENTIFICATION_LINKS = (
    Link('argument','identificationTarget','target','CausalIdentificationArgument','InformationContent','InformationContent','Occurrence',True),
    Link('argument','identificationAssumption','assumption','CausalIdentificationArgument','Proposition','InformationContent','Proposition'),
    Link('argument','identificationConclusion','assertion','CausalIdentificationArgument','AssertionRecord','InformationContent','AssertionRecord'),
    Link('argument','identificationMethod','novel-method','CausalIdentificationArgument','AssessmentMethod','InformationContent','CausalEdge'),
    Link('argument','identificationSource','source','CausalIdentificationArgument','SourceVersion','InformationContent','EvidenceAssessment'),
)
E5_CASES = tuple(Case(c.name,c.roots,c.excluded+(STAT_IDENTIFICATION,),c.links) for c in E4_CASES) + (
    Case('causal-identification',(STAT_IDENTIFICATION,),NEW_FINANCE+(ACCOUNTING,GAME,MICRO,MACRO,HISTORIC,EPISTEMIC,STAT_DATA,STAT_ESTIMATION,STAT_INFERENCE),IDENTIFICATION_LINKS),
    Case('identification-inference',(STAT_IDENTIFICATION,STAT_INFERENCE),NEW_FINANCE+(ACCOUNTING,GAME,MICRO,MACRO,HISTORIC,EPISTEMIC,STAT_DATA,STAT_ESTIMATION),IDENTIFICATION_LINKS+INFERENCE_LINKS),
    Case('identification-epistemic',(STAT_IDENTIFICATION,EPISTEMIC),NEW_FINANCE+(ACCOUNTING,GAME,MICRO,MACRO,HISTORIC,STAT_DATA,STAT_ESTIMATION,STAT_INFERENCE),IDENTIFICATION_LINKS+(ASSESSMENT,DEFEATER)),
)

STAT_EVALUATION = D + 'statistical-evaluation'
EVAL_LINKS = (
    Link('assessment','statisticalEvaluationCriterion','criterion','StatisticalEvaluation','InformationContent','EvidenceAssessment','Occurrence',True),
    Link('assessment','statisticalEvaluationDataset','dataset','StatisticalEvaluation','StatisticalDataset','InformationContent','Proposition'),
    Link('assessment','statisticalEvaluationCondition','condition','StatisticalEvaluation','Proposition','EvidenceAssessment','Proposition'),
    Link('assessment','statisticalEvaluationReference','benchmark','StatisticalEvaluation','Entity','EvidenceAssessment','ModelSpecification'),
    Link('assessment','statisticalEvaluationConclusionRecord','evaluation-assertion','StatisticalEvaluation','AssertionRecord','InformationContent','AssertionRecord'),
    Link('assessment','assessmentMethod','evaluation-method','EvidenceAssessment','AssessmentMethod','Entity','Proposition'),
    Link('assessment','hasEvidence','evidence','EvidenceAssessment','EvidenceItem','Entity','Proposition'),
    Link('evaluation-assertion','assertsContent','evaluation-proposition','AssertionRecord','Proposition','InformationContent','Occurrence'),
)
EVAL_TARGET = Link('assessment','assessmentTarget','unseen-method','EvidenceAssessment','Entity','Entity','Proposition')
CASES = tuple(Case(c.name,c.roots,c.excluded+(STAT_EVALUATION,),c.links) for c in E5_CASES) + (
    Case('statistical-evaluation',(STAT_EVALUATION,),NEW_FINANCE+(ACCOUNTING,GAME,MICRO,MACRO,HISTORIC,EPISTEMIC,STAT_DATA,STAT_ESTIMATION,STAT_INFERENCE,STAT_IDENTIFICATION),EVAL_LINKS+(EVAL_TARGET,)),
    Case('evaluation-epistemic',(STAT_EVALUATION,EPISTEMIC),NEW_FINANCE+(ACCOUNTING,GAME,MICRO,MACRO,HISTORIC,STAT_DATA,STAT_ESTIMATION,STAT_INFERENCE,STAT_IDENTIFICATION),EVAL_LINKS+(EVAL_TARGET,DEFEATER)),
    Case('evaluation-inference',(STAT_EVALUATION,STAT_INFERENCE),NEW_FINANCE+(ACCOUNTING,GAME,MICRO,MACRO,HISTORIC,EPISTEMIC,STAT_DATA,STAT_ESTIMATION,STAT_IDENTIFICATION),EVAL_LINKS+INFERENCE_LINKS),
)

def selected_plan(modules, case):
    entries = plan(modules, case.roots)
    selected = {entry['iri'] for entry in entries}
    if len(entries) != len(selected):
        raise ValueError(f'{case.name}: duplicate selected ontology')
    unexpected = selected.intersection(case.excluded)
    if unexpected:
        raise ValueError(f'{case.name}: unintended dependency: {sorted(unexpected)}')
    return entries


def load_selected(repo, entries):
    graph = Graph()
    for entry in entries:
        graph.parse(Path(repo) / entry['path'], format='turtle')
    return graph


def check_vocabulary(graph, case):
    """Assert declared terms, direct domain/range, and named subclass paths.

    This is a static check, NOT an OWL reasoner. HermiT independently tests
    actual entailments and consistency on the same selected import closure.
    """
    for link in case.links:
        p, domain, range_, parent, forbidden = (E[x] for x in (
            link.property, link.domain, link.range, link.parent, link.forbidden))
        for cls in (domain, range_, parent, forbidden):
            if (cls, RDF.type, OWL.Class) not in graph:
                raise ValueError(f'{case.name}: undeclared class {cls}')
        for triple in ((p, RDF.type, OWL.ObjectProperty), (p, RDFS.domain, domain), (p, RDFS.range, range_)):
            if triple not in graph:
                raise ValueError(f'{case.name}: missing property contract {triple}')
        if parent != domain and parent not in set(graph.transitive_objects(domain, RDFS.subClassOf)):
            raise ValueError(f'{case.name}: missing named superclass {parent} for {domain}')
        if link.disjoint and not ((domain, OWL.disjointWith, forbidden) in graph or
                                  (forbidden, OWL.disjointWith, domain) in graph):
            raise ValueError(f'{case.name}: missing explicit disjointness {domain} / {forbidden}')


def write_case(repo, modules, case, output):
    entries = selected_plan(modules, case)
    check_vocabulary(load_selected(repo, entries), case)
    rows = [('case', case.name)]
    rows.extend(('module', e['iri'], e['path']) for e in entries)
    rows.extend(('root', root) for root in case.roots)
    for l in case.links:
        rows.append(('link', l.subject, l.property, l.object, l.domain, l.range,
                     l.parent, l.forbidden, str(l.disjoint).lower()))
    if any('\t' in v or '\n' in v or '\r' in v for row in rows for v in row):
        raise ValueError('Invalid TSV field')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output / (case.name + '.tsv')).write_text(''.join('\t'.join(row) + '\n' for row in rows), encoding='utf-8')
    return len(entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()):
        parser.error('Use a new or empty output directory to avoid stale case plans')
    modules = inventory(args.repo)
    for case in CASES:
        count = write_case(args.repo, modules, case, args.output)
        print(f'PASS: {case.name}: {count} selected ontology documents; vocabulary contracts present')


if __name__ == '__main__':
    main()
