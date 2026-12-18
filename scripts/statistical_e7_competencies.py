"""Synthetic KG competency cases for the statistical branch; never modifies ontology sources."""
import argparse
from pathlib import Path

from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD
from scripts.inspect_ontology_modules import inventory, plan

E = Namespace('https://w3id.org/effo/')
D = str(E['ontology/domains/'])
FOUNDATION = str(E['ontology/effo'])
STATISTICS = tuple(D + x for x in ('statistical-data', 'statistical-estimation',
                                   'statistical-inference', 'causal-identification',
                                   'statistical-evaluation'))
EPISTEMIC = str(E['ontology/epistemic-evaluation'])
NETWORK = str(E['ontology/profiles/effo-financial-networks'])
CASES = {
    'financial-exposure': STATISTICS + (EPISTEMIC, NETWORK),
    'equipment-reliability': STATISTICS,
    'labour-policy': STATISTICS + (EPISTEMIC,),
}


def fixture(case):
    """Shared semantic pattern with genuinely different application structures.

    All individuals are synthetic. Only the equipment case declares a new,
    application-local subclass, to test extensibility without changing EFFO.
    """
    roots = CASES[case]
    n = Namespace('urn:effo:e7:' + case + ':')
    g = Graph()
    g.bind('e', E)
    g.bind('f', n)
    g.add((n.ontology, RDF.type, OWL.Ontology))
    for root in roots:
        g.add((n.ontology, OWL.imports, URIRef(root)))

    def node(name, cls=None):
        u = n[name]
        g.add((u, RDF.type, OWL.NamedIndividual))
        if cls is not None:
            g.add((u, RDF.type, E[cls]))
        return u

    def link(subject, prop, obj):
        g.add((node(subject), E[prop], node(obj)))

    for name, cls in (
        ('dataset', 'StatisticalDataset'), ('variable', 'StatisticalVariable'),
        ('unit', 'Entity'), ('datum', 'StatisticalDatum'), ('missing', 'StatisticalDatum'),
        ('target', 'StatisticalEstimand'), ('procedure', 'StatisticalInference'),
        ('estimate', 'StatisticalEstimate'), ('result', 'StatisticalInferenceResult'),
        ('uncertainty', 'UncertaintyDescription'), ('unknown-result', 'StatisticalInferenceResult'),
        ('hypothesis', 'Proposition'), ('claim', 'Proposition'),
        ('atomic', 'AtomicContent'), ('designator', 'RelationDesignator'),
        ('shared-evidence', 'EvidenceItem'), ('shared-source', 'SourceVersion'),
        ('criterion', 'AssessmentMethod'), ('evaluator', 'AssessmentMethod'),
        ('evaluation-a', 'StatisticalEvaluation'), ('evaluation-b', 'StatisticalEvaluation'),
        ('identification', 'CausalIdentificationArgument'), ('assumption', 'Proposition'),
        ('identification-record', 'AssertionRecord'), ('identification-claim', 'Proposition'),
    ):
        node(name, cls)
    # No class assertion for estimator: OWL must infer it from the property range.
    for s, p, o in (
        ('dataset', 'statisticalDatasetDatum', 'datum'), ('dataset', 'statisticalDatasetDatum', 'missing'),
        ('datum', 'statisticalDatumVariable', 'variable'), ('missing', 'statisticalDatumVariable', 'variable'),
        ('datum', 'statisticalDatumUnit', 'unit'), ('missing', 'statisticalDatumUnit', 'unit'),
        ('procedure', 'inferenceDataset', 'dataset'), ('procedure', 'statisticalInferenceEstimand', 'target'),
        ('procedure', 'statisticalInferenceEstimator', 'estimator'), ('procedure', 'statisticalInferenceHypothesis', 'hypothesis'),
        ('estimate', 'estimateProcedure', 'procedure'), ('estimate', 'statisticalEstimateEstimand', 'target'),
        ('result', 'statisticalInferenceResultProcedure', 'procedure'), ('result', 'statisticalInferenceResultRepresentation', 'estimate'),
        ('uncertainty', 'uncertaintyDescriptionProcedure', 'procedure'), ('uncertainty', 'uncertaintyTarget', 'estimate'),
        ('identification', 'identificationTarget', 'target'),
        ('identification', 'identificationAssumption', 'assumption'),
        ('identification', 'identificationConclusion', 'identification-record'),
        ('identification-record', 'assertsContent', 'identification-claim'),
        ('shared-evidence', 'evidenceSource', 'shared-source'),
        ('claim', 'hasExpression', 'atomic'), ('atomic', 'subjectResource', 'result'),
        ('atomic', 'predicateDesignator', 'designator'), ('atomic', 'objectResource', 'reported-run'),
    ):
        link(s, p, o)
    g.add((n.datum, E.statisticalDatumLiteral, Literal(0)))
    # A paper claims an application took place. This is quoted content, not an
    # asserted statisticalInferenceResultApplication triple, nor evidence of an actual run.
    g.add((n.designator, E.predicateIRI, Literal(str(E.statisticalInferenceResultApplication), datatype=XSD.anyURI)))
    g.add((n.designator, E.predicateMode, E.ObjectMode))
    g.add((n.designator, E.direction, E.Forward))
    for suffix, stance in (('a', E.Affirmed), ('b', E.Denied)):
        record, provenance, source = ('record-' + suffix, 'provenance-' + suffix, 'source-' + suffix)
        node(record, 'AssertionRecord'); node(provenance, 'ProvenanceRecord'); node(source, 'SourceVersion')
        link(record, 'assertsContent', 'claim')
        g.add((n[record], E.stance, stance))
        link(record, 'hasProvenance', provenance); link(provenance, 'sourceVersion', source)
        link('result', 'statisticalInferenceResultAssertion', record)
        for p, o in (('assessmentTarget', 'estimator'), ('assessmentMethod', 'evaluator'),
                     ('statisticalEvaluationCriterion', 'criterion'), ('statisticalEvaluationDataset', 'dataset'),
                     ('statisticalEvaluationConclusionRecord', record), ('hasEvidence', 'shared-evidence')):
            link('evaluation-' + suffix, p, o)
    # Explicitly distinguish reports, but leave identity of their sources open.
    g.add((n['record-a'], OWL.differentFrom, n['record-b']))
    if EPISTEMIC in roots:
        node('defeater', 'DefeaterAssessment')
        link('defeater', 'defeaterTargetAssessment', 'evaluation-a')
        node('evidence-dependence', 'EvidenceDependenceRecord')
        link('evidence-dependence', 'evidenceDependenceMember', 'shared-evidence')
        link('evidence-dependence', 'dependenceBasis', 'shared-source')
    if case == 'financial-exposure':
        for name, cls in (('population', 'StatisticalPopulation'), ('sample', 'StatisticalSample'),
                          ('design', 'SamplingDesign'), ('model', 'StatisticalModelSpecification'),
                          ('observed-run', 'ModelApplication'), ('observed-result', 'StatisticalInferenceResult')):
            node(name, cls)
        for s,p,o in (('sample','statisticalSamplePopulation','population'), ('sample','statisticalSampleDesign','design'),
                      ('dataset','statisticalDatasetSample','sample'), ('target','statisticalEstimandPopulation','population'),
                      ('model','statisticalModelSpecificationVariable','variable'), ('procedure','statisticalInferenceSpecification','model'),
                      ('observed-run','modelApplicationInference','procedure'),
                      ('observed-result','statisticalInferenceResultApplication','observed-run'),
                      ('liability-entry','financialNetworkLiabilityEntryDebtor','unit')):
            link(s,p,o)
    elif case == 'equipment-reliability':
        # An external application may define its own method class. The EFFO
        # schema remains unchanged. No sample, model or executed run is required.
        g.add((n.NovelReliabilityEstimator, RDF.type, OWL.Class))
        g.add((n.NovelReliabilityEstimator, RDFS.subClassOf, E.StatisticalEstimator))
        g.add((n.estimator, RDF.type, n.NovelReliabilityEstimator))
        node('simulation', 'Occurrence'); link('datum','statisticalDatumGeneration','simulation')
        node('derived-data','StatisticalDataset'); link('derived-data','statisticalDatasetDerivedFrom','dataset')
    elif case == 'labour-policy':
        # Competing non-graphical identification arguments for the same target.
        node('alternative-identification','CausalIdentificationArgument')
        node('alternative-assumption','Proposition'); node('alternative-record','AssertionRecord')
        node('alternative-claim','Proposition')
        link('alternative-identification','identificationTarget','target')
        link('alternative-identification','identificationAssumption','alternative-assumption')
        link('alternative-identification','identificationConclusion','alternative-record')
        link('alternative-record','assertsContent','alternative-claim')
    return g, n


