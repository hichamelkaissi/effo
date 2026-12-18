"""E1: source-level reuse and explicit-record competencies, not OWL proof.

No new ontology terms, external dependencies, numerical solver, or world facts.
The live closure tests use the existing module planner; the fixtures are synthetic.
"""
from pathlib import Path
from collections import Counter

import pytest
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, XSD
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:e1:synthetic:')
FOUNDATION = str(E['ontology/effo'])
EPISTEMIC = str(E['ontology/epistemic-evaluation'])


def selected_schema(*roots):
    from scripts.inspect_ontology_modules import inventory, plan
    entries = plan(inventory(ROOT), roots)
    graph = Graph()
    for entry in entries:
        graph.parse(ROOT / entry['path'], format='turtle')
    return entries, graph


def test_e1_foundation_owns_statistical_vocabulary():
    entries, g = selected_schema(FOUNDATION)
    assert all(not any(p in Path(x['path']).parts for p in
                       ('core', 'domains', 'extensions', 'profiles')) for x in entries)
    classes = ('ProbabilitySpace', 'RandomVariable', 'StatisticalDataset',
               'StatisticalInference', 'StatisticalEstimate', 'MathematicalSymbol',
               'ModelSpecification', 'QuantityValue', 'UncertaintyDescription',
               'CausalGraph', 'CausalQuery', 'EvidenceAssessment')
    for name in classes:
        assert (E[name], RDF.type, OWL.Class) in g, name
    for name, domain, range_ in (
        ('inferenceDataset', 'StatisticalInference', 'StatisticalDataset'),
        ('inferenceTarget', 'StatisticalInference', 'MathematicalSymbol'),
        ('estimateProcedure', 'StatisticalEstimate', 'StatisticalInference'),
        ('estimateQuantity', 'StatisticalEstimate', 'QuantityValue'),
        ('symbolScope', 'MathematicalSymbol', 'InformationContent'),
        ('assessmentTarget', 'EvidenceAssessment', 'Entity'),
    ):
        assert (E[name], RDF.type, OWL.ObjectProperty) in g
        assert (E[name], RDFS.domain, E[domain]) in g
        assert (E[name], RDFS.range, E[range_]) in g


def test_e1_finite_probability_profile_is_not_general_probability():
    _, g = selected_schema(FOUNDATION)
    assert (E.FiniteProbabilitySpace, RDFS.subClassOf, E.ProbabilitySpace) in g
    assert (E.FiniteRandomVariable, RDFS.subClassOf, E.RandomVariable) in g
    assert (E.ProbabilitySpace, RDFS.subClassOf, E.FiniteProbabilitySpace) not in g
    assert (E.RandomVariable, RDFS.subClassOf, E.FiniteRandomVariable) not in g
    shapes = Graph().parse(ROOT / 'constraints/inference.ttl', format='turtle')
    assert list(shapes.subjects(SH.targetClass, E.FiniteProbabilitySpace))
    assert not list(shapes.subjects(SH.targetClass, E.ProbabilitySpace))
    # Direct declarations and shape targets only, not a proof of non-entailment.


def test_e1_epistemic_extension_can_be_selected_without_economics():
    entries, g = selected_schema(FOUNDATION, EPISTEMIC)
    assert EPISTEMIC in {x['iri'] for x in entries}
    assert all(not any(p in Path(x['path']).parts for p in ('core', 'domains', 'profiles'))
               for x in entries)
    for name in ('EvidenceBearingAssessment', 'MethodReliabilityAssessment', 'DefeaterAssessment'):
        assert (E[name], RDFS.subClassOf, E.EvidenceAssessment) in g
    assert (E.EvidenceDependenceRecord, RDF.type, OWL.Class) in g
    assert (E.epistemicContext, RDFS.domain, E.EvidenceAssessment) in g
    assert (E.epistemicContext, RDFS.range, E.EpistemicEvaluationContext) in g


