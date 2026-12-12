'''ML6: interpretation, competing evidence, uncertainty and revision competencies.

All ABox evidence is fictional. RDF/SPARQL queries are not causal proofs, OWL
non-entailment checks or evidence of real ML performance. Optional SHACL
warnings do not prescribe epistemic verdicts. Tests support new non-financial
methods without a closed model taxonomy.
'''
from pathlib import Path
import json

import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Variable
from rdflib.namespace import SH

ROOT = Path(__file__).resolve().parents[1]
E = Namespace('https://w3id.org/effo/')
F = Namespace('urn:effo:ml6:finance:')
U = Namespace('urn:effo:ml6:unseen:')
A = Namespace('urn:effo:ml6:ambiguous:')
IRI = E['ontology/domains/machine-learning-explanations']
TASKS = E['ontology/domains/machine-learning-tasks']
FILES = {
 'ontology': 'ontology/domains/machine-learning/model-explanations.ttl',
 'shapes': 'constraints/domains/machine-learning/model-explanation-review.ttl',
 'finance': 'tests/fixtures/domains/machine-learning/ml6_financial_explanations.ttl',
 'unseen': 'tests/fixtures/domains/machine-learning/ml6_unseen_science_explanations.ttl',
 'ambiguous': 'tests/fixtures/domains/machine-learning/ml6_ambiguous_explanation_evidence.ttl',
}
COMP = 'docs/specifications/domains/machine-learning-ml6-competencies.json'
SOURCES = 'docs/specifications/domains/machine-learning-ml6-source-map.json'
PROPS = {
 'explanationModel': 'ModelSpecification',
 'explanationTarget': 'Entity',
 'explanationClaim': 'Proposition',
 'explanationMethod': 'InformationContent',
 'explanationCondition': 'Proposition',
 'explanationSource': 'SourceVersion',
 'explanationAssertion': 'AssertionRecord',
 'explanationAssessment': 'EvidenceAssessment',
}


def load(name):
 return Graph().parse(ROOT / FILES[name], format='turtle')


def rows(graph, query, **bindings):
 return {tuple(r) for r in graph.query(query, initBindings={Variable(k):v for k,v in bindings.items()})}


def queries():
 g=load('shapes')
 return {str(g.value(s, SH.message)): str(g.value(s, SH.select))
         for shape in g.subjects(RDF.type, SH.NodeShape)
         for s in g.objects(shape, SH.sparql)}


def warnings(g, node):
 return {label for label, query in queries().items() if rows(g,query,**{'this':node})}


@pytest.fixture(scope='module')
def schema():return load('ontology')

@pytest.fixture(scope='module')
def finance():return load('finance')

@pytest.fixture(scope='module')
def unseen():return load('unseen')

@pytest.fixture(scope='module')
def ambiguous():return load('ambiguous')


@pytest.mark.parametrize('name',sorted(FILES))
def test_turtle_files_parse(name):
 assert len(load(name)) >= 20


@pytest.mark.parametrize('name', ('finance','unseen','ambiguous'))
def test_fixtures_are_abox_not_ontology(name):
 g=load(name)
 assert not list(g.subjects(RDF.type, OWL.Ontology))
 assert not list(g.subjects(RDF.type, OWL.Class))
 assert not list(g.subjects(RDF.type, OWL.ObjectProperty))
 assert not list(g.triples((None,OWL.sameAs,None)))


def test_exact_optional_module(schema):
 assert set(schema.subjects(RDF.type,OWL.Ontology))=={IRI}
 assert set(schema.objects(IRI,OWL.imports))=={TASKS}
 assert (IRI,OWL.versionIRI,E['ontology/domains/machine-learning-explanations/0.1.0-alpha.1']) in schema


def test_one_class_and_information_not_occurrence(schema):
 assert set(schema.subjects(RDF.type, OWL.Class))=={E.LearningExplanationRecord}
 assert (E.LearningExplanationRecord,RDFS.subClassOf,E.InformationContent) in schema
 assert (E.LearningExplanationRecord,OWL.disjointWith,E.Occurrence) in schema


def test_exact_eight_object_properties_no_enumeration(schema):
 assert set(schema.subjects(RDF.type,OWL.ObjectProperty))=={E[k] for k in PROPS}
 for category in (OWL.DatatypeProperty,OWL.NamedIndividual,OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.Restriction):
  assert not list(schema.subjects(RDF.type, category))
 for predicate in (OWL.sameAs,OWL.equivalentClass,OWL.equivalentProperty,OWL.propertyChainAxiom,OWL.oneOf):
  assert not list(schema.triples((None,predicate,None)))


@pytest.mark.parametrize('p,rng',sorted(PROPS.items()))
def test_property_contract(schema,p,rng):
 prop=E[p]
 assert set(schema.objects(prop,RDFS.domain))=={E.LearningExplanationRecord}
 assert set(schema.objects(prop,RDFS.range))=={E[rng]}
 assert (prop,RDFS.label,None) in schema
 assert (prop,RDFS.comment,None) in schema


