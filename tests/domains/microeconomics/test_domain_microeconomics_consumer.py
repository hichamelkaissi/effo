"""Phase 3.2c: conditional consumer theory, source traceability, exact numerics.

When pySHACL is installed (as pinned in CI), tests execute real SHACL/SPARQL.
Otherwise a bounded RDFLib fallback executes all of this increment's cardinality,
class, datatype, enumeration and SPARQL constraints; this is NOT SHACL certification.
"""
import importlib.util
from fractions import Fraction
from math import isqrt
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, XSD
from rdflib.namespace import SH
from rdflib.term import URIRef, Variable

from scripts.check_consumer_theory_profile import check

ROOT = Path(__file__).resolve().parents[3]
E = Namespace('https://w3id.org/effo/')
F = Namespace('https://w3id.org/effo/fixture/domains/micro/consumer/')
ONTOLOGY = ROOT / 'ontology/domains/microeconomics/microeconomics-consumer.ttl'
SHAPES = ROOT / 'constraints/domains/microeconomics/microeconomics-consumer.ttl'
POSITIVE = ROOT / 'tests/fixtures/domains/microeconomics_consumer_positive.ttl'
BASE_SHAPES = [
    ROOT / 'constraints/domains/microeconomics/microeconomics.ttl',
    ROOT / 'constraints/domains/microeconomics/microeconomics-theory.ttl',
    ROOT / 'constraints/extensions/epistemology/epistemic-evaluation.ttl',
]
HAS_PYSHACL = importlib.util.find_spec('pyshacl') is not None


def graph(path):
    return Graph().parse(path, format='turtle')


def profile_shapes():
    shapes = graph(SHAPES)
    for path in BASE_SHAPES:
        shapes += graph(path)
    return shapes


def bounded_profile(data, shapes):
    """Bounded local fallback, never advertised as a pySHACL pass."""
    # A named predicate's expected classes may be subclass declarations in the
    # fixed published files. Never accept instance-supplied schema amendments.
    ontology = graph(ONTOLOGY)
    for path in ['ontology/domains/microeconomics/microeconomics-theory.ttl',
                 'ontology/domains/microeconomics/microeconomics.ttl']:
        ontology += graph(ROOT / path)
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        target = shapes.value(shape, SH.targetClass)
        if target is None:
            continue
        instances = list(data.subjects(RDF.type, target))
        for subject in instances:
            if shapes.value(shape, SH.nodeKind) == SH.IRI and not isinstance(subject, URIRef):
                return False
            for constraint in shapes.objects(shape, SH.property):
                predicate = shapes.value(constraint, SH.path)
                vals = list(set(data.objects(subject, predicate)))
                minimum = int(shapes.value(constraint, SH.minCount, default=Literal(0)))
                maximum = shapes.value(constraint, SH.maxCount)
                if len(vals) < minimum or (maximum is not None and len(vals) > int(maximum)):
                    return False
                allowed_type = shapes.value(constraint, SH.datatype)
                expected_class = shapes.value(constraint, SH['class'])
                if expected_class is not None:
                    descendants = set(ontology.transitive_subjects(RDFS.subClassOf, expected_class))
                    descendants.add(expected_class)
                permitted = shapes.value(constraint, SH['in'])
                allowed = set()
                while permitted is not None and permitted != RDF.nil:
                    allowed.add(shapes.value(permitted, RDF.first))
                    permitted = shapes.value(permitted, RDF.rest)
                for value in vals:
                    if allowed_type is not None and (not isinstance(value, Literal) or value.datatype != allowed_type):
                        return False
                    if expected_class is not None and not any((value, RDF.type, c) in data for c in descendants):
                        return False
                    if permitted is not None and value not in allowed:
                        return False
            for constraint in shapes.objects(shape, SH.sparql):
                query = str(shapes.value(constraint, SH.select))
                if list(data.query(query, initBindings={Variable('this'): subject})):
                    return False
    return True


def conforms(data, *, full=True):
    shapes = profile_shapes() if full else graph(SHAPES)
    if HAS_PYSHACL:
        from pyshacl import validate
        accepted, report, diagnostic = validate(
            data_graph=data, shacl_graph=shapes, inference='none',
            advanced=True, abort_on_first=False, allow_warnings=False,
        )
        return bool(accepted)
    return bounded_profile(data, shapes)


def modified(*triples_remove, add=()):
    data = graph(POSITIVE)
    for triple in triples_remove:
        data.remove(triple)
    for triple in add:
        data.add(triple)
    return data


