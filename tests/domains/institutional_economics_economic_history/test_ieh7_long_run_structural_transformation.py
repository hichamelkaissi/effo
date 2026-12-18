"""IEH7: historical transformation, measurement comparability and unseen-mechanism competencies.
The complete-repository import/OWL declaration gate runs in CI, not isolated ZIP staging.
"""
from scripts.ontology_consolidation_v1 import migrated_version
from pathlib import Path
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS, OWL
import pytest

ROOT=Path(__file__).resolve().parents[3]
F=ROOT/'ontology/domains/institutional-economics-economic-history/institutional-economic-history-long-run-structural-transformation.ttl'
E=Namespace('https://w3id.org/effo/')
I=URIRef('https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-long-run-structural-transformation')
IMPORTS={URIRef(x) for x in ['https://w3id.org/effo/ontology/domains/institutional-economics-economic-history-markets-firms-states-coordination', 'https://w3id.org/effo/ontology/domains/development-economics-theories-structural-change', 'https://w3id.org/effo/ontology/domains/labour-economics-structural-change', 'https://w3id.org/effo/ontology/domains/international-economics-finance/trade-production-networks', 'https://w3id.org/effo/ontology/domains/monetary-economics/monetary-arrangements', 'https://w3id.org/effo/ontology/domains/industrial-organisation-dynamics', 'https://w3id.org/effo/ontology/domains/macroeconomics-national-accounts']}
CLASSES={'HistoricalDistributionalChangeAssessment': 'EvidenceAssessment',
 'HistoricalEconomicMeasurementComparison': 'EvidenceAssessment',
 'HistoricalIndustrialisationAssessment': 'EvidenceAssessment',
 'HistoricalMonetaryFinancialEvolutionAccount': 'InformationContent',
 'HistoricalStructuralTransformationAccount': 'InformationContent',
 'HistoricalTechnologyTransitionAccount': 'InformationContent',
 'HistoricalTradeIntegrationAssessment': 'EvidenceAssessment',
 'LongRunEconomicTrajectoryComparison': 'InstitutionalTrajectoryComparison'}
