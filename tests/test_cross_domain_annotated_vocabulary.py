"""Acceptance controls for the shared vocabulary and its epistemic boundaries."""

from pathlib import Path

from pyshacl import validate
import pytest
from rdflib import Graph, Literal, Namespace, RDF, SH, XSD

from scripts.empirical_transfer import supported_transfer_conforms
from scripts.ief1_competency import closure
from scripts.scoped_conditional_reasoning import derive_model_results_with_trace


ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
C = Namespace("urn:effo:bronze-conservation:")
CONSUMER = Namespace("https://w3id.org/effo/fixture/domains/micro/consumer/")
GAME = Namespace("https://w3id.org/effo/fixture/domains/game-theory/")
CONSERVATION = "tests/fixtures/epistemology/bronze_conservation_transfer.ttl"
EVALUATION = "extensions/epistemology/epistemic-evaluation.ttl"


def load(*paths):
    graph = Graph()
    for path in paths:
        graph.parse(ROOT / path, format="turtle")
    return graph


def qualified_reviews(graph):
    return set(graph.query("""
        PREFIX e: <https://w3id.org/effo/>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        SELECT ?review ?model ?questionContext ?assessment ?proposition
               ?assertion ?adoptedPremise ?candidate ?localConclusion WHERE {
          ?review a e:ConditionalRuleApplicationAssessment ;
            e:ruleApplicationAssessmentModel ?model ;
            e:ruleApplicationAssessmentContext ?questionContext ;
            e:ruleApplicationAssessmentRule ?rule ;
            e:ruleApplicationPremiseAssessment ?assessment ;
            e:ruleApplicationCandidateConclusion ?candidate ;
            e:premiseApplicabilityStatus "assumptions-satisfied"^^xsd:string .
          ?assessment a e:AssumptionAssessment ; e:modelAssumptionAssessment ?model ;
            e:assessedProposition ?proposition ; e:assumptionDisposition "adopted"^^xsd:string .
          OPTIONAL { ?assertion a e:AssertionRecord ; e:assertsContent ?proposition . }
          OPTIONAL {
            ?run a e:ModelApplication ; e:usesSpecification ?model ;
              e:applicationRule ?rule ; e:applicationContext ?setting ;
              e:applicationPremise ?adoptedPremise .
            ?rule e:ruleContext ?setting .
            FILTER (?adoptedPremise = ?proposition)
            OPTIONAL {
              ?result a e:ScientificResult ; e:resultApplication ?run ;
                e:resultSpecification ?model ;
                e:resultAppliedRule ?rule ; e:resultContent ?localConclusion .
            }
          }
        }
        """))


def test_one_query_reads_two_covered_domains_and_an_unfamiliar_setting():
    ontology = load(
        f"ontology/{EVALUATION}",
        "ontology/domains/microeconomics/microeconomics-consumer.ttl",
        "ontology/domains/game-theory/game-theory.ttl",
        "ontology/extensions/reasoning/scoped-conditional-inference.ttl",
    )
    data = load(
        "tests/fixtures/domains/microeconomics_consumer_positive.ttl",
        "tests/fixtures/domains/game_theory_positive.ttl",
        CONSERVATION,
    )
    expanded = closure(ontology, data)
    assert not derive_model_results_with_trace(expanded)
    original_rows = qualified_reviews(expanded)
    assert {row[0] for row in original_rows} == {CONSUMER.standardApplication, GAME.application, C.applicationReview}
    assert (CONSUMER.standardApplication, CONSUMER.standard, CONSUMER.standardContext,
            CONSUMER.assumePrices, CONSUMER.strictPrices, None, None, CONSUMER.slutskyIdentity, None) in original_rows
    assert (GAME.application, GAME.model, GAME.context, GAME.assessOptimisation,
            GAME.premiseOptimisation, None, None, GAME.conclusion, None) in original_rows
    assessed_trial = (C.applicationReview, C.humidityModel, C.inquiry, C.assessedTrial, C.trialWasDrier, C.publishedTrial)
    assert (*assessed_trial, None, C.localPrediction, None) in original_rows
    assert (C.applicationReview, RDF.type, E.ModelApplication) not in expanded
    assert set(expanded.objects(C.run, E.applicationContext)) == {C.displayCabinet}

    # The separately adopted input is needed even after a recorded assessment of it.
    data.add((C.run, E.applicationPremise, C.trialWasDrier))
    expanded = closure(ontology, data)
    results = derive_model_results_with_trace(expanded)
    assert set(results.objects(None, E.resultContent)) == {C.localPrediction}
    rows = qualified_reviews(expanded + results)
    assert (*assessed_trial, C.trialWasDrier, C.localPrediction, C.localPrediction) in rows
    assert all(row[8] is None for row in rows if row[0] != C.applicationReview)
    assert not list(expanded.triples((None, E.applicationPremise, C.displayPrediction)))


@pytest.mark.parametrize("change", ("bridge_withdrawn", "foreign_context"))
def test_empirical_warrant_fails_closed_and_original_assertion_is_retained(change):
    data = load(CONSERVATION)
    shapes = load(f"constraints/{EVALUATION}")
    assert supported_transfer_conforms(data, C.transfer)
    conforming, _, report = validate(data, shacl_graph=shapes, inference="none")
    assert conforming, report

    if change == "bridge_withdrawn":
        data.remove((C.warrant, E.guardianWarrantPremise, C.comparableChlorides))
    else:
        data.set((C.warrant, E.guardianWarrantContext, C.otherInquiry))

    assert not supported_transfer_conforms(data, C.transfer)
    conforming, report_graph, report = validate(data, shacl_graph=shapes, inference="none")
    assert not conforming, report
    assert set(report_graph.objects(None, SH.focusNode)) == {C.transfer}
    assert set(data.subjects(E.assertsContent, C.trialWasDrier)) == {C.publishedTrial}


def test_dependent_reports_and_rival_models_remain_queryable():
    data = load(CONSERVATION)
    source_counts = list(data.query("""
        PREFIX e: <https://w3id.org/effo/>
        PREFIX c: <urn:effo:bronze-conservation:>
        SELECT (COUNT(DISTINCT ?item) AS ?reports) (COUNT(DISTINCT ?basis) AS ?bases) WHERE {
          c:warrant e:guardianWarrantEvidence ?item .
          ?item e:evidenceSource ?reportVersion .
          OPTIONAL {
            ?record a e:EvidenceDependenceRecord ; e:evidenceDependenceMember ?item ; e:dependenceBasis ?shared .
          }
          BIND (COALESCE(?shared, ?reportVersion) AS ?basis)
        }
        """))
    assert [(int(reports), int(bases)) for reports, bases in source_counts] == [(3, 2)]

    rival_assessments = set(data.query("""
        PREFIX e: <https://w3id.org/effo/>
        PREFIX c: <urn:effo:bronze-conservation:>
        SELECT ?model ?proposition ?qualification WHERE {
          ?assessment a e:EvidenceBearingAssessment ; e:hasEvidence c:labReport ;
            e:assessmentTarget ?proposition ; e:assessmentCaveat ?qualification ; e:epistemicContext ?inquiry .
          ?inquiry e:evaluationModel ?model .
        }
        """))
    assert rival_assessments == {
        (C.humidityModel, C.localPrediction,
         Literal("Comparable surface chloride exposure is required for transfer.", datatype=XSD.string)),
        (C.chlorideModel, C.chlorideExplanation,
         Literal("Surface chloride is assumed to have changed during the trial.", datatype=XSD.string)),
    }
    assert not derive_model_results_with_trace(data)