def test_every_ontology_term_has_a_label_and_comment(schema):
 for kind in (OWL.Class, OWL.ObjectProperty):
  for term in schema.subjects(RDF.type,kind):
   assert (term,RDFS.label,None) in schema
   assert (term,RDFS.comment,None) in schema


@pytest.mark.parametrize('name', ('finance','unseen','ambiguous'))
def test_no_direct_world_level_financial_event_assertions(name):
 g=load(name)
 for cls in (E.PaymentActivity,E.FinancialLossEvent,E.MarketTransaction):
  assert not list(g.subjects(RDF.type,cls))


def test_financial_model_and_prediction_are_separate(finance):
 assert (F.prediction,RDF.type,E.ScientificResult) in finance
 assert (F.account1,E.explanationTarget,F.prediction) in finance
 assert (F.account1,E.explanationModel,F.stressModel) in finance
 assert (F.account1,RDF.type,E.ScientificResult) not in finance


def test_model_explanation_has_provenance_and_scoped_assumption(finance):
 assert (F.account1,F.sensitivityClaim,F.condition,F.paper1) in rows(finance,'''
  PREFIX e: <https://w3id.org/effo/>
  SELECT ?explanation ?claim ?condition ?source WHERE {
    ?explanation e:explanationClaim ?claim ; e:explanationCondition ?condition ;
      e:explanationSource ?source .
  }''')


def test_competing_finance_explanations_are_not_identical(finance):
 assert set(finance.subjects(E.explanationTarget,F.prediction))=={F.account1,F.account2}
 assert F.sensitivityClaim!=F.alternativeClaim
 assert (F.account2,E.explanationMethod,F.otherMethod) in finance


def test_competing_assessment_statuses_are_not_ontology_contradictions(finance):
 assert set(finance.objects(F.assessment1,E.assessmentConclusion))=={E.Supports}
 assert set(finance.objects(F.assessment2,E.assessmentConclusion))=={E.Challenges}
 assert (F.account1,E.explanationAssessment,F.assessment1) in finance
 assert (F.account2,E.explanationAssessment,F.assessment2) in finance


def test_evaluation_is_not_an_asserted_truth(finance):
 assert (F.claimReport1,E.assertsContent,F.sensitivityClaim) in finance
 assert (F.sensitivityClaim,RDF.type,E.Proposition) in finance
 assert (F.sensitivityClaim,RDF.type,E.FinancialLossEvent) not in finance
 assert (F.prediction,RDF.type,E.PaymentActivity) not in finance


def test_model_comparison_and_explanation_are_distinct(finance):
 assert (F.comparison,RDF.type,E.ModelComparison) in finance
 assert (F.comparison,E.comparisonBaseline,F.stressModel) in finance
 assert (F.comparison,E.comparisonTarget,F.alternativeModel) in finance
 assert (F.comparison,E.comparisonCondition,F.condition) in finance
 assert (F.account1,RDF.type,E.ModelComparison) not in finance


def test_revision_does_not_erase_original_attribution(finance):
 assert (F.revision,E.supersedes,F.claimReport1) in finance
 assert (F.claimReport1,E.stance,E.Affirmed) in finance
 assert (F.revision,E.stance,E.Questioned) in finance
 assert (F.revision,E.hasProvenance,F.prov3) in finance
 assert (F.prov3,E.sourceVersion,F.paper2) in finance


def test_explicit_epistemic_defeater_does_not_erase_assessment(finance):
 assert (F.defeater,RDF.type,E.DefeaterAssessment) in finance
 assert (F.defeater,E.defeaterTargetAssessment,F.assessment1) in finance
 assert (F.assessment1,E.assessmentConclusion,E.Supports) in finance
 assert (F.defeater,E.assessmentConclusion,E.Challenges) in finance


def test_evidence_dependence_is_not_a_universal_independence_verdict(finance):
 assert (F.sourceDependence,RDF.type,E.EvidenceDependenceRecord) in finance
 assert set(finance.objects(F.sourceDependence,E.evidenceDependenceMember))=={F.evidence1,F.evidence2}
 assert (F.sourceDependence,E.dependenceBasis,F.paper2) in finance


def test_uncertainty_is_separate_from_model_claim(finance):
 assert (F.uncertainty,RDF.type,E.UncertaintyDescription) in finance
 assert (F.uncertaintyEvidence,E.assessmentTarget,F.uncertainty) in finance
 assert (F.uncertaintyEvidence,E.assessmentConclusion,E.Inconclusive) in finance
 assert (F.uncertainty,RDF.type,E.Proposition) not in finance


def test_source_dependence_reuses_source_work(finance):
 assert (F.paper1,E.sourceWork,F.sourceWork) in finance
 assert (F.paper2,E.sourceWork,F.sourceWork) in finance
 assert (F.externalPaper,E.sourceWork,F.externalWork) in finance
 assert F.sourceWork!=F.externalWork


def test_unknown_science_uses_same_properties(unseen):
 assert (U.interpretation,E.explanationModel,U.reefModel) in unseen
 assert (U.interpretation,E.explanationMethod,U.novelMethod) in unseen
 assert (U.interpretation,E.explanationCondition,U.seasonalCondition) in unseen
 assert (U.interpretation,E.explanationAssessment,U.evaluation) in unseen


