"""DE5: additive structural integrity, positive RDFS entailments and epistemic KG checks."""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
import pytest
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

E = Namespace("https://w3id.org/effo/")
ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "ontology/domains/development-economics"
MODULE = DIR / "development-economics-rural-urban-migration.ttl"
PREVIOUS = [DIR / "development-economics-foundations.ttl",
            DIR / "development-economics-poverty-inequality.ttl",
            DIR / "development-economics-theories-structural-change.ttl",
            DIR / "development-economics-human-capital-health-demography.ttl"]
ONT = URIRef("https://w3id.org/effo/ontology/domains/development-economics-rural-urban-migration")
CLASSES = {'DevelopmentAgrarianSystemAccount': 'InformationContent', 'DevelopmentLandAccessAssessment': 'DevelopmentConstraintAssessment', 'DevelopmentRuralLivelihoodAccount': 'DevelopmentSituationAccount', 'DevelopmentAgriculturalTransitionAccount': 'DevelopmentStructuralTransformation', 'DevelopmentSettlementSystemAccount': 'InformationContent', 'DevelopmentUrbanisationAssessment': 'DevelopmentOutcomeAssessment', 'DevelopmentMigrationPathwayAccount': 'DevelopmentPathwaySpecification', 'DevelopmentSpatialMechanismComparison': 'DevelopmentMechanismComparison'}
PROPERTIES = {'developmentAgrarianSystemAccountSubject': ('DevelopmentAgrarianSystemAccount', 'Entity'), 'developmentAgrarianSystemAccountProduction': ('DevelopmentAgrarianSystemAccount', 'ProductionStructureDescription'), 'developmentAgrarianSystemAccountInstitution': ('DevelopmentAgrarianSystemAccount', 'InformationContent'), 'developmentAgrarianSystemAccountContext': ('DevelopmentAgrarianSystemAccount', 'Context'), 'developmentAgrarianSystemAccountSource': ('DevelopmentAgrarianSystemAccount', 'SourceVersion'), 'developmentLandAccessAssessmentSubject': ('DevelopmentLandAccessAssessment', 'Entity'), 'developmentLandAccessAssessmentRuleAccount': ('DevelopmentLandAccessAssessment', 'InformationContent'), 'developmentLandAccessAssessmentClaim': ('DevelopmentLandAccessAssessment', 'Proposition'), 'developmentLandAccessAssessmentEvidence': ('DevelopmentLandAccessAssessment', 'EvidenceItem'), 'developmentLandAccessAssessmentContext': ('DevelopmentLandAccessAssessment', 'Context'), 'developmentRuralLivelihoodAccountActivity': ('DevelopmentRuralLivelihoodAccount', 'InformationContent'), 'developmentRuralLivelihoodAccountSituation': ('DevelopmentRuralLivelihoodAccount', 'DevelopmentSituationAccount'), 'developmentRuralLivelihoodAccountAssessment': ('DevelopmentRuralLivelihoodAccount', 'DevelopmentOutcomeAssessment'), 'developmentRuralLivelihoodAccountContext': ('DevelopmentRuralLivelihoodAccount', 'Context'), 'developmentAgriculturalTransitionAccountAgrarian': ('DevelopmentAgriculturalTransitionAccount', 'DevelopmentAgrarianSystemAccount'), 'developmentAgriculturalTransitionAccountMechanism': ('DevelopmentAgriculturalTransitionAccount', 'EconomicMechanismRecord'), 'developmentAgriculturalTransitionAccountSector': ('DevelopmentAgriculturalTransitionAccount', 'DevelopmentSectorTransition'), 'developmentAgriculturalTransitionAccountClaim': ('DevelopmentAgriculturalTransitionAccount', 'Proposition'), 'developmentAgriculturalTransitionAccountContext': ('DevelopmentAgriculturalTransitionAccount', 'Context'), 'developmentSettlementSystemAccountSubject': ('DevelopmentSettlementSystemAccount', 'Entity'), 'developmentSettlementSystemAccountStandard': ('DevelopmentSettlementSystemAccount', 'InformationContent'), 'developmentSettlementSystemAccountMeasurement': ('DevelopmentSettlementSystemAccount', 'EconomicMeasurementRecord'), 'developmentSettlementSystemAccountContext': ('DevelopmentSettlementSystemAccount', 'Context'), 'developmentUrbanisationAssessmentUrbanSettlement': ('DevelopmentUrbanisationAssessment', 'DevelopmentSettlementSystemAccount'), 'developmentUrbanisationAssessmentUrbanIndicator': ('DevelopmentUrbanisationAssessment', 'DevelopmentIndicatorSpecification'), 'developmentUrbanisationAssessmentUrbanClaim': ('DevelopmentUrbanisationAssessment', 'Proposition'), 'developmentUrbanisationAssessmentUrbanEvidence': ('DevelopmentUrbanisationAssessment', 'EvidenceItem'), 'developmentMigrationPathwayAccountOrigin': ('DevelopmentMigrationPathwayAccount', 'Context'), 'developmentMigrationPathwayAccountDestination': ('DevelopmentMigrationPathwayAccount', 'Context'), 'developmentMigrationPathwayAccountDecision': ('DevelopmentMigrationPathwayAccount', 'LabourMobilityDecisionSpecification'), 'developmentMigrationPathwayAccountEpisode': ('DevelopmentMigrationPathwayAccount', 'LabourMigrationEpisode'), 'developmentMigrationPathwayAccountClaim': ('DevelopmentMigrationPathwayAccount', 'Proposition'), 'developmentMigrationPathwayAccountContext': ('DevelopmentMigrationPathwayAccount', 'Context'), 'developmentSpatialMechanismComparisonComparisonAccount': ('DevelopmentSpatialMechanismComparison', 'InformationContent'), 'developmentSpatialMechanismComparisonComparisonEvidence': ('DevelopmentSpatialMechanismComparison', 'EvidenceItem'), 'developmentSpatialMechanismComparisonComparisonClaim': ('DevelopmentSpatialMechanismComparison', 'Proposition'), 'developmentSpatialMechanismComparisonComparisonContext': ('DevelopmentSpatialMechanismComparison', 'Context')}