PROPERTIES={'historicalDistributionalChangeAssessmentDistributionClaim': ('HistoricalDistributionalChangeAssessment', 'Proposition'),
 'historicalDistributionalChangeAssessmentDistributionContext': ('HistoricalDistributionalChangeAssessment', 'Context'),
 'historicalDistributionalChangeAssessmentDistributionEvidence': ('HistoricalDistributionalChangeAssessment', 'EvidenceItem'),
 'historicalDistributionalChangeAssessmentDistributionMeasure': ('HistoricalDistributionalChangeAssessment', 'StatisticalMeasure'),
 'historicalDistributionalChangeAssessmentDistributionMethod': ('HistoricalDistributionalChangeAssessment', 'AssessmentMethod'),
 'historicalDistributionalChangeAssessmentDistributionSource': ('HistoricalDistributionalChangeAssessment', 'SourceVersion'),
 'historicalMonetaryFinancialEvolutionAccountClaim': ('HistoricalMonetaryFinancialEvolutionAccount', 'Proposition'),
 'historicalMonetaryFinancialEvolutionAccountInstitution': ('HistoricalMonetaryFinancialEvolutionAccount', 'InstitutionalConfigurationAccount'),
 'historicalMonetaryFinancialEvolutionAccountMechanism': ('HistoricalMonetaryFinancialEvolutionAccount', 'EconomicMechanismRecord'),
 'historicalMonetaryFinancialEvolutionAccountSequence': ('HistoricalMonetaryFinancialEvolutionAccount', 'InstitutionalHistoricalSequenceAccount'),
 'historicalMonetaryFinancialEvolutionAccountSource': ('HistoricalMonetaryFinancialEvolutionAccount', 'SourceVersion'),
 'historicalIndustrialisationAssessmentIndustryChange': ('HistoricalIndustrialisationAssessment', 'IndustryEvolutionSpecification'),
 'historicalIndustrialisationAssessmentIndustryClaim': ('HistoricalIndustrialisationAssessment', 'Proposition'),
 'historicalIndustrialisationAssessmentIndustryContext': ('HistoricalIndustrialisationAssessment', 'Context'),
 'historicalIndustrialisationAssessmentIndustryEvidence': ('HistoricalIndustrialisationAssessment', 'EvidenceItem'),
 'historicalIndustrialisationAssessmentIndustryMeasure': ('HistoricalIndustrialisationAssessment', 'StatisticalMeasure'),
 'historicalIndustrialisationAssessmentIndustryMethod': ('HistoricalIndustrialisationAssessment', 'AssessmentMethod'),
 'historicalEconomicMeasurementComparisonClaim': ('HistoricalEconomicMeasurementComparison', 'Proposition'),
 'historicalEconomicMeasurementComparisonEarlier': ('HistoricalEconomicMeasurementComparison', 'StatisticalMeasure'),
 'historicalEconomicMeasurementComparisonFramework': ('HistoricalEconomicMeasurementComparison', 'NationalAccountingFramework'),
 'historicalEconomicMeasurementComparisonLater': ('HistoricalEconomicMeasurementComparison', 'StatisticalMeasure'),
 'historicalEconomicMeasurementComparisonMethod': ('HistoricalEconomicMeasurementComparison', 'StatisticalCompilationMethod'),
 'historicalEconomicMeasurementComparisonSource': ('HistoricalEconomicMeasurementComparison', 'SourceVersion'),
 'historicalMonetaryFinancialEvolutionAccountArrangement': ('HistoricalMonetaryFinancialEvolutionAccount', 'MonetaryArrangementSpecification'),
 'historicalStructuralTransformationAccountClaim': ('HistoricalStructuralTransformationAccount', 'Proposition'),
 'historicalStructuralTransformationAccountEpisode': ('HistoricalStructuralTransformationAccount', 'HistoricalEconomicEpisodeAccount'),
 'historicalStructuralTransformationAccountLabour': ('HistoricalStructuralTransformationAccount', 'LabourStructuralTransformationDescription'),
 'historicalStructuralTransformationAccountProduction': ('HistoricalStructuralTransformationAccount', 'ProductionStructureDescription'),
 'historicalStructuralTransformationAccountSource': ('HistoricalStructuralTransformationAccount', 'SourceVersion'),
 'historicalStructuralTransformationAccountTransition': ('HistoricalStructuralTransformationAccount', 'DevelopmentStructuralTransformation'),
 'historicalTechnologyTransitionAccountClaim': ('HistoricalTechnologyTransitionAccount', 'Proposition'),
 'historicalTechnologyTransitionAccountContext': ('HistoricalTechnologyTransitionAccount', 'Context'),
 'historicalTechnologyTransitionAccountIndustry': ('HistoricalTechnologyTransitionAccount', 'IndustryEvolutionSpecification'),
 'historicalTechnologyTransitionAccountInstitution': ('HistoricalTechnologyTransitionAccount', 'InstitutionalConfigurationAccount'),
 'historicalTechnologyTransitionAccountMechanism': ('HistoricalTechnologyTransitionAccount', 'EconomicMechanismRecord'),
 'historicalTechnologyTransitionAccountSource': ('HistoricalTechnologyTransitionAccount', 'SourceVersion'),
 'historicalTradeIntegrationAssessmentClaim': ('HistoricalTradeIntegrationAssessment', 'Proposition'),
 'historicalTradeIntegrationAssessmentComparison': ('HistoricalTradeIntegrationAssessment', 'TradeProductionComparison'),
 'historicalTradeIntegrationAssessmentContext': ('HistoricalTradeIntegrationAssessment', 'Context'),
 'historicalTradeIntegrationAssessmentEvidence': ('HistoricalTradeIntegrationAssessment', 'EvidenceItem'),
 'historicalTradeIntegrationAssessmentMechanism': ('HistoricalTradeIntegrationAssessment', 'EconomicMechanismRecord'),
 'historicalTradeIntegrationAssessmentProduction': ('HistoricalTradeIntegrationAssessment', 'ProductionStructureDescription'),
 'longRunEconomicTrajectoryComparisonClaim': ('LongRunEconomicTrajectoryComparison', 'Proposition'),
 'longRunEconomicTrajectoryComparisonEarlier': ('LongRunEconomicTrajectoryComparison', 'HistoricalEconomicEpisodeAccount'),
 'longRunEconomicTrajectoryComparisonEvidence': ('LongRunEconomicTrajectoryComparison', 'EvidenceItem'),
 'longRunEconomicTrajectoryComparisonLater': ('LongRunEconomicTrajectoryComparison', 'HistoricalEconomicEpisodeAccount'),
 'longRunEconomicTrajectoryComparisonMechanism': ('LongRunEconomicTrajectoryComparison', 'EconomicMechanismRecord'),
 'longRunEconomicTrajectoryComparisonStructural': ('LongRunEconomicTrajectoryComparison', 'HistoricalStructuralTransformationAccount')}