def selected(root, case, modules=None):
    modules = inventory(root) if modules is None else modules
    roots = CASES[case]
    base = {r['iri'] for r in plan(modules, [FOUNDATION])}
    stat = {r['iri'] for r in plan(modules, STATISTICS)}
    if stat != base | set(STATISTICS):
        raise ValueError('Statistical branch acquired an unrelated import')
    rows = plan(modules, roots)
    expected = stat.copy()
    for optional in roots[len(STATISTICS):]:
        expected.update(r['iri'] for r in plan(modules, [optional]))
    if {r['iri'] for r in rows} != expected:
        raise ValueError('Combined closure differs from independent selections')
    return rows


def write_cases(root, output):
    root, output = Path(root).resolve(), Path(output)
    modules = inventory(root)
    output.mkdir(parents=True, exist_ok=False)
    for case in CASES:
        folder = output / case
        folder.mkdir()
        rows = selected(root, case, modules)
        (folder/'modules.tsv').write_text(''.join(r['iri']+'\t'+r['path']+'\n' for r in rows), encoding='utf-8')
        g, _ = fixture(case)
        g.serialize(folder/'fixture.rdf', format='xml', encoding='utf-8')
        print(f'PLAN: {case}: {len(rows)} local ontology documents')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    write_cases(args.repo, args.output)


if __name__ == '__main__':
    main()