def explicit_fixture(topic):
    """Two model scopes, one dataset, two estimates; no asserted true parameter.

    All identifiers are test-local; no new EFFO terms are introduced.
    """
    g = Graph()
    def node(name):
        return F[f'{topic}:{name}']
    dataset = node('dataset')
    g.add((dataset, RDF.type, E.StatisticalDataset))
    source = node('source')
    g.add((source, RDF.type, E.SourceVersion))
    context = node('evaluation')
    g.add((context, RDF.type, E.EpistemicEvaluationContext))
    method = node('review-method')
    g.add((method, RDF.type, E.AssessmentMethod))
    g.add((method, E.methodVersion, Literal('1')))
    expected = []
    for suffix, value, conclusion in [('a', '0.2', E.Supports), ('b', '0.3', E.Challenges)]:
        spec, symbol, proc, estimate, qty, evidence, assessment = (
            node(f'{n}-{suffix}') for n in
            ('spec', 'symbol', 'procedure', 'estimate', 'quantity', 'evidence', 'assessment'))
        for t in [
            (spec, RDF.type, E.ModelSpecification),
            (symbol, RDF.type, E.MathematicalSymbol),
            (symbol, E.symbolScope, spec), (symbol, E.mathematicalSymbolSort, E.RealSort),
            (symbol, E.symbolGlyph, Literal('theta')),
            (proc, RDF.type, E.StatisticalInference),
            (proc, E.inferenceDataset, dataset), (proc, E.inferenceTarget, symbol),
            (proc, E.inferenceMethod, E.PointEstimation),
            (estimate, RDF.type, E.StatisticalEstimate),
            (estimate, E.estimateProcedure, proc), (estimate, E.estimateQuantity, qty),
            (qty, RDF.type, E.QuantityValue), (qty, E.quantityKind, E.Probability),
            (qty, E.quantityUnit, E.PureRatio),
            (qty, E.quantityNumber, Literal(value, datatype=XSD.decimal)),
            (evidence, RDF.type, E.EvidenceItem), (evidence, E.evidenceSource, source),
            (assessment, RDF.type, E.EvidenceAssessment),
            (assessment, RDF.type, E.EvidenceBearingAssessment),
            (assessment, E.assessmentTarget, estimate), (assessment, E.hasEvidence, evidence),
            (assessment, E.assessmentMethod, method), (assessment, E.assessor, node('reviewer')),
            (assessment, E.epistemicContext, context), (assessment, E.assessmentConclusion, conclusion),
        ]:
            g.add(t)
        expected.append((estimate, symbol, spec, Literal(value, datatype=XSD.decimal), conclusion, source))
    g.add((node('dependence'), RDF.type, E.EvidenceDependenceRecord))
    g.add((node('dependence'), E.dependenceBasis, source))
    for suffix in ('a', 'b'):
        g.add((node('dependence'), E.evidenceDependenceMember, node(f'evidence-{suffix}')))
    return g, expected, node


@pytest.mark.parametrize('topic', ['credit-default', 'equipment-failure'])
def test_e1_explicit_fixture_preserves_model_scope_and_evidence(topic):
    g, expected, node = explicit_fixture(topic)
    before = set(g)
    rows = list(g.query('''PREFIX e: <https://w3id.org/effo/>
        SELECT ?estimate ?symbol ?spec ?value ?conclusion ?source WHERE {
          ?estimate a e:StatisticalEstimate ; e:estimateProcedure ?proc ;
                    e:estimateQuantity/e:quantityNumber ?value .
          ?proc e:inferenceTarget ?symbol ; e:inferenceDataset ?dataset .
          ?symbol e:symbolScope ?spec .
          ?assessment e:assessmentTarget ?estimate ; e:assessmentConclusion ?conclusion ;
                      e:hasEvidence/e:evidenceSource ?source .
        }'''))
    assert Counter(map(tuple, rows)) == Counter(expected)
    assert set(g.objects(node('dependence'), E.evidenceDependenceMember)) == {
        node('evidence-a'), node('evidence-b')}
    assert set(g.objects(node('dependence'), E.dependenceBasis)) == {node('source')}
    assert not list(g.triples((None, OWL.sameAs, None)))
    assert not list(g.triples((None, RDF.type, E.AssertionRecord)))
    assert set(g) == before
    # These are explicit RDF retrieval/non-mutation checks, not logical
    # non-entailment, empirical verification or a test of estimator validity.
