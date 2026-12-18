"""Phase 3.8 epistemic game theory and information structures adversarial tests."""
from pathlib import Path
import json
import importlib.util
import pytest
from rdflib import Graph, Namespace, RDF, OWL, RDFS, Literal, XSD
from rdflib.namespace import SH
from rdflib.term import Variable
from scripts.check_epistemic_game_information_profiles import check

ROOT = Path(__file__).resolve().parents[3]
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
    # Profile locks verify the historical modules. Compare the returned live
    # registry inventory against the actual canonical declarations, not a
    # historical quota that prevents consolidation of duplicated properties.
    actual = check()
    modules = (('epistemic-game-theory', 25), ('game-information-structures', 26))
    assert len(actual) == len(modules)
    kinds = (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty)
    for (name, module_count), (observed_modules, observed_terms) in zip(modules, actual):
        schema = graph(ROOT / 'ontology/domains/game-theory' / (name + '.ttl'))
        registry = json.loads((ROOT / 'registry/domains/game-theory' / (name + '.json')).read_text())
        declared = {(str(iri), str(kind).rsplit('#', 1)[-1])
                    for kind in kinds for iri in schema.subjects(RDF.type, kind)}
        registered = {(row['iri'], row['kind']) for row in registry['terms']}
        assert declared == registered
        assert observed_terms == registry['term_count'] == len(declared)
        assert observed_modules == module_count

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
    (T.knowledge, E.agentKnowledgeAttributionEpistemicHolder), (T.knowledge, E.agentKnowledgeAttributionEpistemicAccessibility),
    (T.belief, E.agentBeliefOperatorAttributionContent), (T.nested, E.nestedEpistemicAttributionAbout),
    (T.nested, E.nestedEpistemicAttributionNestingDepth), (T.everyone, E.everyoneKnowsAttributionGroupParticipant),
    (T.common, E.commonKnowledgeAttributionContent), (T.prior, E.commonPriorHypothesisClaim),
    (T.epistemicApplication, E.epistemicConditionalApplicationRule),
    (T['partition'], E.gameInformationPartitionAgent), (T.privateSignal, E.gameSignalSpecificationAudience),
    (T.publicSignal, E.gameSignalSpecificationAudience), (T.observation, E.gameInformationObservationSignal),
    (T.posterior, E.gamePosteriorBeliefHolder), (T.update, E.gameBayesianUpdatePrior),
    (T.update, E.gameBayesianUpdateObservation), (T.update, E.gameBayesianUpdatePosterior),
    (T.update, E.gameBayesianUpdateRule), (T.disclosure, E.gameDisclosurePolicySignal),
    (T.informationApplication, E.gameInformationConditionalApplicationAssessment)
])
def test_required(subject, predicate):
    g = fixture()
    g.remove((subject, predicate, None))
    assert not conforms(g)

@pytest.mark.parametrize('subject,predicate', [
    (T.knowledge, E.agentKnowledgeAttributionEpistemicModel),
    (T.accessibility, E.epistemicAccessibilityRelationModel),
    (T.belief, E.agentBeliefOperatorAttributionModel),
    (T.nested, E.nestedEpistemicAttributionModel),
    (T.common, E.commonKnowledgeAttributionModel),
    (T.prior, E.commonPriorHypothesisModel),
    (T['partition'], E.gameInformationPartitionModel),
    (T.privateSignal, E.gameSignalSpecificationModel),
    (T.observation, E.gameInformationObservationModel),
    (T.posterior, E.gamePosteriorBeliefModel),
    (T.update, E.gameBayesianUpdateModel)
])
def test_cross_model(subject, predicate):
    g = fixture()
    g.set((subject, predicate, F.alternativeModel))
    assert not conforms(g)

@pytest.mark.parametrize('subject,predicate', [
    (T.epistemicApplication, E.epistemicConditionalApplicationAssessment),
    (T.informationApplication, E.gameInformationConditionalApplicationAssessment)
])
def test_unaccounted_premise(subject, predicate):
    g = fixture()
    g.remove((subject, predicate, None))
    assert not conforms(g)

@pytest.mark.parametrize('rule,premise,app,status,assessment', [
    (T.epistemicRule, E.epistemicConditionalRulePremise, T.epistemicApplication, E.epistemicConditionalApplicationStatus, E.epistemicConditionalApplicationAssessment),
    (T.informationRule, E.gameInformationConditionalRulePremise, T.informationApplication, E.gameInformationConditionalApplicationStatus, E.gameInformationConditionalApplicationAssessment)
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
    g.set((T.epistemicApplication, E.epistemicConditionalApplicationStatus, Literal('assumptions-violated', datatype=XSD.string)))
    assert conforms(g)

def test_model_belief_does_not_imply_actual_knowledge():
    g=fixture()
    assert (F.actualBank, E.agentBeliefOperatorAttributionContent, T.beliefClaim) not in g
    assert (F.actualBank, E.agentKnowledgeAttributionEpistemicContent, T.knowledgeClaim) not in g

@pytest.mark.skipif(not HAS_PYSHACL, reason='pySHACL not installed; RDFlib fallback runs in all other tests')
def test_pyshacl_validation():
    assert conforms(fixture())
