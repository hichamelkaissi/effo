"""DE4: additive schema contract, local semantic closure and unfamiliar-KG competencies."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

E = Namespace('https://w3id.org/effo/')
ROOT = Path(__file__).resolve().parents[3]
DOMAIN = ROOT / 'ontology/domains/development-economics'
SOURCE = DOMAIN / 'development-economics-human-capital-health-demography.ttl'
UPSTREAM = [
    DOMAIN / 'development-economics-foundations.ttl',
    DOMAIN / 'development-economics-poverty-inequality.ttl',
    DOMAIN / 'development-economics-theories-structural-change.ttl',
]
ONT = URIRef('https://w3id.org/effo/ontology/domains/development-economics-human-capital-health-demography')
CLASSES = {'DevelopmentHumanCapitalFormationAccount': 'InformationContent', 'DevelopmentEducationAccessAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentLearningOutcomeAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentHealthBurdenAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentDemographicChangeAccount': 'InformationContent', 'DevelopmentLifeCourseAccount': 'InformationContent', 'DevelopmentCapabilityOpportunityAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentHumanMechanismComparison': 'DevelopmentComparisonRecord'}
PROPERTIES = {'developmentHumanCapitalFormationAccountSubject': ('DevelopmentHumanCapitalFormationAccount', 'Entity'), 'developmentHumanCapitalFormationAccountEducation': ('DevelopmentHumanCapitalFormationAccount', 'DevelopmentEducationAccessAssessment'), 'developmentHumanCapitalFormationAccountLearning': ('DevelopmentHumanCapitalFormationAccount', 'DevelopmentLearningOutcomeAssessment'), 'developmentHumanCapitalFormationAccountHealth': ('DevelopmentHumanCapitalFormationAccount', 'DevelopmentHealthBurdenAssessment'), 'developmentHumanCapitalFormationAccountMechanism': ('DevelopmentHumanCapitalFormationAccount', 'EconomicMechanismRecord'), 'developmentHumanCapitalFormationAccountContext': ('DevelopmentHumanCapitalFormationAccount', 'Context'), 'developmentHumanCapitalFormationAccountSource': ('DevelopmentHumanCapitalFormationAccount', 'SourceVersion'), 'developmentEducationAccessAssessmentSituation': ('DevelopmentEducationAccessAssessment', 'DevelopmentSituationAccount'), 'developmentEducationAccessAssessmentIndicator': ('DevelopmentEducationAccessAssessment', 'DevelopmentIndicatorSpecification'), 'developmentEducationAccessAssessmentClaim': ('DevelopmentEducationAccessAssessment', 'Proposition'), 'developmentEducationAccessAssessmentEvidence': ('DevelopmentEducationAccessAssessment', 'EvidenceItem'), 'developmentLearningOutcomeAssessmentIndicator': ('DevelopmentLearningOutcomeAssessment', 'DevelopmentIndicatorSpecification'), 'developmentLearningOutcomeAssessmentEducation': ('DevelopmentLearningOutcomeAssessment', 'DevelopmentEducationAccessAssessment'), 'developmentLearningOutcomeAssessmentClaim': ('DevelopmentLearningOutcomeAssessment', 'Proposition'), 'developmentLearningOutcomeAssessmentEvidence': ('DevelopmentLearningOutcomeAssessment', 'EvidenceItem'), 'developmentHealthBurdenAssessmentSituation': ('DevelopmentHealthBurdenAssessment', 'DevelopmentSituationAccount'), 'developmentHealthBurdenAssessmentIndicator': ('DevelopmentHealthBurdenAssessment', 'DevelopmentIndicatorSpecification'), 'developmentHealthBurdenAssessmentClaim': ('DevelopmentHealthBurdenAssessment', 'Proposition'), 'developmentHealthBurdenAssessmentEvidence': ('DevelopmentHealthBurdenAssessment', 'EvidenceItem'), 'developmentDemographicChangeAccountDemographyPopulation': ('DevelopmentDemographicChangeAccount', 'Entity'), 'developmentDemographicChangeAccountDemographyIndicator': ('DevelopmentDemographicChangeAccount', 'DevelopmentIndicatorSpecification'), 'developmentDemographicChangeAccountDemographyMeasurement': ('DevelopmentDemographicChangeAccount', 'EconomicMeasurementRecord'), 'developmentDemographicChangeAccountDemographyPathway': ('DevelopmentDemographicChangeAccount', 'DevelopmentPathwaySpecification'), 'developmentDemographicChangeAccountDemographyContext': ('DevelopmentDemographicChangeAccount', 'Context'), 'developmentDemographicChangeAccountDemographySource': ('DevelopmentDemographicChangeAccount', 'SourceVersion'), 'developmentLifeCourseAccountSubject': ('DevelopmentLifeCourseAccount', 'Entity'), 'developmentLifeCourseAccountContext': ('DevelopmentLifeCourseAccount', 'Context'), 'developmentLifeCourseAccountAssessment': ('DevelopmentLifeCourseAccount', 'DevelopmentOutcomeAssessment'), 'developmentLifeCourseAccountMechanism': ('DevelopmentLifeCourseAccount', 'EconomicMechanismRecord'), 'developmentCapabilityOpportunityAssessmentSubject': ('DevelopmentCapabilityOpportunityAssessment', 'Entity'), 'developmentCapabilityOpportunityAssessmentStandard': ('DevelopmentCapabilityOpportunityAssessment', 'InformationContent'), 'developmentCapabilityOpportunityAssessmentClaim': ('DevelopmentCapabilityOpportunityAssessment', 'Proposition'), 'developmentCapabilityOpportunityAssessmentEvidence': ('DevelopmentCapabilityOpportunityAssessment', 'EvidenceItem'), 'developmentHumanMechanismComparisonAccount': ('DevelopmentHumanMechanismComparison', 'DevelopmentHumanCapitalFormationAccount'), 'developmentHumanMechanismComparisonClaim': ('DevelopmentHumanMechanismComparison', 'Proposition'), 'developmentHumanMechanismComparisonContext': ('DevelopmentHumanMechanismComparison', 'Context'), 'developmentHumanMechanismComparisonEvidence': ('DevelopmentHumanMechanismComparison', 'EvidenceItem')}

@pytest.fixture(scope='module')
def graph():
    assert SOURCE.is_file(), f'Missing DE4 ontology: {SOURCE}'
    return Graph().parse(SOURCE, format='turtle')

@pytest.fixture(scope='module')
def upstream():
    parts=[]
    for p in UPSTREAM:
        assert p.is_file(), f'Missing DE1-DE3 dependency: {p}'
        parts.append(Graph().parse(p, format='turtle'))
    return parts

def test_identity_version_import_and_attribution(graph,upstream):
    assert (ONT,RDF.type,OWL.Ontology) in graph
    assert (ONT,OWL.versionIRI,migrated_version(ROOT, str(ONT)+'/0.1.0-alpha.1')) in graph
    parent=URIRef('https://w3id.org/effo/ontology/domains/development-economics-theories-structural-change')
    assert (ONT,OWL.imports,parent) in graph
    assert (parent,RDF.type,OWL.Ontology) in upstream[2]
    for required in ('unesco','who.int','unstats.un.org'):
        assert any(required in str(x) for x in graph.objects(ONT,RDFS.seeAlso))

@pytest.mark.parametrize('name,parent',sorted(CLASSES.items()))
def test_class_is_documented_and_reuses_base(graph,name,parent):
    term=E[name]
    assert (term,RDF.type,OWL.Class) in graph
    assert list(graph.objects(term,RDFS.subClassOf)) == [E[parent]]
    assert len(list(graph.objects(term,RDFS.label))) == 1
    assert len(list(graph.objects(term,RDFS.comment))) == 1

@pytest.mark.parametrize('name,types',sorted(PROPERTIES.items()))
def test_property_is_documented_and_has_one_domain_and_range(graph,name,types):
    term=E[name]
    assert (term,RDF.type,OWL.ObjectProperty) in graph
    assert list(graph.objects(term,RDFS.domain)) == [E[types[0]]]
    assert list(graph.objects(term,RDFS.range)) == [E[types[1]]]
    assert len(list(graph.objects(term,RDFS.label))) == 1
    assert len(list(graph.objects(term,RDFS.comment))) == 1

def declared(g,kind):
    return {s for s in g.subjects(RDF.type,kind) if str(s).startswith(str(E))}

def test_exact_additive_signature_and_no_previous_declarations(graph,upstream):
    assert declared(graph,OWL.Class)=={E[x] for x in CLASSES}
    assert declared(graph,OWL.ObjectProperty)=={E[x] for x in PROPERTIES}
    assert not declared(graph,OWL.DatatypeProperty)
    for old in upstream:
        for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            assert not (declared(old,typ)&(declared(graph,typ)))

def test_references_existing_de1_de2_de3_classes(graph,upstream):
    combined=Graph()
    for g in upstream: combined+=g
    expected={E[x] for x in CLASSES}
    parent_refs={v for c in CLASSES.values() for v in [E[c]]}
    linked_refs={E[v] for dom,rng in PROPERTIES.values() for v in (dom,rng)}
    referenced=(parent_refs|linked_refs)-expected
    local_declared=declared(combined,OWL.Class)
    # Dependencies provided by the external EFFO foundation/core are checked independently below.
    de_specific={x for x in referenced if str(x).startswith(str(E)+'Development')}
    assert de_specific <= local_declared, sorted(map(str,de_specific-local_declared))
    assert (E.DevelopmentIndicatorSpecification,RDF.type,OWL.Class) in combined
    assert (E.DevelopmentMechanismComparison,RDF.type,OWL.Class) in combined

def test_well_scoped_rdfs_entailment_and_no_extra_welfare_conclusion(graph,upstream):
    # Positive entailments are computed explicitly; plain RDFLib parse is not a reasoner.
    ex=Namespace('urn:de4:inference:')
    facts=[(ex.account,E.developmentHumanCapitalFormationAccountLearning,ex.learning),
           (ex.learning,E.developmentLearningOutcomeAssessmentEducation,ex.access),
           (ex.demography,E.developmentDemographicChangeAccountDemographyPopulation,ex.population)]
    inferred=Graph()
    for s,p,o in facts:
        inferred.add((s,p,o))
        for dom in graph.objects(p,RDFS.domain): inferred.add((s,RDF.type,dom))
        for rng in graph.objects(p,RDFS.range): inferred.add((o,RDF.type,rng))
    assert (ex.account,RDF.type,E.DevelopmentHumanCapitalFormationAccount) in inferred
    assert (ex.learning,RDF.type,E.DevelopmentLearningOutcomeAssessment) in inferred
    assert (ex.access,RDF.type,E.DevelopmentEducationAccessAssessment) in inferred
    assert (ex.population,RDF.type,E.Entity) in inferred
    assert (E.DevelopmentLearningOutcomeAssessment,RDFS.subClassOf,E.DevelopmentOutcomeAssessment) in graph
    assert not list(inferred.triples((None,E.assessmentConclusion,None)))
    assert (ex.access,RDF.type,E.DevelopmentLearningOutcomeAssessment) not in inferred

def test_unseen_hybrid_digital_learning_and_health_mechanisms_can_coexist(graph):
    ex=Namespace('urn:de4:new:')
    kg=Graph();kg+=graph
    for candidate in (ex.remote_tutoring,ex_neuro:=ex.neuroadaptive_training):
        kg.add((candidate,RDF.type,E.DevelopmentHumanCapitalFormationAccount))
        kg.add((ex.comparison,E.developmentHumanMechanismComparisonAccount,candidate))
        kg.add((candidate,E.developmentHumanCapitalFormationAccountLearning,ex.learning_assessment))
    kg.add((ex.learning_assessment,E.developmentLearningOutcomeAssessmentIndicator,ex.novel_learning_indicator))
    kg.add((ex.comparison,E.developmentHumanMechanismComparisonClaim,ex.contested_transfer_hypothesis))
    assert len(set(kg.objects(ex.comparison,E.developmentHumanMechanismComparisonAccount)))==2
    assert (ex.remote_tutoring,OWL.sameAs,ex.neuroadaptive_training) not in kg
    assert (ex.contested_transfer_hypothesis,RDF.type,E.Proposition) not in kg
    assert not list(kg.triples((None,E.assessmentConclusion,None)))

def test_competing_population_scenarios_without_deterministic_stages(graph):
    ex=Namespace('urn:de4:demography:');kg=Graph();kg+=graph
    for scenario in (ex.ageing,ex_migration:=ex.migration,ex.cohort_shift):
        kg.add((scenario,RDF.type,E.DevelopmentDemographicChangeAccount))
        kg.add((scenario,E.developmentDemographicChangeAccountDemographyPopulation,ex.population))
        kg.add((scenario,E.developmentDemographicChangeAccountDemographyContext,ex.reference_period))
    assert len(set(kg.subjects(E.developmentDemographicChangeAccountDemographyPopulation,ex.population)))==3
    for pred in ('hasDemographicDividend','causesEconomicGrowth','inevitablyConverges','hasPovertyCause'):
        assert not list(kg.triples((None,E[pred],None)))

def test_capabilities_are_not_reduced_to_human_capital_or_income(graph):
    ex=Namespace('urn:de4:capability:');kg=Graph();kg+=graph
    kg.add((ex.opportunity,RDF.type,E.DevelopmentCapabilityOpportunityAssessment))
    kg.add((ex.opportunity,E.developmentCapabilityOpportunityAssessmentStandard,ex.unknown_future_framework))
    kg.add((ex.opportunity,E.developmentCapabilityOpportunityAssessmentClaim,ex.access_to_new_technology))
    assert (E.DevelopmentCapabilityOpportunityAssessment,RDFS.subClassOf,E.DevelopmentOutcomeAssessment) in graph
    assert (ex.opportunity,RDF.type,E.DevelopmentHumanCapitalFormationAccount) not in kg
    assert not list(kg.triples((None,E.isWelfareMaximising,None)))

def test_no_automatic_causal_or_normative_axioms(graph):
    forbidden={OWL.equivalentClass,OWL.sameAs,OWL.propertyChainAxiom,OWL.hasKey,
               OWL.disjointUnionOf,OWL.oneOf,OWL.hasValue,OWL.disjointWith}
    assert not any(p in forbidden for _,p,_ in graph)
    assert not list(graph.subjects(RDF.type,OWL.NamedIndividual))
    for typ in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.TransitiveProperty,OWL.Restriction):
        assert not list(graph.subjects(RDF.type,typ))
    assert not list(graph.triples((None,E.assessmentConclusion,None)))

def test_external_classes_resolve_in_actual_repo(graph,upstream):
    # Deliberately fail closed when invoked outside a full repo; no staging skips in CI.
    paths=[
        ROOT/'ontology/foundations/entity.ttl',
        ROOT/'ontology/foundations/epistemology.ttl',
        ROOT/'ontology/foundations/context.ttl',
        ROOT/'ontology/core/measurement.ttl',
        ROOT/'ontology/core/decisions.ttl',
    ]
    closure=Graph()
    for part in upstream: closure+=part
    for path in paths:
        assert path.is_file(),f'Missing full-repository prerequisite: {path}'
        closure.parse(path,format='turtle')
    new={E[x] for x in CLASSES}
    references={obj for predicate in (RDFS.subClassOf,RDFS.domain,RDFS.range)
       for _,_,obj in graph.triples((None,predicate,None)) if str(obj).startswith(str(E)) and obj not in new}
    unresolved=[str(x) for x in references if (x,RDF.type,OWL.Class) not in closure]
    assert not unresolved,unresolved
