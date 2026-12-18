"""DE2: contract, cross-module reuse, positive RDFS inference and guarded unseen KG tests."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace("https://w3id.org/effo/")
ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "ontology/domains/development-economics/development-economics-poverty-inequality.ttl"
DE1 = ROOT / "ontology/domains/development-economics/development-economics-foundations.ttl"
ONT = URIRef("https://w3id.org/effo/ontology/domains/development-economics-poverty-inequality")
CLASSES = {'DevelopmentPovertyAssessment', 'DevelopmentDeprivationProfile', 'DevelopmentInequalityAssessment', 'PovertyThresholdSpecification', 'DevelopmentIndicatorSpecification', 'DevelopmentDistributionComparison'}
PROPERTIES = {'developmentDeprivationProfileIndicator', 'povertyThresholdSpecificationSource', 'developmentDistributionComparisonAssessment', 'developmentDeprivationProfileSituation', 'developmentDistributionComparisonClaim', 'developmentIndicatorSpecificationSource', 'developmentDistributionComparisonSituation', 'developmentInequalityAssessmentIndicator', 'developmentDeprivationProfileContext', 'developmentPovertyAssessmentProfile', 'developmentInequalityAssessmentProposition', 'developmentDeprivationProfileThreshold', 'developmentInequalityAssessmentEvidence', 'developmentPovertyAssessmentContext', 'povertyThresholdSpecificationContext', 'developmentIndicatorSpecificationConcept', 'developmentIndicatorSpecificationMeasurement', 'developmentDistributionComparisonContext', 'povertyThresholdSpecificationIndicator', 'developmentPovertyAssessmentProposition', 'developmentPovertyAssessmentEvidence'}
SUPERCLASSES = {'DevelopmentIndicatorSpecification': 'InformationContent', 'PovertyThresholdSpecification': 'InformationContent', 'DevelopmentDeprivationProfile': 'InformationContent', 'DevelopmentPovertyAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentInequalityAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentDistributionComparison': 'InformationContent'}
SIGNATURE = {'developmentIndicatorSpecificationConcept': ('DevelopmentIndicatorSpecification', 'Proposition'), 'developmentIndicatorSpecificationMeasurement': ('DevelopmentIndicatorSpecification', 'EconomicMeasurementRecord'), 'developmentIndicatorSpecificationSource': ('DevelopmentIndicatorSpecification', 'SourceVersion'), 'povertyThresholdSpecificationIndicator': ('PovertyThresholdSpecification', 'DevelopmentIndicatorSpecification'), 'povertyThresholdSpecificationContext': ('PovertyThresholdSpecification', 'Context'), 'povertyThresholdSpecificationSource': ('PovertyThresholdSpecification', 'SourceVersion'), 'developmentDeprivationProfileSituation': ('DevelopmentDeprivationProfile', 'DevelopmentSituationAccount'), 'developmentDeprivationProfileIndicator': ('DevelopmentDeprivationProfile', 'DevelopmentIndicatorSpecification'), 'developmentDeprivationProfileThreshold': ('DevelopmentDeprivationProfile', 'PovertyThresholdSpecification'), 'developmentDeprivationProfileContext': ('DevelopmentDeprivationProfile', 'Context'), 'developmentPovertyAssessmentProfile': ('DevelopmentPovertyAssessment', 'DevelopmentDeprivationProfile'), 'developmentPovertyAssessmentProposition': ('DevelopmentPovertyAssessment', 'Proposition'), 'developmentPovertyAssessmentEvidence': ('DevelopmentPovertyAssessment', 'EvidenceItem'), 'developmentPovertyAssessmentContext': ('DevelopmentPovertyAssessment', 'Context'), 'developmentInequalityAssessmentIndicator': ('DevelopmentInequalityAssessment', 'DevelopmentIndicatorSpecification'), 'developmentInequalityAssessmentProposition': ('DevelopmentInequalityAssessment', 'Proposition'), 'developmentInequalityAssessmentEvidence': ('DevelopmentInequalityAssessment', 'EvidenceItem'), 'developmentDistributionComparisonSituation': ('DevelopmentDistributionComparison', 'DevelopmentSituationAccount'), 'developmentDistributionComparisonAssessment': ('DevelopmentDistributionComparison', 'DevelopmentOutcomeAssessment'), 'developmentDistributionComparisonContext': ('DevelopmentDistributionComparison', 'Context'), 'developmentDistributionComparisonClaim': ('DevelopmentDistributionComparison', 'Proposition')}

@pytest.fixture(scope="module")
def graph():
    assert SOURCE.is_file(), f"Missing DE2 source: {SOURCE}"
    return Graph().parse(SOURCE, format="turtle")

@pytest.fixture(scope="module")
def de1():
    assert DE1.is_file(), f"Missing DE1 prerequisite: {DE1}"
    return Graph().parse(DE1, format="turtle")

def test_identity_version_and_direct_import(graph, de1):
    assert (ONT, RDF.type, OWL.Ontology) in graph
    assert (ONT, OWL.versionIRI, migrated_version(ROOT, str(ONT) + "/0.1.0-alpha.1")) in graph
    imported = URIRef("https://w3id.org/effo/ontology/domains/development-economics-foundations")
    assert (ONT, OWL.imports, imported) in graph
    assert (imported, RDF.type, OWL.Ontology) in de1

def test_exact_additive_signature(graph, de1):
    def terms(g, kind):
        return {str(s)[len(str(E)):] for s in g.subjects(RDF.type, kind) if str(s).startswith(str(E))}
    assert terms(graph, OWL.Class) == CLASSES
    assert terms(graph, OWL.ObjectProperty) == PROPERTIES
    assert not terms(graph, OWL.DatatypeProperty)
    for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
        assert not (terms(graph, kind) & terms(de1, kind)), "DE2 must not redefine DE1 terms"

@pytest.mark.parametrize("name,parent", sorted(SUPERCLASSES.items()))
def test_class_documented_and_inherits_from_existing_type(graph, name, parent):
    term = E[name]
    assert (term, RDF.type, OWL.Class) in graph
    assert (term, RDFS.subClassOf, E[parent]) in graph
    assert list(graph.objects(term, RDFS.label))
    assert list(graph.objects(term, RDFS.comment))

@pytest.mark.parametrize("name,domain,range_", [(n,*v) for n,v in sorted(SIGNATURE.items())])
def test_property_scope_and_documentation(graph, name, domain, range_):
    term = E[name]
    assert (term, RDF.type, OWL.ObjectProperty) in graph
    assert set(graph.objects(term, RDFS.domain)) == {E[domain]}
    assert set(graph.objects(term, RDFS.range)) == {E[range_]}
    assert list(graph.objects(term, RDFS.label))
    assert list(graph.objects(term, RDFS.comment))

def test_external_classes_exist_in_local_de1_and_foundations(graph, de1):
    closure = Graph()
    closure += de1
    for rel in ["ontology/foundations/entity.ttl", "ontology/foundations/epistemology.ttl",
                "ontology/foundations/context.ttl", "ontology/core/measurement.ttl"]:
        path = ROOT / rel
        assert path.is_file(), f"Missing EFFO prerequisite: {path}"
        closure.parse(path, format="turtle")
    local = {E[n] for n in CLASSES}
    external = {o for p in (RDFS.subClassOf, RDFS.domain, RDFS.range)
                for _,_,o in graph.triples((None,p,None))
                if str(o).startswith(str(E)) and o not in local}
    missing = {str(term) for term in external if (term, RDF.type, OWL.Class) not in closure}
    assert not missing, f"Undeclared referenced class(es): {sorted(missing)}"

def test_positive_schema_inference_paths(graph, de1):
    # Transitive RDFS subclass witnesses, not automatic poverty or legal findings.
    assert (E.DevelopmentPovertyAssessment, RDFS.subClassOf, E.DevelopmentOutcomeAssessment) in graph
    assert (E.DevelopmentOutcomeAssessment, RDFS.subClassOf, E.EvidenceAssessment) in de1
    assert (E.DevelopmentInequalityAssessment, RDFS.subClassOf, E.DevelopmentOutcomeAssessment) in graph
    assert (E.DevelopmentIndicatorSpecification, RDFS.subClassOf, E.InformationContent) in graph

def test_open_world_and_epistemic_safety(graph):
    for predicate in (OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
                      OWL.hasKey, OWL.hasValue, OWL.sameAs, OWL.oneOf):
        assert not list(graph.triples((None,predicate,None)))
    for kind in (OWL.Restriction, OWL.NamedIndividual, OWL.FunctionalProperty,
                 OWL.InverseFunctionalProperty, OWL.TransitiveProperty):
        assert not list(graph.subjects(RDF.type,kind))

def test_unseen_metrics_and_competing_poverty_assessments(graph):
    ex = Namespace("urn:de2:novel:")
    kg = Graph()
    kg += graph
    kg.add((ex.profile, RDF.type, E.DevelopmentDeprivationProfile))
    kg.add((ex.profile, E.developmentDeprivationProfileSituation, ex.unknown_community))
    for indicator in (ex.digital_access_metric, ex.environmental_exposure_metric):
        kg.add((indicator, RDF.type, E.DevelopmentIndicatorSpecification))
        kg.add((ex.profile, E.developmentDeprivationProfileIndicator, indicator))
    for assessment in (ex.account_A, ex.account_B):
        kg.add((assessment, RDF.type, E.DevelopmentPovertyAssessment))
        kg.add((assessment, E.developmentPovertyAssessmentProfile, ex.profile))
    assert len(set(kg.objects(ex.profile, E.developmentDeprivationProfileIndicator))) == 2
    assert len(set(kg.subjects(E.developmentPovertyAssessmentProfile, ex.profile))) == 2
    assert not list(kg.triples((ex.unknown_community, RDF.type, E.DevelopmentPovertyAssessment)))
    assert not list(kg.triples((ex.unknown_community, E.assessmentConclusion, None)))

def test_incompatible_thresholds_are_allowed_without_forced_equivalence(graph):
    ex = Namespace("urn:de2:novel:")
    kg = Graph()
    kg += graph
    for threshold in (ex.national_rule, ex.international_rule):
        kg.add((threshold, RDF.type, E.PovertyThresholdSpecification))
        kg.add((threshold, E.povertyThresholdSpecificationIndicator, ex.per_capita_indicator))
    assert len(set(kg.subjects(E.povertyThresholdSpecificationIndicator, ex.per_capita_indicator))) == 2
    assert (ex.national_rule, OWL.sameAs, ex.international_rule) not in kg
    assert (ex.national_rule, OWL.differentFrom, ex.international_rule) not in kg

def test_no_automatic_discrimination_or_welfare_conclusions(graph):
    # Reported distribution differences alone do not prove causes or normative judgements.
    forbidden = ('isDiscriminatedAgainst', 'causesPoverty', 'isUnjust', 'isPoor', 'isDeprived')
    for s,p,o in graph:
        assert not (str(s).startswith(str(E)) and str(s).split('/')[-1] in forbidden)
        assert not (str(p).startswith(str(E)) and str(p).split('/')[-1] in forbidden)
    assert not list(graph.triples((None, OWL.propertyChainAxiom, None)))
