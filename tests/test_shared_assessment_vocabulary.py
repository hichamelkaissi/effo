"""Cross-domain competencies for the canonical assessment vocabulary."""
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, SH, XSD

from scripts.empirical_transfer import adoption_query, supported_transfer_conforms
from scripts.ief1_competency import closure
from scripts.scoped_conditional_reasoning import derive_model_results


ROOT = Path(__file__).resolve().parents[1]
E = Namespace("https://w3id.org/effo/")
CASE = Namespace("urn:effo:canopy-cover-example:")
ADOPT = Namespace("urn:effo:empirical-adoption:")
SHAPES = "constraints/extensions/epistemology/epistemic-evaluation.ttl"
SUPPORTED = Literal("supported", datatype=XSD.string)


def load(*paths):
    result = Graph()
    for path in paths:
        result.parse(ROOT / path, format="turtle")
    return result


def new_case():
    """Authored case about whether a model of canopy cover transfers to another site."""
    return Graph().parse(data="""
        @prefix e: <https://w3id.org/effo/> .
        @prefix case: <urn:effo:canopy-cover-example:> .
        @prefix adopt: <urn:effo:empirical-adoption:> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

        case:review a e:ContextTransferAssessment ;
            e:empiricalTransferStatus "supported"^^xsd:string ;
            e:empiricalTransferPremise case:canopyModelResult ;
            e:transferSourceContext case:trialSite ;
            e:transferTargetContext case:restorationSite ;
            e:transferBridgePremise case:comparableSeasonalConditions ;
            e:epistemicContext case:fieldReview ;
            e:empiricalTransferWarrant case:warrant ;
            e:hasEvidence case:fieldRecords ;
            adopt:targetProposition case:tentativeFieldClaim .

        case:fieldReview a e:EpistemicEvaluationContext ;
            e:evaluationQuestion "Does the canopy model apply at the restoration site?" .
        case:fieldRecords a e:EvidenceItem ; e:evidenceSource case:surveyVersion .
        case:warrant a e:GuardianInferenceWarrant ;
            e:guardianWarrantDisposition "supported"^^xsd:string ;
            e:guardianWarrantConclusion case:tentativeFieldClaim ;
            e:guardianWarrantContext case:fieldReview ;
            e:guardianWarrantPremise case:canopyModelResult, case:comparableSeasonalConditions ;
            e:guardianWarrantEvidence case:fieldRecords .

        case:paperAssertion a e:AssertionRecord ; e:assertsContent case:canopyModelResult .
    """, format="turtle")


def test_shared_transfer_rejects_warrant_missing_a_bridge_premise():
    data = new_case()
    shapes = load(SHAPES)
    assert list(shapes.objects(None, SH.select)).count(Literal(adoption_query())) == 1
    assert supported_transfer_conforms(data, CASE.review)
    assert validate(data, shacl_graph=shapes, inference="none")[0]

    data.remove((CASE.warrant, E.guardianWarrantPremise, CASE.comparableSeasonalConditions))
    assert not supported_transfer_conforms(data, CASE.review)
    assert not validate(data, shacl_graph=shapes, inference="none")[0]
    assert (CASE.paperAssertion, E.assertsContent, CASE.canopyModelResult) in data


def test_an_attributed_model_result_does_not_supply_an_adopted_premise():
    data = new_case()
    data.add((CASE.modelRun, RDF.type, E.ModelApplication))
    data.add((CASE.modelRun, E.usesSpecification, CASE.model))
    data.add((CASE.modelRun, E.applicationContext, CASE.fieldReview))
    data.add((CASE.modelRun, E.applicationRule, CASE.rule))
    data.add((CASE.rule, RDF.type, E.ScopedInferenceRule))
    data.add((CASE.rule, E.ruleSpecification, CASE.model))
    data.add((CASE.rule, E.ruleContext, CASE.fieldReview))
    data.add((CASE.rule, E.rulePremise, CASE.canopyModelResult))
    data.add((CASE.rule, E.rulePremise, CASE.comparableSeasonalConditions))
    data.add((CASE.rule, E.ruleConclusion, CASE.tentativeFieldClaim))
    data.add((CASE.modelRun, E.applicationPremise, CASE.comparableSeasonalConditions))
    assert not derive_model_results(data)
    data.add((CASE.modelRun, E.applicationPremise, CASE.canopyModelResult))
    results = derive_model_results(data)
    assert list(results.subjects(E.resultApplication, CASE.modelRun))
    assert (CASE.paperAssertion, E.assertsContent, CASE.canopyModelResult) in data


def test_shared_vocabulary_preserves_sector_and_referent_boundaries():
    ontology = load(
        "ontology/extensions/epistemology/epistemic-evaluation.ttl",
        "ontology/domains/industrial-organisation/industrial-organisation-epistemic-generalisation.ttl",
        "ontology/core/rights-obligations.ttl",
        "ontology/domains/financial-technology-digital-finance/financial-technology-digital-finance-epistemic-integration.ttl",
    )
    data = new_case()
    data.add((CASE.marketStudy, E.transferTargetContext, CASE.newMarket))
    data.add((CASE.mapping, E.industrialNovelCaseMappingClaim, CASE.structuralAnalogy))
    data.add((CASE.regulatoryReview, RDF.type, E.DigitalFinanceRegulatoryApplicabilityAssessment))
    data.add((CASE.regulatoryReview, E.regulatoryRuleApplicabilityAssessmentLegalText, CASE.text))
    expanded = closure(ontology, data)

    assert set(expanded.subjects(RDF.type, E.ContextTransferAssessment)) == {CASE.review, CASE.marketStudy}
    assert (CASE.review, RDF.type, E.IndustrialTransferAssessment) not in expanded
    assert (CASE.review, E.transferSourceContext, CASE.restorationSite) not in expanded
    assert (CASE.mapping, RDF.type, E.NovelCaseMapping) in expanded
    assert (CASE.mapping, E.novelMappingClaim, CASE.structuralAnalogy) in expanded
    assert (CASE.regulatoryReview, RDF.type, E.RegulatoryApplicabilityAssessment) in expanded
    assert (CASE.text, RDF.type, E.LegalRuleText) in expanded
    assert (CASE.text, RDF.type, E.InstitutionalRule) not in expanded
    assert not list(expanded.triples((None, OWL.sameAs, None)))


def test_generic_premise_status_stays_separate_from_proof_and_truth():
    ontology = load("ontology/extensions/epistemology/epistemic-evaluation.ttl")
    shapes = load(SHAPES)
    data = Graph()
    data.add((CASE.newRuleReview, E.premiseApplicabilityStatus, Literal("unresolved", datatype=XSD.string)))
    assert validate(data, shacl_graph=shapes, inference="none")[0]
    expanded = closure(ontology, data)
    assert (CASE.newRuleReview, RDF.type, E.ConditionalRuleApplicationAssessment) in expanded
    assert (CASE.newRuleReview, RDF.type, E.ModelApplication) not in expanded
    assert (CASE.newRuleReview, RDF.type, E.ScientificResult) not in expanded
    data.add((CASE.newRuleReview, E.premiseApplicabilityStatus, SUPPORTED))
    assert not validate(data, shacl_graph=shapes, inference="none")[0]