def test_science_causal_hypothesis_not_inferred_from_attribution(unseen):
 assert (U.causalQuery,RDF.type,E.CausalQuery) in unseen
 assert (U.causalHypothesis,E.assertsContent,U.ecologicalCausationClaim) in unseen
 assert (U.interpretation,E.explanationClaim,U.interpretiveClaim) in unseen
 assert (U.interpretation,E.explanationClaim,U.ecologicalCausationClaim) not in unseen


def test_sparse_new_explanation_is_allowed(unseen):
 assert (U.additionalInterpretation,RDF.type,E.LearningExplanationRecord) in unseen
 assert not list(unseen.objects(U.additionalInterpretation,E.explanationAssessment))
 assert not list(unseen.objects(U.additionalInterpretation,E.explanationMethod))


def test_warning_shapes_are_optional_and_open():
 shape=load('shapes')
 assert len(list(shape.subjects(RDF.type,SH.NodeShape)))==2
 for pred in (SH.minCount,SH.maxCount,SH.closed,SH.rule):
  assert not list(shape.triples((None,pred,None)))
 assert len(list(shape.subjects(SH.path,None)))==6
 assert len(queries())==3


def test_review_flags_same_model_conflicting_assessments(finance):
 assert any('contrasting' in x for x in warnings(finance,F.account1))
 assert any('contrasting' in x for x in warnings(finance,F.account2))


def test_review_flags_shared_origin_without_declaring_invalidity(finance):
 assert any('same work' in x for x in warnings(finance,F.account1))
 assert not any('same work' in x for x in warnings(finance,F.account2))


def test_review_flags_explicit_assertion_content_mismatch(ambiguous):
 assert any('different proposition' in x for x in warnings(ambiguous,A.accountA))


def test_review_scope_excludes_different_models(ambiguous):
 assert any('contrasting' in x for x in warnings(ambiguous,A.accountA))
 assert not warnings(ambiguous,A.accountOtherModel)


def test_no_warning_from_unproven_assumption_only(unseen):
 assert not warnings(unseen,U.interpretation)
 assert not warnings(unseen,U.additionalInterpretation)


def test_missing_explicit_evidence_is_unknown_not_failure(unseen):
 assert not list(unseen.objects(U.additionalInterpretation,E.explanationAssessment))
 assert not any('same work' in x for x in warnings(unseen,U.additionalInterpretation))


def test_rdfs_domain_and_range_entail_implicit_explanation_types(schema):
 g=Graph()
 g.add((U.untagged,E.explanationModel,U.unknownModel))
 result=Graph();result+=g;result+=schema
 for s,p,o in list(g):
  for cls in schema.objects(p,RDFS.domain):result.add((s,RDF.type,cls))
  for cls in schema.objects(p,RDFS.range):result.add((o,RDF.type,cls))
 assert (U.untagged,RDF.type,E.LearningExplanationRecord) in result
 assert (U.unknownModel,RDF.type,E.ModelSpecification) in result
 assert (U.untagged,RDF.type,E.Occurrence) not in result


def test_local_import_closure_only_ml_branch():
 try:
  from scripts.inspect_ontology_modules import inventory,plan
 except ModuleNotFoundError:
  pytest.skip('Full repository import planner unavailable in local staging')
 entries=plan(inventory(ROOT),[str(IRI)])
 selected={x['iri'] for x in entries}
 assert str(IRI) in selected
 assert str(TASKS) in selected
 assert str(E['ontology/domains/machine-learning-activities']) in selected
 assert str(E['ontology/domains/financial-network-clearing']) not in selected
 assert str(E['ontology/domains/derivatives-valuation-comparison']) not in selected


def test_pyshacl_positive_and_warning_behaviour(finance,unseen):
 try:
  from pyshacl import validate
 except ImportError:
  pytest.skip('pySHACL unavailable in local staging')
 shapes=load('shapes')
 for g in (finance,unseen):
  conforms, report, text=validate(g,shacl_graph=shapes,inference='none',advanced=False,
                                 allow_warnings=True)
  assert conforms, text
  assert all(level==SH.Warning for level in report.objects(None,SH.resultSeverity))


def test_metadata_contracts_and_source_limitations():
 obj=json.loads((ROOT/COMP).read_text())
 sources=json.loads((ROOT/SOURCES).read_text())
 assert obj['phase']==sources['phase']=='ML6'
 assert obj['counts']['new_owl_classes']==1
 assert obj['counts']['new_object_properties']==len(PROPS)
 assert obj['acceptance_status']=='local-implementation-not-final-workstream-release'
 assert len(obj['competency_questions'])>=20
 assert len(sources['references'])==8
 assert all(x['supports'] and x['does_not_establish'] for x in sources['references'])


def test_competencies_reference_real_test_functions():
 obj=json.loads((ROOT/COMP).read_text())
 names=set(globals())
 assert all(x['test'] in names and callable(globals()[x['test']]) for x in obj['competency_questions'])
 assert len({x['id'] for x in obj['competency_questions']})==len(obj['competency_questions'])
