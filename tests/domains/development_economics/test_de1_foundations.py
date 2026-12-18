"""DE1: source-based ontology contract with open-world and cross-domain guardrails."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace("https://w3id.org/effo/")
ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "ontology/domains/development-economics/development-economics-foundations.ttl"
ONT = URIRef("https://w3id.org/effo/ontology/domains/development-economics-foundations")
CLASSES = {'DevelopmentInquiry', 'DevelopmentConstraintAssessment', 'DevelopmentSituationAccount', 'DevelopmentOutcomeAssessment', 'DevelopmentComparisonRecord', 'DevelopmentPathwaySpecification'}
PROPERTIES = {'developmentSituationAccountMeasurement', 'developmentPathwaySpecificationContext', 'developmentInquirySituation', 'developmentInquiryConstraint', 'developmentOutcomeAssessmentProposition', 'developmentComparisonRecordSituation', 'developmentInquiryPathway', 'developmentInquiryQuestion', 'developmentSituationAccountSubject', 'developmentSituationAccountContext', 'developmentPathwaySpecificationMechanism', 'developmentComparisonRecordQuestion', 'developmentComparisonRecordEvidence', 'developmentConstraintAssessmentProposition', 'developmentConstraintAssessmentEvidence', 'developmentSituationAccountSource', 'developmentInquiryOutcome'}
SUPERCLASSES = {'DevelopmentInquiry': 'ScientificInvestigation', 'DevelopmentSituationAccount': 'InformationContent', 'DevelopmentOutcomeAssessment': 'EvidenceAssessment', 'DevelopmentConstraintAssessment': 'EvidenceAssessment', 'DevelopmentPathwaySpecification': 'InformationContent', 'DevelopmentComparisonRecord': 'InformationContent'}
SIGNATURE = {'developmentInquirySituation': ('DevelopmentInquiry', 'DevelopmentSituationAccount'), 'developmentInquiryOutcome': ('DevelopmentInquiry', 'DevelopmentOutcomeAssessment'), 'developmentInquiryConstraint': ('DevelopmentInquiry', 'DevelopmentConstraintAssessment'), 'developmentInquiryPathway': ('DevelopmentInquiry', 'DevelopmentPathwaySpecification'), 'developmentInquiryQuestion': ('DevelopmentInquiry', 'Proposition'), 'developmentSituationAccountSubject': ('DevelopmentSituationAccount', 'Entity'), 'developmentSituationAccountContext': ('DevelopmentSituationAccount', 'Context'), 'developmentSituationAccountSource': ('DevelopmentSituationAccount', 'SourceVersion'), 'developmentSituationAccountMeasurement': ('DevelopmentSituationAccount', 'EconomicMeasurementRecord'), 'developmentOutcomeAssessmentProposition': ('DevelopmentOutcomeAssessment', 'Proposition'), 'developmentConstraintAssessmentProposition': ('DevelopmentConstraintAssessment', 'Proposition'), 'developmentConstraintAssessmentEvidence': ('DevelopmentConstraintAssessment', 'EvidenceItem'), 'developmentPathwaySpecificationMechanism': ('DevelopmentPathwaySpecification', 'EconomicMechanismRecord'), 'developmentPathwaySpecificationContext': ('DevelopmentPathwaySpecification', 'Context'), 'developmentComparisonRecordSituation': ('DevelopmentComparisonRecord', 'DevelopmentSituationAccount'), 'developmentComparisonRecordQuestion': ('DevelopmentComparisonRecord', 'Proposition'), 'developmentComparisonRecordEvidence': ('DevelopmentComparisonRecord', 'EvidenceItem')}

@pytest.fixture(scope="module")
def graph():
    assert SOURCE.is_file(), f"Missing DE1 source: {SOURCE}"
    return Graph().parse(SOURCE, format="turtle")

def test_identity_import_version(graph):
    assert (ONT, RDF.type, OWL.Ontology) in graph
    assert (ONT, OWL.versionIRI, migrated_version(ROOT, str(ONT) + "/0.1.0-alpha.1")) in graph
    assert (ONT, OWL.imports, URIRef("https://w3id.org/effo/ontology/core/decisions")) in graph

def test_source_declarations_match_contract(graph):
    actual_classes = {str(s)[len(str(E)):] for s in graph.subjects(RDF.type, OWL.Class) if str(s).startswith(str(E))}
    actual_properties = {str(s)[len(str(E)):] for s in graph.subjects(RDF.type, OWL.ObjectProperty) if str(s).startswith(str(E))}
    assert actual_classes == CLASSES
    assert actual_properties == PROPERTIES
    assert not list(graph.subjects(RDF.type, OWL.DatatypeProperty))

@pytest.mark.parametrize("name,parent", sorted(SUPERCLASSES.items()))
def test_class_reuses_existing_superclasses(graph, name, parent):
    assert (E[name], RDFS.subClassOf, E[parent]) in graph
    assert any(graph.objects(E[name], RDFS.label))
    assert any(graph.objects(E[name], RDFS.comment))

@pytest.mark.parametrize("name,domain,range_", [(k,*v) for k,v in sorted(SIGNATURE.items())])
def test_property_has_exact_scope_and_documentation(graph, name, domain, range_):
    term = E[name]
    assert (term, RDF.type, OWL.ObjectProperty) in graph
    assert set(graph.objects(term, RDFS.domain)) == {E[domain]}
    assert set(graph.objects(term, RDFS.range)) == {E[range_]}
    assert any(graph.objects(term, RDFS.label))
    assert any(graph.objects(term, RDFS.comment))

def test_local_import_target_and_referenced_classes_exist(graph):
    core = ROOT / "ontology/core/decisions.ttl"
    assert core.is_file(), f"Missing dependency: {core}"
    closure = Graph()
    for rel in ["ontology/foundations/entity.ttl", "ontology/foundations/epistemology.ttl",
                "ontology/foundations/context.ttl", "ontology/core/agents.ttl",
                "ontology/core/measurement.ttl", "ontology/core/decisions.ttl"]:
        p = ROOT / rel
        assert p.is_file(), f"Missing prerequisite: {p}"
        closure.parse(p, format="turtle")
    external = {obj for pred in (RDFS.subClassOf, RDFS.domain, RDFS.range)
                for _,_,obj in graph.triples((None,pred,None))
                if str(obj).startswith(str(E)) and obj not in {E[n] for n in CLASSES}}
    assert all((term,RDF.type,OWL.Class) in closure for term in external), sorted(str(x) for x in external if (x,RDF.type,OWL.Class) not in closure)

def test_no_premature_closures_or_causal_entailments(graph):
    for pred in (OWL.equivalentClass, OWL.disjointWith, OWL.propertyChainAxiom,
                 OWL.hasKey, OWL.oneOf, OWL.sameAs, OWL.hasValue):
        assert not list(graph.triples((None,pred,None)))
    for kind in (OWL.FunctionalProperty, OWL.InverseFunctionalProperty,
                 OWL.TransitiveProperty, OWL.Restriction, OWL.NamedIndividual):
        assert not list(graph.subjects(RDF.type,kind))

def test_unseen_referent_and_competing_constraint_accounts(graph):
    kg = Graph()
    kg += graph
    a, b, subject, situation = [URIRef('urn:de1:novel:' + x) for x in ('a','b','referent','situation')]
    kg.add((situation,RDF.type,E.DevelopmentSituationAccount))
    kg.add((situation,E.developmentSituationAccountSubject,subject))
    for candidate in (a,b):
        kg.add((candidate,RDF.type,E.DevelopmentConstraintAssessment))
        kg.add((URIRef('urn:de1:novel:inquiry'),E.developmentInquiryConstraint,candidate))
    assert len(set(kg.objects(URIRef('urn:de1:novel:inquiry'),E.developmentInquiryConstraint))) == 2
    assert not list(kg.triples((subject,E.assessmentConclusion,None)))
    assert not list(kg.triples((subject,RDF.type,E.EconomicAgent)))