@pytest.fixture(scope="module")
def graph():
    assert MODULE.is_file(), f"DE5 ontology missing: {MODULE}"
    return Graph().parse(MODULE, format="turtle")

@pytest.fixture(scope="module")
def previous():
    parts = []
    for p in PREVIOUS:
        assert p.is_file(), f"DE1-DE4 prerequisite missing: {p}"
        parts.append(Graph().parse(p, format="turtle"))
    return parts

def declared(g, kind):
    return {s for s in g.subjects(RDF.type, kind) if str(s).startswith(str(E))}

def test_module_identity_version_import(graph,previous):
    assert (ONT, RDF.type, OWL.Ontology) in graph
    assert (ONT, OWL.versionIRI, migrated_version(ROOT, str(ONT)+"/0.1.0-alpha.1")) in graph
    parent = URIRef("https://w3id.org/effo/ontology/domains/development-economics-human-capital-health-demography")
    assert (ONT, OWL.imports, parent) in graph
    assert (parent, RDF.type, OWL.Ontology) in previous[-1]
    assert len(list(graph.subjects(RDF.type, OWL.Ontology))) == 1

@pytest.mark.parametrize("name,parent", sorted(CLASSES.items()))
def test_class_definition(graph,name,parent):
    node=E[name]
    assert (node, RDF.type, OWL.Class) in graph
    assert list(graph.objects(node, RDFS.subClassOf)) == [E[parent]]
    assert len(list(graph.objects(node,RDFS.label))) == 1
    assert len(list(graph.objects(node,RDFS.comment))) == 1

@pytest.mark.parametrize("name,pair", sorted(PROPERTIES.items()))
def test_property_contract(graph,name,pair):
    node=E[name]
    assert (node,RDF.type,OWL.ObjectProperty) in graph
    assert list(graph.objects(node,RDFS.domain)) == [E[pair[0]]]
    assert list(graph.objects(node,RDFS.range)) == [E[pair[1]]]
    assert len(list(graph.objects(node,RDFS.label))) == 1
    assert len(list(graph.objects(node,RDFS.comment))) == 1

def test_exact_new_signature_without_duplicates(graph,previous):
    assert declared(graph, OWL.Class) == {E[k] for k in CLASSES}
    assert declared(graph, OWL.ObjectProperty) == {E[k] for k in PROPERTIES}
    assert not declared(graph, OWL.DatatypeProperty)
    for g in previous:
        for kind in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
            assert not (declared(graph, kind) & declared(g, kind))

def test_development_dependencies_exist(graph,previous):
    union=Graph()
    for g in previous: union+=g
    refs={E[p] for p in CLASSES.values()} | {E[x] for pair in PROPERTIES.values() for x in pair}
    for term in refs:
        if str(term).split('/')[-1].startswith('Development') and term not in {E[n] for n in CLASSES}:
            assert (term,RDF.type,OWL.Class) in union, str(term)

def test_external_reuse_resolves_in_full_repository(graph):
    required={
      'ProductionStructureDescription':'ontology/domains/international-economics-finance/trade-production-networks.ttl',
      'LabourMobilityDecisionSpecification':'ontology/domains/labour-economics/labour-economics-mobility.ttl',
      'LabourMigrationEpisode':'ontology/domains/labour-economics/labour-economics-mobility.ttl',
      'EconomicMechanismRecord':'ontology/core/decisions.ttl',
      'EconomicMeasurementRecord':'ontology/core/measurement.ttl',
      'EvidenceItem':'ontology/foundations/context.ttl',
      'SourceVersion':'ontology/foundations/context.ttl',
      'Proposition':'ontology/foundations/epistemology.ttl',
    }
    for term,rel in required.items():
        path=ROOT/rel
        assert path.is_file(), f"Missing external EFFO dependency: {path}"
        external=Graph().parse(path,format='turtle')
        assert (E[term],RDF.type,OWL.Class) in external, f"Wrong reused class {term} in {rel}"