@pytest.fixture(scope='module')
def graph(): return Graph().parse(F,format='turtle')

def test_ontology_identity_version_and_imports(graph):
    assert set(graph.subjects(RDF.type,OWL.Ontology)) == {I}
    assert (I,OWL.versionIRI,migrated_version(ROOT, str(I)+'/0.1.0-alpha.1')) in graph
    assert set(graph.objects(I,OWL.imports)) == IMPORTS

def test_exact_new_vocabulary_no_collision_with_earlier_ieh(graph):
    assert set(graph.subjects(RDF.type,OWL.Class)) == {E[x] for x in CLASSES}
    assert set(graph.subjects(RDF.type,OWL.ObjectProperty)) == {E[x] for x in PROPERTIES}
    assert not list(graph.subjects(RDF.type,OWL.DatatypeProperty))
    earlier=sorted(F.parent.glob('institutional-economic-history-*.ttl'))
    assert len(earlier)>=7
    for older_path in earlier:
        if older_path==F: continue
        older=Graph().parse(older_path,format='turtle')
        for typ in (OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty):
            assert set(graph.subjects(RDF.type,typ)).isdisjoint(set(older.subjects(RDF.type,typ)))

@pytest.mark.parametrize('name,parent',sorted(CLASSES.items()))
def test_classes_use_existing_superclasses_and_document_semantics(graph,name,parent):
    assert (E[name],RDFS.subClassOf,E[parent]) in graph
    assert list(graph.objects(E[name],RDFS.label))
    assert list(graph.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name,signature',sorted(PROPERTIES.items()))
def test_property_signatures_and_documentation(graph,name,signature):
    dom,ran=signature
    assert (E[name],RDFS.domain,E[dom]) in graph
    assert (E[name],RDFS.range,E[ran]) in graph
    assert list(graph.objects(E[name],RDFS.label))
    assert list(graph.objects(E[name],RDFS.comment))

@pytest.mark.parametrize('name',sorted(PROPERTIES))
def test_properties_do_not_force_universal_historical_mechanisms(graph,name):
    for predicate in (OWL.inverseOf,OWL.equivalentProperty,OWL.propertyChainAxiom,RDFS.subPropertyOf):
        assert not list(graph.objects(E[name],predicate))
    for typ in (OWL.FunctionalProperty,OWL.InverseFunctionalProperty,OWL.SymmetricProperty,OWL.TransitiveProperty):
        assert (E[name],RDF.type,typ) not in graph

@pytest.mark.parametrize('predicate',(OWL.equivalentClass,OWL.disjointWith,OWL.oneOf,OWL.unionOf,OWL.intersectionOf,OWL.complementOf,OWL.hasKey,OWL.sameAs,OWL.allValuesFrom,OWL.someValuesFrom,OWL.hasValue,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality))
def test_no_forced_historical_stages_or_cardinality(graph,predicate):
    assert not list(graph.triples((None,predicate,None)))

def test_canonical_statistical_and_historical_sources_are_version_sensitive(graph):
    urls={str(x) for x in graph.objects(I,RDFS.seeAlso)}
    assert any('sna2025' in x for x in urls)
    assert any('unido.org' in x for x in urls)
    assert any('ilo.org' in x for x in urls)
    assert any('worldbank.org' in x for x in urls)
    assert not list(graph.subjects(RDF.type,OWL.NamedIndividual))

def test_no_unqualified_world_level_causes_or_outcomes(graph):
    # No historical specific fact, causal property chain or welfare ranking is added.
    assert not list(graph.triples((None,OWL.propertyChainAxiom,None)))
    for name in ('RealisedOutcomeRecord','GrossDomesticProduct','DevelopmentStructuralTransformation','InstitutionalRule','Organisation','MonetaryArrangementSpecification'):
        assert (E[name],RDF.type,OWL.Class) not in graph

@pytest.mark.parametrize('scenario',(
 'medieval-textile-network','early-modern-merchant-route','post-war-manufacturing',
 'colonial-export-economy','financial-crisis-transformation','digital-service-reallocation',
 'ai-agent-production','informal-platform-economy','energy-transition',
 'long-run-stagnation','unknown-future-technology','contested-counterfactual'))
def test_unseen_and_rival_growth_mechanisms_are_representable(graph,scenario):
    n=Namespace('urn:effo:ieh7:'+scenario+':')
    g=Graph()
    g.add((n.trajectory,RDF.type,E.LongRunEconomicTrajectoryComparison))
    g.add((n.industrialisation,RDF.type,E.HistoricalIndustrialisationAssessment))
    g.add((n.trade,RDF.type,E.HistoricalTradeIntegrationAssessment))
    g.add((n.measurement,RDF.type,E.HistoricalEconomicMeasurementComparison))
    for pred,obj in ((E.longRunEconomicTrajectoryComparisonMechanism,n.mechanismOne),
                     (E.longRunEconomicTrajectoryComparisonMechanism,n.mechanismTwo),
                     (E.longRunEconomicTrajectoryComparisonClaim,n.rivalClaimOne),
                     (E.longRunEconomicTrajectoryComparisonClaim,n.rivalClaimTwo),
                     (E.longRunEconomicTrajectoryComparisonEvidence,n.incompleteEvidence)):
        g.add((n.trajectory,pred,obj))
    for pred,obj in ((E.historicalEconomicMeasurementComparisonEarlier,n.historicalMeasure),
                     (E.historicalEconomicMeasurementComparisonLater,n.revisedMeasure),
                     (E.historicalEconomicMeasurementComparisonFramework,n.statisticalStandard)):
        g.add((n.measurement,pred,obj))
    assert len(set(g.objects(n.trajectory,E.longRunEconomicTrajectoryComparisonMechanism)))==2
    assert len(set(g.objects(n.trajectory,E.longRunEconomicTrajectoryComparisonClaim)))==2
    assert len(set(g.objects(n.measurement,E.historicalEconomicMeasurementComparisonEarlier)))==1
    assert len(set(g.objects(n.measurement,E.historicalEconomicMeasurementComparisonLater)))==1
    for prohibited in (E.RealisedOutcomeRecord,E.EconomicAgent,E.GameEquilibriumCandidate,E.LegalApplicabilityRecord):
        assert not list(g.subjects(RDF.type,prohibited))
    assert not list(g.triples((None,OWL.sameAs,None)))

def test_positive_typing_of_historical_measurement_and_superclass(graph):
    n=Namespace('urn:effo:ieh7:type:')
    g=Graph()
    g += graph
    g.add((n.comparison,E.historicalEconomicMeasurementComparisonClaim,n.uncertainClaim))
    for _ in range(4):
        add=set()
        for subject,predicate,obj in list(g):
            for klass in graph.objects(predicate,RDFS.domain):add.add((subject,RDF.type,klass))
            for klass in graph.objects(predicate,RDFS.range):add.add((obj,RDF.type,klass))
            if predicate==RDF.type:
                for parent in graph.objects(obj,RDFS.subClassOf):add.add((subject,RDF.type,parent))
        delta=add-set(g)
        if not delta:break
        for x in delta:g.add(x)
    assert (n.comparison,RDF.type,E.HistoricalEconomicMeasurementComparison) in g
    assert (n.comparison,RDF.type,E.EvidenceAssessment) in g
    assert (n.uncertainClaim,RDF.type,E.Proposition) in g
    assert (n.uncertainClaim,RDF.type,E.RealisedOutcomeRecord) not in g

def test_statistical_revisions_remain_distinct_from_historical_economy(graph):
    n=Namespace('urn:effo:ieh7:revision:');g=Graph()
    g.add((n.compare,E.historicalEconomicMeasurementComparisonEarlier,n.reconstruction1980))
    g.add((n.compare,E.historicalEconomicMeasurementComparisonLater,n.reconstruction2025))
    g.add((n.compare,E.historicalEconomicMeasurementComparisonClaim,n.incomparabilityClaim))
    assert n.reconstruction1980 != n.reconstruction2025
    assert len(list(g.objects(n.compare,E.historicalEconomicMeasurementComparisonEarlier)))==1
    assert (E.historicalEconomicMeasurementComparisonEarlier,RDF.type,OWL.FunctionalProperty) not in graph
    assert not list(g.triples((None,OWL.sameAs,None)))

def test_full_repository_import_closure_and_external_declarations():
    # Required in the complete EFFO checkout; no silent skipping or network resolution.
    from scripts.inspect_ontology_modules import inventory,plan
    modules=inventory(ROOT)
    assert str(I) in modules
    closure=plan(modules,[str(I)])
    combined=Graph()
    for entry in closure:combined.parse(ROOT/entry['path'],format='turtle')
    assert set(combined.objects(I,OWL.imports))==IMPORTS
    referenced=set(CLASSES.values()) | {x for pair in PROPERTIES.values() for x in pair}
    declared=set(combined.subjects(RDF.type,OWL.Class))
    assert {E[x] for x in referenced}<=declared
    # All referenced classes are found in this exact imported graph; no remote files.
