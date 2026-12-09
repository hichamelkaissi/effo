"""Phase 3.8 epistemic game theory and information structures adversarial tests."""
from pathlib import Path
import importlib.util
import pytest
from rdflib import Graph, Namespace, RDF, OWL, RDFS, Literal, XSD
from rdflib.namespace import SH
from rdflib.term import Variable
from scripts.check_epistemic_game_information_profiles import check

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('https://w3id.org/effo/fixture/domains/game-theory/')
T = Namespace('https://w3id.org/effo/fixture/domains/epistemic-information/')
SHAPES = [ROOT / 'constraints/domains/game-theory/epistemic-game-theory.ttl', ROOT / 'constraints/domains/game-theory/game-information-structures.ttl']
HAS_PYSHACL = importlib.util.find_spec('pyshacl') is not None

def graph(path):
    return Graph().parse(path, format='turtle')

def fixture():
    g = graph(ROOT / 'tests/fixtures/domains/game_theory_positive.ttl')
    g.parse(ROOT / 'tests/fixtures/domains/epistemic_game_information_positive.ttl', format='turtle')
    return g

def conforms(data):
    shapes = Graph()
    for path in SHAPES:
        shapes.parse(path, format='turtle')
    if HAS_PYSHACL:
        from pyshacl import validate
        valid, _, _ = validate(data_graph=data, shacl_graph=shapes, inference='none', advanced=True)
        return bool(valid)
    # A local RDFlib fallback covering all SHACL constructs authored in these two modules.
    # This is NOT equivalent to a full pySHACL implementation.
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        target = shapes.value(shape, SH.targetClass)
        if target is None:
            continue
        for subject in data.subjects(RDF.type, target):
            for spec in shapes.objects(shape, SH.property):
                path = shapes.value(spec, SH.path)
                values = set(data.objects(subject, path))
                low = int(shapes.value(spec, SH.minCount, default=Literal(0)))
                upper = shapes.value(spec, SH.maxCount)
                if len(values) < low or (upper is not None and len(values) > int(upper)):
                    return False
                klass, dtype = shapes.value(spec, SH['class']), shapes.value(spec, SH.datatype)
                permitted, lst = set(), shapes.value(spec, SH['in'])
                while lst is not None and lst != RDF.nil:
                    permitted.add(shapes.value(lst, RDF.first))
                    lst = shapes.value(lst, RDF.rest)
                for value in values:
                    if klass is not None and (value, RDF.type, klass) not in data:
                        return False
                    if dtype is not None and getattr(value, 'datatype', None) != dtype:
                        return False
                    if shapes.value(spec, SH['in']) is not None and value not in permitted:
                        return False
            for rule in shapes.objects(shape, SH.sparql):
                q = str(shapes.value(rule, SH.select))
                if list(data.query('PREFIX e: <https://w3id.org/effo/>\n' + q, initBindings={Variable('this'): subject})):
                    return False
    return True

def test_closure():
    assert check() == [(25, 53), (26, 44)]

def test_positive():
    assert conforms(fixture())

def test_terms_documented():
    for filename in ('epistemic-game-theory.ttl', 'game-information-structures.ttl'):
        g = graph(ROOT / 'ontology/domains/game-theory' / filename)
        assert all(g.value(term, RDFS.label) and g.value(term, RDFS.comment)
                   for klass in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
                   for term in g.subjects(RDF.type, klass))

def test_no_epistemic_shortcuts():
    ontology = Graph()
    for f in ('epistemic-game-theory.ttl', 'game-information-structures.ttl'):
        ontology.parse(ROOT / 'ontology/domains/game-theory' / f, format='turtle')
    for left, right in ((E.EveryoneKnowsAttribution, E.CommonKnowledgeAttribution),
                        (E.AgentBeliefOperatorAttribution, E.AgentKnowledgeAttribution),
                        (E.GamePublicSignal, E.CommonKnowledgeAttribution),
                        (E.GamePosteriorBelief, E.EpistemicVerificationAssessment)):
        assert (left, RDFS.subClassOf, right) not in ontology

