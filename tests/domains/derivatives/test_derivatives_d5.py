"""D5: model-dependent valuation and cross-domain epistemic competencies.

Instance graphs are synthetic. RDF entailments, explicit SPARQL matches and
opt-in SHACL review are separately tested. Absence of a triple in an ABox is
NOT proof of absence in the world. A model comparison is not a truth verdict.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from rdflib import BNode, Graph, Literal, Namespace, URIRef, Variable
from rdflib.namespace import OWL, RDF, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:derivatives:d5:finance:')
U = Namespace('urn:effo:derivatives:d5:unseen:')
R = Namespace('urn:effo:derivatives:d5:review:')
MODULE = Path('ontology/domains/derivatives/valuation-model-comparison.ttl')
SHAPES = Path('constraints/domains/derivatives/valuation-model-review.ttl')
FINANCE = Path('tests/fixtures/domains/derivatives/d5_competing_derivative_valuations.ttl')
UNSEEN = Path('tests/fixtures/domains/derivatives/d5_unseen_competing_models.ttl')
SPEC = Path('docs/specifications/domains/derivatives-d5-competencies.json')
REUSED_SCHEMA = (
    Path('ontology/foundations/context.ttl'),
    Path('ontology/core/value-money.ttl'),
    Path('ontology/domains/asset-pricing/asset-pricing-payoffs.ttl'),
    Path('ontology/extensions/epistemology/epistemic-evaluation.ttl'),
)


def parse(path: Path) -> Graph:
    return Graph().parse(ROOT / path, format='turtle')


def copy(g: Graph) -> Graph:
    result = Graph()
    result += g
    return result


@pytest.fixture(scope='module')
def ontology() -> Graph:
    return parse(MODULE)


@pytest.fixture(scope='module')
def shapes() -> Graph:
    return parse(SHAPES)


@pytest.fixture(scope='module')
def finance() -> Graph:
    return parse(FINANCE)


@pytest.fixture(scope='module')
def unseen() -> Graph:
    return parse(UNSEEN)


@pytest.fixture(scope='module')
def spec() -> dict:
    return json.loads((ROOT / SPEC).read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def schema() -> Graph:
    result = Graph()
    for p in REUSED_SCHEMA:
        result += parse(p)
    return result


def bounded_rdfs_types(schema: Graph, data: Graph) -> set[tuple]:
    """Only RDFS domain, range and subclass inferences; not a full OWL reasoner."""
    types = set(data.subject_objects(RDF.type))
    parents = {}
    for child, ancestor in schema.subject_objects(RDFS.subClassOf):
        parents.setdefault(child, set()).add(ancestor)
    for s, p, o in data:
        for cls in schema.objects(p, RDFS.domain):
            types.add((s, cls))
        if isinstance(o, (URIRef, BNode)):
            for cls in schema.objects(p, RDFS.range):
                types.add((o, cls))
    todo = list(types)
    while todo:
        s, cls = todo.pop()
        for ancestor in parents.get(cls, ()):
            if (s, ancestor) not in types:
                types.add((s, ancestor))
                todo.append((s, ancestor))
    return types


def shacl_sparql_violations(graph: Graph, shapes: Graph, review: URIRef) -> list[int]:
    """Run the actual embedded SHACL SELECT queries using RDFLib, no SHACL runtime.

    This tests *SPARQL constraint logic* only; full SHACL is separately tested.
    """
    shape = R.ModelValuationReviewShape
    errors = []
    for index, constraint in enumerate(shapes.objects(shape, SH.sparql), 1):
        queries = list(shapes.objects(constraint, SH.select))
        assert len(queries) == 1
        found = list(graph.query(str(queries[0]), initBindings={Variable('this'): review}))
        if found:
            errors.append(index)
    return errors


def full_review_graph(graph: Graph) -> Graph:
    return copy(graph)


def exact_pair(graph: Graph, rev: URIRef) -> set[tuple]:
    q = '''PREFIX e: <https://w3id.org/effo/>
PREFIX r: <urn:effo:derivatives:d5:review:>
SELECT ?comparison ?first ?second WHERE {
  VALUES ?review { %s }
  ?review r:reviewComparison ?comparison ; r:reviewBaselineValuation ?first ;
    r:reviewTargetValuation ?second ; r:reviewPayoff ?payoff ;
    r:reviewSubject ?subject ; r:reviewContext ?context ;
    r:reviewBasis ?basis ; r:reviewTime ?time .
  ?comparison e:comparisonBaseline ?m1 ; e:comparisonTarget ?m2 .
  ?first e:valuationSpecification ?m1 ; e:valuationPayoff ?payoff ;
    e:valueSubject ?subject ; e:valueContext ?context ;
    e:valueBasis ?basis ; e:valueTime ?time .
  ?second e:valuationSpecification ?m2 ; e:valuationPayoff ?payoff ;
    e:valueSubject ?subject ; e:valueContext ?context ;
    e:valueBasis ?basis ; e:valueTime ?time .
  FILTER(?first != ?second && ?m1 != ?m2)
}''' % ('<' + str(rev) + '>')
    return {tuple(row) for row in graph.query(q)}


def test_d5_contract_and_reference_basis(spec):
    assert spec['stage'] == 'D5' and spec['workstream'] == 'derivatives'
    assert spec['new_canonical_vocabulary'] == {'classes': [], 'object_properties': [], 'datatype_properties': [], 'named_individuals': []}
    assert len(spec['competency_questions']) >= 18
    assert len({x['id'] for x in spec['competency_questions']}) == len(spec['competency_questions'])
    joined = ' '.join(spec['reference_basis'])
    for author in ('Nagel', 'Godfrey-Smith', 'Hull', 'McDonald', 'Mazzoni', 'Ross'):
        assert author in joined
    assert all(x['question'] and x['epistemic_boundary'] for x in spec['competency_questions'])


def test_no_new_canonical_terms_and_no_global_restrictions(ontology):
    assert len(set(ontology.subjects(RDF.type, OWL.Ontology))) == 1
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.NamedIndividual):
        assert not list(ontology.subjects(RDF.type, kind))
    for p in (OWL.equivalentClass, OWL.disjointWith, OWL.cardinality, OWL.minCardinality,
              OWL.maxCardinality, OWL.propertyChainAxiom, OWL.sameAs, OWL.oneOf):
        assert not list(ontology.triples((None, p, None)))


def test_opt_in_import_composition(ontology):
    o = E['ontology/domains/derivatives/valuation-model-comparison']
    assert (o, RDF.type, OWL.Ontology) in ontology
    assert set(ontology.objects(o, OWL.imports)) == {
        E['ontology/domains/asset-pricing-payoffs'], E['ontology/domains/statistical-inference'],
        E['ontology/epistemic-evaluation']}
    assert not list(ontology.triples((None, OWL.imports, E['ontology/domains/derivatives/swaps-multiperiod-performance'])))


def test_shapes_only_target_explicit_review(shapes):
    assert set(shapes.subjects(RDF.type, SH.NodeShape)) == {R.ModelValuationReviewShape}
    assert set(shapes.objects(R.ModelValuationReviewShape, SH.targetClass)) == {R.ModelValuationReview}
    assert len(list(shapes.objects(R.ModelValuationReviewShape, SH.sparql))) == 3
    assert len(list(shapes.objects(R.ModelValuationReviewShape, SH.property))) == 10
    assert not list(shapes.triples((None, SH.targetClass, E.ValuationRecord)))
    assert not list(shapes.triples((None, SH.closed, None)))


@pytest.mark.parametrize('graph_name,review,expected', [
    ('finance', F.reviewSubmission, (F.comparison, F.curveValue, F.scenarioValue)),
    ('unseen', U.reviewSubmission, (U.comparison, U.baselineCost, U.revisedCost)),
])
def test_exact_comparable_pair(request, graph_name, review, expected):
    data = request.getfixturevalue(graph_name)
    assert expected in exact_pair(data, review)


@pytest.mark.parametrize('graph_name,review', [('finance', F.reviewSubmission), ('unseen', U.reviewSubmission)])
def test_positive_embedded_sparql_checks(request, shapes, graph_name, review):
    assert shacl_sparql_violations(request.getfixturevalue(graph_name), shapes, review) == []


@pytest.mark.parametrize('subject,kind', [
    (F.curveValue, E.MonetaryValueRecord),
    (F.scenarioValue, E.EconomicValueRecord),
    (F.comparison, E.InformationContent),
    (F.swapPayoff, E.InformationContent),
    (F.uncertaintyA, E.InformationContent),
    (F.marketQuote, E.PriceRecord),
])
def test_real_rdfs_inference(schema, finance, subject, kind):
    assert (subject, kind) in bounded_rdfs_types(schema, finance)


def test_sparse_rdfs_domain_range_entailment(schema):
    data = Graph()
    data.add((F.untypedValuation, E.valuationSpecification, F.untypedModel))
    data.add((F.untypedValuation, E.valuationPayoff, F.untypedPayoff))
    inferred = bounded_rdfs_types(schema, data)
    assert (F.untypedValuation, E.ValuationRecord) in inferred
    assert (F.untypedValuation, E.MonetaryValueRecord) in inferred
    assert (F.untypedModel, E.ModelSpecification) in inferred
    assert (F.untypedPayoff, E.PayoffSpecification) in inferred
    assert (F.untypedPayoff, E.InformationContent) in inferred
    assert (F.untypedValuation, E.TransactionPriceRecord) not in inferred
    assert (F.untypedValuation, E.PaymentActivity) not in inferred


def test_distinct_model_outputs_and_assumptions(finance):
    assert (F.curveValue, E.valuationSpecification, F.curveModel) in finance
    assert (F.scenarioValue, E.valuationSpecification, F.scenarioModel) in finance
    assert (F.curveValueAmount, E.quantityNumber, None) in finance
    assert (F.assumptionUseA, E.roleContext, F.curveModel) in finance
    assert (F.assumptionUseB, E.roleContext, F.scenarioModel) in finance
    assert F.curveModel != F.scenarioModel


def test_model_amounts_can_differ_without_selecting_a_true_model(finance):
    first = next(finance.objects(F.curveValueAmount, E.quantityNumber))
    second = next(finance.objects(F.scenarioValueAmount, E.quantityNumber))
    assert first != second
    assert {str(first), str(second)} == {'105.00', '97.00'}


def test_equal_estimates_do_not_identify_models(finance, shapes):
    # Price equality is not a sufficient reason to identify scientific models.
    revised = copy(finance)
    for old in list(revised.objects(F.scenarioValueAmount, E.quantityNumber)):
        revised.remove((F.scenarioValueAmount, E.quantityNumber, old))
    revised.add((F.scenarioValueAmount, E.quantityNumber, Literal('105.00', datatype=XSD.decimal)))
    assert shacl_sparql_violations(revised, shapes, F.reviewSubmission) == []
    assert F.curveModel != F.scenarioModel


def test_uncertainty_has_method_target_and_source(finance):
    assert (F.uncertaintyA, E.uncertaintyTarget, F.curveValue) in finance
    assert (F.uncertaintyA, E.uncertaintyMethod, F.curveMethod) in finance
    assert (F.uncertaintyA, E.uncertaintyDescriptionSource, F.modelMemo) in finance
    assert (F.uncertaintyB, E.uncertaintyTarget, F.scenarioValue) in finance
    assert (F.uncertaintyB, E.uncertaintyDescriptionSource, F.independentStudy) in finance


def test_competing_assessments_and_defeater_coexist(finance):
    assert (F.review, E.assessmentTarget, F.comparison) in finance
    assert (F.challenge, E.assessmentTarget, F.comparison) in finance
    assert (F.defeater, E.defeaterTargetAssessment, F.review) in finance
    assert (F.review, E.assessmentConclusion, F.reviewConclusion) in finance
    assert (F.challenge, E.assessmentConclusion, F.challengeConclusion) in finance
    assert F.reviewConclusion != F.challengeConclusion


def test_quotes_are_not_valuations_or_executions(schema, finance):
    closure = bounded_rdfs_types(schema, finance)
    assert (F.marketQuote, E.PriceRecord) in closure
    for forbidden in (E.TransactionPriceRecord, E.ValuationRecord, E.PaymentActivity):
        assert (F.marketQuote, forbidden) not in closure
    assert not list(finance.subjects(RDF.type, E.PaymentActivity))
    assert not list(finance.triples((None, E.cashFlowRelatedPayment, None)))


def test_nonfinancial_transfer_without_new_industry_taxonomy(schema, unseen):
    closure = bounded_rdfs_types(schema, unseen)
    assert (U.restorationPayoff, E.InformationContent) in closure
    assert (U.baselineCost, E.MonetaryValueRecord) in closure
    assert (U.comparison, E.InformationContent) in closure
    assert (U.restorationProgramme, E.FinancialInstrument) not in closure
    assert (U.restorationProgramme, E.DerivativeInstrument) not in closure


def test_adversarial_wrong_model_pair_caught(finance, shapes):
    corrupt = copy(finance)
    corrupt.remove((F.scenarioValue, E.valuationSpecification, F.scenarioModel))
    corrupt.add((F.scenarioValue, E.valuationSpecification, F.curveModel))
    assert exact_pair(corrupt, F.reviewSubmission) == set()
    assert 1 in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)


def test_adversarial_wrong_payoff_caught(finance, shapes):
    corrupt = copy(finance)
    corrupt.remove((F.scenarioValue, E.valuationPayoff, F.swapPayoff))
    corrupt.add((F.scenarioValue, E.valuationPayoff, F.otherPayoff))
    assert 1 in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)


def test_adversarial_wrong_context_caught(finance, shapes):
    corrupt = copy(finance)
    corrupt.remove((F.scenarioValue, E.valueContext, F.pricingContext))
    corrupt.add((F.scenarioValue, E.valueContext, F.anotherContext))
    assert 1 in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)


def test_adversarial_wrong_time_caught(finance, shapes):
    corrupt = copy(finance)
    corrupt.remove((F.scenarioValue, E.valueTime, F.asOf))
    corrupt.add((F.scenarioValue, E.valueTime, F.otherTime))
    assert 1 in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)


def test_adversarial_wrong_basis_caught(finance, shapes):
    corrupt = copy(finance)
    corrupt.remove((F.scenarioValue, E.valueBasis, F.commonBasis))
    corrupt.add((F.scenarioValue, E.valueBasis, F.alternativeBasis))
    assert 1 in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)


def test_adversarial_source_mismatch_caught(finance, shapes):
    corrupt = copy(finance)
    corrupt.remove((F.comparisonProvenance, E.sourceVersion, F.modelMemo))
    corrupt.add((F.comparisonProvenance, E.sourceVersion, F.independentStudy))
    assert 2 in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)
    assert 1 not in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)


def test_adversarial_wrong_evidence_target_caught(finance, shapes):
    corrupt = copy(finance)
    corrupt.remove((F.review, E.assessmentTarget, F.comparison))
    corrupt.add((F.review, E.assessmentTarget, F.unrelatedModel))
    assert 3 in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)


def test_adversarial_evidence_lost_caught(finance, shapes):
    corrupt = copy(finance)
    corrupt.remove((F.reviewEvidence, E.evidenceSource, F.independentStudy))
    assert 3 in shacl_sparql_violations(corrupt, shapes, F.reviewSubmission)


def test_unseen_adversarial_cross_model_caught(unseen, shapes):
    corrupt = copy(unseen)
    corrupt.remove((U.revisedCost, E.valuationSpecification, U.revisedModel))
    corrupt.add((U.revisedCost, E.valuationSpecification, U.baselineModel))
    assert 1 in shacl_sparql_violations(corrupt, shapes, U.reviewSubmission)


def test_unreviewed_valuation_is_not_forced_to_be_complete(finance, shapes):
    # Values and assumptions can be incomplete. Only opted-in reviews are checked.
    assert (F.unmatchedValue, RDF.type, E.ValuationRecord) in finance
    assert F.unmatchedValue not in set(finance.subjects(RDF.type, R.ModelValuationReview))
    assert shacl_sparql_violations(finance, shapes, F.reviewSubmission) == []


def test_optional_pyshacl_positive(shapes, finance, unseen, schema):
    pyshacl = pytest.importorskip('pyshacl')
    for graph in (finance, unseen):
        conforms, _, report = pyshacl.validate(
            graph, shacl_graph=shapes, ont_graph=schema, inference='rdfs', advanced=True)
        assert conforms, report


def test_optional_pyshacl_corrupt_graph(shapes, finance, schema):
    pyshacl = pytest.importorskip('pyshacl')
    corrupt = copy(finance)
    corrupt.remove((F.scenarioValue, E.valueBasis, F.commonBasis))
    corrupt.add((F.scenarioValue, E.valueBasis, F.alternativeBasis))
    conforms, _, _ = pyshacl.validate(
        corrupt, shacl_graph=shapes, ont_graph=schema, inference='rdfs', advanced=True)
    assert not conforms