def test_new_ontology_imports_epistemic_profile_without_changing_old_profile():
    assert check() == 19
    g = graph(ONTOLOGY)
    onto = E['ontology/domains/microeconomics-consumer']
    assert (onto, OWL.imports, E['ontology/domains/effo-integrated-epistemic']) in g
    for cls in [E.ConsumerUtilityMaximisation, E.ConsumerExpenditureMinimisation,
                E.MarshallianDemandSpecification, E.HicksianDemandSpecification,
                E.IndirectUtilitySpecification, E.ExpenditureFunctionSpecification,
                E.SlutskyDecompositionSpecification, E.ConsumerTheoryRule,
                E.ConsumerRuleApplication, E.ConsumerParameterSpecification]:
        assert (cls, RDF.type, OWL.Class) in g
    assert (E.ConsumerUtilityMaximisation, RDFS.subClassOf, E.OptimisationProblemDescription) in g
    assert (E.MarshallianDemandSpecification, RDFS.subClassOf, E.DemandCorrespondenceDescription) in g
    assert (E.HicksianDemandSpecification, RDFS.subClassOf, E.DemandCorrespondenceDescription) in g


def test_no_unconditional_rationality_or_truth_axioms():
    g = graph(ONTOLOGY)
    assert not list(g.triples((None, OWL.equivalentClass, None)))
    assert not list(g.triples((None, OWL.equivalentProperty, None)))
    assert not list(g.triples((E.PreferenceRelationRecord, RDFS.subClassOf, E.ConsumerUtilityMaximisation)))
    assert not list(g.triples((E.ConsumerRuleApplication, RDFS.subClassOf, E.Proposition)))
    assert (E.ConsumerRuleApplication, OWL.disjointWith, E.ObservedChoiceRecord) in g


def test_positive_fixtures_satisfy_entire_domain_constraint_stack():
    assert conforms(graph(POSITIVE))


def test_two_models_disagree_without_theorem_or_observation_inference():
    data = graph(POSITIVE)
    assert data.value(F.assumeRegular, E.assessedProposition) == data.value(F.rejectRegular, E.assessedProposition)
    assert data.value(F.assumeRegular, E.assumptionDisposition) != data.value(F.rejectRegular, E.assumptionDisposition)
    assert data.value(F.standardApplication, E.premiseApplicabilityStatus) == Literal('assumptions-satisfied', datatype=XSD.string)
    assert data.value(F.relaxedApplication, E.premiseApplicabilityStatus) == Literal('assumptions-violated', datatype=XSD.string)
    assert not list(data.subjects(RDF.type, E.ObservedChoiceRecord))
    assert conforms(data)


def test_missing_mandatory_rule_assessment_rejected():
    assert not conforms(modified((F.standardApplication, E.ruleApplicationPremiseAssessment, F.assumeMatching)))


def test_new_rule_premise_without_assessment_rejected():
    data = modified(add=[(F.rule, E.consumerRuleRequires, F.indirectClaim)])
    assert not conforms(data)


def test_rejected_assumption_cannot_be_labelled_satisfied():
    data = modified((F.assumeRegular, E.assumptionDisposition, Literal('adopted',datatype=XSD.string)),
                    add=[(F.assumeRegular, E.assumptionDisposition, Literal('rejected', datatype=XSD.string))])
    assert not conforms(data)


def test_conflicting_evaluations_block_satisfied_label():
    data = modified(add=[
        (F.conflicting, RDF.type, E.AssumptionAssessment),
        (F.conflicting, E.modelAssumptionAssessment, F.standard),
        (F.conflicting, E.assessedProposition, F.regularDemand),
        (F.conflicting, E.assessmentSource, F.source),
        (F.conflicting, E.assumptionDisposition, Literal('rejected', datatype=XSD.string)),
        (F.standardApplication, E.ruleApplicationPremiseAssessment, F.conflicting),
    ])
    assert not conforms(data)


def test_cross_model_assumption_assessment_rejected():
    data = modified((F.assumeMatching, E.modelAssumptionAssessment, F.standard),
                    add=[(F.assumeMatching, E.modelAssumptionAssessment, F.relaxed)])
    assert not conforms(data)


def test_missing_rule_required_premises_rejected():
    data = modified(
        (F.rule, E.consumerRuleRequires, F.strictPrices),
        (F.rule, E.consumerRuleRequires, F.regularDemand),
        (F.rule, E.consumerRuleRequires, F.matchingTargets),
    )
    assert not conforms(data)


def test_inconsistent_rule_conclusion_rejected():
    data = modified((F.standardApplication, E.ruleApplicationCandidateConclusion, F.slutskyIdentity),
                    add=[(F.standardApplication, E.ruleApplicationCandidateConclusion, F.uncompensatedClaim)])
    assert not conforms(data)


def test_cross_model_hicksian_optimisation_rejected():
    data = modified((F.expenditureMin, E.optimisationModel, F.standard),
                    add=[(F.expenditureMin, E.optimisationModel, F.relaxed)])
    assert not conforms(data)


def test_cross_model_marshallian_demand_rejected():
    data = modified((F.marshallian, E.demandModel, F.standard),
                    add=[(F.marshallian, E.demandModel, F.relaxed)])
    assert not conforms(data)