@pytest.mark.parametrize('subject,predicate', [
    (T.knowledge, E.egtEpistemicHolder), (T.knowledge, E.egtEpistemicAccessibility),
    (T.belief, E.egtBeliefContent), (T.nested, E.egtNestedAbout),
    (T.nested, E.egtNestingDepth), (T.everyone, E.egtGroupParticipant),
    (T.common, E.egtCommonContent), (T.prior, E.egtPriorClaim),
    (T.epistemicApplication, E.egtApplicationRule),
    (T['partition'], E.gisPartitionAgent), (T.privateSignal, E.gisSignalAudience),
    (T.publicSignal, E.gisSignalAudience), (T.observation, E.gisObservationSignal),
    (T.posterior, E.gisPosteriorHolder), (T.update, E.gisUpdatePrior),
    (T.update, E.gisUpdateObservation), (T.update, E.gisUpdatePosterior),
    (T.update, E.gisUpdateRule), (T.disclosure, E.gisDisclosureSignal),
    (T.informationApplication, E.gisApplicationAssessment)
])
def test_required(subject, predicate):
    g = fixture()
    g.remove((subject, predicate, None))
    assert not conforms(g)

@pytest.mark.parametrize('subject,predicate', [
    (T.knowledge, E.egtEpistemicModel),
    (T.accessibility, E.egtAccessibilityModel),
    (T.belief, E.egtBeliefModel),
    (T.nested, E.egtNestedModel),
    (T.common, E.egtCommonModel),
    (T.prior, E.egtPriorModel),
    (T['partition'], E.gisPartitionModel),
    (T.privateSignal, E.gisSignalModel),
    (T.observation, E.gisObservationModel),
    (T.posterior, E.gisPosteriorModel),
    (T.update, E.gisUpdateModel)
])
def test_cross_model(subject, predicate):
    g = fixture()
    g.set((subject, predicate, F.alternativeModel))
    assert not conforms(g)

@pytest.mark.parametrize('subject,predicate', [
    (T.epistemicApplication, E.egtApplicationAssessment),
    (T.informationApplication, E.gisApplicationAssessment)
])
def test_unaccounted_premise(subject, predicate):
    g = fixture()
    g.remove((subject, predicate, None))
    assert not conforms(g)

@pytest.mark.parametrize('rule,premise,app,status,assessment', [
    (T.epistemicRule, E.egtRulePremise, T.epistemicApplication, E.egtApplicationStatus, E.egtApplicationAssessment),
    (T.informationRule, E.gisRulePremise, T.informationApplication, E.gisApplicationStatus, E.gisApplicationAssessment)
])
def test_missing_registered_premise(rule,premise,app,status,assessment):
    g = fixture()
    g.add((rule, premise, T.secondPremise))
    assert not conforms(g)
    g.set((app, status, Literal('unresolved', datatype=XSD.string)))
    assert conforms(g)
    g.add((T.extraAssessment, RDF.type, E.AssumptionAssessment))
    g.add((T.extraAssessment, E.modelAssumptionAssessment, F.model))
    g.add((T.extraAssessment, E.assessedProposition, T.secondPremise))
    g.add((T.extraAssessment, E.assumptionDisposition, Literal('adopted', datatype=XSD.string)))
    g.add((app, assessment, T.extraAssessment))
    g.set((app, status, Literal('assumptions-satisfied', datatype=XSD.string)))
    assert conforms(g)

def test_rejected_premise_disallows_satisfied():
    g=fixture()
    g.set((T.epistemicAssessment, E.assumptionDisposition, Literal('rejected', datatype=XSD.string)))
    assert not conforms(g)
    g.set((T.epistemicApplication, E.egtApplicationStatus, Literal('assumptions-violated', datatype=XSD.string)))
    assert conforms(g)

def test_model_belief_does_not_imply_actual_knowledge():
    g=fixture()
    assert (F.actualBank, E.egtBeliefContent, T.beliefClaim) not in g
    assert (F.actualBank, E.egtEpistemicContent, T.knowledgeClaim) not in g

@pytest.mark.skipif(not HAS_PYSHACL, reason='pySHACL not installed; RDFlib fallback runs in all other tests')
def test_pyshacl_validation():
    assert conforms(fixture())
