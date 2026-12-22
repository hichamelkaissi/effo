"""Check public queries on canonical data across domains and conditional reasoning roles."""
from rdflib import Dataset, Namespace, OWL, RDF, URIRef

from scripts.authoring_generalisation import EFFO as E, VOCAB
from scripts.effo_migrate import catalog, generalise, read_schema

EX = Namespace("urn:effo:test:authoring:")


def test_transfer_across_domains_and_unseen_scope():
    data = Dataset()
    graph = data.default_context
    for node, old in ((EX.spatial, E.SpatialEconomicsContextTransferAssessment),
                      (EX.political, E.PoliticalEconomyContextTransferAssessment),
                      (EX.mixed, E.SpatialEconomicsContextTransferAssessment),
                      (EX.mixed, E.PoliticalEconomyContextTransferAssessment)):
        graph.add((node, RDF.type, old))
    graph.add((EX.unseen, RDF.type, E.ContextTransferAssessment))
    graph.add((EX.unseen, E.hasClassification, EX.classification))
    graph.add((EX.classification, E.classificationTopic, VOCAB["topic/context-transfer"]))
    graph.add((EX.classification, E.classificationScope, EX.bankingSystems))
    generalise(data)
    assert set(graph.subjects(RDF.type, E.ContextTransferAssessment)) == {EX.political, EX.spatial, EX.mixed, EX.unseen}
    hits = set(graph.query("""
        SELECT DISTINCT ?item ?scope WHERE {
            ?item a e:ContextTransferAssessment ; e:hasClassification ?c .
            ?c e:classificationTopic topic:context-transfer ; e:classificationScope ?scope .
        }""", initNs={"e": E, "topic": Namespace(str(VOCAB) + "topic/")}))
    spatial = VOCAB["scope/economic-geography-and-spatial-economics"]
    political = VOCAB["scope/political-economy"]
    assert hits == {(EX.spatial, spatial), (EX.political, political), (EX.mixed, spatial),
                    (EX.mixed, political), (EX.unseen, EX.bankingSystems)}
    assert not list(graph.triples((None, E.statesConclusion, None)))


def test_required_and_adopted_premises_keep_roles_on_the_exact_edge():
    data = Dataset()
    graph = data.default_context
    for p in (E.applicationPremise, E.conditionalCompositionStepPremise, E.statesPremise):
        graph.add((EX.case, p, EX.claim))
    graph.add((EX.case, E.applicationPremise, EX.other))
    generalise(data)
    assert set(graph.objects(EX.case, E.statesPremise)) == {EX.claim, EX.other}
    rows = set(graph.query("""
        SELECT ?value ?role WHERE {
            ?r e:qualifiedRelationSubject ?s ; e:qualifiedRelationObject ?value ;
               e:qualifiedRelationDesignator/e:classificationTopic ?role .
        }""", initBindings={"s": EX.case}, initNs={"e": E}))
    assert rows == {(EX.claim, VOCAB["role/required-premise"]), (EX.claim, VOCAB["role/adopted-premise"]),
                    (EX.other, VOCAB["role/adopted-premise"])}
    assert not list(graph.triples((None, E.statesConclusion, None)))
    schema = read_schema([catalog()["entry_points"]["lean"]], "lean")
    for p in (E.applicationPremise, E.conditionalCompositionStepPremise):
        assert (p, RDF.type, OWL.ObjectProperty) not in schema


def test_shared_attribution_and_condition_queries_keep_the_source_and_stance():
    data = Dataset()
    graph = data.default_context
    graph.add((EX.digital, RDF.type, E.DigitalFinanceResearchClaimAccount))
    graph.add((EX.math, RDF.type, E.FinancialMathematicalClaimAttribution))
    graph.add((EX.math, E.financialMathematicalClaimAttributionClaim, EX.payoffClaim))
    graph.add((EX.math, E.financialMathematicalClaimAttributionSource, EX.paper))
    graph.add((EX.terms, RDF.type, E.ParticipationCondition))
    graph.add((EX.review, RDF.type, E.ParticipationConditionAssessment))
    graph.add((EX.structure, RDF.type, E.GameInformationStructure))
    graph.add((EX.output, RDF.type, E.ProductionTechnologyDescription))
    graph.add((EX.adjustment, RDF.type, E.AccountingConsolidationElimination))
    generalise(data)
    assert {EX.digital, EX.math} <= set(graph.subjects(RDF.type, E.AssertionRecord))
    assert (EX.math, E.indexedStatementSource, EX.paper) in graph
    assert (EX.digital, E.indexedStatementSource, EX.paper) not in graph
    assert (EX.math, E.indexedStatementProposition, EX.payoffClaim) in graph
    assert (EX.math, RDF.type, E.Proposition) not in graph
    assert (EX.review, RDF.type, E.AssessmentRecord) in graph
    assert (EX.review, RDF.type, E.ParticipationCondition) not in graph
    assert (EX.structure, RDF.type, E.InformationStructureSpecification) in graph
    assert (EX.output, RDF.type, E.ProductionTechnologySpecification) in graph
    assert (EX.adjustment, RDF.type, E.DescriptiveAccount) in graph
    assert (EX.adjustment, RDF.type, E.ConsolidationElimination) not in graph