def test_incorrect_choice_link_rejected():
    data = modified((F.marshallian, E.demandProblem, F.choice),
                    add=[(F.marshallian, E.demandProblem, F.anotherChoice)])
    assert not conforms(data)


def test_cross_model_indirect_utility_rejected():
    data = modified((F.indirect, E.indirectUtilityModel, F.standard),
                    add=[(F.indirect, E.indirectUtilityModel, F.relaxed)])
    assert not conforms(data)


def test_cross_model_slutsky_relation_rejected():
    data = modified((F.slutsky, E.slutskyModel, F.standard),
                    add=[(F.slutsky, E.slutskyModel, F.relaxed)])
    assert not conforms(data)


def test_wrong_epistemic_context_rejected():
    data = modified((F.standardApplication, E.ruleApplicationAssessmentContext, F.standardContext),
                    add=[(F.standardApplication, E.ruleApplicationAssessmentContext, F.relaxedContext)])
    assert not conforms(data)


def test_violated_requires_explicit_rejection():
    data = modified((F.rejectRegular, E.assumptionDisposition, Literal('rejected',datatype=XSD.string)),
                    add=[(F.rejectRegular, E.assumptionDisposition, Literal('undecided', datatype=XSD.string))])
    assert not conforms(data)


def test_undetermined_status_is_allowed_without_ascribing_truth():
    data = modified((F.relaxedApplication, E.premiseApplicabilityStatus, Literal('assumptions-violated',datatype=XSD.string)),
                    add=[(F.relaxedApplication, E.premiseApplicabilityStatus, Literal('unresolved', datatype=XSD.string))])
    assert conforms(data)


def test_invented_applicability_status_rejected():
    data = modified((F.standardApplication, E.premiseApplicabilityStatus, Literal('assumptions-satisfied',datatype=XSD.string)),
                    add=[(F.standardApplication, E.premiseApplicabilityStatus, Literal('proven-true', datatype=XSD.string))])
    assert not conforms(data)


def test_book_source_and_formula_are_attached_to_the_rule():
    data = graph(POSITIVE)
    assert data.value(F.rule, E.consumerRuleSource) == F.source
    assert data.value(F.rule, E.consumerRuleFormula) == F.notationSlutsky
    assert data.value(F.parameters, E.consumerParameterModel) == F.standard
    assert (F.slutsky, E.slutskyClaim, F.slutskyIdentity) in data


def test_exact_cobb_douglas_half_share_example_and_slutsky_identity():
    """One exactly solvable calibration; NOT a universal theorem verifier.

    u(x1,x2)=sqrt(x1*x2), p=(2,8), m=80, interior positive solution.
    Verify x, h, v, e and all four Slutsky derivative identities in Q.
    """
    p1,p2,m = (Fraction(2),Fraction(8),Fraction(80))
    x1,x2 = m/(2*p1), m/(2*p2)
    assert (x1,x2) == (20,5)
    u_squared = x1*x2
    assert u_squared == 100
    u = Fraction(isqrt(u_squared.numerator),isqrt(u_squared.denominator))
    assert u == 10
    e = 2*u*Fraction(isqrt((p1*p2).numerator),isqrt((p1*p2).denominator))
    assert e == m
    h1, h2 = e/(2*p1), e/(2*p2)
    assert (h1,h2) == (x1,x2)
    prices = (p1,p2)
    quantities = (x1,x2)
    for i in range(2):
        for j in range(2):
            pi,pj = prices[i],prices[j]
            dx_dp = -m/(2*pi*pi) if i == j else Fraction(0)
            dh_dp = -m/(4*pi*pi) if i == j else m/(4*pi*pj)
            dx_dm = Fraction(1,2)/pi
            assert dx_dp == dh_dp - quantities[j]*dx_dm


def test_boundary_of_numeric_example_is_not_a_universal_constraint():
    """The exact calibration has positive prices; a different model is not forced to."""
    data = graph(POSITIVE)
    assert data.value(F.relaxedPrices,E.assumptionDisposition)==Literal('undecided', datatype=XSD.string)
    assert conforms(data)


def test_consumer_term_registry_matches_declared_vocabulary():
    import json
    registry = json.loads((ROOT/'registry/domains/microeconomics/microeconomics-consumer.json').read_text())
    g = graph(ONTOLOGY)
    terms = set().union(*(set(g.subjects(RDF.type,k)) for k in
                        [OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty]))
    assert registry['term_count'] == len(registry['terms']) == len(terms) == 34
    assert {URIRef(row['iri']) for row in registry['terms']} == terms
    for row in registry['terms']:
        term=URIRef(row['iri'])
        assert (term,RDF.type,URIRef(row['type'])) in g
        assert row['label'] in {str(v) for v in g.objects(term,RDFS.label)}
        assert row['definition'] in {str(v) for v in g.objects(term,RDFS.comment)}