def test_positive_schema_inference_is_not_truth_inference(graph):
    ex=Namespace('urn:effo:de5:entail:')
    triples=[(ex.pathway,E.developmentMigrationPathwayAccountOrigin,ex.origin),
             (ex.pathway,E.developmentMigrationPathwayAccountEpisode,ex.movement),
             (ex.farming,E.developmentAgrarianSystemAccountProduction,ex.productive_system),
             (ex.urban,E.developmentUrbanisationAssessmentUrbanSettlement,ex.settlement)]
    inferred=Graph()
    for s,p,o in triples:
        inferred.add((s,p,o))
        for domain in graph.objects(p,RDFS.domain): inferred.add((s,RDF.type,domain))
        for range_ in graph.objects(p,RDFS.range): inferred.add((o,RDF.type,range_))
    assert (ex.pathway,RDF.type,E.DevelopmentMigrationPathwayAccount) in inferred
    assert (ex.movement,RDF.type,E.LabourMigrationEpisode) in inferred
    assert (ex.productive_system,RDF.type,E.ProductionStructureDescription) in inferred
    assert (ex.urban,RDF.type,E.DevelopmentUrbanisationAssessment) in inferred
    assert not list(inferred.triples((None,E.assessmentConclusion,None)))
    assert not list(inferred.triples((None,E.legallyOwnsLand,None)))

def test_unseen_periurban_hybrid_livelihoods(graph):
    ex=Namespace('urn:effo:de5:unseen:');kg=Graph();kg+=graph
    for activity in (ex.rooftop_farming,ex.remote_digital_services,ex.water_recycling):
        kg.add((ex.livelihood,E.developmentRuralLivelihoodAccountActivity,activity))
    kg.add((ex.livelihood,E.developmentRuralLivelihoodAccountContext,ex.uncertain_settlement_zone))
    kg.add((ex.settlement,E.developmentSettlementSystemAccountStandard,ex.new_spatial_taxonomy))
    assert len(set(kg.objects(ex.livelihood,E.developmentRuralLivelihoodAccountActivity))) == 3
    assert (ex.livelihood,RDF.type,E.DevelopmentRuralLivelihoodAccount) not in kg  # RDFLib parse is not inference
    assert not list(kg.triples((None,E.hasRuralStatus,None)))

def test_migration_options_do_not_require_actual_episode(graph):
    ex=Namespace('urn:effo:de5:migrate:');kg=Graph();kg+=graph
    kg.add((ex.option,RDF.type,E.DevelopmentMigrationPathwayAccount))
    kg.add((ex.option,E.developmentMigrationPathwayAccountOrigin,ex.home))
    kg.add((ex.option,E.developmentMigrationPathwayAccountDestination,ex.region))
    kg.add((ex.option,E.developmentMigrationPathwayAccountClaim,ex.counterfactual_return))
    assert not list(kg.objects(ex.option,E.developmentMigrationPathwayAccountEpisode))
    assert not list(kg.triples((None,E.automaticWageGain,None)))

def test_competing_land_claims_and_spatial_mechanisms(graph):
    ex=Namespace('urn:effo:de5:rival:');kg=Graph();kg+=graph
    for claim in (ex.customary_tenure,ex.statute_based_tenure):
        kg.add((ex.access,E.developmentLandAccessAssessmentClaim,claim))
    for alternative in (ex.transport_access,ex.agricultural_productivity,ex.water_security):
        kg.add((ex.review,E.developmentSpatialMechanismComparisonComparisonAccount,alternative))
    assert len(set(kg.objects(ex.access,E.developmentLandAccessAssessmentClaim)))==2
    assert len(set(kg.objects(ex.review,E.developmentSpatialMechanismComparisonComparisonAccount)))==3
    assert not list(kg.triples((None,OWL.sameAs,None)))
    assert not list(kg.triples((None,E.legallyEntitled,None)))

def test_official_standards_documented_not_binding(graph):
    urls=[str(x) for x in graph.objects(ONT,RDFS.seeAlso)]
    assert any('fao.org' in v for v in urls)
    assert any('unstats.un.org' in v for v in urls)
    assert any('ilostat.ilo.org' in v for v in urls)
    assert not list(graph.triples((ONT,OWL.equivalentClass,None)))

def test_no_strong_factual_or_normative_axioms(graph):
    forbidden={OWL.equivalentClass,OWL.sameAs,OWL.propertyChainAxiom,OWL.hasKey,
               OWL.disjointUnionOf,OWL.oneOf,OWL.hasValue,OWL.disjointWith}
    assert not any(predicate in forbidden for _,predicate,_ in graph)
    for kind in (OWL.Restriction,OWL.NamedIndividual,OWL.FunctionalProperty,
                 OWL.InverseFunctionalProperty,OWL.TransitiveProperty):
        assert not list(graph.subjects(RDF.type,kind))

def test_absence_of_global_development_claims(graph):
    for name in ('alwaysUrbanises','causesPoverty','guaranteesProductivityGrowth',
                 'impliesMigration','isLegallyOwned','necessarilyImprovesWelfare'):
        assert not list(graph.triples((None,E[name],None)))
